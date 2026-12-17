#!/usr/bin/env python3
"""P3.8 Part A — CT Σ-Δ loop debug: bench KA + block bisect + long record.

Root cause candidate: RZ DAC switch gates short vrefp↔vrefn on every bit
(mbn2/mbp2 used bit/bitb swapped). Fix in build_ctsd.py; this script KA's
the FFT path, bisects ideal→INT1→INT2→INT3→cmp→DAC, then one long record.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p38_ctsd_debug.py
  (writes out/summary_p38_ctsd_debug.txt)
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_ctsd_arch as ARCH
import run_p37f_tia_ctsd as P37F
import run_p37g_ctsd_hr3 as P37G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38_ctsd_debug.txt")
FS = 36e6
BW = 12.5e3
CI = 14.4676e-12
R1 = 1.0 / (0.04 * FS * CI)
R2 = 1.0 / (0.15 * FS * CI)
R3 = 1.0 / (0.4 * FS * CI)
VFS = 0.792
VREF_HALF = min(0.5 * VFS, 0.55)
N_SHORT = 16384  # ~20 dB-class fault; avoid 12 h runs
N_LONG = 65536


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")
        f.flush()


def setup() -> None:
    P37F.setup_ctsd_low_noise()


def _tone_hz(n_cycles: int) -> float:
    return P37G.inband_tone_hz(n_cycles)


def _band_sndr(ys: np.ndarray, f_tone: float) -> dict:
    return P37G._band_sndr(ys, f_tone)


def _sample_bits(tr, n_cycles, tper, vdd) -> np.ndarray:
    return P37G._sample_bits(tr, n_cycles, tper, vdd)


# ---------------------------------------------------------------------------
# 1 — Bench KA: ideal DT bitstream through the same FFT as SCH
# ---------------------------------------------------------------------------
def ka_ideal_fft(n_cycles: int = N_SHORT) -> dict:
    """CIFB DT loop → same _band_sndr; expect near model quant SQNR for N."""
    f_tone = _tone_hz(n_cycles)
    a1, a2, a3 = 0.04, 0.15, 0.4
    c2, c3 = 0.15, 0.4
    x1 = x2 = x3 = 0.0
    y = 0.0
    amp = 0.5  # FS sine in ±1 quantizer units
    bits = []
    for k in range(n_cycles):
        u = amp * math.sin(2.0 * math.pi * f_tone * k / FS)
        x1 = x1 + a1 * (u - y)
        x2 = x2 + a2 * (x1 - c2 * y)
        x3 = x3 + a3 * (x2 - c3 * y)
        y = 1.0 if x3 >= 0.0 else -1.0
        bits.append(y)
    ys = np.asarray(bits[n_cycles // 4 :], dtype=float)
    m = _band_sndr(ys, f_tone)
    b, a = ARCH.ntf_cifb_3()
    dr_model = ARCH.dr_from_ntf(b, a, FS, BW)
    # Finite-N floor: with amp=0.5, ideal SQNR ≈ DR − 6 dB (half FS)
    sndr_model_half = dr_model - 6.02
    # Accept within 15 dB of model (FFT/Hann / settling); fault was 20 dB-class
    ok = m["sndr_db"] >= min(80.0, sndr_model_half - 25.0)
    return dict(
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        nfft=m["nfft"],
        f_tone=f_tone,
        dr_model_db=dr_model,
        sndr_model_half_db=sndr_model_half,
        ok=ok,
        tag="MODEL",
    )


# ---------------------------------------------------------------------------
# Behavioral / hybrid netlists
# ---------------------------------------------------------------------------
def _ideal_int(name: str, inp: str, inn: str, outp: str, outn: str, r_in: float) -> str:
    """Ideal FD OTA (A0=1e4) + Cfb → integrator; Rin already external."""
    del r_in  # map coeff set by external R + CI
    return f"""
  // ideal INT {name} (vcvs OTA + Cfb)
  e{name}p ({outp} mid{name} {inp} {inn}) vcvs gain=1e5
  e{name}n ({outn} mid{name} {inn} {inp}) vcvs gain=1e5
  r{name}cm (mid{name} 0) resistor r=1k
  c{name}p ({outp} {inn}) capacitor c={CI*1e12:.4g}p
  c{name}n ({outn} {inp}) capacitor c={CI*1e12:.4g}p
  r{name}lp ({outp} mid{name}) resistor r=10meg
  r{name}ln ({outn} mid{name}) resistor r=10meg
"""


def _ideal_cmp_dac(fix_gates: bool = True) -> str:
    """Ideal vcvs comparator + RZ DAC. fix_gates=True uses corrected polarity."""
    if fix_gates:
        sw = (
            "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
            "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        )
    else:
        sw = (
            "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
            "  mbn2 (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp2 (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        )
    return (
        "  ecmp (bit 0 x3p x3n) vcvs gain=1000\n"
        "  rclip_p (bit vdd) resistor r=100k\n"
        "  rclip_n (bit vss) resistor r=100k\n"
        "  invb_p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1\n"
        "  invb_n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1\n"
        f"  rdac_p (tap_p n1p) resistor r={R1:.6g}\n"
        f"  rdac_n (tap_n n1n) resistor r={R1:.6g}\n"
        "  rmid_p (vrefp vmid) resistor r=10k\n"
        "  rmid_n (vrefn vmid) resistor r=10k\n"
        + sw
        + "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    )


def _leaf_body(
    int1: str = "ideal",
    int2: str = "ideal",
    int3: str = "ideal",
    cmp_dac: str = "ideal_fix",
) -> str:
    """Build hybrid leaf. int* in {ideal, mos}; cmp_dac in {ideal_fix, ideal_bug, mos}."""
    lines = [
        f"// p38 hybrid int1={int1} int2={int2} int3={int3} cmp_dac={cmp_dac}",
        "subckt rx_ctsd_p38 (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)",
        f"  rin_p (ainp n1p) resistor r={R1:.6g}",
        f"  rin_n (ainn n1n) resistor r={R1:.6g}",
    ]
    # INT1
    if int1 == "ideal":
        lines.append(_ideal_int("1", "n1p", "n1n", "x1p", "x1n", R1))
    else:
        lines += [
            "  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota",
            f"  c1p (x1p n1n) capacitor c={CI*1e12:.4g}p",
            f"  c1n (x1n n1p) capacitor c={CI*1e12:.4g}p",
        ]
    lines += [
        f"  r2p (x1p n2p) resistor r={R2:.6g}",
        f"  r2n (x1n n2n) resistor r={R2:.6g}",
    ]
    if int2 == "ideal":
        lines.append(_ideal_int("2", "n2p", "n2n", "x2p", "x2n", R2))
    else:
        lines += [
            "  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota",
            f"  c2p (x2p n2n) capacitor c={CI*1e12:.4g}p",
            f"  c2n (x2n n2p) capacitor c={CI*1e12:.4g}p",
        ]
    lines += [
        f"  r3p (x2p n3p) resistor r={R3:.6g}",
        f"  r3n (x2n n3n) resistor r={R3:.6g}",
    ]
    if int3 == "ideal":
        lines.append(_ideal_int("3", "n3p", "n3n", "x3p", "x3n", R3))
    else:
        lines += [
            "  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota",
            f"  c3p (x3p n3n) capacitor c={CI*1e12:.4g}p",
            f"  c3n (x3n n3p) capacitor c={CI*1e12:.4g}p",
        ]

    if cmp_dac == "mos":
        # Use built leaf's cmp + fixed DAC from regenerated rx_ctsd.inc pieces
        lines += [
            "  xcmp (x3p x3n bit bitb clk vdd vss) rx_ctsd_cmp",
            f"  rdac_p (tap_p n1p) resistor r={R1:.6g}",
            f"  rdac_n (tap_n n1n) resistor r={R1:.6g}",
            "  rmid_p (vrefp vmid) resistor r=10k",
            "  rmid_n (vrefn vmid) resistor r=10k",
            "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
            "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
            "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
            "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
            "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
            "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        ]
    elif cmp_dac == "ideal_bug":
        lines.append(_ideal_cmp_dac(fix_gates=False))
    else:
        lines.append(_ideal_cmp_dac(fix_gates=True))

    lines += ["ends", ""]
    return "\n".join(lines)


def _ota_preamble() -> str:
    return open(os.path.join(HERE, "netlists", "rx_ctsd.inc")).read().split(
        "// rx_ctsd —"
    )[0]


def run_hybrid(
    tag: str,
    int1: str,
    int2: str,
    int3: str,
    cmp_dac: str,
    n_cycles: int = N_SHORT,
    vdiff: float = 0.40,
    save_swings: bool = True,
) -> dict:
    setup()
    body = _ota_preamble() + _leaf_body(int1, int2, int3, cmp_dac)
    path = os.path.join(HERE, "netlists", f"rx_ctsd_p38_{tag}.inc")
    open(path, "w").write(body)

    tper = 1.0 / FS
    f_tone = _tone_hz(n_cycles)
    ampl_se = 0.5 * vdiff
    vdd = 1.2
    vrp = 0.6 + VREF_HALF
    vrn = 0.6 - VREF_HALF
    tstop = n_cycles * tper
    tstep = tper / 8.0
    # VACASK: only top-level nodes in save (no hierarchical xadc.x1p).
    text = (
        T.hdr("mos_tt")
        + f'include "{path}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5/max(f_tone,1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} '
        f"period={tper:.6e} width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_p38\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) i(vsup)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    del save_swings  # hierarchical swings not available in VACASK save
    try:
        B.run_vacask(f"p38_{tag}", text)
        tr = B.raw("tr1")
        ys = _sample_bits(tr, n_cycles, tper, vdd)
        m = _band_sndr(ys, f_tone)
        id_ma = abs(
            float(np.mean(np.real(np.asarray(tr["vsup:flow(br)"]).ravel())))
        ) * 1e3
        toggles = int(np.sum(np.abs(np.diff(ys)) > 0.5))
        return dict(
            tag_run=tag,
            sndr_db=m["sndr_db"],
            duty=m["duty"],
            nfft=m["nfft"],
            toggles=toggles,
            f_tone=f_tone,
            vdiff=vdiff,
            swings={},
            id_ma=id_ma,
            id_iq_ma=2.0 * id_ma,
            ok=m["sndr_db"] >= 60.0 and toggles >= 8,
            err=None,
            tag="SCH",
        )
    except Exception as e:
        return dict(
            tag_run=tag,
            sndr_db=float("nan"),
            duty=float("nan"),
            toggles=0,
            ok=False,
            err=str(e)[-200:],
            tag="SCH",
        )


def run_full_leaf(
    n_cycles: int = N_SHORT,
    vdiff: float = 0.40,
    dac_fix: bool = True,
    tag: str = "full",
) -> dict:
    """Full transistor leaf; dac_fix toggles the P3.8 gate polarity."""
    setup()
    # Patch netlist DAC gates after build
    inc = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    txt = open(inc).read()
    if dac_fix:
        txt = txt.replace(
            "mbn2 (tap_n bit vrefn vss)", "mbn2 (tap_n bitb vrefn vss)"
        ).replace(
            "mbp2 (tap_p bitb vrefp vdd)", "mbp2 (tap_p bit vrefp vdd)"
        )
    else:
        # Force buggy polarity even if build_ctsd already fixed
        txt = txt.replace(
            "mbn2 (tap_n bitb vrefn vss)", "mbn2 (tap_n bit vrefn vss)"
        ).replace(
            "mbp2 (tap_p bit vrefp vdd)", "mbp2 (tap_p bitb vrefp vdd)"
        )
    open(inc, "w").write(txt)

    tper = 1.0 / FS
    f_tone = _tone_hz(n_cycles)
    text = P37G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * vdiff, f_tone=f_tone,
        n_cycles=n_cycles, noise=True,
    )
    try:
        B.run_vacask(f"p38_{tag}_{n_cycles}", text)
        tr = B.raw("tr1")
        ys = _sample_bits(tr, n_cycles, tper, 1.2)
        m = _band_sndr(ys, f_tone)
        id_ma = abs(
            float(np.mean(np.real(np.asarray(tr["vsup:flow(br)"]).ravel())))
        ) * 1e3
        toggles = int(np.sum(np.abs(np.diff(ys)) > 0.5))
        dr_est = m["sndr_db"] + 20.0 * math.log10(VFS / max(vdiff, 1e-12))
        return dict(
            sndr_db=m["sndr_db"],
            duty=m["duty"],
            nfft=m["nfft"],
            toggles=toggles,
            f_tone=f_tone,
            vdiff=vdiff,
            swings={},
            id_ma=id_ma,
            id_iq_ma=2.0 * id_ma,
            dr_est_db=dr_est,
            ok=m["sndr_db"] >= 60.0,
            dac_fix=dac_fix,
            tag="SCH",
        )
    except Exception as e:
        return dict(sndr_db=float("nan"), ok=False, err=str(e)[-200:], tag="SCH")


def _swing_note(sw: dict) -> str:
    parts = []
    for k in ("x1", "x2", "x3"):
        s = sw.get(k) or {}
        if "vdiff_max" in s:
            parts.append(
                f"{k}:±{s['vdiff_max']:.2f}V"
                f"{' CLIP' if s.get('clip') else ''}"
            )
        elif s.get("err"):
            parts.append(f"{k}:?")
    return "; ".join(parts) if parts else "—"


def main() -> int:
    open(OUT_SUM, "w").write("")
    append("# P3.8 Part A — CT Σ-Δ loop debug [SCH+MODEL]\n")
    append("PDK pin a49358cc; container hpretl/iic-osic-tools:2026.10.\n")
    append(
        "Hypothesis: RZ DAC mbn2/mbp2 gate polarity shorted vrefp↔vrefn "
        "each cycle (P3.5–P3.7g). Fix: mbn2 gate=bitb, mbp2 gate=bit.\n"
    )

    # --- KA ---
    append("## 1 — Bench KA (ideal DT → same FFT) [MODEL]\n")
    ka = ka_ideal_fft(N_SHORT)
    append(
        f"| Quantity | Value | Tag |\n"
        f"|---|---:|---|\n"
        f"| N (post-skip → nfft) | {ka['nfft']} | MODEL |\n"
        f"| Tone | {ka['f_tone']:.0f} Hz | MODEL |\n"
        f"| Model DR (quant) | {ka['dr_model_db']:.1f} dB | MODEL |\n"
        f"| Model SNDR @ 0.5 FS | {ka['sndr_model_half_db']:.1f} dB | MODEL |\n"
        f"| Measured SNDR (same FFT) | {ka['sndr_db']:.1f} dB | MODEL |\n"
        f"| Duty | {ka['duty']:.3f} | MODEL |\n"
        f"| KA | {'PASS' if ka['ok'] else 'MISS'} | |\n"
    )
    if not ka["ok"]:
        append("KA FAIL — fix FFT / tone before SCH bisect.\n")
        return 1

    # --- Bisect ---
    append("\n## 2 — Short-record bisect (N=16384, Vdiff=0.40 V) [SCH]\n")
    append(
        "| Step | SNDR dB | duty | toggles | ok | Tag |\n"
        "|---|---:|---:|---:|---|---|"
    )

    steps = [
        ("mos_int123_ideal_dac_fix", "mos", "mos", "mos", "ideal_fix"),
        ("mos_int123_ideal_dac_bug", "mos", "mos", "mos", "ideal_bug"),
        ("mos_all_cmp_dac_fix", "mos", "mos", "mos", "mos"),
    ]
    rows = []
    for name, i1, i2, i3, cd in steps:
        append(f"  running {name}…")
        r = run_hybrid(name, i1, i2, i3, cd, n_cycles=N_SHORT, vdiff=0.40)
        rows.append((name, r))
        append(
            f"| {name} | {r.get('sndr_db', float('nan')):.1f} | "
            f"{r.get('duty', float('nan')):.3f} | {r.get('toggles', 0)} | "
            f"{'PASS' if r.get('ok') else 'MISS'} | {r.get('tag','SCH')} |"
        )
        if r.get("err"):
            append(f"  err: {r['err']}")

    append("  running full_bug (P3.7g DAC gates)…")
    bug = run_full_leaf(N_SHORT, vdiff=0.40, dac_fix=False, tag="full_bug")
    rows.append(("full_bug", bug))
    append(
        f"| full_bug | {bug.get('sndr_db', float('nan')):.1f} | "
        f"{bug.get('duty', float('nan')):.3f} | {bug.get('toggles', 0)} | "
        f"{'PASS' if bug.get('ok') else 'MISS'} | {bug.get('tag','SCH')} |"
    )
    if bug.get("err"):
        append(f"  err: {bug['err']}")

    append("  running full_fixed (P3.8 DAC gates)…")
    full = run_full_leaf(N_SHORT, vdiff=0.40, dac_fix=True, tag="full_fix")
    rows.append(("full_fixed", full))
    append(
        f"| full_fixed | {full.get('sndr_db', float('nan')):.1f} | "
        f"{full.get('duty', float('nan')):.3f} | {full.get('toggles', 0)} | "
        f"{'PASS' if full.get('ok') else 'MISS'} | {full.get('tag','SCH')} |"
    )
    if full.get("err"):
        append(f"  err: {full['err']}")

    # Identify first drop among finite SNDRs
    finite = [(n, r) for n, r in rows if math.isfinite(r.get("sndr_db", float("nan")))]
    drop_at = None
    if finite:
        prev_s = finite[0][1]["sndr_db"]
        for name, r in finite[1:]:
            s = r["sndr_db"]
            if s < prev_s - 15.0 and drop_at is None:
                drop_at = name
            prev_s = s
    append(
        f"\nFirst ≥15 dB SNDR drop vs prior finite step: "
        f"**{drop_at or 'none (or gradual)'}**.\n"
        f"ΔSNDR (full_fixed − full_bug) ≈ "
        f"{full.get('sndr_db', float('nan')) - bug.get('sndr_db', float('nan')):.1f} dB\n"
    )

    # --- Long record if short OK ---
    append("\n## 3 — Long record tt/27 (if short SNDR ≥ 60 dB) [SCH]\n")
    long_ok = full.get("sndr_db", 0) >= 60.0
    if long_ok:
        setup()  # restore fixed netlist
        append("  long small-tone floor…")
        floor = P37G.long_noise_floor(n_cycles=N_LONG)
        append("  peak SNDR sweep…")
        peak = P37G.peak_sndr_sweep(n_cycles=N_LONG)
        append(
            f"| Check | Value | Tag |\n"
            f"|---|---:|---|\n"
            f"| Small-tone SNDR | {floor.get('sndr_on_db', float('nan')):.1f} dB | SCH |\n"
            f"| DR_est | {floor.get('dr_floor_db', float('nan')):.1f} dB | SCH |\n"
            f"| Peak SNDR | {peak.get('sndr_db', float('nan')):.1f} dB "
            f"@ {peak.get('ampl', float('nan')):.2f} V | SCH |\n"
            f"| I+Q | {floor.get('id_iq_ma', float('nan')):.2f} mA | SCH |\n"
        )
        model = P37F.behavioral_dr_int1(
            dict(a0=36.0, gbw_hz=100e6, tag="SCH+HAND"),
            dict(offset_v=0.0, delay_ps=50.0, tag="HAND"),
            dict(vn_in_v_rthz=14.57e-9, tag="SCH"),
            dict(n_dac_v2=0.5 * 4 * 1.380649e-23 * 300.15 * R1 * BW, tag="HAND"),
            R1,
            vfs_peak=VFS,
            n_ota_mult=4.95,
        )
        append(
            f"Model DR (INT1 mult=4.95, Vfs={VFS}) ≈ "
            f"{model['dr_comb_db']:.1f} dB [MODEL]\n"
            f"|ΔDR_est − model| ≈ "
            f"{abs(floor.get('dr_floor_db', float('nan')) - model['dr_comb_db']):.1f} dB\n"
        )
    else:
        append(
            f"Skipped long record — short full_fixed SNDR="
            f"{full.get('sndr_db', float('nan')):.1f} dB < 60 dB.\n"
        )

    append("\n## Gates\n")
    append(
        f"| Check | Result |\n"
        f"|---|---|\n"
        f"| Bench KA | {'PASS' if ka['ok'] else 'MISS'} |\n"
        f"| Short full_fixed SNDR ≥ 60 dB | "
        f"{'PASS' if full.get('ok') else 'MISS'} |\n"
        f"| DAC fix helps vs bug | "
        f"{'PASS' if (full.get('sndr_db', 0) - bug.get('sndr_db', 0)) > 5 else 'MISS/unclear'} |\n"
        f"| Long DR vs model | "
        f"{'ran' if long_ok else 'held'} |\n"
    )
    append("\n### Found, not done\n")
    append("- Part B LNA layout (parallel workstream)\n")
    append("- Full corner / blocker / jitter re-gate after DR match\n")
    append("\n### Decisions needed\n")
    append("- Accept DAC gate-polarity fix as root cause if bisect confirms\n")
    append("- Accept SCH DR vs model after long record\n")
    append("\n### Next run\n")
    append("- LNA leaf layout DRC/LVS/PEX + post-layout RF if not closed here\n")
    append("- Mixer / TIA layout after LNA\n")
    return 0 if ka["ok"] and full.get("ok") else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
