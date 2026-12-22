#!/usr/bin/env python3
"""P3.10 — Magic flatten extract of rx_ctsd [PEX-RC].

The KLayout-flat GDS extract did not keep the circuit ports. This retry
uses the same Magic flatten that succeeded on the previous layout.

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_ctsd_magic_flat.py
"""
from __future__ import annotations

import os
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
CELL = "rx_ctsd"


def main() -> int:
    src = os.path.join(OUT, f"{CELL}.gds")
    pex = os.path.join(OUT, "pex_p310", "rx_ctsd_magic_flat")
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{CELL}.gds")
    shutil.copy2(src, gds)
    spice = os.path.join(pex, f"{CELL}.pex.spice")
    tcl = os.path.join(pex, "pex_rc.tcl")
    open(tcl, "w").write(
        "crashbackups stop\n"
        "drc off\n"
        f"gds read {gds}\n"
        f"load {CELL}\n"
        "select top cell\n"
        f"flatten {CELL}_flat\n"
        f"load {CELL}_flat\n"
        f"cellname delete {CELL}\n"
        f"cellname rename {CELL}_flat {CELL}\n"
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
    header = ""
    n_x = n_r = n_c = 0
    for ln in open(spice, errors="ignore"):
        if ln.startswith(".subckt rx_ctsd "):
            header = ln.strip()
        elif ln.startswith("X"):
            n_x += 1
        elif ln.startswith("R"):
            n_r += 1
        elif ln.startswith("C"):
            n_c += 1
    print(header, flush=True)
    print(f"devices X={n_x} R={n_r} C={n_c}", flush=True)
    want = ".subckt rx_ctsd ainp ainn bit bitb clk clkb vrefp vrefn vdd vss"
    if header != want:
        print("port list mismatch", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
