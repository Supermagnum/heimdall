#!/usr/bin/env python3
"""P3.8b — CT Σ-Δ coefficient remap with DAC pulse + ELD [MODEL].

1) Continuous-time behavioral (actual a_i = 1/(R_i C_i fs), DAC pulse, delay)
   must reproduce circuit-class ~34–41 dB SNDR with the P3.8 map.
2) Re-map for NRZ / RZ with comparator→DAC delay and ELD compensation path
   into INT3; pick pulse that recovers model SQNR; report jitter sensitivity.
3) Emit new a_i / R / C / k_eld for build_ctsd.

No PDK required. Run:
  python3 -u run_p38b_ctsd_remap.py | tee out/summary_p38b_ctsd_remap.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p34_ctsd_arch as ARCH
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38b_ctsd_remap.txt")

FS = 36e6
BW = 12.5e3
CI = 14.4676e-12
# P3.8 map (DT a_i used as 1/(R C fs) without ELD)
A_OLD = (0.04, 0.15, 0.4)
C_OLD = (0.15, 0.4)  # feedback to INT2 / INT3
N_SHORT = 32768
AMP = 0.5  # FS fraction in ±1 units
DELAY = 1  # DFF: DAC updates one sample after compare [SCH]
STEPS = 8  # substeps per clock for CT integration


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def r_of(a: float, ci: float = CI, fs: float = FS) -> float:
    return 1.0 / (a * fs * ci)


def band_sndr_bits(ys: np.ndarray, f_tone: float, fs: float = FS) -> dict:
    return G._band_sndr(ys.astype(float), f_tone)


def inband_tone(n: int, fs: float = FS) -> float:
    # Match G.inband_tone_hz: largest odd bin under BW with nfft after skip
    nfft = 1 << int(math.floor(math.log2(max(n - n // 4, 2))))
    bin_hz = fs / nfft
    k_bw = max(2, int(round(BW / bin_hz)))
    # tone near 1/3 of band
    k = max(1, min(k_bw - 2, int(round(k_bw / 3))))
    if k % 2 == 0:
        k = max(1, k - 1)
    return k * bin_hz


def ct_step(
    x: np.ndarray,
    u: float,
    dac: float,
    a: tuple[float, float, float],
    c: tuple[float, float],
    k_eld: float,
    dt: float,
) -> np.ndarray:
    """One Euler step of CIFB-3 CT (normalized Ts=1 units via a_i)."""
    a1, a2, a3 = a
    c2, c3 = c
    x1, x2, x3 = x
    dx1 = a1 * (u - dac)
    dx2 = a2 * (x1 - c2 * dac)
    dx3 = a3 * (x2 - c3 * dac) + k_eld * dac
    return np.array([x1 + dx1 * dt, x2 + dx2 * dt, x3 + dx3 * dt], dtype=float)


def simulate_ct(
    a: tuple[float, float, float],
    c: tuple[float, float],
    *,
    pulse: str = "nrz",
    delay: int = DELAY,
    k_eld: float = 0.0,
    n: int = N_SHORT,
    amp: float = AMP,
    jitter_rms: float = 0.0,
    seed: int = 1,
) -> dict:
    """CT CIFB-3 behavioral. time unit = 1/fs; a_i already = 1/(R C fs).

    pulse: 'nrz' | 'rz' (half-period return to 0)
    delay: integer samples before DAC applies new bit (DFF ≈ 1)
    jitter_rms: rms timing error as fraction of Ts on DAC edges [MODEL]
    """
    rng = np.random.default_rng(seed)
    f_tone = inband_tone(n)
    x = np.zeros(3)
    y = 0.0
    dac_pipe = [0.0] * max(delay, 0)
    bits = []
    dt = 1.0 / STEPS
    for k in range(n):
        u = amp * math.sin(2.0 * math.pi * f_tone * k / FS)
        # quantize at start of period (after prior DAC settled)
        y = 1.0 if x[2] >= 0.0 else -1.0
        bits.append(y)
        if delay > 0:
            dac_pipe.append(y)
            dac_val = dac_pipe.pop(0)
        else:
            dac_val = y
        # substeps
        for s in range(STEPS):
            frac = (s + 0.5) / STEPS
            if pulse == "rz":
                # active first half; optional edge jitter
                edge = 0.5
                if jitter_rms > 0.0:
                    edge = min(0.9, max(0.1, 0.5 + float(rng.normal(0.0, jitter_rms))))
                dac = dac_val if frac < edge else 0.0
            else:
                dac = dac_val
                if jitter_rms > 0.0 and s == 0:
                    # NRZ: smear first substep weight
                    dac *= 1.0 + float(rng.normal(0.0, jitter_rms))
            x = ct_step(x, u, dac, a, c, k_eld, dt)
            # soft clip integrators (supply-like)
            x = np.clip(x, -5.0, 5.0)
    ys = np.asarray(bits[n // 4 :], dtype=float)
    m = band_sndr_bits(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    return dict(
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        toggles=tog,
        k_bw=m["k_bw"],
        nfft=m["nfft"],
        f_tone=f_tone,
        valid=tog >= 8 and 0.2 <= m["duty"] <= 0.8,
        a=a,
        c=c,
        k_eld=k_eld,
        pulse=pulse,
        delay=delay,
    )


def dt_reference(n: int = N_SHORT, amp: float = AMP) -> dict:
    a1, a2, a3 = A_OLD
    c2, c3 = C_OLD
    f_tone = inband_tone(n)
    x1 = x2 = x3 = 0.0
    y = 0.0
    bits = []
    for k in range(n):
        u = amp * math.sin(2.0 * math.pi * f_tone * k / FS)
        x1 = x1 + a1 * (u - y)
        x2 = x2 + a2 * (x1 - c2 * y)
        x3 = x3 + a3 * (x2 - c3 * y)
        y = 1.0 if x3 >= 0.0 else -1.0
        bits.append(y)
    ys = np.asarray(bits[n // 4 :], dtype=float)
    m = band_sndr_bits(ys, f_tone)
    b, aa = ARCH.ntf_cifb_3()
    return dict(
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        toggles=int(np.sum(np.abs(np.diff(ys)) > 0.5)),
        dr_ntf=ARCH.dr_from_ntf(b, aa, FS, BW),
        f_tone=f_tone,
    )


def optimize_map(pulse: str, delay: int = DELAY) -> dict:
    """Grid + refine on a_i, c, k_eld for max valid SNDR [MODEL]."""
    best = None
    # Compact grid: hold feedforward a≈DT; sweep feedback + ELD (main ELD knob)
    for a1, a2, a3 in (
        (0.04, 0.15, 0.40),
        (0.03, 0.12, 0.35),
        (0.05, 0.18, 0.45),
        (0.035, 0.14, 0.50),
    ):
        for c2 in (0.10, 0.15, 0.20):
            for c3 in (0.30, 0.40, 0.50):
                for k_eld in (0.0, 0.08, 0.15, 0.25, 0.35, 0.50, 0.65):
                    r = simulate_ct(
                        (a1, a2, a3),
                        (c2, c3),
                        pulse=pulse,
                        delay=delay,
                        k_eld=k_eld,
                        n=8192,
                        amp=AMP,
                    )
                    if not r["valid"]:
                        continue
                    if best is None or r["sndr_db"] > best["sndr_db"]:
                        best = r
    if best is None:
        return dict(ok=False, pulse=pulse)
    a0, c0, k0 = best["a"], best["c"], best["k_eld"]
    refined = best
    for da1 in (-0.005, 0.0, 0.005):
        for da3 in (-0.05, 0.0, 0.05):
            for dk in (-0.08, -0.04, 0.0, 0.04, 0.08, 0.12):
                a = (
                    max(0.015, a0[0] + da1),
                    a0[1],
                    max(0.20, a0[2] + da3),
                )
                r = simulate_ct(
                    a,
                    c0,
                    pulse=pulse,
                    delay=delay,
                    k_eld=max(0.0, k0 + dk),
                    n=N_SHORT,
                )
                if r["valid"] and r["sndr_db"] > refined["sndr_db"]:
                    refined = r
    refined["ok"] = refined["sndr_db"] >= 60.0
    return refined


def jitter_sweep(cfg: dict) -> list[dict]:
    rows = []
    for jrms in (0.0, 0.001, 0.002, 0.005, 0.01):
        r = simulate_ct(
            cfg["a"],
            cfg["c"],
            pulse=cfg["pulse"],
            delay=cfg["delay"],
            k_eld=cfg["k_eld"],
            n=16384,
            jitter_rms=jrms,
        )
        rows.append(dict(jrms=jrms, sndr_db=r["sndr_db"], valid=r["valid"]))
    return rows


def emit_build_env(cfg: dict) -> str:
    a1, a2, a3 = cfg["a"]
    c2, c3 = cfg["c"]
    k = cfg["k_eld"]
    # Keep Ci; map R from a; ELD as parallel R from DAC taps to INT3 summing
    # 1/(R_eld Ci) = k_eld * fs → R_eld = 1/(k_eld fs Ci)
    lines = [
        f"# P3.8b remap env ({cfg['pulse']}, delay={cfg['delay']})",
        f"CTSD_FS={FS}",
        f"CTSD_CINT={CI}",
        f"CTSD_A1={a1:.6g}",
        f"CTSD_A2={a2:.6g}",
        f"CTSD_A3={a3:.6g}",
        f"CTSD_C2={c2:.6g}",
        f"CTSD_C3={c3:.6g}",
        f"CTSD_K_ELD={k:.6g}",
        f"CTSD_PULSE={cfg['pulse']}",
        f"CTSD_DAC_DELAY={cfg['delay']}",
        f"R1={r_of(a1):.6g}",
        f"R2={r_of(a2):.6g}",
        f"R3={r_of(a3):.6g}",
        f"RDAC={r_of(a1):.6g}",
        f"R_ELD={r_of(k) if k > 1e-6 else float('inf'):.6g}",
        f"C2_fb_scale={c2 / a2:.6g}  # R_fb2 = R2 / (c2/a2) if separate",
        f"C3_fb_scale={c3 / a3:.6g}",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    open(OUT_SUM, "w").write("")
    append("# P3.8b CT Σ-Δ remap with ELD [MODEL]\n")
    append(f"FS={FS/1e6:.0f} MHz Ci={CI*1e12:.4g} pF BW={BW/1e3:.1f} kHz\n")
    append(f"Old map a={A_OLD} c_fb={C_OLD} delay={DELAY} (DFF) [SCH/MODEL]\n")

    # --- 1 reproduce ---
    append("## 1 — Reproduce circuit-class SNDR with CT behavioral [MODEL]\n")
    dt = dt_reference()
    append(
        f"| Case | SNDR | duty | tog | note | Tag |\n"
        f"|---|---:|---:|---:|---|---|\n"
        f"| DT CIFB (no ELD) | {dt['sndr_db']:.1f} | {dt['duty']:.3f} | "
        f"{dt['toggles']} | NTF DR={dt['dr_ntf']:.1f} | MODEL |"
    )
    rows_rep = []
    for pulse in ("nrz", "rz"):
        for dly in (0, 1):
            r = simulate_ct(A_OLD, C_OLD, pulse=pulse, delay=dly, k_eld=0.0, n=N_SHORT)
            rows_rep.append(r)
            append(
                f"| CT old map {pulse} dly={dly} | {r['sndr_db']:.1f} | "
                f"{r['duty']:.3f} | {r['toggles']} | "
                f"{'valid' if r['valid'] else 'invalid'} | MODEL |"
            )
    # Expect delay=1 NRZ ~40 dB class
    nrz_d1 = next(r for r in rows_rep if r["pulse"] == "nrz" and r["delay"] == 1)
    rz_d1 = next(r for r in rows_rep if r["pulse"] == "rz" and r["delay"] == 1)
    append(
        f"\nReproduce gate: NRZ dly=1 SNDR={nrz_d1['sndr_db']:.1f} "
        f"(circuit NRZ was 40.6) [MODEL vs SCH]\n"
        f"RZ dly=1 SNDR={rz_d1['sndr_db']:.1f} (circuit RZ was 27.3) [MODEL vs SCH]\n"
    )

    # --- 2 remap ---
    append("\n## 2 — Remap with ELD compensation [MODEL]\n")
    append("Optimizing NRZ and RZ (delay=1)…\n")
    maps = {}
    for pulse in ("nrz", "rz"):
        append(f"  scout {pulse}…")
        maps[pulse] = optimize_map(pulse, delay=DELAY)
        m = maps[pulse]
        if not m.get("a"):
            append(f"| {pulse} | FAIL | — | — | — | MODEL |")
            continue
        append(
            f"| {pulse} remapped | {m['sndr_db']:.1f} | a={m['a']} c={m['c']} "
            f"k_eld={m['k_eld']:.3f} | {'PASS' if m.get('ok') else 'MISS'} | MODEL |"
        )

    # pick winner
    cands = [m for m in maps.values() if m.get("a") and m.get("valid")]
    if not cands:
        append("\nNo valid remapped map — stop.\n")
        return 1
    # Prefer NRZ if within 3 dB of best
    best = max(cands, key=lambda r: r["sndr_db"])
    nrz = maps.get("nrz")
    if (
        nrz
        and nrz.get("valid")
        and nrz["sndr_db"] >= best["sndr_db"] - 3.0
    ):
        chosen = nrz
    else:
        chosen = best
    append(
        f"\n**Chosen pulse: {chosen['pulse']}** SNDR={chosen['sndr_db']:.1f} dB "
        f"a={chosen['a']} c={chosen['c']} k_eld={chosen['k_eld']:.3f} [MODEL]\n"
    )

    append("\n### Jitter sensitivity (rms edge / Ts) [MODEL]\n")
    append("| pulse | jrms | SNDR | valid | Tag |")
    append("|---|---:|---:|---|---|")
    for pulse, m in maps.items():
        if not m.get("a"):
            continue
        for row in jitter_sweep(m):
            append(
                f"| {pulse} | {row['jrms']:.3f} | {row['sndr_db']:.1f} | "
                f"{row['valid']} | MODEL |"
            )

    env = emit_build_env(chosen)
    open(os.path.join(HERE, "out", "p38b_remap_env.txt"), "w").write(env)
    append("\n## Emit for build_ctsd\n")
    append("```")
    append(env.rstrip())
    append("```")

    # Save chosen as JSON-ish for apply script
    open(os.path.join(HERE, "out", "p38b_remap_chosen.txt"), "w").write(
        f"pulse={chosen['pulse']}\n"
        f"a1={chosen['a'][0]}\na2={chosen['a'][1]}\na3={chosen['a'][2]}\n"
        f"c2={chosen['c'][0]}\nc3={chosen['c'][1]}\n"
        f"k_eld={chosen['k_eld']}\n"
        f"delay={chosen['delay']}\n"
        f"sndr_model={chosen['sndr_db']}\n"
    )
    append("\nDONE")
    return 0 if chosen.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
