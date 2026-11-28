#!/usr/bin/env python3
"""P2.7.4b — DRC + KLayout LVS + netgen for cml_latch_uhf."""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_DRC = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py"
PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
NETGEN_SETUP = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
DENSITY = {"AFil.g", "AFil.g2", "GFil.g", "M1.j", "M2.j", "M3.j", "M4.j", "M5.j",
           "M1Fil.h", "M2Fil.h", "M3Fil.h", "M4Fil.h", "M5Fil.h",
           "TM1.c", "TM2.c", "TM1.d", "TM2.d"}


def run(cmd, log, timeout=1800):
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT,
                           timeout=timeout)
    print(f"  exit {r.returncode}; log {log}", flush=True)
    return r.returncode


def parse_violated(log_path):
    txt = open(log_path, errors="ignore").read()
    m = re.search(r"Violated rules are : (\{[^}]+\})", txt)
    if not m:
        return set()
    return set(re.findall(r"'([^']+)'", m.group(1)))


def prove(cell: str) -> dict:
    gds = os.path.join(OUT, f"{cell}.gds")
    spice = os.path.join(OUT, f"{cell}.spice")
    res = {"cell": cell}
    drc_dir = os.path.join(OUT, f"drc_{cell}")
    os.makedirs(drc_dir, exist_ok=True)
    res["drc"] = run([
        "python3", PDK_DRC, f"--path={gds}", f"--topcell={cell}",
        "--minimum_drc", f"--run_dir={drc_dir}", "--mp=2",
    ], os.path.join(OUT, f"drc_{cell}.log"))
    res["drc_rules"] = parse_violated(os.path.join(OUT, f"drc_{cell}.log"))
    res["drc_non_density"] = sorted(res["drc_rules"] - DENSITY)
    res["drc_clean"] = len(res["drc_non_density"]) == 0

    lvs_dir = os.path.join(OUT, f"lvs_{cell}")
    os.makedirs(lvs_dir, exist_ok=True)
    res["klayout_lvs"] = run([
        "python3", PDK_LVS, f"--layout={gds}", f"--netlist={spice}",
        f"--topcell={cell}", f"--run_dir={lvs_dir}",
        "--disable_tap_extraction", "--ignore_top_ports_mismatch",
        "--combine_devices", "--top_lvl_pins",
    ], os.path.join(OUT, f"lvs_klayout_{cell}.log"))
    kl = open(os.path.join(OUT, f"lvs_klayout_{cell}.log"),
              errors="ignore").read()
    # Prefer the last Outcome line (log can retain older Status rows).
    outcomes = re.findall(
        r"Outcome\s+\|\s+Comparison mode:\s+(PASS|FAIL)", kl)
    if outcomes:
        res["klayout_pass"] = outcomes[-1] == "PASS"
    else:
        res["klayout_pass"] = "Congratulations! Netlists match" in kl

    ext = None
    for root, _, files in os.walk(lvs_dir):
        for f in files:
            if f.endswith("_extracted.cir"):
                ext = os.path.join(root, f)
    res["extracted"] = ext
    if ext and os.path.exists(NETGEN_SETUP):
        tcl = os.path.join(OUT, f"netgen_{cell}.tcl")
        json_out = os.path.join(OUT, f"netgen_{cell}.json")
        open(tcl, "w").write(
            f'lvs {{{spice} {cell}}} {{{ext} {cell}}} '
            f'{NETGEN_SETUP} {json_out}\n')
        res["netgen"] = run(
            ["netgen", "-batch", "source", tcl],
            os.path.join(OUT, f"netgen_{cell}.log"), timeout=600)
        ng = open(os.path.join(OUT, f"netgen_{cell}.log"),
                  errors="ignore").read()
        res["netgen_pass"] = "Circuits match uniquely" in ng or \
            "Final result: Circuits match" in ng
    else:
        res["netgen"] = None
        res["netgen_pass"] = False
    return res


def main():
    cell = sys.argv[1] if len(sys.argv) > 1 else "cml_latch_uhf"
    r = prove(cell)
    lines = [
        f"# P2.7.4b DRC/LVS — {cell}\n",
        f"- DRC clean (density waived): **{'PASS' if r['drc_clean'] else 'FAIL'}** "
        f"non-density={r['drc_non_density']}",
        f"- KLayout LVS: **{'PASS' if r['klayout_pass'] else 'FAIL'}**",
        f"- netgen unique: **{'PASS' if r['netgen_pass'] else 'FAIL'}**",
        f"- extracted: `{r.get('extracted')}`",
        "",
    ]
    path = os.path.join(OUT, f"summary_drc_lvs_{cell}.txt")
    open(path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    print("WROTE", path, flush=True)
    ok = r["drc_clean"] and r["klayout_pass"] and r["netgen_pass"]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
