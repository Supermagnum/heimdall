#!/usr/bin/env python3
"""P2.7.6 — pin and bbox facts for LO routes [GDS].

Reads placed GDS (no parent synth top exists). Prints cell bboxes, top
texts, and leaf pins mapped through each band-top instance transform.
Stack-up thicknesses are printed from the pinned openEMS XML when the
PDK path is present. Does not invent route R/L/C.
"""
from __future__ import annotations

import os
import re
import sys
import xml.etree.ElementTree as ET

import pya

REPO = os.environ.get("HEIMDALL_ROOT", "/work")
LO = os.path.join(REPO, "analog/lo/layout/p274b/out")
VCO = os.path.join(REPO, "analog/vco/layout/p272c/out/vco_top.gds")
STACK = os.environ.get(
    "STACK_XML",
    "/foss/pdks/ihp-sg13g2/libs.tech/openems/"
    "openems_ihp_sg13g2/workflow/SG13G2_200um.xml",
)

WANT = {
    "tp", "tn", "ckp", "ckn", "ct", "vt", "vdd", "gnd",
    "x_clk", "y", "qp", "qn", "q2p", "q2n", "dp", "dn",
    "x_p0", "x_p1", "x_p2", "x_p3",
    "x_r1", "x_r2", "x_r3", "x_r4",
    "x_r1b", "x_r2b", "x_r3b", "x_r4b",
}
LEAF = {
    "lo_buffer": os.path.join(LO, "lo_buffer.gds"),
    "cml_div3_vhf": os.path.join(LO, "cml_div3_vhf.gds"),
    "cml_dff_uhf": os.path.join(LO, "cml_dff_uhf.gds"),
    "lo_johnson_vhf": os.path.join(LO, "lo_johnson_vhf.gds"),
    "lo_johnson_uhf": os.path.join(LO, "lo_johnson_uhf.gds"),
    "cml_conv": os.path.join(LO, "cml_conv.gds"),
}


def text_name(raw) -> str:
    s = raw[0] if isinstance(raw, tuple) else str(raw)
    m = re.match(r"\('([^']+)'", s)
    if m:
        return m.group(1)
    m = re.match(r"^([A-Za-z0-9_]+)", s)
    return m.group(1) if m else s


def texts_of(ly: pya.Layout, cell: pya.Cell) -> dict:
    out = {}
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        for s in cell.shapes(li).each():
            if not s.is_text():
                continue
            name = text_name(s.text)
            p = s.text_dtrans.disp
            out.setdefault(name, []).append(
                (info.layer, info.datatype, p.x, p.y))
    return out


def bbox_of(ly: pya.Layout, cell: pya.Cell):
    bb = cell.bbox().to_dtype(ly.dbu)
    return bb


def load_top(path: str, name: str):
    ly = pya.Layout()
    ly.read(path)
    cell = None
    for c in ly.each_cell():
        if c.name == name:
            cell = c
            break
    if cell is None:
        cell = ly.top_cell()
    return ly, cell


def leaf_pins(path: str, name: str) -> dict:
    ly, cell = load_top(path, name)
    pins = {}
    for n, hits in texts_of(ly, cell).items():
        # Prefer drawing-adjacent text (datatype 25), first hit.
        hits = sorted(hits, key=lambda h: (0 if h[1] == 25 else 1, h[0]))
        pins[n] = (hits[0][2], hits[0][3], hits[0][0], hits[0][1])
    return pins


def fmt_bb(bb) -> str:
    return (f"({bb.left:.3f},{bb.bottom:.3f});"
            f"({bb.right:.3f},{bb.top:.3f}) "
            f"w={bb.right - bb.left:.3f} h={bb.top - bb.bottom:.3f}")


def dump_cell(path: str, name: str, leaf_db: dict) -> None:
    print(f"\n=== {name} ===")
    print(f"file {path}")
    ly, cell = load_top(path, name)
    bb = bbox_of(ly, cell)
    print(f"cell {cell.name} bb {fmt_bb(bb)}")
    tops = texts_of(ly, cell)
    print("top texts:")
    for n in sorted(tops):
        for layer, dt, x, y in tops[n]:
            if n in WANT or n.startswith("x_") or n in ("tp", "tn", "vt", "ct"):
                print(f"  {n:8s} L{layer}/{dt} ({x:.3f},{y:.3f})")
    print("direct instances:")
    for inst in cell.each_inst():
        cname = inst.cell.name
        if cname.startswith("via_stack"):
            continue
        ib = inst.bbox().to_dtype(ly.dbu)
        tr = inst.dtrans
        print(f"  {cname} trans={tr} bb=({ib.left:.3f},{ib.bottom:.3f});"
              f"({ib.right:.3f},{ib.top:.3f})")
        if cname not in leaf_db:
            continue
        for pn, (px, py, layer, dt) in sorted(leaf_db[cname].items()):
            if pn not in WANT and not pn.startswith("x_"):
                continue
            p = tr * pya.DPoint(px, py)
            print(f"    pin {pn:8s} leaf L{layer}/{dt} "
                  f"({px:.3f},{py:.3f}) -> ({p.x:.3f},{p.y:.3f})")


def dump_stack(path: str) -> None:
    print("\n=== stack ===")
    print(f"file {path} exists={os.path.isfile(path)}")
    if not os.path.isfile(path):
        return
    root = ET.parse(path).getroot()
    print(f"root {root.tag}")
    # Print a compact view of every element that carries a name-like
    # attribute or a short text, so metal z/thickness/eps can be read
    # without assuming the schema.
    n = 0
    for el in root.iter():
        attrib = {k: v for k, v in el.attrib.items()}
        text = (el.text or "").strip()
        if not attrib and not text:
            continue
        if len(text) > 60:
            text = text[:60] + "..."
        kids = [c.tag for c in list(el)[:6]]
        if attrib or text:
            print(f"  {el.tag} attrib={attrib} text={text!r} kids={kids}")
            n += 1
        if n > 400:
            print("  ... truncated")
            break


def main() -> int:
    leaf_db = {}
    print("=== leaf pins ===")
    for name, path in LEAF.items():
        if not os.path.isfile(path):
            print(f"MISSING {path}")
            continue
        leaf_db[name] = leaf_pins(path, name)
        bb_ly, bb_cell = load_top(path, name)
        bb = bbox_of(bb_ly, bb_cell)
        print(f"\n{name} bb {fmt_bb(bb)}")
        for pn, (x, y, layer, dt) in sorted(leaf_db[name].items()):
            if pn in WANT or pn.startswith("x_"):
                print(f"  {pn:8s} L{layer}/{dt} ({x:.3f},{y:.3f})")

    for name, fn in (
            ("lo_uhf_top", "lo_uhf_top.gds"),
            ("lo_vhf_top", "lo_vhf_top.gds")):
        dump_cell(os.path.join(LO, fn), name, leaf_db)

    if os.path.isfile(VCO):
        print("\n=== vco_top ===")
        ly, cell = load_top(VCO, "vco_top")
        bb = bbox_of(ly, cell)
        print(f"cell {cell.name} bb {fmt_bb(bb)}")
        tops = texts_of(ly, cell)
        print("wanted texts:")
        for n in sorted(tops):
            if n not in ("tn", "tp", "ct", "vt", "vdd", "gnd", "vbp"):
                continue
            for layer, dt, x, y in tops[n]:
                print(f"  {n:8s} L{layer}/{dt} ({x:.3f},{y:.3f})")
        print("direct instances (no via_stack):")
        for inst in cell.each_inst():
            cname = inst.cell.name
            if cname.startswith("via_stack"):
                continue
            ib = inst.bbox().to_dtype(ly.dbu)
            print(f"  {cname} trans={inst.dtrans} "
                  f"bb=({ib.left:.3f},{ib.bottom:.3f});"
                  f"({ib.right:.3f},{ib.top:.3f})")
    else:
        print(f"MISSING {VCO}")

    dump_stack(STACK)
    return 0


if __name__ == "__main__":
    sys.exit(main())
