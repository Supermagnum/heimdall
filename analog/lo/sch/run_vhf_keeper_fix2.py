#!/usr/bin/env python3
"""VHF keeper: stronger sizes for MC N=100 yield [SCH].

keep_L0.50 cleared the 3 known seeds but MC was 80/100
[`summary_vhf_keeper_fix.txt`]. Try wider keepers.
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import run_vhf_keeper_fix as K  # noqa: E402

# Stronger than L=0.5 alone
CANDIDATES = [
    ("keep_W0.30_L0.50", 0.30, 0.60, 0.50),
    ("keep_W0.50_1.0", 0.50, 1.00, 0.13),
    ("keep_W0.50_L0.50", 0.50, 1.00, 0.50),
    ("keep_W1.0_2.0", 1.00, 2.00, 0.13),
    ("keep_W1.0_L0.50", 1.00, 2.00, 0.50),
]


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    split = K.SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = [
        "# VHF keeper fix2 — MC yield [SCH + π-RC + HAND]\n\n",
        "- Prior: L=0.50 → 3/3 known seeds OK, MC **80/100** FAIL.\n\n",
        "## Candidate screen\n\n",
        "| name | Wn | Wp | L | 3 seeds | note |\n"
        "|---|---:|---:|---:|---|---|\n",
    ]
    chosen = None
    for name, wn, wp, fl in CANDIDATES:
        print(f"=== try {name} ===", flush=True)
        bad = K.seeds_ok(split, wn, wp, fl)
        ok = len(bad) == 0
        lines.append(
            f"| {name} | {wn:g} | {wp:g} | {fl:g} | "
            f"{'PASS' if ok else 'FAIL '+str(bad)} | |\n"
        )
        if ok and chosen is None:
            # Probe a few of the prior MC fails quickly
            prior_fails = [61609175, 862198697, 2036519845, 1864733255,
                           312974493]
            K.setup(wn, wp, fl)
            still = []
            for i, seed in enumerate(prior_fails):
                r = K.one(K.SS, K.F, split, tag=f"_pf{i}",
                          rng=np.random.default_rng(seed))
                if not r["ok"]:
                    still.append(seed)
                print(f"  prior-fail seed {seed} → "
                      f"{'OK' if r['ok'] else 'FAIL'}", flush=True)
            lines.append(
                f"| {name} prior-fail probe | | | | | "
                f"still fail {still} |\n"
            )
            if not still:
                chosen = dict(name=name, wn=wn, wp=wp, fl=fl)
                break
            # If fewer fails, keep as candidate but continue for cleaner
            if chosen is None and len(still) <= 1:
                chosen = dict(name=name, wn=wn, wp=wp, fl=fl,
                              prior_left=still)

    if chosen is None or chosen.get("prior_left"):
        # take best tried that cleared 3 seeds with fewest prior-left
        if chosen is None:
            lines.append(
                "\n**No size clears 3 seeds + prior-fail probe.** Stop.\n"
            )
            open(os.path.join(OUT, "summary_vhf_keeper_fix2.txt"), "w").write(
                "".join(lines))
            print("VHF_KEEPER_FIX2_FAIL", flush=True)
            return 1

    lines.append(f"\n**Chosen for MC100:** `{chosen['name']}` {chosen}\n\n")
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])

    # Corners
    lines.append("## Corners\n\n")
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | I_LO mA | gate |\n"
        "|---|---:|---|---:|---:|---|\n"
    )
    worst_ilo = 0.0
    cfail = []
    for cname, mos, vdd, temp in K.CORNERS:
        for f in K.FREQS:
            print(f"corner {cname} {f/1e9:.2f}", flush=True)
            r = K.one((cname, mos, vdd, temp), f, split, tag=f"_{cname}")
            worst_ilo = max(worst_ilo, r["ilo"])
            ph = r["max_phase"]
            ok = r["ok"] and ph <= K.PHASE8_MAX + 0.05
            if not ok:
                cfail.append((cname, f))
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if r['ok'] else 'FAIL'} | "
                f"{ph:.3f} | {r['ilo']*1e3:.2f} | "
                f"{'PASS' if ok else 'FAIL'} |\n"
            )

    print("=== floor ===", flush=True)
    K.setup(chosen["wn"], chosen["wp"], chosen["fl"])
    L_sum, parts, cy = K.floor_db()
    fl_ok = L_sum == L_sum and L_sum <= K.VHF_FLOOR
    lines.append(f"\n## Floor Cy={cy*1e15:.1f} fF\n\n")
    lines.append("| Stage | L@f_out | L→LO |\n|---|---:|---:|\n")
    for name, Lm, Llo, _ in parts:
        lines.append(f"| {name} | {Lm:.1f} | {Llo:.1f} |\n")
    lines.append(
        f"\nSummed **{L_sum:.1f}** vs ≤ {K.VHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL'}** [SCH]\n"
    )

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
        f"\n## MC N={K.MC_N} ss / 4.20 GHz\n\n"
        f"- Divide OK **{K.MC_N - len(mc_fail)}/{K.MC_N}** "
        f"(fails {len(mc_fail)})\n"
        f"- max\\|φ\\| of OK **{max_ph:.3f}°**\n"
        f"- I_LO MC **{ilo_mc*1e3:.2f}** / corners **{worst_ilo*1e3:.2f}** "
        f"vs ≤ {K.D7_MA} → **{'PASS' if d7_ok else 'FAIL'}**\n"
        f"- Rule-of-3 ~95 % upper fail rate "
        f"{'≤ '+format(p95*100,'.1f')+' %' if mc_ok else 'n/a'} [HAND]\n"
        f"- Gate: **{'PASS' if mc_ok and ph_ok and d7_ok and not cfail and fl_ok else 'FAIL'}**\n"
    )
    if mc_fail:
        lines.append(
            "- Fail: " + ", ".join(f"{i}:{s}" for i, s in mc_fail[:20]) + "\n"
        )
    overall = mc_ok and ph_ok and d7_ok and not cfail and fl_ok
    lines.append(
        f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}** — "
        f"`{chosen['name']}`.\n"
    )
    open(os.path.join(OUT, "vhf_keeper_fix_knobs.txt"), "w").write(
        repr(chosen) + "\n")
    open(os.path.join(OUT, "summary_vhf_keeper_fix2.txt"), "w").write(
        "".join(lines))
    print("WROTE summary_vhf_keeper_fix2.txt", flush=True)
    print("VHF_KEEPER_FIX2_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
