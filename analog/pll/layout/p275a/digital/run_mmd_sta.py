#!/usr/bin/env python3
"""Static timing of the MMD program/swallow counter and the bandcal upper
counter, ihp-sg13g2 ss (slow_1p08V_125C = LibreLane nom_slow).

mmd_cnt: 550 MHz (f2 = fin/4). bandcal_hi: 275 MHz (div8 = f1/8) after the
÷8 TSPC ripple prefix.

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
# Extra wire cap on every net (pF). OpenSTA 3.1 in this image has no set_wire_rc.
NET_CAP = 0.003

DESIGNS = {
    "mmd_cnt": {
        "sv": "mmd_cnt.sv",
        "clk": "f2",
        "freq": 550e6,
        "abc_d": 700,
    },
    "bandcal_hi": {
        "sv": "bandcal_hi.sv",
        "clk": "div8",
        "freq": 275e6,
        "abc_d": 1400,
    },
}


def run(cmd, cwd, log_path):
    print("+", " ".join(cmd), flush=True)
    with open(log_path, "w") as fh:
        r = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    print(f"  exit {r.returncode} log {log_path}", flush=True)
    return r.returncode


def synth(top, sv, nl, abc_d):
    ys = os.path.join(OUT, f"sta_{top}.ys")
    open(ys, "w").write(f"""
read_liberty -lib {LIB}
read_verilog -sv {sv}
hierarchy -check -top {top}
proc; opt; fsm; opt; memory; opt
techmap; opt
dfflibmap -liberty {LIB}
opt
abc -liberty {LIB} -D {abc_d}
opt_clean -purge
write_verilog -noattr -noexpr -nohex {nl}
stat
""")
    return run(["yosys", "-q", "-l", os.path.join(OUT, f"sta_{top}_yosys.log"), ys],
               HERE, os.path.join(OUT, f"sta_{top}_yosys_console.log"))


def sdc_for(top, clk, period_ns):
    """Per-design constraints. mc must be valid 0.9 ns after f2 (pll-topology §9)."""
    path = os.path.join(OUT, f"sta_{top}.sdc")
    per = f"{period_ns:.6f}"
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


def one(top):
    cfg = DESIGNS[top]
    os.makedirs(OUT, exist_ok=True)
    period_ns = 1.0 / cfg["freq"] * 1e9
    nl = os.path.join(OUT, f"sta_{top}_gl.v")
    sv = os.path.join(HERE, cfg["sv"])
    rc_y = synth(top, sv, nl, cfg["abc_d"])
    sdc_path = sdc_for(top, cfg["clk"], period_ns)
    rc_s, rpt = sta(top, nl, sdc_path)
    text = open(rpt).read() if os.path.exists(rpt) else ""
    log = open(os.path.join(OUT, f"sta_{top}_sta.log"), errors="ignore").read()
    setup, hold = parse_wns(log + "\n" + text)
    return {
        "top": top, "yosys": rc_y, "sta": rc_s,
        "setup": setup, "hold": hold, "rpt": rpt,
        "freq": cfg["freq"], "period_ns": period_ns, "clk": cfg["clk"],
        "log_tail": (log + text)[-2500:],
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or list(DESIGNS)
    results = [one(t) for t in only if t in DESIGNS]
    lines = []
    lines.append(
        "# MMD / bandcal-hi static timing, ss 1.08 V 125 C [TOOL]\n")
    lines.append(
        "Liberty: sg13g2_stdcell_slow_1p08V_125C.lib "
        "(LibreLane corner name nom_slow_1p08V_125C).\n")
    lines.append(
        f"Flow: yosys dfflibmap + abc timing-driven map, OpenSTA. Ideal clock, "
        f"{NET_CAP * 1e3:.1f} fF added on every net, "
        "setup uncertainty 50 ps, hold uncertainty 20 ps.\n")
    lines.append(
        "mmd_cnt @ 550 MHz (f2). bandcal_hi @ 275 MHz (div8 = f1/8 after "
        "the 3-bit TSPC ripple). Input delay 0.30 ns max / 0 min. "
        "Output delay 0.20 ns max / 0 min. rst_n is a false path.\n\n")
    fail = False
    for r in results:
        su, ho = r["setup"], r["hold"]
        su_ok = su is not None and su >= 0
        ho_ok = ho is not None and ho >= 0
        if not (su_ok and ho_ok and r["yosys"] == 0 and r["sta"] == 0):
            fail = True
        lines.append(f"## {r['top']} ({r['clk']} @ {r['freq']/1e6:.0f} MHz, "
                     f"T={r['period_ns']:.6f} ns)\n")
        lines.append(f"- yosys exit {r['yosys']}, sta exit {r['sta']}\n")
        lines.append(f"- setup WNS {su} ns → **{'PASS' if su_ok else 'FAIL'}**\n")
        lines.append(f"- hold WNS {ho} ns → **{'PASS' if ho_ok else 'FAIL'}**\n")
        lines.append(f"- report `{r['rpt']}`\n\n")
    lines.append(f"Overall: **{'PASS' if not fail else 'FAIL'}**\n")
    path = os.path.join(OUT, "summary_p275a_mmd_sta.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    if any(r["setup"] is None or r["hold"] is None for r in results):
        dbg = os.path.join(OUT, "sta_parse_debug.txt")
        open(dbg, "w").write("\n\n".join(r["log_tail"] for r in results))
        print("slack parse missed; see", dbg, flush=True)
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
