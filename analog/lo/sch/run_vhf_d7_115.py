#!/usr/bin/env python3
"""VHF: one 2/4 µm ckbuf per FF, TSPC sz3, D7 ≤ 11.5 mA [SCH + π-RC].

[decisions 2026-11-30]. MC division failures = gate failures.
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
import run_stage_noise as SN  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
PHASE8_MAX = 1.0
MC_N = 20
D7_MA = 11.5
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
VHF_FLOOR = -150.0
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.12e9, 4.20e9]


def setup():
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    C.L2.VHF_ONE_BUF_PER_FF = True
    C.L2.TSPC_SZ = 3.0
    C.L2.TSPC_SZ_VHF = 3.0
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = 1.0, 2.0
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = 2.0, 4.0
    C.L1.kick = lambda n: ""


def one(corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "vhf", f, corner, rng=rng, tag=f"_vd7{tag}")
    # Phase stubs 10 fF / 8 Ω (same as summary_vhf_buf_sz3) [SCH];
    # clock load is the resized load-split [PEX-RC×HAND].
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
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    setup()
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = [
        "# VHF one-buf-per-FF sz3 vs D7 ≤ 11.5 mA [SCH + π-RC + HAND]\n\n",
        "- TSPC **sz=3**; LOCAL_CKBUF; **12×** 1/2→2/4 µm buffers.\n",
        f"- Trunk Cy≈{split['trunk']['c_trunk']:.1f} fF; local sum "
        f"{split['sum_local']:.1f} fF [PEX-RC×HAND].\n",
        f"- D7 ≤ **{D7_MA:.1f} mA** (VCO {VCO_TYP*1e3:.2f} + PLL "
        f"{PLL_HAND*1e3:.1f} [HAND] unchanged).\n",
        "- MC division failures = gate failures.\n\n",
        "| Corner | f | divide | max\\|φ\\| | I_LO mA | gate |\n",
        "|---|---:|---|---:|---:|---|\n",
    ]
    fails = []
    worst_ilo = 0.0
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            print(f"vhf {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one((cname, mos, vdd, temp), f, split,
                        tag=f"_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"]) and r["max_phase_err"] <= PHASE8_MAX + 0.05
                mpe = float(r["max_phase_err"])
                ilo = float(r["ilo"])
                worst_ilo = max(worst_ilo, ilo)
            except Exception as e:
                ok, mpe, ilo = False, float("nan"), float("nan")
                print(f"  EXC {e}", flush=True)
            if not ok:
                fails.append(f"corner {cname} {f/1e9:.2f}")
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                f"{mpe:.3f} | {ilo*1e3 if ilo==ilo else float('nan'):.2f} | "
                f"**{'PASS' if ok else 'FAIL'}** |\n"
            )

    lines.append(
        "\n### ±30 % local load ss\n\n"
        "| scale | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---:|---|---:|---:|---|\n"
    )
    for sc in (0.70, 1.00, 1.30):
        print(f"vhf local×{sc}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 4.20e9, split,
                    tag=f"_ls{sc:.2f}", local_scale=sc)
            ok = bool(r["ok"]) and r["max_phase_err"] <= PHASE8_MAX + 0.05
            mpe = float(r["max_phase_err"])
            ilo = float(r["ilo"])
            worst_ilo = max(worst_ilo, ilo)
        except Exception as e:
            ok, mpe, ilo = False, float("nan"), float("nan")
            print(f"  EXC {e}", flush=True)
        if not ok:
            fails.append(f"load×{sc}")
        lines.append(
            f"| {sc:.2f} | {'OK' if ok else 'FAIL'} | {mpe:.3f} | "
            f"{ilo*1e3 if ilo==ilo else float('nan'):.2f} | "
            f"**{'PASS' if ok else 'FAIL'}** |\n"
        )

    rng = np.random.default_rng(11)
    mc_ok, mc_errs, mc_div = 0, [], 0
    for i in range(MC_N):
        print(f"vhf MC {i+1}/{MC_N}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 4.20e9, split,
                    tag=f"_mc{i}",
                    rng=np.random.default_rng(
                        int(rng.integers(0, 2**31 - 1))))
            if not r["ok"]:
                mc_div += 1
            else:
                mc_ok += 1
                mc_errs.append(float(r["max_phase_err"]))
                worst_ilo = max(worst_ilo, float(r["ilo"]))
        except Exception as e:
            mc_div += 1
            print(f"  EXC {e}", flush=True)
    mx = float(np.max(mc_errs)) if mc_errs else float("nan")
    p95 = float(np.percentile(mc_errs, 95)) if mc_errs else float("nan")
    mc_pass = mc_div == 0 and (mx == mx) and mx <= PHASE8_MAX + 0.05
    if not mc_pass:
        fails.append(f"MC div={mc_div} maxφ={mx:.3f}")
    lines.append(
        f"\n### MC N={MC_N}\n\n"
        f"- Divide OK **{mc_ok}/{MC_N}** (div fails **{mc_div}**)\n"
        f"- max\\|φ\\| **{mx:.3f}°** p95 **{p95:.3f}°** → "
        f"**{'PASS' if mc_pass else 'FAIL'}** [SCH]\n"
    )

    # Floor
    print("FLOOR vhf", flush=True)
    cy = SP.CK_TSPC_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    try:
        for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
            m = fn("vhf", SN.F_VCO_VHF, SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn("vhf", SN.F_VCO_VHF, SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, SN.F_VCO_VHF / 24)
    except Exception as e:
        L_sum, parts = float("nan"), []
        print(f"  FLOOR EXC {e}", flush=True)
    fl_ok = L_sum == L_sum and L_sum <= VHF_FLOOR
    if not fl_ok:
        fails.append(f"floor {L_sum:.1f}")
    lines.append(f"\n### Floor Cy={cy*1e15:.1f} fF\n\n")
    lines.append("| Stage | L@f_out | L→LO |\n|---|---:|---:|\n")
    for name, Lm, Llo, _ in parts:
        lines.append(f"| {name} | {Lm:.1f} | {Llo:.1f} |\n")
    lines.append(
        f"\nSummed **{L_sum:.1f}** vs ≤ {VHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL'}** [SCH]\n"
    )

    d7 = worst_ilo * 1e3 <= D7_MA + 0.05
    if not d7:
        fails.append(f"D7 {worst_ilo*1e3:.2f}")
    lines.append(
        f"\n### D7\n\nI_LO worst **{worst_ilo*1e3:.2f} mA** vs ≤ {D7_MA:.1f} → "
        f"**{'PASS' if d7 else 'FAIL'}** [SCH+HAND]\n"
    )
    overall = len(fails) == 0
    lines.append(
        f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}**"
        + (f": {', '.join(fails)}" if fails else "") + "\n"
    )
    path = os.path.join(OUT, "summary_vhf_d7_115.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_D7_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
