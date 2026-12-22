#!/usr/bin/env python3
"""P3.10 — hierarchical Magic extract, flat spice, no layout flatten [PEX-RC].

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_ctsd_hier_flatspice.py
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
    pex = os.path.join(OUT, "pex_p310", "rx_ctsd_hierflat")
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
        "ext2spice hierarchy off\n"
        f"ext2spice -p {pex} -o {spice}\n"
        "quit -noprompt\n"
    )
    log = os.path.join(pex, "magic_pex_rc.log")
    cmd = ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl]
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        rc = subprocess.run(cmd, cwd=pex, stdout=fh, stderr=subprocess.STDOUT).returncode
    print(f"magic exit {rc}; log {log}", flush=True)
    if not os.path.isfile(spice):
        return 1
    header = next(
        (ln.strip() for ln in open(spice, errors="ignore") if ln.startswith(".subckt rx_ctsd ")),
        "",
    )
    print(header, flush=True)
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
