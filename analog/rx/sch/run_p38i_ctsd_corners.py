#!/usr/bin/env python3
"""P3.8i — All-MOS rx_ctsd corners at N=32768 [SCH].

Corners: ss/85, ff/−40, tt/−40, tt/85 (own vacask analysis / raw each).
Gate: SNDR ≥ 60 dB, no integrator clipping, I+Q ≤ 4 mA.
Do not edit decisions.md.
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
import run_p38c_cycle_diff as D
import run_p38d_ctsd_sndr as P38D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38i_ctsd_corners.txt")
N = 32768
VDIFF = 0.40
CLIP_V = 1.05
IQ_LIM_MA = 4.0

CORNERS = [
    # (tag, mos, temp_C, vdd)
    ("ss_85", "mos_ss", 85, 1.08),
    ("ff_m40", "mos_ff", -40, 1.32),
    ("tt_m40", "mos_tt", -40, 1.20),
    ("tt_85", "mos_tt", 85, 1.20),
]


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def setup() -> None:
    D.setup_env(cmp="dff")
    path = os.path.join(HERE, "out", "p38f_a1_meas.txt")
    if os.path.isfile(path):
        kv = {}
        for ln in open(path):
            if "=" in ln:
                k, v = ln.strip().split("=", 1)
                kv[k] = v
        if "a1" in kv:
            os.environ["CTSD_A1"] = kv["a1"]
            print(f"Using measured CTSD_A1={kv['a1']} [SCH/MODEL]", flush=True)
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()


def run_corner(tag: str, mos: str, temp: float, vdd: float,
               f_tone: float) -> dict:
    """All-MOS hybrid at one PVT; unique aname / raw [SCH]."""
    setup()
    raw = open(os.path.join(HERE, "netlists", "rx_ctsd.inc")).read()
    if "subckt rx_ctsd_ota" not in raw:
        raise RuntimeError("rx_ctsd_ota missing from rx_ctsd.inc")
    i0 = raw.index("// rx_ctsd_ota") if "// rx_ctsd_ota" in raw else raw.index(
        "subckt rx_ctsd_ota"
    )
    i1 = raw.index("ends", i0)
    ota = raw[i0 : i1 + 4] + "\n"
    cmp_txt = open(os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")).read() + "\n"
    body = cmp_txt + ota + P38D._leaf("mos", "mos", "mos", "dff")
    path = os.path.join(HERE, "netlists", f"rx_ctsd_p38i_{tag}.inc")
    open(path, "w").write(body)

    tper = 1.0 / G.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    tstop = N * tper
    tstep = tper / 8.0
    aname = f"p38i_{tag}"
    text = (
        T.hdr(mos)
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
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_p38d\n"
        + f"""
control
  abort always
  options temp={temp:g} reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) i(vsup) v("xadc:x1p") v("xadc:x1n") v("xadc:x2p") v("xadc:x2n") v("xadc:x3p") v("xadc:x3n")
  analysis {aname}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    print(f"  vacask {aname}…", flush=True)
    B.run_vacask(aname, text)
    tr = B.raw(f"{aname}_tr")
    ys = G._sample_bits(tr, N, tper, vdd)
    m = G._band_sndr(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))

    # Supply current: vacask branch flow → one path; I+Q ≈ 2× [HAND]
    id_iq_ma = float("nan")
    try:
        key = "vsup:flow(br)"
        names = list(getattr(tr, "names", []) or [])
        if key not in names:
            for k in names:
                if "vsup" in str(k).lower() and "flow" in str(k).lower():
                    key = k
                    break
        iv = np.asarray(tr[key], dtype=float).ravel()
        n0 = len(iv) // 4
        id_ma = abs(float(np.mean(np.real(iv[n0:])))) * 1e3
        id_iq_ma = 2.0 * id_ma
    except Exception as e:
        append(f"  current probe warn: {e}")

    s1 = s2 = s3 = float("nan")
    clip = False
    names = list(getattr(tr, "names", []) or [])

    def _swing(np_name: str, nn_name: str) -> float:
        if np_name not in names or nn_name not in names:
            return float("nan")
        vp = np.asarray(tr[np_name], dtype=float).ravel()
        vn = np.asarray(tr[nn_name], dtype=float).ravel()
        n0 = len(vp) // 4
        return float(np.max(np.abs(vp[n0:] - vn[n0:])))

    s1 = _swing("xadc:x1p", "xadc:x1n")
    s2 = _swing("xadc:x2p", "xadc:x2n")
    s3 = _swing("xadc:x3p", "xadc:x3n")
    if not math.isfinite(s1):
        s1 = _swing("xadc.x1p", "xadc.x1n")
        s2 = _swing("xadc.x2p", "xadc.x2n")
        s3 = _swing("xadc.x3p", "xadc.x3n")
    clip = any(math.isfinite(s) and s > CLIP_V for s in (s1, s2, s3))
    ok = (
        math.isfinite(m["sndr_db"])
        and m["sndr_db"] >= 60.0
        and 0.2 <= m["duty"] <= 0.8
        and tog >= 8
        and math.isfinite(id_iq_ma)
        and id_iq_ma <= IQ_LIM_MA
        and math.isfinite(s1) and math.isfinite(s2) and math.isfinite(s3)
        and not clip
    )
    return dict(
        tag=tag, mos=mos, temp=temp, vdd=vdd,
        sndr_db=m["sndr_db"], duty=m["duty"], toggles=tog,
        id_iq_ma=id_iq_ma, s1=s1, s2=s2, s3=s3, clip=clip, ok=ok,
    )


def main() -> int:
    open(OUT, "w").write(
        "# P3.8i — All-MOS CT Σ-Δ corners N=32768\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "Do not edit decisions.md.\n\n"
    )
    setup()
    f_tone = G.inband_tone_hz(N)
    append(f"Tone f={f_tone:.0f} Hz, Vdiff={VDIFF} V, N={N} [SCH]\n")
    append("## Corners\n")
    append(
        "| Corner | mos | T | Vdd | SNDR | duty | tog | "
        "I+Q mA | s1/s2/s3 V | ≥60 / ≤4 mA | Tag |"
    )
    append("|---|---|---:|---:|---:|---:|---:|---:|---|---|---|")
    rows = []
    all_ok = True
    for tag, mos, temp, vdd in CORNERS:
        try:
            r = run_corner(tag, mos, temp, vdd, f_tone)
        except Exception as e:
            r = dict(
                tag=tag, mos=mos, temp=temp, vdd=vdd,
                sndr_db=float("nan"), duty=float("nan"), toggles=0,
                id_iq_ma=float("nan"), ok=False, err=str(e)[-160:],
            )
            append(
                f"| {tag} | {mos} | {temp} | {vdd} | FAIL {str(e)[-40:]} | "
                f"— | — | — | — | MISS | SCH |"
            )
            rows.append(r)
            all_ok = False
            continue
        iq = r["id_iq_ma"]
        iq_s = f"{iq:.2f}" if math.isfinite(iq) else "n/a"
        gate = "PASS" if r["ok"] else "MISS"
        append(
            f"| {tag} | {mos} | {temp} | {vdd} | {r['sndr_db']:.1f} | "
            f"{r['duty']:.3f} | {r['toggles']} | {iq_s} | "
            f"{r['s1']:.3f}/{r['s2']:.3f}/{r['s3']:.3f} | {gate} | SCH |"
        )
        rows.append(r)
        all_ok = all_ok and r["ok"]

    append("\n## Gate\n")
    append(
        f"| Check | Result |\n"
        f"|---|---|\n"
        f"| All corners SNDR ≥ 60 dB, duty OK, I+Q ≤ 4 mA | "
        f"{'PASS' if all_ok else 'MISS'} |\n"
    )
    append(
        "Clip gate: integrator |xp-xn| peak ≤ 1.05 V. "
        "I+Q = 2 × |mean i(vsup)| [HAND].\n"
    )
    print(f"wrote {OUT}", flush=True)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
