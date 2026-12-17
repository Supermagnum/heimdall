#!/usr/bin/env python3
"""Analyze existing out/tr1.raw for P3.8 gated-DAC short record."""
from __future__ import annotations

import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16384
LABEL = sys.argv[2] if len(sys.argv) > 2 else "gated"


def main() -> int:
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    tr = B.raw("tr1")
    print("raw names:", list(tr.names), flush=True)
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    sndr = float(m["sndr_db"])
    duty = float(m["duty"])
    line = (
        f"{LABEL} N={N} SNDR={sndr:.1f} duty={duty:.3f} "
        f"tog={tog} k_bw={m['k_bw']} nfft={m['nfft']} f={ft:.0f} "
        f"valid={valid} [SCH]"
    )
    print(line, flush=True)
    out = os.path.join(HERE, "out", f"summary_p38_{LABEL}.txt")
    open(out, "w").write(line + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
