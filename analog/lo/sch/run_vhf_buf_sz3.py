#!/usr/bin/env python3
"""VHF buffer sweep with resized TSPC (sz3) + one buf per FF [SCH + π-RC].

Options: last-stage 2/4, 4/8, 6/12 µm (first stage half). Load split from
45467da / ckbuf_split (resized ck C). Pick smallest that passes corners,
±30 % local loads, 8-phase MC ≤ ≈1°, D7.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import ckbuf_split as SP  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274e_split_sch as SPL  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
PHASE8_MAX = 1.0
MC_N = 20
D7_MA = 10.0
VCO_TYP = 3.59e-3
PLL_HAND = 1.5e-3

# (Wn1, Wp1, Wn2, Wp2) — prompt 2/4, 4/8, 6/12 = last stage
BUF_OPTS = [
    (1.0, 2.0, 2.0, 4.0),
    (2.0, 4.0, 4.0, 8.0),
    (3.0, 6.0, 6.0, 12.0),
]

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.12e9, 4.20e9]


def setup(wn1, wp1, wn2, wp2):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = True  # UHF path unused here
    C.L2.LOCAL_CKBUF = True
    C.L2.TSPC_SZ_VHF = 3.0
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = wn1, wp1
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = wn2, wp2
    C.L1.kick = lambda node: ""


def one(corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "vhf", f, corner, rng=rng, tag=f"_vb{tag}")
    # No measured band-top Cy; split trunk + local π-RC (45467da style)
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=local_scale)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ichain"] = chain
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r


def check_opt(wn1, wp1, wn2, wp2) -> dict:
    setup(wn1, wp1, wn2, wp2)
    split = SP.split_band("vhf", vhf_resized=True)
    label = f"{wn2:g}x{wp2:g}"  # no '/' — used in sim filenames
    print(f"\n## BUF {label}\n", flush=True)
    fails = []
    worst_ilo = 0.0
    corner_rows = []

    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            print(f"  {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one((cname, mos, vdd, temp), f, split,
                        tag=f"_{label}_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"]) and r["max_phase_err"] <= PHASE8_MAX + 0.05
                mpe = float(r["max_phase_err"])
                worst_ilo = max(worst_ilo, r["ilo"])
            except Exception as e:
                ok, mpe = False, float("nan")
                print(f"    EXC {e}", flush=True)
            if not ok:
                fails.append(f"corner {cname} {f/1e9:.2f}")
            corner_rows.append((cname, f, ok, mpe))

    # ±30 % local
    for sc in (0.70, 1.00, 1.30):
        print(f"  local×{sc:.2f}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 4.20e9, split,
                    tag=f"_{label}_ls{sc:.2f}", local_scale=sc)
            ok = bool(r["ok"]) and r["max_phase_err"] <= PHASE8_MAX + 0.05
            mpe = float(r["max_phase_err"])
            worst_ilo = max(worst_ilo, r["ilo"])
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"    EXC {e}", flush=True)
        if not ok:
            fails.append(f"load×{sc:.2f}")
        corner_rows.append((f"ls{sc:.2f}", 4.20e9, ok, mpe))

    # MC
    rng = np.random.default_rng(7)
    mc_errs, mc_ok = [], 0
    for i in range(MC_N):
        print(f"  MC {i+1}/{MC_N}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 4.20e9, split,
                    tag=f"_{label}_mc{i}",
                    rng=np.random.default_rng(
                        int(rng.integers(0, 2**31 - 1))))
            if r["ok"]:
                mc_ok += 1
                mc_errs.append(float(r["max_phase_err"]))
                worst_ilo = max(worst_ilo, r["ilo"])
        except Exception as e:
            print(f"    EXC {e}", flush=True)
    if mc_errs:
        mx = float(np.max(mc_errs))
        p95 = float(np.percentile(mc_errs, 95))
        mc_pass = mx <= PHASE8_MAX + 0.05
    else:
        mx, p95, mc_pass = float("nan"), float("nan"), False
    if not mc_pass:
        fails.append("MC")

    d7_pass = worst_ilo * 1e3 <= D7_MA + 0.05
    if not d7_pass:
        fails.append("D7")

    return dict(
        label=label, wn1=wn1, wp1=wp1, wn2=wn2, wp2=wp2,
        fails=fails, pass_=len(fails) == 0,
        corner_rows=corner_rows,
        mc_ok=mc_ok, mc_max=mx, mc_p95=p95,
        ilo=worst_ilo, d7=d7_pass,
    )


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# VHF buffer sweep with resized TSPC sz3 [SCH + π-RC + HAND]\n\n",
        "- TSPC **sz=3** (W×1.5), wiring C×0.75 → ck **8.95 fF** "
        "[PEX-RC×HAND].\n",
        "- One local ckbuf per FF (12 buffers: 4 ring + 8 retimer) "
        "[decisions 2026-11-29].\n",
        "- Load split trunk + local π-RC (45467da style) [PEX-RC+HAND].\n",
        "- Options: last stage **2/4**, **4/8**, **6/12** µm "
        "(first = half) [SCH].\n\n",
    ]
    results = []
    pick = None
    for wn1, wp1, wn2, wp2 in BUF_OPTS:
        res = check_opt(wn1, wp1, wn2, wp2)
        results.append(res)
        lines += [
            f"## Buffer {res['label']} µm\n\n",
            "| Case | f | divide+φ | max\\|φ\\| |\n",
            "|---|---:|---|---:|\n",
        ]
        for cname, f, ok, mpe in res["corner_rows"]:
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                f"{mpe:.3f} |\n"
            )
        lines += [
            f"\n- MC {res['mc_ok']}/{MC_N}: max\\|φ\\| **{res['mc_max']:.3f}°** "
            f"p95 **{res['mc_p95']:.3f}°** vs ≤ {PHASE8_MAX}°\n",
            f"- I_LO worst **{res['ilo']*1e3:.2f} mA** D7 "
            f"{'PASS' if res['d7'] else 'FAIL'}\n",
            f"- Fails: {res['fails'] or 'none'}\n",
            f"- Gate: **{'PASS' if res['pass_'] else 'FAIL'}**\n\n",
        ]
        if res["pass_"] and pick is None:
            pick = res
            # Do not try larger once smallest passes
            break

    lines += ["## Pick\n\n"]
    if pick is None:
        lines.append(
            "**FAIL** — no buffer size meets divide / ±30 % / MC / D7. "
            "Stop for owner.\n"
        )
        rc = 1
    else:
        lines.append(
            f"**Selected {pick['label']} µm** "
            f"(inv {pick['wn1']:g}/{pick['wp1']:g} → "
            f"{pick['wn2']:g}/{pick['wp2']:g}). "
            f"I_LO {pick['ilo']*1e3:.2f} mA [SCH+HAND].\n"
        )
        # Persist
        open(os.path.join(OUT, "vhf_buf_sz3_pick.txt"), "w").write(
            f"wn1={pick['wn1']} wp1={pick['wp1']} "
            f"wn2={pick['wn2']} wp2={pick['wp2']} "
            f"ilo_ma={pick['ilo']*1e3:.3f}\n"
        )
        rc = 0

    path = os.path.join(OUT, "summary_vhf_buf_sz3.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_BUF_" + ("PASS" if rc == 0 else "FAIL"), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
