#!/usr/bin/env python3
"""P3.8c — align DFF ideal leaf vs model delay 0/1; print first cycles."""
from __future__ import annotations

import numpy as np

import run_p38b_ctsd_remap as R
import run_p38c_cycle_diff as D

N = 300
f = R.inband_tone(N)
m0 = D.model_trace(N, f, delay=0)
m1 = D.model_trace(N, f, delay=1)
c = D.run_flat(N, f, D.RFB2, D.RFB3, "dff_align", clocked=True)
print("ckt", D.bits_str(c["bit_mid"]))
print("m0 ", D.bits_str(m0["bit"]))
print("m1 ", D.bits_str(m1["bit"]))
for name, m in (("dly0", m0), ("dly1", m1)):
    d0 = D.first_bit_diverge(m["bit"], c["bit_mid"], start=0)
    d4 = D.first_bit_diverge(m["bit"], c["bit_mid"], start=4)
    s = D.first_state_diverge(
        m["x"], c["v1"], c["v2"], c["v3"], D.VFS, thr=0.2, start=2
    )
    sf = D.first_state_diverge(
        m["x"], -c["v1"], -c["v2"], -c["v3"], D.VFS, thr=0.2, start=2
    )
    agree = float(np.mean(m["bit"][10:] == c["bit_mid"][10:]))
    print(
        name,
        "bit_div@0", d0, "@4", d4,
        "state", s, "flip", sf, "agree@10", f"{agree:.3f}",
    )
print("--- first 16 ---")
print(f"{'k':>3} {'mb0':>4} {'mb1':>4} {'cb':>4} "
      f"{'mx3_0':>8} {'cv3':>8} {'mx1_0':>8} {'cv1':>8}")
for k in range(16):
    print(
        f"{k:3d} {m0['bit'][k]:4.0f} {m1['bit'][k]:4.0f} {c['bit_mid'][k]:4.0f} "
        f"{m0['x'][k, 2]:8.4f} {c['v3'][k] / D.VFS:8.4f} "
        f"{m0['x'][k, 0]:8.4f} {c['v1'][k] / D.VFS:8.4f}"
    )
