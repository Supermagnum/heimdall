#!/usr/bin/env python3
"""P3.0d — OpenROAD VCD power for phase1l + pll_dig_slow (RX / locked).

Expects VCDs already produced by the cocotb power tests (FST converted
with fst2vcd). Runs inside hpretl/iic-osic-tools:2026.10.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TCL = os.path.join(REPO, "tools", "run_p30d_vcd_power.tcl")

PDK_LIB = {
    "typ": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib",
    "worst": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_slow_1p08V_125C.lib",
}
SRAM_LIB = {
    "typ": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_sram/lib/RM_IHPSG13_1P_64x16_c2_typ_1p20V_25C.lib",
    "worst": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_sram/lib/RM_IHPSG13_1P_64x16_c2_slow_1p08V_125C.lib",
}
VDD = {"typ": 1.20, "worst": 1.08}

DESIGNS = {
    "pll_dig_slow": {
        "run": os.path.join(
            REPO, "analog/pll/layout/p275a/digital/runs/p275a_pll_dig_slow_sta"
        ),
        "top": "pll_dig_slow",
        "out_dir": os.path.join(REPO, "analog/pll/layout/p275a/out"),
        "vcd": os.path.join(
            REPO, "rtl/afe/cocotb/sim_build/pll_dig_power/pll_dig_slow.vcd"
        ),
        "sram": False,
        "scope": "pll_dig_slow",
        # VCD $timescale 10ps → integers are 10 ps ticks.
        # settle 128 ref cycles + boot ≈ 4 µs; window through end (~60.5 µs)
        "begin": "400000",
        "end": "6000000",
    },
    "phase1l": {
        "run": os.path.join(REPO, "rtl/digital/runs/phase1l"),
        "top": "digital_backend",
        "out_dir": os.path.join(REPO, "rtl/digital/out"),
        "vcd": os.path.join(
            REPO, "rtl/cocotb/sim_build/gate/digital_backend.vcd"
        ),
        "sram": True,
        "scope": "digital_backend",
        # SPI + SETTLE=256; keep ~20 µs .. end of ~126.7 µs dump
        "begin": "2000000",
        "end": "12600000",
    },
}


def find_final(run_dir: str, top: str) -> dict:
    final = os.path.join(run_dir, "final")
    odb = os.path.join(final, "odb", f"{top}.odb")
    if not os.path.isfile(odb):
        raise FileNotFoundError(odb)
    spef = os.path.join(final, "spef", "nom", f"{top}.nom.spef")
    if not os.path.isfile(spef):
        spef = ""
    sdc = os.path.join(final, "sdc", f"{top}.sdc")
    if not os.path.isfile(sdc):
        sdc = ""
    return {"odb": odb, "spef": spef, "sdc": sdc}


def parse_power_txt(path: str) -> dict:
    text = open(path).read()
    m = re.search(
        r"Total\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)",
        text,
    )
    if not m:
        raise RuntimeError(f"could not parse power in {path}")
    return {
        "internal_w": float(m.group(1)),
        "switching_w": float(m.group(2)),
        "leakage_w": float(m.group(3)),
        "total_w": float(m.group(4)),
    }


def run_one(name: str, corner: str) -> dict:
    cfg = DESIGNS[name]
    if not os.path.isfile(cfg["vcd"]):
        raise FileNotFoundError(cfg["vcd"])
    paths = find_final(cfg["run"], cfg["top"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    out_txt = os.path.join(cfg["out_dir"], f"power_vcd_{name}_{corner}_rx.txt")
    env = os.environ.copy()
    env.update(
        {
            "ODB": paths["odb"],
            "SPEF": paths["spef"],
            "SDC": paths["sdc"],
            "LIB": PDK_LIB[corner],
            "LIB_SRAM": SRAM_LIB[corner] if cfg["sram"] else "",
            "VCD": cfg["vcd"],
            "VCD_SCOPE": cfg["scope"],
            "BEGIN_NS": cfg["begin"],
            "END_NS": cfg["end"],
            "OUT_TXT": out_txt,
            "CORNER": corner,
            "DESIGN": name,
            "IO_DELAY_CONSTRAINT": "20",
            "MAX_FANOUT_CONSTRAINT": "10",
            "OUTPUT_CAP_LOAD": "33.5",
            "CLOCK_UNCERTAINTY_CONSTRAINT": "0.25",
            "CLOCK_TRANSITION_CONSTRAINT": "0.15",
            "TIME_DERATING_CONSTRAINT": "5",
            "SYNTH_DRIVING_CELL": "sg13g2_buf_8/A",
            "CLOCK_PERIOD": "27.778",
        }
    )
    cmd = ["openroad", "-no_init", "-exit", TCL]
    print("+", " ".join(cmd), f"# {name} {corner}", flush=True)
    log = out_txt.replace(".txt", "_console.log")
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        raise RuntimeError(f"openroad failed ({r.returncode}); see {log}")
    pw = parse_power_txt(out_txt)
    vdd = VDD[corner]
    pw["i_ma"] = pw["total_w"] / vdd * 1e3
    pw["vdd"] = vdd
    pw["corner"] = corner
    pw["design"] = name
    pw["out"] = out_txt
    return pw


def main(argv: list[str]) -> int:
    names = argv[1:] or ["pll_dig_slow", "phase1l"]
    corners = ["typ"]  # P3.0d tally uses typ; worst optional later
    if "--worst" in names:
        names = [n for n in names if n != "--worst"]
        corners = ["typ", "worst"]
        if not names:
            names = ["pll_dig_slow", "phase1l"]
    results = []
    for name in names:
        for corner in corners:
            try:
                results.append(run_one(name, corner))
            except Exception as e:
                print(f"FAIL {name} {corner}: {e}", flush=True)
                return 1
    for r in results:
        print(
            f"{r['design']:14s} {r['corner']:5s}  "
            f"P={r['total_w']*1e3:.3f} mW  I={r['i_ma']:.3f} mA  "
            f"@ {r['vdd']:.2f} V  ({r['out']})",
            flush=True,
        )
    summary = os.path.join(
        REPO, "analog/lo/sch/out/summary_p30d_vcd_power.txt"
    )
    os.makedirs(os.path.dirname(summary), exist_ok=True)
    with open(summary, "w") as fh:
        fh.write("# P3.0d RX-mode VCD power [TOOL]\n")
        fh.write("# OpenROAD read_vcd + report_power; typ @ 1.20 V\n\n")
        for r in results:
            fh.write(
                f"{r['design']:14s} {r['corner']:5s}  "
                f"{r['i_ma']:.3f} mA  "
                f"(int={r['internal_w']*1e3:.3f} sw={r['switching_w']*1e3:.3f} "
                f"leak={r['leakage_w']*1e3:.3f} mW)  {r['out']}\n"
            )
    print(f"wrote {summary}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
