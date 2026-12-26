#!/usr/bin/env python3
"""P4.8 KLayout LVS and netgen on the re-placed synth_top.

Uses the signed synth_top.spice reference. A mismatch is reported as FAIL.

    python3 run_p48_lvs.py
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
P274 = os.path.join(REPO, "analog", "lo", "layout", "p274b")
sys.path.insert(0, P274)
sys.path.insert(0, os.path.join(REPO, "analog", "vco", "layout", "p27_vr_lo"))

from lvs_sub_alias import alias_sub_and_gnd_dig_to_gnd  # noqa: E402

PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
MOSCAP = os.path.join(
    REPO, "analog", "vco", "layout", "p27_vr_lo", "lvs_moscap_metal_bulk.py")
NETGEN = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
GDS = os.path.join(OUT, "synth_top_p48_lvs.gds")
SPICE = os.path.join(P274, "out", "synth_top.spice")


def run(cmd, log, timeout=1800):
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT,
                            timeout=timeout).returncode
    print("  exit", rc, "log", log, flush=True)
    return rc


def main():
    lvs_dir = os.path.join(OUT, "lvs_synth_top_p48")
    os.makedirs(lvs_dir, exist_ok=True)
    log = os.path.join(OUT, "lvs_klayout_synth_top_p48.log")
    deck = MOSCAP if os.path.isfile(MOSCAP) else PDK_LVS
    run([
        "python3", deck,
        "--layout=" + GDS,
        "--netlist=" + SPICE,
        "--topcell=synth_top",
        "--run_dir=" + lvs_dir,
        "--disable_tap_extraction",
        "--ignore_top_ports_mismatch",
        "--combine_devices",
        "--top_lvl_pins",
    ], log)
    text = open(log, errors="ignore").read()
    kl_ok = ("Congratulations! Netlists match" in text and
             text.rfind("Congratulations! Netlists match") >
             text.rfind("ERROR : Netlists don't match"))
    mismatch = ""
    for line in text.splitlines():
        if "Netlists don't match" in line or "don't match" in line:
            mismatch = line.strip()
        if "Circuit 1 contains" in line or "Circuit 2 contains" in line:
            mismatch = (mismatch + " | " + line.strip()).strip(" |")
    ext = None
    for root, _, files in os.walk(lvs_dir):
        for name in files:
            if name.endswith("_extracted.cir"):
                ext = os.path.join(root, name)
                break
    ng_ok = False
    ng_log = os.path.join(OUT, "netgen_synth_top_p48.log")
    if ext:
        spice_ng = os.path.join(OUT, "synth_top_p48_netgen.spice")
        ext_ng = os.path.join(OUT, "synth_top_p48_extracted_netgen.cir")
        open(spice_ng, "w").write(alias_sub_and_gnd_dig_to_gnd(open(SPICE).read()))
        open(ext_ng, "w").write(alias_sub_and_gnd_dig_to_gnd(open(ext).read()))
        tcl = os.path.join(OUT, "netgen_synth_top_p48.tcl")
        js = os.path.join(OUT, "netgen_synth_top_p48.json")
        open(tcl, "w").write(
            "lvs {%s synth_top} {%s synth_top} %s %s\n" % (
                spice_ng, ext_ng, NETGEN, js))
        run(["netgen", "-batch", "source", tcl], ng_log, timeout=600)
        ng = open(ng_log, errors="ignore").read()
        ng_ok = "Circuits match uniquely" in ng
        for line in ng.splitlines():
            if "MISMATCH" in line or "pin matching" in line:
                mismatch = (mismatch + " | " + line.strip()).strip(" |")
    summary = os.path.join(OUT, "summary_p48_lvs.txt")
    lines = [
        "# P4.8 synth_top unique LVS on the re-placed blocks\n\n",
        "Leaf GDS unchanged. Parent routes join the schematic pins.\n",
        "Reference netlist is the signed synth_top.spice.\n\n",
        "- KLayout LVS: %s\n" % ("PASS" if kl_ok else "FAIL"),
        "- netgen unique: %s\n" % ("PASS" if ng_ok else "FAIL"),
        "- layout: synth_top_p48_lvs.gds\n",
        "- extracted: %s\n" % (ext or "none"),
        "- detail: %s\n" % (mismatch or "see logs"),
    ]
    open(summary, "w").write("".join(lines))
    print("klayout", kl_ok, "netgen", ng_ok)
    return 0 if kl_ok and ng_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
