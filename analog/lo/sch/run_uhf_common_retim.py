#!/usr/bin/env python3
"""UHF: f1|f2 + common retimer ckbuf, TSPC sz3, D7 ≤ 11.5 mA [SCH + π-RC].

[decisions 2026-11-30]. Common retimer clock → I/Q edges from one buffer.
MC division failures = gate failures. f_max ss ≥ 4.42 GHz.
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
IQ_MAX = 1.5  # owner 2026-11-30; was 0.46 P2.4 hygiene
MC_N = 20
D7_MA = 11.5
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
UHF_FLOOR = -151.0
NEED_FMAX = 3.84e9 * 1.15  # 4.416 GHz
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.20e9, 3.84e9]
FMAX_SWEEP = [3.20e9, 3.50e9, 3.84e9, 4.00e9, 4.20e9, 4.42e9, 4.50e9]

# Accepted sch first: last stage 6/12 µm with W×2 retimers [2026-12-01]
BUF_OPTS = [
    (3.0, 6.0, 6.0, 12.0),
    (2.0, 4.0, 4.0, 8.0),
    (1.0, 2.0, 2.0, 4.0),
]


def setup(wn1, wp1, wn2, wp2):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.35e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    C.L2.UHF_COMMON_RETIMER_CK = True
    C.L2.TSPC_SZ = 3.0
    C.L2.TSPC_SZ_R = 6.0
    C.L2.NAND_W = 2.0
    C.L2.UHF_CKBUF_WN1, C.L2.UHF_CKBUF_WP1 = wn1, wp1
    C.L2.UHF_CKBUF_WN2, C.L2.UHF_CKBUF_WP2 = wn2, wp2
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = wn1, wp1
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = wn2, wp2
    C.L1.kick = lambda n: ""


def one(corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "uhf", f, corner, rng=rng, tag=f"_ucr{tag}")
    # Phase stubs 10 fF / 8 Ω [SCH]; clock C from resized load-split.
    Lph = {"phase_c_ff": {n: 10.0 for _, n in names},
           "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, Lph, split, trunk_scale=1.0, local_scale=local_scale)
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


def check(wn1, wp1, wn2, wp2) -> dict:
    setup(wn1, wp1, wn2, wp2)
    split = SP.split_band("uhf", uhf_common_retimer=True)
    label = f"{wn2:g}x{wp2:g}"
    fails = []
    worst_ilo = 0.0
    rows = []

    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            print(f"uhf {label} {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one((cname, mos, vdd, temp), f, split,
                        tag=f"_{label}_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"]) and r["max_phase_err"] <= IQ_MAX + 0.05
                mpe = float(r["max_phase_err"])
                ilo = float(r["ilo"])
                worst_ilo = max(worst_ilo, ilo)
            except Exception as e:
                ok, mpe, ilo = False, float("nan"), float("nan")
                print(f"  EXC {e}", flush=True)
            if not ok:
                fails.append(f"corner {cname} {f/1e9:.2f}")
            rows.append((cname, f, ok, mpe, ilo))

    for sc in (0.70, 1.00, 1.30):
        print(f"uhf {label} local×{sc}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 3.84e9, split,
                    tag=f"_{label}_ls{sc:.2f}", local_scale=sc)
            ok = bool(r["ok"]) and r["max_phase_err"] <= IQ_MAX + 0.05
            mpe = float(r["max_phase_err"])
            ilo = float(r["ilo"])
            worst_ilo = max(worst_ilo, ilo)
        except Exception as e:
            ok, mpe, ilo = False, float("nan"), float("nan")
            print(f"  EXC {e}", flush=True)
        if not ok:
            fails.append(f"load×{sc}")
        rows.append((f"ls{sc:.2f}", 3.84e9, ok, mpe, ilo))

    f_max = 0.0
    for f in FMAX_SWEEP:
        print(f"uhf {label} fmax {f/1e9:.2f}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), f, split,
                    tag=f"_{label}_fm{f/1e9:.2f}")
            ok = bool(r["ok"]) and r["max_phase_err"] <= IQ_MAX + 0.05
            mpe = float(r["max_phase_err"])
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"  EXC {e}", flush=True)
        rows.append((f"fm{f/1e9:.2f}", f, ok, mpe, float("nan")))
        if ok:
            f_max = f
        elif f > 3.84e9:
            break
    if f_max + 1e6 < NEED_FMAX:
        fails.append(f"f_max {f_max/1e9:.2f}<{NEED_FMAX/1e9:.2f}")

    rng = np.random.default_rng(11)
    mc_ok, mc_errs, mc_div = 0, [], 0
    for i in range(MC_N):
        print(f"uhf {label} MC {i+1}/{MC_N}", flush=True)
        try:
            r = one(("ss", "mos_ss", V_MIN, 125), 3.84e9, split,
                    tag=f"_{label}_mc{i}",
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
    mc_pass = mc_div == 0 and (mx == mx) and mx <= IQ_MAX + 0.05
    if not mc_pass:
        fails.append(f"MC div={mc_div} maxφ={mx:.3f}")

    d7 = worst_ilo * 1e3 <= D7_MA + 0.05
    if not d7:
        fails.append(f"D7 {worst_ilo*1e3:.2f}")

    return dict(
        label=label, fails=fails, pass_=len(fails) == 0, rows=rows,
        f_max=f_max, mc_ok=mc_ok, mc_div=mc_div, mc_max=mx, mc_p95=p95,
        ilo=worst_ilo, d7=d7,
    )


def run_floor(lines):
    print("FLOOR uhf", flush=True)
    setup(1.0, 2.0, 2.0, 4.0)
    cy = SP.CK_TSPC_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    try:
        for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
            m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, SN.F_VCO_UHF / 8)
    except Exception as e:
        L_sum, parts = float("nan"), []
        print(f"  FLOOR EXC {e}", flush=True)
    ok = L_sum == L_sum and L_sum <= UHF_FLOOR
    lines.append(f"\n## Floor Cy={cy*1e15:.1f} fF\n\n")
    lines.append("| Stage | L@f_out | L→LO |\n|---|---:|---:|\n")
    for name, Lm, Llo, _ in parts:
        lines.append(f"| {name} | {Lm:.1f} | {Llo:.1f} |\n")
    lines.append(
        f"\nSummed **{L_sum:.1f}** vs ≤ {UHF_FLOOR:.0f} → "
        f"**{'PASS' if ok else 'FAIL'}** [SCH]\n"
    )
    return ok, L_sum


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# UHF common-retimer ckbuf sz3 vs D7 ≤ 11.5 mA [SCH + π-RC + HAND]\n\n",
        "- TSPC **sz=3**; buffers: f1 | f2 | **common x_ck_r** (4 retimers).\n",
        "- I/Q from one clock edge [decisions 2026-11-30].\n",
        f"- Need f_max ≥ **{NEED_FMAX/1e9:.2f} GHz**, I/Q ≤ {IQ_MAX}°, "
        f"D7 ≤ {D7_MA:.1f} mA, floor ≤ {UHF_FLOOR:.0f}.\n",
        "- MC division failures = gate failures.\n\n",
    ]
    pick = None
    for wn1, wp1, wn2, wp2 in BUF_OPTS:
        res = check(wn1, wp1, wn2, wp2)
        lines += [
            f"## Buffer last-stage {res['label']} µm\n\n",
            "| Case | f | divide+φ | max\\|φ\\| | I_LO |\n",
            "|---|---:|---|---:|---:|\n",
        ]
        for cname, f, ok, mpe, ilo in res["rows"]:
            ilo_s = f"{ilo*1e3:.2f}" if ilo == ilo else "—"
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                f"{mpe:.3f} | {ilo_s} |\n"
            )
        lines += [
            f"\n- f_max **{res['f_max']/1e9:.2f}** "
            f"(need ≥ {NEED_FMAX/1e9:.2f})\n",
            f"- MC {res['mc_ok']}/{MC_N} (div fails {res['mc_div']}): "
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

    fl_ok, L_sum = run_floor(lines)
    if pick and not fl_ok:
        pick = None
        lines.append(f"Floor FAIL ({L_sum:.1f}) blocks pick.\n")

    if pick:
        lines.append(
            f"\n## Gate\n\n**PASS** — pick **{pick['label']} µm** "
            f"common-retimer tree.\n"
        )
        rc = 0
    else:
        lines.append(
            "\n## Gate\n\n**FAIL** — stop for owner. "
            "If I/Q fails with common clock: report skew / duty; options are "
            "larger retimer buf, shorter stub, or retimer device tweak.\n"
        )
        rc = 1

    path = os.path.join(OUT, "summary_uhf_common_retim.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("UHF_COMMON_" + ("PASS" if rc == 0 else "FAIL"), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
