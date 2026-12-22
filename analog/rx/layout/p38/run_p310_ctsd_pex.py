#!/usr/bin/env python3
"""P3.10 — RC extract of rx_ctsd children, then a hierarchical parent [PEX-RC].

The flat parent extract exited -11. Each child is flattened and extracted.
The parent is extracted without flatten so the child netlists stay separate
and the parent routing is kept.

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_ctsd_pex.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"

CHILDREN = (
    "rx_ctsd_ota",
    "rx_ctsd_cmp",
    "rx_tia_c_14p47",
    "rx_tia_c_0p2",
    "rx_tia_r_48000",
    "rx_tia_r_12800",
    "rx_tia_r_4800",
    "rx_tia_r_10000",
    "rx_tia_r_85330",
    "rx_tia_r_12000",
    "rx_tia_r_13710",
    "rx_tia_r_20000",
    "rx_tia_r_8000",
    "rx_tia_r_1000",
    "rx_tia_r_40000",
    "rx_tia_n_12_0p13_4",
    "rx_tia_p_12_0p13_4",
    "rx_tia_n_4_1p0_1",
    "rx_tia_n_20_1p0_8",
    "rx_tia_n_60_1p0_16",
    "rx_tia_p_40_1p0_4",
    "rx_tia_n_8_1p0_2",
    "rx_tia_p_8_1p0_2",
    "rx_tia_p_2_1p0_1",
    "rx_tia_p_4_0p5_2",
    "rx_tia_p_4_0p13_2",
    "rx_tia_n_2_0p5_1",
    "rx_tia_p_2_0p13_1",
    "rx_tia_n_1_0p13_1",
    "sg13g2_dfrbp_1",
    "sg13g2_buf_16",
)


def magic(tcl: str, cwd: str, log: str) -> int:
    cmd = ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl]
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    print(f"magic exit {r.returncode}; log {log}", flush=True)
    return r.returncode


def extract_flat(cell: str) -> int:
    src = os.path.join(OUT, f"{cell}.gds")
    if not os.path.isfile(src):
        print("missing", src, flush=True)
        return 1
    pex = os.path.join(OUT, "pex_p310", cell)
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
    rc = magic(tcl, pex, os.path.join(pex, "magic_pex_rc.log"))
    if rc != 0 or not os.path.isfile(spice):
        return 1
    txt = open(spice, errors="ignore").read()
    n_x = sum(1 for ln in txt.splitlines() if ln.startswith("X"))
    n_r = sum(1 for ln in txt.splitlines() if ln.startswith("R"))
    n_c = sum(1 for ln in txt.splitlines() if ln.startswith("C"))
    print(f"{cell} devices X={n_x} R={n_r} C={n_c}", flush=True)
    return 0


def extract_parent() -> int:
    cell = "rx_ctsd"
    src = os.path.join(OUT, f"{cell}.gds")
    pex = os.path.join(OUT, "pex_p310", cell)
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{cell}.gds")
    shutil.copy2(src, gds)
    spice = os.path.join(pex, f"{cell}.pex.spice")
    tcl = os.path.join(pex, "pex_rc.tcl")
    # No flatten. Child cells stay hierarchical.
    open(tcl, "w").write(
        "crashbackups stop\n"
        "drc off\n"
        f"gds read {gds}\n"
        f"load {cell}\n"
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
        "ext2spice hierarchy on\n"
        f"ext2spice -p {pex} -o {spice}\n"
        "quit -noprompt\n"
    )
    rc = magic(tcl, pex, os.path.join(pex, "magic_pex_rc.log"))
    if rc != 0 or not os.path.isfile(spice):
        return 1
    txt = open(spice, errors="ignore").read()
    print(
        f"{cell} hier lines {len(txt.splitlines())} "
        f"subckt {sum(1 for ln in txt.splitlines() if ln.lower().startswith('.subckt'))}",
        flush=True,
    )
    return 0


def main() -> int:
    rc = 0
    for cell in CHILDREN:
        rc |= extract_flat(cell)
        if rc:
            print(f"stop after {cell}", flush=True)
            return rc
    return extract_parent()


if __name__ == "__main__":
    raise SystemExit(main())
