#!/usr/bin/env python3
"""P3.0c — OpenROAD static power for phase1l and pll_dig_slow (RX mode).

Runs inside hpretl/iic-osic-tools:2026.10 (or host with openroad + PDK).
Writes summaries under the design out/ dirs and a combined
spec-facing summary at analog/lo/sch/out/summary_p30c_fixed_currents.txt
(caller may relocate).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDK_LIB = {
    "typ": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib",
    "worst": "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_slow_1p08V_125C.lib",
}
VDD = {"typ": 1.20, "worst": 1.08}
TCL = os.path.join(REPO, "tools", "run_rx_digital_power.tcl")

DESIGNS = {
    "pll_dig_slow": {
        "run": os.path.join(
            REPO, "analog/pll/layout/p275a/digital/runs/p275a_pll_dig_slow_sta"
        ),
        "top": "pll_dig_slow",
        "out_dir": os.path.join(REPO, "analog/pll/layout/p275a/out"),
        "spef_name": "pll_dig_slow.nom.spef",
    },
    "phase1l": {
        "run": os.path.join(REPO, "rtl/digital/runs/phase1l"),
        "top": "digital_backend",
        "out_dir": os.path.join(REPO, "rtl/digital/out"),
        "spef_name": "digital_backend.nom.spef",
        # LibreLane sometimes names SPEF after design
        "spef_alt": ["digital_backend.spef", "digital_backend.nom.spef"],
    },
}


def find_final(run_dir: str, top: str) -> dict:
    final = os.path.join(run_dir, "final")
    if not os.path.isdir(final):
        raise FileNotFoundError(f"missing LibreLane final/: {final}")
    odb = os.path.join(final, "odb", f"{top}.odb")
    if not os.path.isfile(odb):
        # some flows nest
        cands = []
        for root, _, files in os.walk(final):
            for f in files:
                if f.endswith(".odb") and top in f:
                    cands.append(os.path.join(root, f))
        if not cands:
            raise FileNotFoundError(f"no odb for {top} under {final}")
        odb = cands[0]
    spef = None
    spef_dir = os.path.join(final, "spef")
    if os.path.isdir(spef_dir):
        for root, _, files in os.walk(spef_dir):
            for f in files:
                if f.endswith(".spef") and ("nom" in f or top in f):
                    spef = os.path.join(root, f)
                    break
            if spef:
                break
    sdc = os.path.join(final, "sdc", f"{top}.sdc")
    if not os.path.isfile(sdc):
        sdc = ""
    return {"odb": odb, "spef": spef or "", "sdc": sdc}


def parse_power_txt(path: str) -> dict:
    text = open(path).read()
    # Prefer Total row in watts
    m = re.search(
        r"Total\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)",
        text,
    )
    if not m:
        # json sidecar
        jpath = path.replace(".txt", ".json")
        if os.path.isfile(jpath):
            data = json.load(open(jpath))
            # OpenROAD json shape varies; try common keys
            for key in ("total", "power", "Total"):
                if key in data:
                    return {"total_w": float(data[key]), "raw": data}
        raise RuntimeError(f"could not parse power in {path}")
    return {
        "internal_w": float(m.group(1)),
        "switching_w": float(m.group(2)),
        "leakage_w": float(m.group(3)),
        "total_w": float(m.group(4)),
    }


def run_one(name: str, corner: str, mode: str = "rx") -> dict:
    cfg = DESIGNS[name]
    paths = find_final(cfg["run"], cfg["top"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    out_txt = os.path.join(cfg["out_dir"], f"power_{name}_{corner}_{mode}.txt")
    env = os.environ.copy()
    env.update(
        {
            "ODB": paths["odb"],
            "SPEF": paths["spef"],
            "SDC": paths["sdc"],
            "LIB": PDK_LIB[corner],
            "OUT_TXT": out_txt,
            "CORNER": corner,
            "DESIGN": name,
            "MODE": mode,
            "IO_DELAY_CONSTRAINT": "20",
            "MAX_FANOUT_CONSTRAINT": "10",
            "OUTPUT_CAP_LOAD": "33.5",
            "CLOCK_UNCERTAINTY_CONSTRAINT": "0.25",
            "CLOCK_TRANSITION_CONSTRAINT": "0.15",
            "TIME_DERATING_CONSTRAINT": "5",
            "SYNTH_DRIVING_CELL": "sg13g2_buf_8/A",
            "CLOCK_PERIOD": "27.778",
            "CLOCK_PORT": "clk" if name == "phase1l" else "div_clk",
        }
    )
    cmd = ["openroad", "-no_init", "-exit", TCL]
    print("+", " ".join(cmd), f"# {name} {corner} {mode}", flush=True)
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
    pw["mode"] = mode
    pw["out"] = out_txt
    return pw


def main(argv: list[str]) -> int:
    names = argv[1:] or ["pll_dig_slow", "phase1l"]
    results = []
    for name in names:
        for corner in ("typ", "worst"):
            try:
                results.append(run_one(name, corner, "rx"))
            except FileNotFoundError as e:
                print(f"SKIP {name}: {e}", flush=True)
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
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
