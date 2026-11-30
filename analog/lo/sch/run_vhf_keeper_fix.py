#!/usr/bin/env python3
"""VHF Johnson keeper MM fix: screen sizes, MC N=100 [SCH + π-RC].

Bisection: ÷3 healthy; Johnson/retimer MM (0.15 µm Q keepers) causes the
3 MC fails [`summary_vhf_div3_bisect.txt`]. Widen / lengthen keepers.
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
MC_N = 100
D7_MA = 11.5
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
VHF_FLOOR = -150.0
SEED0 = 11
FAIL_SEEDS = [1529378280, 278687433, 1335484845]
SS = ("ss", "mos_ss", V_MIN, 125)
F = 4.20e9
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.12e9, 4.20e9]

# (name, wn, wp, l) — smallest first
CANDIDATES = [
    ("keep_L0.26", 0.15, 0.30, 0.26),
    ("keep_L0.50", 0.15, 0.30, 0.50),
    ("keep_W0.30_0.60", 0.30, 0.60, 0.13),
    ("keep_W0.50_1.0", 0.50, 1.00, 0.13),
    ("keep_W0.50_L0.26", 0.50, 1.00, 0.26),
    ("keep_W1.0_2.0", 1.00, 2.00, 0.13),
]


def setup(wn=0.15, wp=0.3, fl=0.13):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.KEEP_WN, C.KEEP_WP, C.KEEP_L = wn, wp, fl
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    C.L2.VHF_ONE_BUF_PER_FF = True
    C.L2.TSPC_SZ = 3.0
    C.L2.TSPC_SZ_VHF = 3.0
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = 1.0, 2.0
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = 2.0, 4.0
    C.L1.kick = lambda n: ""


def one(corner, f, split, tag="", rng=None):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "vhf", f, corner, rng=rng, tag=f"_kf{tag}")
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    r["max_phase"] = r["max_phase_err"]
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r


def seeds_ok(split, wn, wp, fl):
    setup(wn, wp, fl)
    bad = []
    for i, seed in enumerate(FAIL_SEEDS):
        print(f"  seed {seed}", flush=True)
        try:
            r = one(SS, F, split, tag=f"_s{i}",
                    rng=np.random.default_rng(seed))
            if not r["ok"]:
                bad.append(seed)
                print("    FAIL", flush=True)
            else:
                print(f"    OK φ={r['max_phase']:.3f}", flush=True)
        except Exception as e:
            bad.append(seed)
            print(f"    EXC {e}", flush=True)
    return bad


def floor_db():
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
        print(f"  FLOOR EXC {e}", flush=True)
        return float("nan"), [], cy
    return L_sum, parts, cy


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = [
        "# VHF TSPC keeper fix (Johnson MM) [SCH + π-RC + HAND]\n\n",
        "- Cause: Johnson/retimer Q-keeper MM (not ÷3) "
        "[`summary_vhf_div3_bisect.txt`].\n",
        f"- MC N={MC_N}; D7 ≤ {D7_MA}; 8-ph ≤ ≈ {PHASE8_MAX}°.\n\n",
    ]

    print("=== baseline keepers 0.15/0.3 ===", flush=True)
    bad0 = seeds_ok(split, 0.15, 0.30, 0.13)
    lines.append(
        f"## Baseline keepers Wn/Wp/L = 0.15/0.30/0.13\n\n"
        f"- Fail seeds: **{len(bad0)}/{len(FAIL_SEEDS)}** {bad0}\n\n"
    )

    chosen = None
    lines.append("## Candidate screen\n\n")
    lines.append("| name | Wn | Wp | L | seeds |\n|---|---:|---:|---:|---|\n")
    for name, wn, wp, fl in CANDIDATES:
        print(f"=== try {name} ===", flush=True)
        bad = seeds_ok(split, wn, wp, fl)
        ok = len(bad) == 0
        lines.append(
            f"| {name} | {wn:g} | {wp:g} | {fl:g} | "
            f"{'PASS' if ok else 'FAIL '+str(bad)} |\n"
        )
        if ok:
            chosen = dict(name=name, wn=wn, wp=wp, fl=fl)
            break

    if chosen is None:
        lines.append(
            "\n**No keeper size clears the 3 seeds.** Topology / other "
            "options for owner. Stop.\n"
        )
        open(os.path.join(OUT, "summary_vhf_keeper_fix.txt"), "w").write(
            "".join(lines))
        print("VHF_KEEPER_FIX_FAIL", flush=True)
        return 1

    lines.append(f"\n**Chosen:** `{chosen['name']}` {chosen}\n\n")
    setup(chosen["wn"], chosen["wp"], chosen["fl"])

    lines.append("## Corners\n\n")
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | I_LO mA | gate |\n"
        "|---|---:|---|---:|---:|---|\n"
    )
    worst_ilo = 0.0
    cfail = []
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            print(f"corner {cname} {f/1e9:.2f}", flush=True)
            r = one((cname, mos, vdd, temp), f, split, tag=f"_{cname}")
            worst_ilo = max(worst_ilo, r["ilo"])
            ph = r["max_phase"]
            ok = r["ok"] and ph <= PHASE8_MAX + 0.05
            if not ok:
                cfail.append((cname, f))
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if r['ok'] else 'FAIL'} | "
                f"{ph:.3f} | {r['ilo']*1e3:.2f} | "
                f"{'PASS' if ok else 'FAIL'} |\n"
            )

    print("=== floor ===", flush=True)
    setup(chosen["wn"], chosen["wp"], chosen["fl"])
    L_sum, parts, cy = floor_db()
    fl_ok = L_sum == L_sum and L_sum <= VHF_FLOOR
    lines.append(f"\n## Floor Cy={cy*1e15:.1f} fF\n\n")
    lines.append("| Stage | L@f_out | L→LO |\n|---|---:|---:|\n")
    for name, Lm, Llo, _ in parts:
        lines.append(f"| {name} | {Lm:.1f} | {Llo:.1f} |\n")
    lines.append(
        f"\nSummed **{L_sum:.1f}** vs ≤ {VHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL / did-not-run'}** [SCH]\n"
    )

    print(f"=== MC N={MC_N} ===", flush=True)
    setup(chosen["wn"], chosen["wp"], chosen["fl"])
    rng = np.random.default_rng(SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{MC_N} seed={seed}", flush=True)
        try:
            r = one(SS, F, split, tag=f"_mc{i}",
                    rng=np.random.default_rng(seed))
            ilo_mc = max(ilo_mc, r["ilo"])
            if not r["ok"]:
                mc_fail.append((i, seed))
            else:
                mc_ph.append(r["max_phase"])
        except Exception as e:
            mc_fail.append((i, seed))
            print(f"  EXC {e}", flush=True)

    max_ph = max(mc_ph) if mc_ph else float("nan")
    d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    ph_ok = (not mc_ph) or max_ph <= PHASE8_MAX + 0.05
    # Clopper-Pearson-ish note: 0 fails in N → upper 95% fail rate ~3/N
    p95_fail = 3.0 / MC_N if mc_ok else float("nan")
    lines.append(
        f"\n## MC N={MC_N} ss / 4.20 GHz\n\n"
        f"- Divide OK **{MC_N - len(mc_fail)}/{MC_N}** "
        f"(fails {len(mc_fail)})\n"
        f"- max\\|φ\\| of OK **{max_ph:.3f}°** vs ≤ {PHASE8_MAX}\n"
        f"- I_LO worst MC **{ilo_mc*1e3:.2f} mA**; corners "
        f"**{worst_ilo*1e3:.2f} mA** vs ≤ {D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}**\n"
        f"- If 0 fails: rule-of-3 upper ~95 % fail rate ≤ "
        f"**{p95_fail*100:.1f} %** (≤ {p95_fail*100:.1f}/100) [HAND]\n"
        f"- Gate: **{'PASS' if mc_ok and ph_ok and d7_ok and not cfail and fl_ok else 'FAIL'}**\n"
    )
    if mc_fail:
        lines.append(
            "- Fail seeds: " + ", ".join(
                f"{i}:{s}" for i, s in mc_fail[:20]) + "\n"
        )

    overall = mc_ok and ph_ok and d7_ok and not cfail and fl_ok
    lines.append(
        f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}** — "
        f"keepers `{chosen['name']}`.\n"
    )
    open(os.path.join(OUT, "vhf_keeper_fix_knobs.txt"), "w").write(
        repr(chosen) + "\n")
    open(os.path.join(OUT, "summary_vhf_keeper_fix.txt"), "w").write(
        "".join(lines))
    print("WROTE summary_vhf_keeper_fix.txt", flush=True)
    print("VHF_KEEPER_FIX_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
