#!/usr/bin/env python3
"""P2.7.4b — Magic RC wiring C for lo_johnson_uhf (x_clk = y-load) [PEX-RC]."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
sys.path.insert(0, HERE)
import wiring_c_method as W  # noqa: E402

INTEREST = ("x_clk", "x_p0", "x_p1", "x_p2", "x_p3", "vdg", "gnd")
# Step-1 estimate: 6×12.39 + spine ≈ 94.34 fF [PEX-RC × HAND]
YLOAD_EST_FF = 94.34


def run_magic(cell: str) -> str:
    pex = os.path.join(OUT, f"pex_{cell}")
    gds_src = os.path.join(OUT, f"{cell}.gds")
    if not os.path.exists(gds_src):
        raise SystemExit(f"missing {gds_src}")
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{cell}.gds")
    shutil.copy2(gds_src, gds)
    spice = os.path.join(pex, f"{cell}.pex.spice")
    tcl = os.path.join(pex, "pex.tcl")
    open(tcl, "w").write(f"""
crashbackups stop
drc off
gds read {gds}
load {cell}
select top cell
flatten {cell}_flat
load {cell}_flat
cellname delete {cell}
cellname rename {cell}_flat {cell}
select top cell
extract path {pex}
extract do unique
extract all
ext2spice lvs
ext2spice cthresh 0.01
ext2spice -p {pex} -o {spice}
quit -noprompt
""")
    log = os.path.join(pex, "magic_pex.log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl],
            cwd=pex, stdout=fh, stderr=subprocess.STDOUT)
    ext = os.path.join(pex, f"{cell}.ext")
    print(f"magic exit={r.returncode} ext={os.path.exists(ext)}", flush=True)
    if r.returncode != 0 or not os.path.exists(ext):
        raise SystemExit("Magic PEX failed")
    return ext


def main():
    cell = "lo_johnson_uhf"
    ext = run_magic(cell)
    rows = W.wiring_per_net(ext, INTEREST)
    lines = [
        f"# {cell} wiring C — substrate + coupling [PEX-RC]\n\n",
        W.METHOD_BLURB,
        "\n",
        "| net | substrate | coupling | wiring C | unit | tag | note |\n",
        "|---|---:|---:|---:|---|---|---|\n",
    ]
    for p in INTEREST:
        r = rows[p]
        note = r.get("note") or ("bound" if r.get("bound") else "unbound")
        lines.append(
            f"| {p} | {r['sub_ff']:.3f} | {r['coup_ff']:.3f} | "
            f"**{r['wire_ff']:.3f}** | fF | [PEX-RC] | {note} |\n"
        )
    ck = rows["x_clk"]["wire_ff"]
    lines.append(
        f"\nMeasured x_clk (converter y-load) **{ck:.2f} fF** [PEX-RC] vs "
        f"step-1 estimate **{YLOAD_EST_FF:.2f} fF** "
        f"[PEX-RC × HAND].\n"
    )
    if ck > YLOAD_EST_FF * 1.05:
        lines.append(
            f"Measured > estimate+5%: re-run UHF/VHF floors and phases "
            f"with C={ck:.2f} fF.\n"
        )
        rc = 2
    else:
        lines.append("Measured ≤ estimate (+5%): floors/phases from step 1 "
                     "stand.\n")
        rc = 0
    path = os.path.join(OUT, f"summary_wiring_c_{cell}.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
