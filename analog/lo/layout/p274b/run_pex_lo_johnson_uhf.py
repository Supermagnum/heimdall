#!/usr/bin/env python3
"""P2.7.4b — Magic RC wiring C for lo_johnson_uhf (trunk + local ck) [PEX-RC]."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "sch"))
import wiring_c_method as W  # noqa: E402
from ckbuf_split import split_band  # noqa: E402

INTEREST = (
    "x_clk", "x_ck_f1", "x_ck_f2", "x_ck_r",
    "x_p0", "x_p1", "x_p2", "x_p3", "vdg", "gnd",
)
# HAND trunk target from ckbuf_split (converter-side) [PEX-RC+HAND]
TRUNK_HAND_FF = split_band("uhf")["trunk"]["c_trunk"]


def stamp_pex_labels(gds_path: str, cell: str) -> None:
    """Add M2 texts from builder label file onto PEX GDS only [PEX-RC]."""
    import pya  # noqa: WPS433
    lab = os.path.join(OUT, f"{cell}_pex_labels.txt")
    if not os.path.isfile(lab):
        print(f"no {lab}; trunk-only PEX", flush=True)
        return
    ly = pya.Layout()
    ly.read(gds_path)
    top = None
    for c in ly.each_cell():
        if c.name == cell:
            top = c
            break
    if top is None:
        top = ly.top_cell()
    m2 = ly.layer(10, 0)
    for line in open(lab):
        parts = line.split()
        if len(parts) < 3:
            continue
        name, x, y = parts[0], float(parts[1]), float(parts[2])
        # Text on Metal2 drawing layer touches the bus [TOOL]
        top.shapes(m2).insert(pya.DText(name, x, y))
    ly.write(gds_path)
    print(f"stamped PEX labels from {lab}", flush=True)


def run_magic(cell: str) -> str:
    pex = os.path.join(OUT, f"pex_{cell}")
    gds_src = os.path.join(OUT, f"{cell}.gds")
    if not os.path.exists(gds_src):
        raise SystemExit(f"missing {gds_src}")
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{cell}.gds")
    shutil.copy2(gds_src, gds)
    stamp_pex_labels(gds, cell)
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
    S = split_band("uhf")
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
    locs = []
    for net in ("x_ck_f1", "x_ck_f2", "x_ck_r"):
        locs.append((net, rows[net]["wire_ff"]))
    sum_loc = sum(c for _, c in locs)
    lines.append(
        f"\n- Trunk `x_clk` (converter y-load) **{ck:.2f} fF** [PEX-RC] vs "
        f"HAND target **{TRUNK_HAND_FF:.1f} fF** [ckbuf_split].\n"
        f"- Local sum **{sum_loc:.2f} fF** [PEX-RC] vs HAND "
        f"**{S['sum_local']:.1f} fF** [ckbuf_split].\n"
        f"- Band Cy context gate remains ≤ **240 fF** until tops re-extract.\n"
    )
    for net, c in locs:
        lines.append(f"  - `{net}` **{c:.2f} fF**\n")
    path = os.path.join(OUT, f"summary_pex_wiring_{cell}.txt")
    open(path, "w").write("".join(lines))
    # Keep legacy name as pointer
    open(os.path.join(OUT, f"summary_wiring_c_{cell}.txt"), "w").write(
        "".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
