#!/usr/bin/env python3
"""P3.8m — Magic RC extract of the VHF and UHF mixer parents [PEX-RC]."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
CELLS = ("rx_mixer_vhf", "rx_mixer_uhf")


def run_one(cell: str) -> int:
    src = os.path.join(OUT, f"{cell}.gds")
    if not os.path.isfile(src):
        print("missing", src, flush=True)
        return 1
    pex = os.path.join(OUT, f"pex_{cell}")
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{cell}.gds")
    shutil.copy2(src, gds)
    spice = os.path.join(pex, f"{cell}.pex.spice")
    tcl = os.path.join(pex, "pex_rc.tcl")
    open(tcl, "w").write(
        "crashbackups stop\n"
        "drc off\n"
        f"gds read {gds}\n"
        f"load {cell}\n"
        "select top cell\n"
        f"flatten {cell}_flat\n"
        f"load {cell}_flat\n"
        f"cellname delete {cell}\n"
        f"cellname rename {cell}_flat {cell}\n"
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
        r = subprocess.run(cmd, cwd=pex, stdout=fh, stderr=subprocess.STDOUT)
    print(f"{cell} magic exit {r.returncode}; log {log}", flush=True)
    if r.returncode != 0 or not os.path.isfile(spice):
        return 1
    txt = open(spice, errors="ignore").read()
    n_x = sum(1 for ln in txt.splitlines() if ln.startswith("X"))
    n_r = sum(1 for ln in txt.splitlines() if ln.startswith("R"))
    n_c = sum(1 for ln in txt.splitlines() if ln.startswith("C"))
    print(f"{cell} devices X={n_x} R={n_r} C={n_c}", flush=True)
    return 0


def main() -> int:
    rc = 0
    for cell in CELLS:
        rc |= run_one(cell)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
