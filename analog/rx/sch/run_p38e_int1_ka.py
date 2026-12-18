#!/usr/bin/env python3
"""P3.8e — standalone INT1 known-answer: polarity, CMFB, output CM [SCH].

DC step Vin → expect ramp slope ≈ +Vin/(R·C) for non-inverting OTA + crossed Cfb
(matches ideal VCVS INT + CIFB loop sign). Output CM near VDD/2; CMFB holds CM.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p38c_cycle_diff as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38e_int1_ka.txt")
VDD = 1.2
VCM = 0.6
RIN = D.R1  # 48k
CI = D.CI   # 14.47p
VIN_STEP = 0.05  # differential step [V]
T_SETTLE = 2.0e-6  # allow CMFB to centre before step
T_RAMP = 2e-6
TOL_SLOPE = 0.35  # relative
CM_LO, CM_HI = 0.45, 0.75
CM_PK_MAX = 0.30
# Crossed Cfb + inverting OTA → +feedback (slope >> expect); flag it.
POSFB_RATIO = 3.0


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def build_deck(swap_inputs: bool = False, aname: str = "int1_ka") -> str:
    D.setup_env(cmp="dff")
    BLD.build()
    ota = open(os.path.join(HERE, "netlists", "rx_ctsd.inc")).read()
    # OTA only
    i0 = ota.index("// rx_ctsd_ota")
    i1 = ota.index("ends", i0)
    ota = ota[i0 : i1 + 4] + "\n"
    # Crossed Cfb (outp→inn, outn→inp) matches ideal INT; OTA must be non-inv.
    # xota (inp inn outp outn)
    if swap_inputs:
        xota = "xota (n1n n1p x1p x1n vdd 0) rx_ctsd_ota\n"
        note = "inputs swapped (force invert — expect +fb fail)"
    else:
        xota = "xota (n1p n1n x1p x1n vdd 0) rx_ctsd_ota\n"
        note = "nominal port order (non-inv OTA + crossed C)"
    leaf = f"""
// INT1 KA — {note}
rin_p (ainp n1p) resistor r={RIN:.6g}
rin_n (ainn n1n) resistor r={RIN:.6g}
{xota}c1p (x1p n1n) capacitor c={CI*1e12:.4g}p
c1n (x1n n1p) capacitor c={CI*1e12:.4g}p
"""
    # Step at T_SETTLE: ainp = VCM+VIN/2, ainn = VCM-VIN/2
    half = 0.5 * VIN_STEP
    text = (
        T.hdr("mos_tt")
        + ota
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + f"vcm (vcm 0) vsource dc={VCM}\n"
        + f'vinp (ainp vcm) vsource type="pulse" val0=0 val1={half} '
        f"delay={T_SETTLE:.6e} rise=100p fall=100p width=1 "
        f"period=10\n"
        + f'vinn (ainn vcm) vsource type="pulse" val0=0 val1={-half} '
        f"delay={T_SETTLE:.6e} rise=100p fall=100p width=1 "
        f"period=10\n"
        + leaf
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(x1p) v(x1n) v(n1p) v(n1n) v(ainp) v(ainn)
  analysis {aname}_tr tran stop={T_SETTLE + T_RAMP:.6e} step=2e-9 maxstep=5e-9
endc
"""
    )
    return text


def measure(tr) -> dict:
    t = np.real(np.asarray(tr["time"]).ravel())
    xp = np.real(np.asarray(tr["x1p"]).ravel())
    xn = np.real(np.asarray(tr["x1n"]).ravel())
    vod = xp - xn
    vocm = 0.5 * (xp + xn)
    # slope window: skip 0.3 µs after step; CM window: later half of ramp
    t0 = T_SETTLE + 0.3e-6
    t1 = T_SETTLE + T_RAMP - 0.1e-6
    m = (t >= t0) & (t <= t1)
    if np.count_nonzero(m) < 10:
        raise RuntimeError("too few samples in ramp window")
    tw, vw = t[m], vod[m]
    coef = np.polyfit(tw - tw[0], vw, 1)
    slope = float(coef[0])
    expect = +VIN_STEP / (RIN * CI)
    t_cm0 = T_SETTLE + 1.0e-6
    mcm = (t >= t_cm0) & (t <= t1)
    if np.count_nonzero(mcm) < 5:
        mcm = m
    cm_mean = float(np.mean(vocm[mcm]))
    cm_pk = float(np.max(np.abs(vocm[mcm] - VCM)))
    pol_ok = (slope * expect) > 0 and abs(slope) > 0.2 * abs(expect)
    slope_ok = abs(slope - expect) / abs(expect) <= TOL_SLOPE
    pos_fb = abs(slope) > POSFB_RATIO * abs(expect)
    if pos_fb:
        slope_ok = False
    cm_ok = CM_LO <= cm_mean <= CM_HI and cm_pk <= CM_PK_MAX
    return dict(
        slope=slope, expect=expect, cm_mean=cm_mean, cm_pk=cm_pk,
        pol_ok=pol_ok, slope_ok=slope_ok, cm_ok=cm_ok, pos_fb=pos_fb,
        ok=pol_ok and slope_ok and cm_ok,
    )


def run_one(tag: str, swap: bool) -> dict:
    text = build_deck(swap_inputs=swap, aname=tag)
    append(f"  vacask {tag}…")
    B.run_vacask(f"p38e_{tag}", text)
    tr = B.raw(f"{tag}_tr")
    return measure(tr)


def fix_ota_noninv() -> None:
    """Ensure OTA input gates are swapped (non-inv) for crossed Cfb."""
    path = os.path.join(HERE, "build_ctsd.py")
    src = open(path).read()
    # Already non-inv after P3.8e edit?
    noninv = 'f"  minp (xip inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",'
    inv = 'f"  minp (xip inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",'
    if noninv in src:
        append("OTA already non-inv (minp←inn) in build_ctsd.py [SCH]")
        return
    if inv not in src:
        raise RuntimeError("OTA input lines not found for swap")
    src2 = src.replace(
        'f"  minp (xip inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",',
        'f"  minp (xip inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",',
        1,
    )
    src2 = src2.replace(
        'f"  minn (xin inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",',
        'f"  minn (xin inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",',
        1,
    )
    if src2 == src:
        raise RuntimeError("OTA swap no-op")
    open(path, "w").write(src2)
    append("Applied OTA input-pair gate swap → non-inv in build_ctsd.py [SCH]")


def fix_cmfb_polarity() -> None:
    """Swap CMFB diffpair gates if CM runs away."""
    path = os.path.join(HERE, "build_ctsd.py")
    src = open(path).read()
    a = 'f"  mep (nplus vsense ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",'
    b = 'f"  men (nminus vcm ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",'
    if a not in src:
        raise RuntimeError("CMFB lines missing")
    src2 = src.replace(a, 'f"  mep (nplus vcm ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",', 1)
    src2 = src2.replace(b, 'f"  men (nminus vsense ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",', 1)
    open(path, "w").write(src2)
    append("Applied CMFB diffpair gate swap in build_ctsd.py [SCH]")


def main() -> int:
    open(OUT, "w").write(
        "# P3.8e — INT1 standalone KA (polarity / CMFB / CM)\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n\n"
    )
    expect = +VIN_STEP / (RIN * CI)
    append(
        f"Vin_step={VIN_STEP} V R={RIN:.4g} Ci={CI:.4g} "
        f"expect_slope={expect:.4e} V/s (non-inv OTA + crossed C)\n"
    )
    append("| Case | slope V/s | expect | CM mean | CM pkdev | pol | slope | CM | Tag |")
    append("|---|---:|---:|---:|---:|---|---|---|---|")

    rows = []
    # Ensure build has non-inv OTA before first run
    fix_ota_noninv()
    try:
        r0 = run_one("int1_nom", swap=False)
    except Exception as e:
        append(f"| nominal | FAIL {e} | — | — | — | — | — | — | SCH |")
        return 1
    rows.append(("nominal", r0))
    append(
        f"| nominal | {r0['slope']:.4e} | {r0['expect']:.4e} | "
        f"{r0['cm_mean']:.3f} | {r0['cm_pk']:.3f} | "
        f"{'PASS' if r0['pol_ok'] else 'MISS'} | "
        f"{'PASS' if r0['slope_ok'] else 'MISS'} | "
        f"{'PASS' if r0['cm_ok'] else 'MISS'} | SCH |"
    )
    if r0.get("pos_fb"):
        append("Note: |slope|>>expect → positive feedback (OTA/C mismatch) [SCH]")

    # Clear any prior CMFB-boost env from failed iterations
    os.environ.pop("CTSD_NG_CM", None)
    os.environ.pop("CTSD_WCM", None)

    append("\n## Gate\n")
    append(f"| INT1 KA | {'PASS' if r0['ok'] else 'MISS'} |")
    # restore production leaf netlist
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    append(f"\nwrote {OUT}")
    return 0 if r0["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
