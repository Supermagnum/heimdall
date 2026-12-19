#!/usr/bin/env python3
"""P3.8l — Magic RC extract of joined rx_lna [PEX-RC].

Magic treats the inductor drawing layer as non-electrical, so the spiral
is not an L in the netlist. Layer 157 is stripped on a copy so Magic can
read the cell. The RF deck stitches the schematic 8.2 nH across the
extracted source node and ground.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PEX = os.path.join(OUT, "pex_rx_lna")
GDS = os.path.join(OUT, "rx_lna.gds")
PDK_MAGIC = "/foss/pdks/ihp-sg13g2/libs.tech/magic"
# Silicided poly, IHP rppd/rsil sheet resistance 7 ohm/square [DS].
# Magic wants milliohm/square. FET gates are excluded from the poly
# resistor type, so the gate devices get the same sheet value.
POLY_MOHM = 7000
# Bias-cell gate label on Metal2 text, top-cell um. Magic skips a net
# that has only FET gate terminals unless a res:drive@ attribute is present.
GATE_DRIVE_UM = (681.035, 209.106)


def magic_overlay(dst: str) -> str:
    """Copy the PDK Magic tech and add poly sheet resistance.

    The PDK tech is not edited. The overlay stays under the PEX directory.
    """
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(PDK_MAGIC, dst)
    ext = os.path.join(dst, "ihp-sg13g2-extract.tech")
    text = open(ext).read()
    needle = " resist (allm7)/metal7            11\n"
    insert = (
        needle
        + f" resist (poly)/poly               {POLY_MOHM}\n"
        + f" resist nfet,pfet/poly            {POLY_MOHM}\n"
    )
    if needle not in text:
        raise RuntimeError("extract tech metal7 resist line not found")
    if "resist (poly)/poly" not in text:
        text = text.replace(needle, insert, 1)
        open(ext, "w").write(text)
    rc = os.path.join(dst, "ihp-sg13g2.magicrc")
    rc_txt = open(rc).read()
    rc_txt = rc_txt.replace(
        "tech load [file dirname [file normalize [info script]]]/ihp-sg13g2.tech",
        f"tech load {dst}/ihp-sg13g2.tech",
    )
    open(rc, "w").write(rc_txt)
    return rc


def stamp_gate_drive(gds: str) -> None:
    """Mark the input-gate net so Magic will mesh a gate-only net."""
    ly = pya.Layout()
    ly.read(gds)
    top = ly.cell("rx_lna")
    x, y = GATE_DRIVE_UM
    top.shapes(ly.layer(10, 25)).insert(pya.DText("res:drive@", x, y))
    ly.write(gds)


def strip_layer_157(src: str, dst: str) -> int:
    ly = pya.Layout()
    ly.read(src)
    n = 0
    drop = []
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.layer == 157:
            drop.append(li)
    for cell in ly.each_cell():
        for li in drop:
            n += cell.shapes(li).size()
            cell.shapes(li).clear()
    ly.write(dst)
    return n


def main() -> int:
    if not os.path.isfile(GDS):
        print("missing", GDS, flush=True)
        return 1
    os.makedirs(PEX, exist_ok=True)
    raw = os.path.join(PEX, "rx_lna.gds")
    pex_gds = os.path.join(PEX, "rx_lna_pex.gds")
    shutil.copy2(GDS, raw)
    n157 = strip_layer_157(raw, pex_gds)
    print(f"stripped layer 157 shapes: {n157}", flush=True)
    stamp_gate_drive(pex_gds)
    magicrc = magic_overlay(os.path.join(PEX, "magic_poly"))
    print(f"magic overlay {magicrc}; poly {POLY_MOHM} mohm/sq", flush=True)
    tcl = os.path.join(PEX, "pex_rc.tcl")
    spice = os.path.join(PEX, "rx_lna.pex.spice")
    open(tcl, "w").write(
        "crashbackups stop\n"
        "drc off\n"
        f"gds read {pex_gds}\n"
        "load rx_lna\n"
        "select top cell\n"
        "flatten rx_lna_flat\n"
        "load rx_lna_flat\n"
        "cellname delete rx_lna\n"
        "cellname rename rx_lna_flat rx_lna\n"
        "select top cell\n"
        f"extract path {PEX}\n"
        "ext2spice lvs\n"
        "extract all\n"
        "extresist threshold 100\n"
        "extresist mindelay 0\n"
        "extresist minres 50\n"
        "extresist debug on\n"
        "extresist all\n"
        "extract do resistance\n"
        "extract do unique\n"
        "extract all\n"
        "ext2spice extresist on\n"
        "ext2spice cthresh 0.01\n"
        f"ext2spice -p {PEX} -o {spice}\n"
        "quit -noprompt\n"
    )
    log = os.path.join(PEX, "magic_pex_rc.log")
    cmd = ["magic", "-dnull", "-noconsole", "-rcfile", magicrc, tcl]
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=PEX, stdout=fh, stderr=subprocess.STDOUT)
    print(f"magic exit {r.returncode}; log {log}", flush=True)
    if r.returncode != 0 or not os.path.isfile(spice):
        return 1
    txt = open(spice, errors="ignore").read()
    n_l = sum(1 for ln in txt.splitlines() if ln[:1] in "Ll" and "inductor" in ln.lower())
    n_x = sum(1 for ln in txt.splitlines() if ln.startswith("X"))
    n_r = sum(1 for ln in txt.splitlines() if ln.startswith("R"))
    n_c = sum(1 for ln in txt.splitlines() if ln.startswith("C"))
    print(f"devices X={n_x} R={n_r} C={n_c} inductor_lines={n_l}", flush=True)
    print("Magic inductor layer is non-electrical; L is stitched in the RF deck.",
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
