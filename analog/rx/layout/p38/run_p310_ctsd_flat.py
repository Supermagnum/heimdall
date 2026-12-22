#!/usr/bin/env python3
"""P3.10 — flatten rx_ctsd in KLayout, then Magic RC extract [PEX-RC].

Magic flatten of this cell exited -11. The child extracts already keep
vdd. This run flattens the GDS in KLayout and extracts that copy, so the
Magic flatten step is not used. The committed layout is not changed.

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_ctsd_flat.py
"""
from __future__ import annotations

import os
import subprocess
import sys

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
CELL = "rx_ctsd"


def main() -> int:
    src = os.path.join(OUT, f"{CELL}.gds")
    pex = os.path.join(OUT, "pex_p310", "rx_ctsd_flat")
    os.makedirs(pex, exist_ok=True)
    flat = os.path.join(pex, f"{CELL}_klayout_flat.gds")
    ly = pya.Layout()
    ly.read(src)
    cell = ly.cell(CELL)
    if cell is None:
        print("missing cell", CELL, flush=True)
        return 1
    print(
        f"before flatten instances {cell.child_instances()} "
        f"shapes {sum(cell.shapes(i).size() for i in ly.layer_indexes())}",
        flush=True,
    )
    cell.flatten(-1, True)
    print(
        f"after flatten instances {cell.child_instances()} "
        f"bbox {cell.bbox()}",
        flush=True,
    )
    # Keep only the flat top cell in the written GDS.
    out_ly = pya.Layout()
    out_ly.dbu = ly.dbu
    top = out_ly.create_cell(CELL)
    top.copy_tree(cell)
    out_ly.write(flat)
    print(f"wrote {flat} bytes {os.path.getsize(flat)}", flush=True)

    spice = os.path.join(pex, f"{CELL}.pex.spice")
    tcl = os.path.join(pex, "pex_rc.tcl")
    open(tcl, "w").write(
        "crashbackups stop\n"
        "drc off\n"
        f"gds read {flat}\n"
        f"load {CELL}\n"
        "select top cell\n"
        f"extract path {pex}\n"
        "ext2spice lvs\n"
        "extresist threshold 100\n"
        "extresist mindelay 0\n"
        "extresist minres 50\n"
        "extresist all\n"
        "extract do resistance\n"
        "extract do unique\n"
        "extract all\n"
        "ext2spice extresist on\n"
        "ext2spice cthresh 0.01\n"
        f"ext2spice -p {pex} -o {spice}\n"
        "quit -noprompt\n"
    )
    log = os.path.join(pex, "magic_pex_rc.log")
    cmd = ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl]
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        rc = subprocess.run(cmd, cwd=pex, stdout=fh, stderr=subprocess.STDOUT).returncode
    print(f"magic exit {rc}; log {log}", flush=True)
    if rc != 0 or not os.path.isfile(spice):
        return 1
    text = open(spice, errors="ignore").read().splitlines()
    header = next((ln for ln in text if ln.startswith(".subckt rx_ctsd ")), "")
    print(header, flush=True)
    n_x = sum(1 for ln in text if ln.startswith("X"))
    n_r = sum(1 for ln in text if ln.startswith("R"))
    n_c = sum(1 for ln in text if ln.startswith("C"))
    print(f"devices X={n_x} R={n_r} C={n_c}", flush=True)
    if " vdd " not in f" {header} ":
        print("vdd missing from extracted ports", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
