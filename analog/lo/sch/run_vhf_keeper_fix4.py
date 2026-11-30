#!/usr/bin/env python3
"""VHF keeper: push past 96/100 [SCH]."""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import run_vhf_keeper_fix as K  # noqa: E402

LEFT = [2106495999, 1862584618, 276509287, 1561210571]
ORIG = [1529378280, 278687433, 1335484845]
CANDS = [
    ("W0.40_L0.75", 0.40, 0.80, 0.75),
    ("W0.45_L0.75", 0.45, 0.90, 0.75),
    ("W0.35_L1.0", 0.35, 0.70, 1.00),
    ("W0.40_L1.0", 0.40, 0.80, 1.00),
]


def main() -> int:
    split = K.SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = ["# Keeper fix4 [SCH]\n\n"]
    chosen = None
    for name, wn, wp, fl in CANDS:
        print(f"=== {name} ===", flush=True)
        K.setup(wn, wp, fl)
        bad = []
        for seed in ORIG + LEFT:
            r = K.one(K.SS, K.F, split, tag="_t",
                      rng=np.random.default_rng(seed))
            if not r["ok"]:
                bad.append(seed)
            print(f"  {seed} {'OK' if r['ok'] else 'FAIL'}", flush=True)
        lines.append(f"- {name}: bad {bad or 'none'}\n")
        if not bad:
            chosen = dict(name=name, wn=wn, wp=wp, fl=fl)
            break
    if not chosen:
        open(os.path.join(OUT, "summary_vhf_keeper_fix4.txt"), "w").write(
            "".join(lines) + "\nNo size clears remaining seeds. Stop.\n")
        print("VHF_KEEPER_FIX4_STOP", flush=True)
        return 1

    lines.append(f"\n**MC100** `{chosen}`\n")
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])
    worst_ilo = 0.0
    cfail = []
    for cname, mos, vdd, temp in K.CORNERS:
        for f in K.FREQS:
            r = K.one((cname, mos, vdd, temp), f, split, tag=f"_{cname}")
            worst_ilo = max(worst_ilo, r["ilo"])
            if not (r["ok"] and r["max_phase"] <= K.PHASE8_MAX + 0.05):
                cfail.append((cname, f))
            print(f"corner {cname} {f/1e9:.2f} ok={r['ok']}", flush=True)
    L_sum, parts, cy = K.floor_db()
    fl_ok = L_sum == L_sum and L_sum <= K.VHF_FLOOR
    lines.append(f"Floor {L_sum:.1f} D7corners {worst_ilo*1e3:.2f}\n")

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
    lines.append(
        f"MC {K.MC_N-len(mc_fail)}/{K.MC_N} maxφ={max_ph:.3f} "
        f"fails={mc_fail[:15]}\n"
    )
    overall = mc_ok and ph_ok and d7_ok and not cfail and fl_ok
    lines.append(f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}**\n")
    open(os.path.join(OUT, "vhf_keeper_fix_knobs.txt"), "w").write(
        repr(chosen) + "\n")
    open(os.path.join(OUT, "summary_vhf_keeper_fix4.txt"), "w").write(
        "".join(lines))
    print("VHF_KEEPER_FIX4_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
