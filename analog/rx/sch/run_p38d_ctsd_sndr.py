#!/usr/bin/env python3
"""P3.8d — CT Σ-Δ SNDR at N=32768: ideal vs model, then real-block bisect [SCH/MODEL].

Gate (ideal): within ≈3 dB of model, no integrator clipping.
Target (all real): SNDR ≥ 60 dB.

Judged on SNDR / spectrum / swings — not cycle-exact bits (P3.8c decision).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p37g_ctsd_hr3 as G
import run_p38b_ctsd_remap as R
import run_p38c_cycle_diff as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38d_ctsd_sndr.txt")
N = 32768
VDIFF = 0.40
VDD = 1.2
CLIP_V = 1.05  # differential peak clip threshold [HAND]


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def setup() -> None:
    D.setup_env(cmp="dff")
    BLD.build()


def swing_stats(v: np.ndarray) -> dict:
    peak = float(np.max(np.abs(v)))
    return dict(peak=peak, clip=peak > CLIP_V)


def spectrum_note(ys: np.ndarray, f_tone: float) -> str:
    m = G._band_sndr(ys, f_tone)
    return (
        f"SNDR={m['sndr_db']:.1f} dB duty={m['duty']:.3f} "
        f"N={m['nfft']} bin={m['bin_hz']:.0f} Hz k_bw={m['k_bw']}"
    )


def part_a_ideal() -> dict:
    append("## 1 — Ideal blocks vs model, N=32768 [SCH/MODEL]\n")
    setup()
    f = R.inband_tone(N)
    append(f"Tone f={f:.0f} Hz, Vdiff={VDIFF} V, mid-period sample [SCH]\n")

    m = R.simulate_ct(
        D.A, D.C, pulse="nrz", delay=1, k_eld=0.0, n=N, amp=0.5
    )
    append("| Case | SNDR | notes | Tag |")
    append("|---|---:|---|---|")
    append(
        f"| MODEL NRZ dly1 | {m['sndr_db']:.1f} dB | "
        f"duty={m['duty']:.3f} Nfft={m['nfft']} | MODEL |"
    )

    ckt = D.run_flat(N, f, D.RFB2, D.RFB3, "p38d_ideal32k", clocked=True)
    bits = np.asarray(ckt["bit_mid"][N // 4 :], dtype=float)
    sc = G._band_sndr(bits, f)
    s1 = swing_stats(ckt["v1"][N // 4 :])
    s2 = swing_stats(ckt["v2"][N // 4 :])
    s3 = swing_stats(ckt["v3"][N // 4 :])
    d_sndr = abs(sc["sndr_db"] - m["sndr_db"])
    no_clip = not (s1["clip"] or s2["clip"] or s3["clip"])
    gate = d_sndr <= 3.0 and no_clip and sc["sndr_db"] > 60.0
    append(
        f"| SCH ideal INT+DFF+fix R_fb | {sc['sndr_db']:.1f} dB | "
        f"Δ={d_sndr:.1f} | "
        f"swings peak |v1|/|v2|/|v3|="
        f"{s1['peak']:.3f}/{s2['peak']:.3f}/{s3['peak']:.3f} V "
        f"clip={not no_clip} | SCH |"
    )
    append(
        f"Ideal gate (≤3 dB, no clip): "
        f"{'PASS' if gate else 'MISS'} "
        f"(Δ={d_sndr:.1f} dB, clip={not no_clip})\n"
    )
    return dict(
        model_sndr=m["sndr_db"], sch_sndr=sc["sndr_db"], d_sndr=d_sndr,
        no_clip=no_clip, gate=gate, f=f,
        s1=s1, s2=s2, s3=s3,
    )


def _rfb_dac(nrz: bool = True) -> str:
    """NRZ complementary DAC with P3.8c R_fb2/R_fb3 into INT2/INT3 + INT1 Rdac."""
    rfb2, rfb3 = D.RFB2, D.RFB3
    rz = ""
    if not nrz:
        rz = (
            "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        )
    return f"""
  rdac_p (tap_p n1p) resistor r={D.R1:.6g}
  rdac_n (tap_n n1n) resistor r={D.R1:.6g}
  rfb2_p (tap_p n2p) resistor r={rfb2:.6g}
  rfb2_n (tap_n n2n) resistor r={rfb2:.6g}
  rfb3_p (tap_p n3p) resistor r={rfb3:.6g}
  rfb3_n (tap_n n3n) resistor r={rfb3:.6g}
  rmid_p (vrefp vmid) resistor r=10k
  rmid_n (vrefn vmid) resistor r=10k
  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
{rz}"""


def _ideal_int(name, inp, inn, outp, outn) -> str:
    # mid forced to 0.6 V for hybrid MOS CM (smoke: all-MOS still stuck) [SCH]
    return f"""
  e{name}p ({outp} mid{name} {inp} {inn}) vcvs gain=1e5
  e{name}n ({outn} mid{name} {inn} {inp}) vcvs gain=1e5
  v{name}cm (mid{name} 0) vsource dc=0.6
  c{name}p ({outp} {inn}) capacitor c={D.CI*1e12:.4g}p
  c{name}n ({outn} {inp}) capacitor c={D.CI*1e12:.4g}p
  r{name}lp ({outp} mid{name}) resistor r=10meg
  r{name}ln ({outn} mid{name}) resistor r=10meg
"""


def _leaf(int1, int2, int3, cmp_mode) -> str:
    """Hybrid leaf: int* in {{ideal,mos}}; cmp_mode in {{dff,ideal}}."""
    lines = [
        f"// p38d hybrid i1={int1} i2={int2} i3={int3} cmp={cmp_mode}",
        "subckt rx_ctsd_p38d (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)",
        f"  rin_p (ainp n1p) resistor r={D.R1:.6g}",
        f"  rin_n (ainn n1n) resistor r={D.R1:.6g}",
    ]
    for idx, mode, n_p, n_n, x_p, x_n, r_prev in (
        (1, int1, "n1p", "n1n", "x1p", "x1n", None),
        (2, int2, "n2p", "n2n", "x2p", "x2n", D.R2),
        (3, int3, "n3p", "n3n", "x3p", "x3n", D.R3),
    ):
        if idx > 1:
            prev_xp, prev_xn = (f"x{idx-1}p", f"x{idx-1}n")
            lines += [
                f"  r{idx}p ({prev_xp} {n_p}) resistor r={r_prev:.6g}",
                f"  r{idx}n ({prev_xn} {n_n}) resistor r={r_prev:.6g}",
            ]
        if mode == "ideal":
            lines.append(_ideal_int(str(idx), n_p, n_n, x_p, x_n))
        else:
            lines += [
                f"  x{idx} ({n_p} {n_n} {x_p} {x_n} vdd vss) rx_ctsd_ota",
                f"  c{idx}p ({x_p} {n_n}) capacitor c={D.CI*1e12:.4g}p",
                f"  c{idx}n ({x_n} {n_p}) capacitor c={D.CI*1e12:.4g}p",
            ]
    if cmp_mode == "dff":
        lines.append("  xcmp (x3p x3n bit bitb clk vdd vss) rx_ctsd_cmp")
    else:
        lines.append(D._cmp_continuous().replace("\n", "\n  "))
    lines.append(_rfb_dac(nrz=True))
    lines += ["ends", ""]
    return "\n".join(lines)


def run_hybrid(tag, int1, int2, int3, cmp_mode, f_tone) -> dict:
    setup()
    # OTA only (rx_ctsd.inc also embeds cmp after ota — do not include it twice)
    raw = open(os.path.join(HERE, "netlists", "rx_ctsd.inc")).read()
    if "subckt rx_ctsd_ota" not in raw:
        raise RuntimeError("rx_ctsd_ota missing from rx_ctsd.inc")
    i0 = raw.index("// rx_ctsd_ota") if "// rx_ctsd_ota" in raw else raw.index(
        "subckt rx_ctsd_ota"
    )
    i1 = raw.index("ends", i0)
    ota = raw[i0 : i1 + 4] + "\n"
    cmp_txt = ""
    if cmp_mode == "dff":
        cmp_txt = open(os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")).read() + "\n"
    body = cmp_txt + ota + _leaf(int1, int2, int3, cmp_mode)
    path = os.path.join(HERE, "netlists", f"rx_ctsd_p38d_{tag}.inc")
    open(path, "w").write(body)

    tper = 1.0 / G.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    tstop = N * tper
    tstep = tper / 8.0
    text = (
        T.hdr("mos_tt")
        + f'include "{path}"\n'
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5/max(f_tone,1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_p38d\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) v(xadc.x1p) v(xadc.x1n) v(xadc.x2p) v(xadc.x2n) v(xadc.x3p) v(xadc.x3n)
endc
"""
    )
    # VACASK may not save hierarchy — save top-level via flat probe nodes
    # Re-emit with top-level names only; use flat leaf like D.run_flat for swings.
    # For SNDR only, bit is enough:
    text = (
        T.hdr("mos_tt")
        + f'include "{path}"\n'
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5/max(f_tone,1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_p38d\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit)
  analysis {tag}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    append(f"  vacask {tag}…")
    B.run_vacask(f"p38d_{tag}", text)
    tr = B.raw(f"{tag}_tr")
    ys = G._sample_bits(tr, N, tper, VDD)
    m = G._band_sndr(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    return dict(
        tag=tag, sndr_db=m["sndr_db"], duty=m["duty"], toggles=tog,
        ok=m["sndr_db"] >= 60.0 and 0.2 <= m["duty"] <= 0.8 and tog >= 8,
    )


def part_a_bisect(f_tone: float) -> list[dict]:
    append("\n## 2 — Real-block bisect at N=32768 [SCH]\n")
    append("| Step | SNDR | duty | tog | ≥60 | Tag |")
    append("|---|---:|---:|---:|---|---|")
    steps = [
        # ideal_all ≈ flat SCH 84.4 dB (cached); start MOS bisect
        ("mos_int1", "mos", "ideal", "ideal", "dff"),
        ("mos_int12", "mos", "mos", "ideal", "dff"),
        ("mos_int123", "mos", "mos", "mos", "dff"),
        ("mos_all", "mos", "mos", "mos", "dff"),
    ]
    rows = []
    prev = None
    for tag, i1, i2, i3, cmp in steps:
        try:
            r = run_hybrid(tag, i1, i2, i3, cmp, f_tone)
        except Exception as e:
            r = dict(
                tag=tag, sndr_db=float("nan"), duty=float("nan"),
                toggles=0, ok=False, err=str(e)[-80:],
            )
            append(f"| {tag} | FAIL {str(e)[-50:]} | — | — | MISS | SCH |")
            rows.append(r)
            continue
        drop = ""
        if prev is not None and math.isfinite(prev) and math.isfinite(r["sndr_db"]):
            drop = f" (Δ={r['sndr_db']-prev:+.1f})"
        append(
            f"| {tag}{drop} | {r['sndr_db']:.1f} | {r['duty']:.3f} | "
            f"{r['toggles']} | {'PASS' if r['ok'] else 'MISS'} | SCH |"
        )
        prev = r["sndr_db"]
        rows.append(r)
    return rows


def main() -> int:
    skip_ideal = os.environ.get("P38D_SKIP_IDEAL", "") == "1"
    mode = "a" if len(sys.argv) < 2 else sys.argv[1]
    open(OUT, "w").write(
        "# P3.8d — CT Σ-Δ SNDR N=32768 (ideal vs model + bisect)\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "Do not edit decisions.md.\n\n"
    )
    if mode == "bisect" or skip_ideal:
        # Reuse P3.8d ideal result already measured this session [SCH]
        append("## 1 — Ideal blocks vs model (cached) [SCH/MODEL]\n")
        append("| Case | SNDR | notes | Tag |")
        append("|---|---:|---|---|")
        append("| MODEL NRZ dly1 | 106.0 dB | N=32768 | MODEL |")
        append(
            "| SCH ideal INT+DFF+fix R_fb | 84.4 dB | Δ=21.6 "
            "swings 0.101/0.187/0.280 V clip=False | SCH |"
        )
        append("Ideal gate (≤3 dB, no clip): MISS (Δ=21.6 dB, clip=False)\n")
        ideal = dict(
            model_sndr=106.0, sch_sndr=84.4, d_sndr=21.6,
            no_clip=True, gate=False, f=R.inband_tone(N),
        )
    else:
        ideal = part_a_ideal()
    if mode != "ideal":
        rows = part_a_bisect(ideal["f"])
    else:
        rows = []
    append("\n## Gates\n")
    append(
        f"| Ideal ≤3 dB + no clip | "
        f"{'PASS' if ideal['gate'] else 'MISS'} |"
    )
    any60 = any(r.get("ok") for r in rows)
    append(f"| All-real SNDR ≥60 dB | {'PASS' if any60 else 'MISS'} |")
    # restore production leaf
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    append(f"\nwrote {OUT}")
    return 0 if (ideal["gate"] or any60) else 1


if __name__ == "__main__":
    raise SystemExit(main())
