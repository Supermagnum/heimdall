#!/usr/bin/env python3
"""Force NRZ as P3.8b chosen pulse (owner default) and write env."""
from __future__ import annotations

import os

import run_p38b_ctsd_remap as R

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    # NRZ + mild ELD into INT3 (delay=1 DFF)
    a, c, k = (0.04, 0.15, 0.40), (0.15, 0.40), 0.15
    r = R.simulate_ct(a, c, pulse="nrz", delay=1, k_eld=k, n=32768)
    # Also record zero-ELD NRZ (already strong in CT model)
    r0 = R.simulate_ct(a, c, pulse="nrz", delay=1, k_eld=0.0, n=32768)
    print(
        f"nrz k_eld=0 SNDR={r0['sndr_db']:.1f} valid={r0['valid']} "
        f"k_bw={r0['k_bw']} tog={r0['toggles']}"
    )
    print(
        f"nrz k_eld={k} SNDR={r['sndr_db']:.1f} valid={r['valid']} "
        f"k_bw={r['k_bw']} tog={r['toggles']}"
    )
    use = r if r["sndr_db"] >= r0["sndr_db"] else r0
    k_use = k if use is r else 0.0
    open(os.path.join(HERE, "out", "p38b_remap_chosen.txt"), "w").write(
        f"pulse=nrz\n"
        f"a1={a[0]}\na2={a[1]}\na3={a[2]}\n"
        f"c2={c[0]}\nc3={c[1]}\n"
        f"k_eld={k_use}\n"
        f"delay=1\n"
        f"sndr_model={use['sndr_db']:.1f}\n"
    )
    env = R.emit_build_env(dict(
        a=a, c=c, k_eld=k_use, pulse="nrz", delay=1, sndr_db=use["sndr_db"],
    ))
    open(os.path.join(HERE, "out", "p38b_remap_env.txt"), "w").write(env)
    print(env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
