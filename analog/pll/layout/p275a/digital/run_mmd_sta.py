#!/usr/bin/env python3
"""Static timing of the MMD program/swallow counter and the bandcal upper
counter at 550 MHz, ihp-sg13g2 ss (slow_1p08V_125C = LibreLane nom_slow).

Yosys maps to sg13g2_stdcell, OpenSTA reports setup and hold. Pre-place:
ideal clock, small wire RC. Not a routed sign-off.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OUT = os.path.join(REPO, "analog", "pll", "layout", "p275a", "out")
LIB = ("/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/"
       "sg13g2_stdcell_slow_1p08V_125C.lib")
# 1/550e6. Printed exactly so the report is reproducible.
PERIOD = 1.0 / 550e6 * 1e9  # ns

# Extra wire cap on every net (pF). OpenSTA 3.1 in this image has no set_wire_rc.
NET_CAP = 0.003


def run(cmd, cwd, log_path):
    print("+", " ".join(cmd), flush=True)
    with open(log_path, "w") as fh:
        r = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    print(f"  exit {r.returncode} log {log_path}", flush=True)
    return r.returncode


def synth(top, sv, nl):
    ys = os.path.join(OUT, f"sta_{top}.ys")
    open(ys, "w").write(f"""
read_liberty -lib {LIB}
read_verilog -sv {sv}
hierarchy -check -top {top}
proc; opt; fsm; opt; memory; opt
techmap; opt
dfflibmap -liberty {LIB}
opt
abc -liberty {LIB} -D 700
opt_clean -purge
write_verilog -noattr -noexpr -nohex {nl}
stat
""")
    return run(["yosys", "-q", "-l", os.path.join(OUT, f"sta_{top}_yosys.log"), ys],
               HERE, os.path.join(OUT, f"sta_{top}_yosys_console.log"))


def sdc_for(top, clk):
    """Per-design constraints. mc must be valid 0.9 ns after f2 (pll-topology §9)."""
    path = os.path.join(OUT, f"sta_{top}.sdc")
    per = f"{PERIOD:.6f}"
    if top == "mmd_cnt":
        body = f"""
create_clock -name {clk} -period {per} [get_ports {clk}]
set_clock_uncertainty -setup 0.050 [get_clocks {clk}]
set_clock_uncertainty -hold 0.020 [get_clocks {clk}]
set_clock_transition 0.050 [get_clocks {clk}]
set_input_delay -clock {clk} -max 0.300 [get_ports {{run n[*]}}]
set_input_delay -clock {clk} -min 0.000 [get_ports {{run n[*]}}]
set_output_delay -clock {clk} -max 0.200 [get_ports div_out]
set_output_delay -clock {clk} -min 0.000 [get_ports div_out]
# mc launched on f2, used by the 2/3 cell within ~0.9 ns (pll-topology §9).
set_output_delay -clock {clk} -max [expr {per} - 0.900] [get_ports mc]
set_output_delay -clock {clk} -min 0.000 [get_ports mc]
set_output_delay -clock {clk} -max 0.000 [get_ports {{pc[*] sc[*]}}]
set_output_delay -clock {clk} -min 0.000 [get_ports {{pc[*] sc[*]}}]
set_false_path -from [get_ports rst_n]
set_driving_cell -lib_cell sg13g2_inv_2 -pin Y [get_ports {{run n[*]}}]
set_load 0.005 [get_ports {{div_out mc pc[*] sc[*]}}]
"""
    else:
        body = f"""
create_clock -name {clk} -period {per} [get_ports {clk}]
set_clock_uncertainty -setup 0.050 [get_clocks {clk}]
set_clock_uncertainty -hold 0.020 [get_clocks {clk}]
set_clock_transition 0.050 [get_clocks {clk}]
set_input_delay -clock {clk} -max 0.300 [get_ports clr]
set_input_delay -clock {clk} -min 0.000 [get_ports clr]
set_output_delay -clock {clk} -max 0.200 [get_ports {{q[*]}}]
set_output_delay -clock {clk} -min 0.000 [get_ports {{q[*]}}]
set_false_path -from [get_ports rst_n]
set_driving_cell -lib_cell sg13g2_inv_2 -pin Y [get_ports clr]
set_load 0.010 [get_ports {{q[*]}}]
"""
    open(path, "w").write(body)
    return path


def sta(top, nl, sdc_path):
    tcl = os.path.join(OUT, f"sta_{top}.tcl")
    rpt = os.path.join(OUT, f"sta_{top}.rpt")
    open(tcl, "w").write(f"""
read_liberty {LIB}
read_verilog {nl}
link_design {top}
read_sdc {sdc_path}
foreach _n [get_nets *] {{
  set_load {NET_CAP} $_n
}}
puts "WNS_MAX [worst_slack -max]"
puts "WNS_MIN [worst_slack -min]"
puts "TNS_MAX [total_negative_slack -max]"
puts "TNS_MIN [total_negative_slack -min]"
report_checks -path_delay max -digits 4 -group_count 10 -fields {{slew capacitance}} > {rpt}
report_checks -path_delay min -digits 4 -group_count 10 -fields {{slew capacitance}} >> {rpt}
""")
    rc = run(["sta", "-no_init", "-exit", tcl], HERE,
             os.path.join(OUT, f"sta_{top}_sta.log"))
    return rc, rpt


def parse_wns(text):
    """Lines printed as WNS_MAX / WNS_MIN. report_worst_slack returns the number."""
    mx = re.findall(r"WNS_MAX\s+(-?\d+\.?\d*(?:e[+-]?\d+)?)", text)
    mn = re.findall(r"WNS_MIN\s+(-?\d+\.?\d*(?:e[+-]?\d+)?)", text)
    setup = float(mx[-1]) if mx else None
    hold = float(mn[-1]) if mn else None
    return setup, hold


def one(top, sv, clk, ins, outs):
    os.makedirs(OUT, exist_ok=True)
    nl = os.path.join(OUT, f"sta_{top}_gl.v")
    rc_y = synth(top, sv, nl)
    sdc_path = sdc_for(top, clk)
    rc_s, rpt = sta(top, nl, sdc_path)
    text = open(rpt).read() if os.path.exists(rpt) else ""
    log = open(os.path.join(OUT, f"sta_{top}_sta.log"), errors="ignore").read()
    setup, hold = parse_wns(log + "\n" + text)
    return {
        "top": top, "yosys": rc_y, "sta": rc_s,
        "setup": setup, "hold": hold, "rpt": rpt, "log_tail": (log + text)[-2500:],
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    results = []
    results.append(one(
        "mmd_cnt",
        os.path.join(HERE, "mmd_cnt.sv"),
        "f2",
        ["run", "n"],
        ["div_out"],
    ))
    results.append(one(
        "bandcal_hi",
        os.path.join(HERE, "bandcal_hi.sv"),
        "div4",
        ["clr"],
        ["q"],
    ))
    lines = []
    lines.append("# MMD / bandcal-hi static timing at 550 MHz, ss 1.08 V 125 C [TOOL]\n")
    lines.append(f"Period = 1/550e6 = {PERIOD:.6f} ns.\n")
    lines.append("Liberty: sg13g2_stdcell_slow_1p08V_125C.lib "
                 "(LibreLane corner name nom_slow_1p08V_125C).\n")
    lines.append("Flow: yosys dfflibmap + abc -D 700 (timing-driven map), OpenSTA. Ideal clock, "
                 f"{NET_CAP * 1e3:.1f} fF added on every net, "
                 "setup uncertainty 50 ps, hold uncertainty 20 ps.\n")
    lines.append("mmd_cnt exports mc/pc/sc so the swallow state is not swept. "
                 "mc output delay leaves 0.900 ns after the edge "
                 "(pll-topology §9). pc/sc output delay is 0 (kept for the "
                 "reg-to-reg paths).\n")
    lines.append("Input delay 0.30 ns max / 0 min. Output delay 0.20 ns max / 0 min. "
                 "rst_n is a false path. Load 5 fF. Driver sg13g2_inv_2.\n\n")
    fail = False
    for r in results:
        su, ho = r["setup"], r["hold"]
        su_ok = su is not None and su >= 0
        ho_ok = ho is not None and ho >= 0
        if not (su_ok and ho_ok and r["yosys"] == 0 and r["sta"] == 0):
            fail = True
        lines.append(f"## {r['top']}\n")
        lines.append(f"- yosys exit {r['yosys']}, sta exit {r['sta']}\n")
        lines.append(f"- setup WNS {su} ns → **{'PASS' if su_ok else 'FAIL'}**\n")
        lines.append(f"- hold WNS {ho} ns → **{'PASS' if ho_ok else 'FAIL'}**\n")
        lines.append(f"- report `{r['rpt']}`\n\n")
    lines.append(f"Overall: **{'PASS' if not fail else 'FAIL'}**\n")
    path = os.path.join(OUT, "summary_p275a_mmd_sta.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    # Keep a copy of the parser input if slack was missing, for debug.
    if any(r["setup"] is None or r["hold"] is None for r in results):
        dbg = os.path.join(OUT, "sta_parse_debug.txt")
        open(dbg, "w").write("\n\n".join(r["log_tail"] for r in results))
        print("slack parse missed; see", dbg, flush=True)
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
