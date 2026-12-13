#!/usr/bin/env python3
"""DRC + KLayout LVS + netgen + fingers for pll_cp."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_DRC = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py"
PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
NETGEN_SETUP = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
DENSITY = {"AFil.g", "AFil.g2", "GFil.g", "M1.j", "M2.j", "M3.j", "M4.j", "M5.j",
           "M1Fil.h", "M2Fil.h", "M3Fil.h", "M4Fil.h", "M5Fil.h",
           "TM1.c", "TM2.c", "TM1.d", "TM2.d"}
CELL = "pll_cp"
EXPECT_NG = [4, 4, 4, 5, 5, 5, 8, 40, 40, 40, 80, 80, 4]  # sorted later

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402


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


def fingers(gds, cell):
    ly = pya.Layout()
    ly.read(gds)
    tc = ly.cell(cell)
    ngs = []

    def walk(c, depth=0):
        name = c.name.lower()
        if "nmos" in name or "pmos" in name or "sg13_" in name:
            # pcell param ng
            if c.is_pcell_variant():
                pd = c.pcell_parameters_by_name()
                if "ng" in pd:
                    ngs.append(int(pd["ng"]))
                    return
        for inst in c.each_inst():
            walk(inst.cell, depth + 1)

    walk(tc)
    return sorted(ngs)


def main():
    gds = os.path.join(OUT, f"{CELL}.gds")
    spice = os.path.join(OUT, f"{CELL}.spice")
    lines = [f"# DRC/LVS/fingers {CELL} [TOOL]\n\n"]
    expect = sorted([4, 4, 4, 4, 5, 5, 5, 8, 40, 40, 40, 80, 80])

    drc_dir = os.path.join(OUT, f"drc_{CELL}")
    os.makedirs(drc_dir, exist_ok=True)
    run(["python3", PDK_DRC, f"--path={gds}", f"--topcell={CELL}",
         "--minimum_drc", f"--run_dir={drc_dir}", "--mp=2"],
        os.path.join(OUT, f"drc_{CELL}.log"))
    rules = parse_violated(os.path.join(OUT, f"drc_{CELL}.log"))
    non_d = sorted(rules - DENSITY)
    drc_ok = len(non_d) == 0
    lines.append(f"- DRC non-density: {non_d or 'none'} → "
                 f"**{'PASS' if drc_ok else 'FAIL'}** [TOOL]\n")

    lvs_dir = os.path.join(OUT, f"lvs_{CELL}")
    os.makedirs(lvs_dir, exist_ok=True)
    run(["python3", PDK_LVS, f"--layout={gds}", f"--netlist={spice}",
         f"--topcell={CELL}", f"--run_dir={lvs_dir}",
         "--disable_tap_extraction", "--ignore_top_ports_mismatch",
         "--combine_devices", "--top_lvl_pins"],
        os.path.join(OUT, f"lvs_klayout_{CELL}.log"))
    # Arbiter is the lvsdb [decisions 2026-12-13].
    try:
        _VR = os.path.abspath(os.path.join(
            HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
        if _VR not in sys.path:
            sys.path.insert(0, _VR)
        from lvs_sub_alias import find_lvsdb, klayout_pass_from_lvsdb
        db = find_lvsdb(lvs_dir)
        if db:
            kl_ok, kl_det = klayout_pass_from_lvsdb(db)
        else:
            kl = open(os.path.join(OUT, f"lvs_klayout_{CELL}.log"),
                      errors="ignore").read()
            kl_ok = "Congratulations! Netlists match" in kl
            kl_det = "log fallback"
    except Exception as e:
        kl = open(os.path.join(OUT, f"lvs_klayout_{CELL}.log"),
                  errors="ignore").read()
        kl_ok = "Congratulations! Netlists match" in kl
        kl_det = f"helper error: {e}"
    lines.append(
        f"- KLayout LVS → **{'PASS' if kl_ok else 'FAIL'}** ({kl_det}) [TOOL]\n")

    ext = os.path.join(lvs_dir, f"{CELL}_extracted.cir")
    if not os.path.exists(ext):
        for root, _, files in os.walk(lvs_dir):
            for f in files:
                if f.endswith("_extracted.cir"):
                    ext = os.path.join(root, f)
    ng_ok = False
    if ext and os.path.exists(ext):
        tcl = os.path.join(OUT, f"netgen_{CELL}.tcl")
        open(tcl, "w").write(
            f"puts \"NETGEN {CELL}\"\n"
            f"readnet spice {spice}\n"
            f"readnet spice {ext}\n"
            f"lvs {{{CELL} spice}} {{{CELL} spice}} "
            f"{NETGEN_SETUP} {os.path.join(OUT, f'netgen_{CELL}.log')} "
            f"-json {{ {os.path.join(OUT, f'netgen_{CELL}.json')} }}\n"
        )
        run(["netgen", "-batch", "source", tcl],
            os.path.join(OUT, f"netgen_run_{CELL}.log"))
        nglog = open(os.path.join(OUT, f"netgen_{CELL}.log"),
                     errors="ignore").read() if os.path.exists(
            os.path.join(OUT, f"netgen_{CELL}.log")) else ""
        ng_ok = ("Circuits match uniquely" in nglog
                 or "Netlists match uniquely" in nglog)
        lines.append(
            f"- netgen unique → **{'PASS' if ng_ok else 'FAIL'}** [TOOL]\n")
    else:
        lines.append("- netgen → **FAIL** (no extract) [TOOL]\n")

    got = fingers(gds, CELL)
    fing_ok = Counter(got) == Counter(expect)
    lines.append(
        f"- fingers expect {expect} got {got} → "
        f"**{'PASS' if fing_ok else 'FAIL'}** [TOOL]\n")

    area = None
    summ = os.path.join(OUT, f"summary_build_{CELL}.txt")
    if os.path.exists(summ):
        m = re.search(r"area ([0-9.]+) mm2", open(summ).read())
        if m:
            area = float(m.group(1))
    lines.append(f"\n- Area **{area} mm²** [GDS]\n")
    gate = drc_ok and kl_ok and ng_ok and fing_ok
    lines.append(f"\n## Gate\n\n**{'PASS' if gate else 'FAIL'}**\n")
    open(os.path.join(OUT, f"summary_drc_lvs_{CELL}.txt"), "w").write(
        "".join(lines))
    print("".join(lines), flush=True)
    return 0 if gate else 1


if __name__ == "__main__":
    sys.exit(main())
