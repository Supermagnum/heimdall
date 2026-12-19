#!/usr/bin/env python3
"""P3.9c ss/85 AA check. Writes summary_p39c_aa_ss.txt.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p39c_aa_ss.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p39_bb as B

OUT = os.path.join(HERE, "out", "summary_p39c_aa_ss.txt")
lines = []


def say(s=""):
    print(s, flush=True)
    lines.append(s)


say("# P3.9c AA at ss/85")
say("")
say("Netlist rx_tia_aaf.inc. Same AA definition as run_p39_bb.")
say("")
say("| PGA | Zt 50k | tot 8 | tot 9 | tot 32 | tot 36 | droop |")
say("|---|---:|---:|---:|---:|---:|---:|")
ok = True
for g0, g1, name, _tgt in B.PGA:
    z = B.zt_ac(g0, g1, "mos_ss", 85.0, 1.08)
    t8 = B.aa_db(z, 8e6) + 12.0
    t9 = B.aa_db(z, 9e6) + 12.0
    t32 = B.aa_db(z, 32e6) + 47.9
    t36 = B.aa_db(z, 36e6) + 47.9
    if t8 < 40 or t9 < 40 or t32 < 70 or t36 < 70:
        ok = False
    say(
        "| %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.2f |"
        % (name, z[5e4], t8, t9, t32, t36, B.aa_db(z, 5e5))
    )
say("")
say("AA gate at every PGA, ss/85: %s" % ("PASS" if ok else "MISS"))
open(OUT, "w").write("\n".join(lines) + "\n")
