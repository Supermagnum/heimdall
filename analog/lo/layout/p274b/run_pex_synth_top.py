#!/usr/bin/env python3
"""P2.7.8h — full Magic flatten PEX for synth_top [PEX-RC].

Uses fab spiral GDS (synth_top.gds / .gds.gz). Capacitance extract only
(matches P2.7.8b method in out/pex_synth_top/pex.tcl).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CELL = "synth_top"
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"


def ensure_gds() -> str:
    for name in (f"{CELL}.gds", f"{CELL}.gds.gz", f"{CELL}_fab.gds.gz"):
        p = os.path.join(OUT, name)
        if os.path.isfile(p):
            return p
    raise SystemExit(f"missing {CELL} fab GDS under {OUT}")


def main() -> int:
    pex = os.path.join(OUT, f"pex_{CELL}")
    if os.path.isdir(pex):
        for name in os.listdir(pex):
            if name.endswith((".ext", ".res.ext", ".pex.spice", ".nodes")):
                try:
                    os.remove(os.path.join(pex, name))
                except OSError:
                    pass
    os.makedirs(pex, exist_ok=True)
    src = ensure_gds()
    gds = os.path.join(pex, f"{CELL}.gds")
    if src.endswith(".gz"):
        import gzip
        open(gds, "wb").write(gzip.open(src, "rb").read())
    else:
        shutil.copy2(src, gds)
    spice = os.path.join(pex, f"{CELL}.pex.spice")
    tcl = os.path.join(pex, "pex.tcl")
    # Paths relative to OUT (Magic cwd) — same as P2.7.8b.
    rel_gds = os.path.relpath(gds, OUT)
    rel_pex = os.path.relpath(pex, OUT)
    rel_spice = os.path.relpath(spice, OUT)
    open(tcl, "w").write(f"""
crashbackups stop
drc off
gds read {rel_gds}
load {CELL}
select top cell
flatten {CELL}_flat
load {CELL}_flat
cellname delete {CELL}
cellname rename {CELL}_flat {CELL}
select top cell
extract path {rel_pex}
extract do unique
extract all
ext2spice lvs
ext2spice cthresh 0
ext2spice -p {rel_pex} -o {rel_spice}
quit -noprompt
""")
    log = os.path.join(pex, "magic_pex.log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl],
            cwd=OUT, stdout=fh, stderr=subprocess.STDOUT)
    ext = os.path.join(pex, f"{CELL}.ext")
    warn = 0
    if os.path.isfile(log):
        warn = len(re.findall(r"(?i)warning", open(log, errors="ignore").read()))
    ok = r.returncode == 0 and os.path.isfile(spice) and os.path.getsize(spice) > 0
    summary = (
        f"# P2.7.8h synth_top full Magic flatten PEX [PEX-RC]\n\n"
        f"| file | bytes |\n|---|---:|\n"
        f"| {os.path.basename(spice)} | "
        f"{os.path.getsize(spice) if os.path.isfile(spice) else 0} |\n"
        f"| {os.path.basename(ext)} | "
        f"{os.path.getsize(ext) if os.path.isfile(ext) else 0} |\n\n"
        f"Magic exit={r.returncode}; warnings≈{warn} (see `{os.path.relpath(log, HERE)}`).\n"
    )
    path = os.path.join(OUT, f"summary_pex_{CELL}.txt")
    open(path, "w").write(summary)
    print(summary, flush=True)
    print("WROTE", path, flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
