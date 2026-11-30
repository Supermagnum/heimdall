#!/usr/bin/env python3
"""VHF keeper: W0.25–0.35 × L0.75 for MC N=100 [SCH]."""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import run_vhf_keeper_fix as K  # noqa: E402

STUBBORN = [862198697, 2036519845, 1864733255]
CANDS = [
    ("W0.25_L0.75", 0.25, 0.50, 0.75),
    ("W0.30_L0.75", 0.30, 0.60, 0.75),
    ("W0.35_L0.75", 0.35, 0.70, 0.75),
    ("W0.25_L1.0", 0.25, 0.50, 1.00),
    ("W0.30_L1.0", 0.30, 0.60, 1.00),
]


def main() -> int:
    split = K.SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = [
        "# VHF keeper fix3 [SCH]\n\n",
        "- Probe best: W0.25_L0.75 left 1/8 fail seeds.\n\n",
        "| name | Wn | Wp | L | 3 orig | stubborn |\n"
        "|---|---:|---:|---:|---|---|\n",
    ]
    chosen = None
    for name, wn, wp, fl in CANDS:
        print(f"=== {name} ===", flush=True)
        bad3 = K.seeds_ok(split, wn, wp, fl)
        K.setup(wn, wp, fl)
        stub = []
        for i, seed in enumerate(STUBBORN):
            r = K.one(K.SS, K.F, split, tag=f"_st{i}",
                      rng=np.random.default_rng(seed))
            if not r["ok"]:
                stub.append(seed)
            print(f"  stub {seed} {'OK' if r['ok'] else 'FAIL'}", flush=True)
        lines.append(
            f"| {name} | {wn:g} | {wp:g} | {fl:g} | "
            f"{'PASS' if not bad3 else bad3} | {stub or 'PASS'} |\n"
        )
        if not bad3 and not stub:
            chosen = dict(name=name, wn=wn, wp=wp, fl=fl)
            break
        if not bad3 and chosen is None and len(stub) <= 1:
            chosen = dict(name=name, wn=wn, wp=wp, fl=fl, stub=stub)

    if chosen is None or chosen.get("stub"):
        # Prefer smallest stub count among those that cleared 3 orig
        lines.append(
            f"\nBest partial: {chosen}\n"
            "**No size clears all stubborn seeds.** "
            "Run MC100 on best partial anyway if stub≤1, else stop.\n"
        )
        if chosen is None or len(chosen.get("stub", [1, 1])) > 1:
            open(os.path.join(OUT, "summary_vhf_keeper_fix3.txt"), "w").write(
                "".join(lines))
            print("VHF_KEEPER_FIX3_STOP", flush=True)
            return 1

    lines.append(f"\n**MC100 with** `{chosen['name']}` {chosen}\n\n")
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])

    lines.append("## Corners\n\n")
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---|---:|---|---:|---:|---|\n")
    worst_ilo = 0.0
    cfail = []
    for cname, mos, vdd, temp in K.CORNERS:
        for f in K.FREQS:
            print(f"corner {cname} {f/1e9:.2f}", flush=True)
            r = K.one((cname, mos, vdd, temp), f, split, tag=f"_{cname}")
            worst_ilo = max(worst_ilo, r["ilo"])
            ok = r["ok"] and r["max_phase"] <= K.PHASE8_MAX + 0.05
            if not ok:
                cfail.append((cname, f))
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if r['ok'] else 'FAIL'} | "
                f"{r['max_phase']:.3f} | {r['ilo']*1e3:.2f} | "
                f"{'PASS' if ok else 'FAIL'} |\n")

    print("=== floor ===", flush=True)
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])
    L_sum, parts, cy = K.floor_db()
    fl_ok = L_sum == L_sum and L_sum <= K.VHF_FLOOR
    lines.append(f"\n## Floor {L_sum:.1f} vs ≤{K.VHF_FLOOR:.0f} → "
                 f"{'PASS' if fl_ok else 'FAIL'} [SCH]\n")

    print(f"=== MC N={K.MC_N} ===", flush=True)
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])
    rng = np.random.default_rng(K.SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(K.MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{K.MC_N} seed={seed}", flush=True)
        try:
            r = K.one(K.SS, K.F, split, tag=f"_mc{i}",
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
    d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= K.D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    ph_ok = (not mc_ph) or max_ph <= K.PHASE8_MAX + 0.05
    p95 = 3.0 / K.MC_N if mc_ok else float("nan")
    lines.append(
        f"\n## MC N={K.MC_N}\n\n"
        f"- Divide **{K.MC_N-len(mc_fail)}/{K.MC_N}** fails {len(mc_fail)}\n"
        f"- maxφ **{max_ph:.3f}°**; I_LO MC {ilo_mc*1e3:.2f} / "
        f"corners {worst_ilo*1e3:.2f} D7 {'PASS' if d7_ok else 'FAIL'}\n"
        f"- Rule-of-3 ~95%: "
        f"{'≤ '+format(p95*100,'.1f')+'%' if mc_ok else 'n/a'}\n"
    )
    if mc_fail:
        lines.append("- Fail: " + ", ".join(
            f"{i}:{s}" for i, s in mc_fail[:25]) + "\n")
    overall = mc_ok and ph_ok and d7_ok and not cfail and fl_ok
    lines.append(f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}**\n")
    open(os.path.join(OUT, "vhf_keeper_fix_knobs.txt"), "w").write(
        repr(chosen) + "\n")
    open(os.path.join(OUT, "summary_vhf_keeper_fix3.txt"), "w").write(
        "".join(lines))
    print("WROTE summary_vhf_keeper_fix3.txt", flush=True)
    print("VHF_KEEPER_FIX3_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
