#!/usr/bin/env python3
"""Shared local ckbufs + resized TSPC, only if nobuf tree fails [SCH + π-RC].

Smallest option first: shared retimer pairs, 1/2→2/4 µm; then 2/4→4/8.
MC division failures = gate failures. D7 measured I_LO only.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(HERE, "..", "layout", "p274b", "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import ckbuf_split as SP  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274e_split_sch as SPL  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
IQ_MAX, PHASE8_MAX = 0.46, 1.0
MC_N = 20
D7_MA = 10.0
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3

# (Wn1, Wp1, Wn2, Wp2) — shared first; escalate last-stage size
BUF_OPTS = [
    (1.0, 2.0, 2.0, 4.0),
    (2.0, 4.0, 4.0, 8.0),
]
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQ = {"uhf": [3.20e9, 3.84e9], "vhf": [3.12e9, 4.20e9]}
FMAX_SWEEP = {
    "uhf": [3.20e9, 3.50e9, 3.84e9, 4.00e9, 4.20e9, 4.41e9],
    "vhf": [3.12e9, 3.50e9, 3.84e9, 4.20e9, 4.41e9, 4.83e9],
}


def setup(wn1, wp1, wn2, wp2):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    C.L2.TSPC_SZ = 3.0
    C.L2.TSPC_SZ_VHF = 3.0
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = wn1, wp1
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = wn2, wp2
    C.L1.kick = lambda n: ""


def load_lumped(cell):
    return json.load(open(os.path.join(LAY, f"pex_lumped_{cell}.json")))


def one(band, corner, f, L, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_jsb{tag}")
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


def check_band(band, wn1, wp1, wn2, wp2, L) -> dict:
    setup(wn1, wp1, wn2, wp2)
    split = SP.split_band(band, vhf_resized=True, shared=True)
    label = f"{wn2:g}x{wp2:g}"
    lim = IQ_MAX if band == "uhf" else PHASE8_MAX
    fails = []
    worst_ilo = 0.0
    rows = []

    for cname, mos, vdd, temp in CORNERS:
        for f in FREQ[band]:
            print(f"{band} {label} {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one(band, (cname, mos, vdd, temp), f, L, split,
                        tag=f"_{band}_{label}_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                mpe = float(r["max_phase_err"])
                worst_ilo = max(worst_ilo, float(r["ilo"]))
            except Exception as e:
                ok, mpe = False, float("nan")
                print(f"  EXC {e}", flush=True)
            if not ok:
                fails.append(f"corner {cname} {f/1e9:.2f}")
            rows.append((cname, f, ok, mpe))

    for sc in (0.70, 1.00, 1.30):
        print(f"{band} {label} local×{sc}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), FREQ[band][-1], L,
                    split, tag=f"_{band}_{label}_ls{sc:.2f}",
                    local_scale=sc)
            ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
            mpe = float(r["max_phase_err"])
            worst_ilo = max(worst_ilo, float(r["ilo"]))
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"  EXC {e}", flush=True)
        if not ok:
            fails.append(f"load×{sc}")
        rows.append((f"ls{sc:.2f}", FREQ[band][-1], ok, mpe))

    f_max = 0.0
    need = FREQ[band][-1] * 1.15
    for f in FMAX_SWEEP[band]:
        print(f"{band} {label} fmax {f/1e9:.2f}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), f, L, split,
                    tag=f"_{band}_{label}_fm{f/1e9:.2f}")
            ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
            mpe = float(r["max_phase_err"])
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"  EXC {e}", flush=True)
        rows.append((f"fm{f/1e9:.2f}", f, ok, mpe))
        if ok:
            f_max = f
        elif f > FREQ[band][-1]:
            break
    if f_max + 1e6 < need:
        fails.append(f"f_max {f_max/1e9:.2f}<{need/1e9:.2f}")

    rng = np.random.default_rng(11)
    mc_ok, mc_errs, mc_div_fail = 0, [], 0
    for i in range(MC_N):
        print(f"{band} {label} MC {i+1}/{MC_N}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), FREQ[band][-1], L,
                    split, tag=f"_{band}_{label}_mc{i}",
                    rng=np.random.default_rng(
                        int(rng.integers(0, 2**31 - 1))))
            if not r["ok"]:
                mc_div_fail += 1
            else:
                mc_ok += 1
                mc_errs.append(float(r["max_phase_err"]))
                worst_ilo = max(worst_ilo, float(r["ilo"]))
        except Exception as e:
            mc_div_fail += 1
            print(f"  EXC {e}", flush=True)
    mx = float(np.max(mc_errs)) if mc_errs else float("nan")
    p95 = float(np.percentile(mc_errs, 95)) if mc_errs else float("nan")
    mc_pass = mc_div_fail == 0 and (mx == mx) and mx <= lim + 0.05
    if not mc_pass:
        fails.append(f"MC div_fail={mc_div_fail} maxφ={mx:.3f}")

    d7 = worst_ilo * 1e3 <= D7_MA + 0.05
    if not d7:
        fails.append(f"D7 {worst_ilo*1e3:.2f}")

    return dict(
        band=band, label=label, fails=fails, pass_=len(fails) == 0,
        rows=rows, f_max=f_max, need=need,
        mc_ok=mc_ok, mc_div_fail=mc_div_fail, mc_max=mx, mc_p95=p95,
        ilo=worst_ilo, d7=d7,
    )


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    bands = sys.argv[1:] or ["uhf", "vhf"]
    loads = {b: load_lumped(f"lo_{b}_top") for b in ("uhf", "vhf")}
    lines = [
        "# Johnson sz3 + shared local ckbufs [SCH + π-RC + HAND]\n\n",
        "- TSPC **sz=3**; LOCAL_CKBUF=True; shared retimer pairs.\n",
        "- Load split trunk + local (45467da) [PEX-RC+HAND].\n",
        "- Buffer options: **2/4** then **4/8** µm last stage.\n",
        "- MC division failures = gate failures.\n\n",
    ]
    any_fail = False
    for band in bands:
        pick = None
        for wn1, wp1, wn2, wp2 in BUF_OPTS:
            res = check_band(band, wn1, wp1, wn2, wp2, loads[band])
            lines += [
                f"## {band.upper()} buffer {res['label']} µm\n\n",
                "| Case | f | divide+φ | max\\|φ\\| |\n",
                "|---|---:|---|---:|\n",
            ]
            for cname, f, ok, mpe in res["rows"]:
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                    f"{mpe:.3f} |\n"
                )
            lines += [
                f"\n- f_max **{res['f_max']/1e9:.2f}** "
                f"(need ≥ {res['need']/1e9:.2f})\n",
                f"- MC {res['mc_ok']}/{MC_N} "
                f"(div fails {res['mc_div_fail']}): "
                f"max\\|φ\\| **{res['mc_max']:.3f}°** "
                f"p95 **{res['mc_p95']:.3f}°**\n",
                f"- I_LO **{res['ilo']*1e3:.2f} mA** D7 "
                f"{'PASS' if res['d7'] else 'FAIL'}\n",
                f"- Fails: {res['fails'] or 'none'}\n",
                f"- Gate: **{'PASS' if res['pass_'] else 'FAIL'}**\n\n",
            ]
            if res["pass_"]:
                pick = res
                break
        if pick is None:
            any_fail = True
            lines.append(
                f"**{band.upper()} STOP** — shared buffers failed gates / D7; "
                "owner decision.\n\n"
            )
        else:
            lines.append(
                f"**{band.upper()} pick: {pick['label']} µm shared**\n\n"
            )

    path = os.path.join(OUT, "summary_johnson_sz3_shared_buf.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("JOHNSON_SZ3_BUF_" + ("FAIL" if any_fail else "PASS"), flush=True)
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
