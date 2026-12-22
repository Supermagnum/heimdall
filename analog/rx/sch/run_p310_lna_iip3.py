#!/usr/bin/env python3
"""P3.10 — one VHF IIP3 point on the current LNA extract [PEX-RC].

The board match is set on the command line. vcas 1.00 V. The gate deck
is the signed two-tone transient: 152.5 MHz and 153.5 MHz, 40 us, last
10 us into the P3.1d extractor. A shorter deck was measured and does
not reproduce the kept tt/85 68/15/330/0.3 result, so it is not used
for the gate.

Run inside the container from analog/rx/sch:
  python3 -u run_p310_lna_iip3.py tt 85 68 15 330 0.3
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402

CORNER = {
    ("tt", -40): ("mos_tt", 1.20),
    ("tt", 27): ("mos_tt", 1.20),
    ("tt", 85): ("mos_tt", 1.20),
    ("ss", -40): ("mos_ss", 1.08),
    ("ss", 27): ("mos_ss", 1.08),
    ("ss", 85): ("mos_ss", 1.08),
    ("ff", -40): ("mos_ff", 1.32),
    ("ff", 27): ("mos_ff", 1.32),
    ("ff", 85): ("mos_ff", 1.32),
}


def iip3_named(path: str, f1: float, f2: float, amp: float) -> float | None:
    """Run the validated extractor on a private copy of the raw file."""
    priv = tempfile.mkdtemp(prefix="p310_iip3_")
    shutil.copy2(path, os.path.join(priv, "tr1.raw"))
    old = L.OUT
    try:
        L.OUT = priv
        return L.iip3_from_tran(f1, f2, amp)
    finally:
        L.OUT = old
        shutil.rmtree(priv, ignore_errors=True)


def match_tag(parts: list[str]) -> str:
    return "_".join(a.replace(".", "p") for a in parts)


def main() -> int:
    if len(sys.argv) != 7:
        print("usage: run_p310_lna_iip3.py corner temp L1_nH C1_pF L2_nH C2_pF")
        return 2
    corner = sys.argv[1]
    temp = int(sys.argv[2])
    mos, vdd = CORNER[(corner, temp)]
    L.MATCH["vhf"] = {
        "L1": float(sys.argv[3]) * 1e-9,
        "C1": float(sys.argv[4]) * 1e-12,
        "L2": float(sys.argv[5]) * 1e-9,
        "C2": float(sys.argv[6]) * 1e-12,
        "Q": L.LG_PARTS["vhf"]["Q"],
    }
    meta = L.BANDS["vhf"]
    f1, f2 = meta["f0"], meta["f0"] + 1e6
    temp_tag = f"m{abs(temp)}" if temp < 0 else str(temp)
    parts = match_tag(sys.argv[3:7])
    tag = f"p310_iip3_{corner}_{temp_tag}_{parts}"
    raw_path = os.path.join(L.OUT, tag + ".raw")
    log_path = os.path.join(L.OUT, tag + ".log")
    # Reuse a finished official raw. Skip incomplete killed runs.
    reuse = False
    if os.path.isfile(raw_path) and os.path.isfile(log_path):
        log = open(log_path).read()
        if "Elapsed time:" in log:
            reuse = True
    result = None
    used = None
    wall0 = time.time()
    if reuse:
        result = iip3_named(raw_path, f1, f2, 0.0316)
        used = 0.0316
        print(f"reuse {tag}", flush=True)
    else:
        for amp in (0.0316, 0.02, 0.01):
            deck = P.deck_iip3("vhf", vdd, 1.00, mos, float(temp), f1, f2, amp)
            deck = deck.replace("analysis tr1 tran", f"analysis {tag} tran")
            L.run_vacask(tag, deck)
            result = iip3_named(os.path.join(L.OUT, tag + ".raw"), f1, f2, amp)
            used = amp
            if result is not None:
                break
    wall = time.time() - wall0
    print(
        f"IIP3 {corner}/{temp} match {sys.argv[3]}/{sys.argv[4]}/"
        f"{sys.argv[5]}/{sys.argv[6]} amp {used} wall_s {wall:.1f} -> {result}",
        flush=True,
    )
    return 0 if result is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
