#!/usr/bin/env python3
"""Quick probe: longer keeper L / no-keeper on known fail seeds [SCH]."""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import run_vhf_keeper_fix as K  # noqa: E402

PRIOR = [
    1529378280, 278687433, 1335484845,
    61609175, 862198697, 2036519845, 1864733255, 312974493,
]
_ORIG = C.replace_holds


def no_keeper(body: str) -> str:
    holds = re.findall(
        r"^rk(\S+)([0-5]) \((\S+) 0\) resistor r=1G\s*$", body, flags=re.M)
    by: dict = {}
    for tag, idx, node in holds:
        by.setdefault(tag, {})[idx] = node
    body = re.sub(r"^rk\S+ \(\S+ 0\) resistor r=1G\s*$", "", body, flags=re.M)
    extra = []
    for tag, nodes in by.items():
        for key in ("0", "1", "2"):
            if key in nodes:
                extra.append(
                    f"rk{tag}{key} ({nodes[key]} 0) resistor r=100Meg\n")
    return body + "".join(extra)


def probe(label, setup_fn, split):
    setup_fn()
    bad = []
    for seed in PRIOR:
        r = K.one(K.SS, K.F, split, tag="_p",
                  rng=np.random.default_rng(seed))
        ok = r["ok"]
        if not ok:
            bad.append(seed)
        print(f"  {label} {seed} {'OK' if ok else 'FAIL'}", flush=True)
    print(f"== {label} bad {len(bad)}/{len(PRIOR)} {bad}", flush=True)
    return bad


def main() -> int:
    split = K.SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = ["# Keeper probe on 8 fail seeds [SCH]\n\n"]
    for fl in (0.50, 0.75, 1.0, 1.5):
        bad = probe(f"L={fl}", lambda fl=fl: K.setup(0.15, 0.30, fl), split)
        lines.append(f"- L={fl}: bad {len(bad)}/{len(PRIOR)} {bad}\n")

    def setup_nk():
        K.setup(0.15, 0.30, 0.13)
        C.replace_holds = no_keeper

    bad = probe("no_keeper", setup_nk, split)
    lines.append(f"- no_keeper: bad {len(bad)}/{len(PRIOR)} {bad}\n")
    C.replace_holds = _ORIG

    bad = probe("W0.25_L0.75", lambda: K.setup(0.25, 0.50, 0.75), split)
    lines.append(f"- W0.25_L0.75: bad {len(bad)}/{len(PRIOR)} {bad}\n")

    path = os.path.join(OUT, "summary_vhf_keeper_probe.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("KEEPER_PROBE_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
