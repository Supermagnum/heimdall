#!/usr/bin/env python3
"""P3.0d — per-block Yosys+OpenSTA power for dig_slow / phase1l leaves.

Gate netlists are flat, so block shares come from standalone synth of the
RTL leaves with the same clocks as RX/locked mode, plus a HAND scale note
against the full-chip VCD total.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(REPO, "analog/pll/layout/p275a/out")
OUT_BE = os.path.join(REPO, "rtl/digital/out")
LIB = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib"
VDD = 1.20

# name -> (sv paths relative repo, top, clock port, period_ns, activity)
DIG_SLOW_BLOCKS = [
    ("mmd_cnt", ["analog/pll/layout/p275a/digital/mmd_cnt.sv"], "mmd_cnt", "f2", 1.818182, 0.25),
    ("sdm", ["rtl/afe/sdm.sv"], "sdm", "clk", 27.778, 0.20),
    ("lockdet", ["rtl/afe/lockdet.sv"], "lockdet", "clk_su", 27.778, 0.05),
    ("bandcal_sar", ["analog/pll/layout/p275a/digital/bandcal_sar.sv"], "bandcal_sar", "clk", 27.778, 0.02),
]

# Backend blocks (major). TX is listed to show idle saving if gated.
BE_BLOCKS = [
    ("decim_iq", ["rtl/digital/decim_iq.sv"], "decim_iq", "clk", 27.778, 0.20),
    ("tx_chain", ["rtl/digital/tx_chain.sv"], "tx_chain", "clk", 27.778, 0.20),
]


def run(cmd, cwd, log):
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    return r.returncode


def synth_and_power(tag, svs, top, clk, period, activity, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    nl = os.path.join(out_dir, f"blk_{tag}.nl.v")
    ys = os.path.join(out_dir, f"blk_{tag}.ys")
    sv_list = " ".join(os.path.join(REPO, s) for s in svs)
    open(ys, "w").write(
        f"""
read_liberty -lib {LIB}
read_verilog -sv {sv_list}
hierarchy -check -top {top}
proc; opt; fsm; opt; memory; opt
techmap; opt
dfflibmap -liberty {LIB}
opt
abc -liberty {LIB} -D {period*1000:.0f}
opt_clean -purge
write_verilog -noattr -noexpr -nohex {nl}
stat
"""
    )
    if run(["yosys", "-q", "-l", os.path.join(out_dir, f"blk_{tag}_yosys.log"), ys], REPO, os.path.join(out_dir, f"blk_{tag}_yosys_console.log")):
        return None
    # OpenSTA rejects 'signed' in ANSI ports from Yosys.
    nl_txt = open(nl).read().replace(" signed ", " ")
    open(nl, "w").write(nl_txt)
    tcl = os.path.join(out_dir, f"blk_{tag}_power.tcl")
    rpt = os.path.join(out_dir, f"blk_{tag}_power.txt")
    open(tcl, "w").write(
        f"""
read_liberty {LIB}
read_verilog {nl}
link_design {top}
create_clock -name {clk} -period {period} [get_ports {clk}]
set_power_activity -input -activity {activity} -duty 0.5
set_power_activity -global -activity {activity} -duty 0.5
report_power -digits 6 > {rpt}
exit
"""
    )
    if run(["sta", "-no_init", "-exit", tcl], REPO, os.path.join(out_dir, f"blk_{tag}_sta.log")):
        # OpenROAD as sta fallback
        if run(["openroad", "-no_init", "-exit", tcl], REPO, os.path.join(out_dir, f"blk_{tag}_or.log")):
            return None
    text = open(rpt).read()
    m = re.search(
        r"Total\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)",
        text,
    )
    if not m:
        return None
    p = float(m.group(4))
    return {"tag": tag, "p_w": p, "i_ma": p / VDD * 1e3, "rpt": rpt}


def main():
    rows = []
    print("## dig_slow leaves", flush=True)
    for spec in DIG_SLOW_BLOCKS:
        r = synth_and_power(*spec, OUT)
        if r:
            rows.append(("dig_slow", r))
            print(f"  {r['tag']:12s} {r['i_ma']:.3f} mA", flush=True)
        else:
            print(f"  FAIL {spec[0]}", flush=True)
    print("## backend leaves", flush=True)
    for spec in BE_BLOCKS:
        r = synth_and_power(*spec, OUT_BE)
        if r:
            rows.append(("phase1l", r))
            print(f"  {r['tag']:12s} {r['i_ma']:.3f} mA", flush=True)
        else:
            print(f"  FAIL {spec[0]}", flush=True)
    sum_path = os.path.join(OUT, "summary_p30d_block_power.txt")
    with open(sum_path, "w") as fh:
        fh.write("# P3.0d per-block OpenSTA power (standalone synth) [TOOL]\n")
        fh.write("# Pre-place; activity HAND; scale vs full-chip VCD total.\n\n")
        fh.write("| Group | Block | I (mA) | Tag |\n|---|---|---:|---|\n")
        for g, r in rows:
            fh.write(f"| {g} | {r['tag']} | **{r['i_ma']:.3f}** | [TOOL] |\n")
    print("wrote", sum_path, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
