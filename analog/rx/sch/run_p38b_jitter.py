#!/usr/bin/env python3
"""P3.8b — jitter sweep on chosen NRZ (non-saturated) [MODEL]."""
from __future__ import annotations

import os

import run_p38b_ctsd_remap as R

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38b_jitter.txt")


def main() -> int:
    a, c = (0.04, 0.15, 0.40), (0.15, 0.40)
    lines = ["# P3.8b jitter NRZ vs RZ (old a_i, delay=1) [MODEL]\n",
             "| pulse | jrms | SNDR | valid | tog | Tag |\n",
             "|---|---:|---:|---|---:|---|\n"]
    for pulse, k_eld in (("nrz", 0.0), ("rz", 0.0)):
        for jrms in (0.0, 0.001, 0.002, 0.005, 0.01):
            r = R.simulate_ct(
                a, c, pulse=pulse, delay=1, k_eld=k_eld, n=32768,
                jitter_rms=jrms,
            )
            lines.append(
                f"| {pulse} | {jrms:.3f} | {r['sndr_db']:.1f} | "
                f"{r['valid']} | {r['toggles']} | MODEL |\n"
            )
            print(lines[-1].rstrip(), flush=True)
    open(OUT, "w").writelines(lines)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
