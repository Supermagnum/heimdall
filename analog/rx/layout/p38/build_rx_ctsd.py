#!/usr/bin/env python3
"""P3.9d — CT Sigma-Delta leaves and parents [GDS].

Leaves have M2 face pins and their own p+ rings. Parents route on M2/M3.
Supplies use the 8 um straps of the TIA parent. The comparator DFF is the
PDK cell sg13g2_dfrbp_1, with each M1 pin brought to M2.

Run inside the container:
  python3 -u build_rx_ctsd.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_rx_lna_leaves as L  # noqa: E402
import build_rx_tia as T  # noqa: E402
import pya  # noqa: E402

OUT = L.OUT
INC = os.path.abspath(os.path.join(HERE, "..", "..", "sch", "netlists", "rx_ctsd.inc"))
STD_GDS = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/gds/sg13g2_stdcell.gds"
STD_SPI = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"
DFF = "sg13g2_dfrbp_1"
DFF_PINS = ["Q", "Q_N", "CLK", "D", "RESET_B", "VDD", "VSS"]
BUF = "sg13g2_buf_16"
BUF_PINS = ["X", "A", "VDD", "VSS"]

PORTS = {
    "rx_ctsd_ota": ["inp", "inn", "outp", "outn", "vdd", "vss"],
    "rx_ctsd_cmp": ["inp", "inn", "out", "outb", "clk", "vdd", "vss"],
    "rx_ctsd": ["ainp", "ainn", "bit", "bitb", "clk", "clkb",
                "vrefp", "vrefn", "vdd", "vss"],
}


def build_stdcell(cell_name: str, pin_names: list[str], escape: dict[str, float]) -> None:
    leaf = L._RouteLeaf()
    leaf._out = OUT
    leaf._init_route()
    leaf.faces = {}
    src_ly = pya.Layout()
    src_ly.read(STD_GDS)
    src = src_ly.cell(cell_name)
    if src is None:
        raise RuntimeError(f"stdcell {cell_name} missing")
    leaf.ly.read(STD_GDS)
    raw = leaf.ly.cell(cell_name)
    c = leaf.ly.create_cell(cell_name + "_m2")
    c.insert(pya.DCellInstArray(raw.cell_index(), pya.DTrans()))
    vs12 = leaf.pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "Metal2",
        "vn_columns": 1, "vn_rows": 1,
    })
    pins = {}
    for li in src_ly.layer_indexes():
        info = src_ly.get_info(li)
        if info.layer != 8 or info.datatype != 25:
            continue
        for s in src.shapes(li).each():
            if s.is_text() and s.text.string in pin_names:
                pins[s.text.string] = (
                    L.q(s.text.x * src_ly.dbu), L.q(s.text.y * src_ly.dbu))
    if set(pins) != set(pin_names):
        raise RuntimeError(f"{cell_name} pins {sorted(pins)}")
    via1 = leaf.ly.layer(19, 0)
    # The stdcell has no Metal2. Pins that share an x short if each rises
    # at the pin. Each pin jogs on Metal2 to its own column, then rises to
    # a north pin. The parent treats a short leaf as having no north face.
    # Each north pin stays on its escape column. A channel jog crossed the
    # next column.
    north_y = 11.20
    for name in pin_names:
        x, y = pins[name]
        # The shared Via1 helper draws a 0.68 um M1 pad. That pad is
        # inside the 0.18 um M1 space of the stdcell metal. Draw the cut
        # and a 0.05 um enclosure instead.
        c.shapes(via1).insert(pya.DBox(x - 0.095, y - 0.095, x + 0.095, y + 0.095))
        leaf.box_m1(c, x - 0.15, y - 0.15, x + 0.15, y + 0.15)
        leaf.box_m2(c, x - 0.28, y - 0.28, x + 0.28, y + 0.28)
        ex = escape[name]
        # The pin pad is 0.28 um. A 0.22 um jog left a 0.185 um notch
        # beside the VDD column. Clock and data columns are wide enough
        # for a 0.90 um escape. Supply columns stay narrow.
        hw_esc = 0.22 if name in ("VDD", "VSS", "RESET_B") else 0.45
        leaf.box_m2(c, min(x, ex) - 0.30, y - 0.30, max(x, ex) + 0.30, y + 0.30)
        leaf.box_m2(c, ex - hw_esc, min(y, north_y) - hw_esc, ex + hw_esc, north_y + hw_esc)
        leaf.pin_m2(c, ex, north_y, name)
        leaf.faces[name] = (ex, north_y)
    # Keep the placed cell name equal to the schematic cell.
    raw.name = cell_name + "_core"
    c.name = cell_name
    # Reading the stdcell library leaves every unused cell as a top.
    keep = set()

    def walk(cell):
        if cell.cell_index() in keep:
            return
        keep.add(cell.cell_index())
        for inst in cell.each_inst():
            walk(inst.cell)

    walk(c)
    for cell in list(leaf.ly.each_cell()):
        if cell.cell_index() not in keep:
            leaf.ly.delete_cell(cell.cell_index())
    block = []
    take = False
    for line in open(STD_SPI):
        low = line.strip().lower()
        if low.startswith(".subckt " + cell_name):
            take = True
        if take:
            raw_line = line.rstrip("\n")
            fields = raw_line.split()
            # PDK stdcell spice writes MOS as X cards. The KLayout reader
            # treats X as a subcircuit. Netgen accepts either form. Emit M
            # cards so both LVS checks read the same transistors.
            if (len(fields) >= 6 and fields[0][:1].upper() == "X"
                    and fields[5] in ("sg13_lv_nmos", "sg13_lv_pmos")):
                raw_line = "M" + raw_line[1:]
            block.append(raw_line)
        if take and low.startswith(".ends"):
            break
    if not block:
        raise RuntimeError(f"{cell_name} spice missing")
    open(os.path.join(OUT, f"{cell_name}.spice"), "w").write("\n".join(block) + "\n")
    leaf._write(cell_name, c)


def build_dff() -> None:
    # RESET_B is tied to vdd in the comparator. CLK and VSS share an x,
    # and RESET_B and VDD share an x. VDD moves left and RESET_B moves to
    # 5.10. A column on the CLK or Q_N pad left 0.19 um of Metal2.
    build_stdcell(DFF, DFF_PINS, {
        "D": 0.40,
        "VDD": 1.40,
        "RESET_B": 5.10,
        "CLK": 7.60,
        "VSS": 9.40,
        "Q_N": 11.56,
        "Q": 13.34,
    })


def build_buf() -> None:
    # VDD and VSS sit 0.23 um apart. A and X are on opposite sides.
    build_stdcell(BUF, BUF_PINS, {
        "X": 1.10,
        "VDD": 3.80,
        "VSS": 6.60,
        "A": 9.60,
    })


def parent_insts(raw_insts):
    out = []
    for name, nodes, kind, rest in raw_insts:
        if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            leaf = T.mos_key(kind, rest)
            pins = T.leaf_pins(kind)
            mapped = nodes
        elif kind == "resistor":
            leaf = T.res_key(T.res_ohms(rest))
            pins = T.leaf_pins(kind)
            mapped = T.map_nodes(kind, nodes)
        elif kind == "capacitor":
            leaf = T.cap_key(T.cap_pf(rest))
            pins = T.leaf_pins(kind)
            mapped = T.map_nodes(kind, nodes)
        elif kind == DFF:
            leaf = DFF
            pins = list(DFF_PINS)
            mapped = nodes
        elif kind == BUF:
            leaf = BUF
            pins = list(BUF_PINS)
            mapped = nodes
        elif kind in PORTS:
            leaf = kind
            pins = list(PORTS[kind])
            mapped = nodes
        else:
            raise RuntimeError(kind)
        if len(mapped) != len(pins):
            raise RuntimeError(f"{name} nodes {mapped} pins {pins}")
        out.append((name, mapped, leaf, pins))
    return out


def main() -> int:
    cells = T.parse_inc(INC)
    # The DFF body uses nanometre widths. The leaf builder reads microns.
    # The comparator places the PDK cell, not those transistors.
    cells.pop("sg13g2_dfrbp_1", None)
    cells.pop("sg13g2_buf_16", None)
    T.build_leaves(cells)
    print("=== dff ===", flush=True)
    build_dff()
    print("=== buf ===", flush=True)
    build_buf()
    for cell in ("rx_ctsd_ota", "rx_ctsd_cmp", "rx_ctsd"):
        print("===", cell, "===", flush=True)
        insts = parent_insts(cells[cell])
        T.Parent().build(cell, insts, PORTS[cell])
        # clkb is a schematic port. The signed body never uses it, so the
        # layout pin is floating and the extract drops it. LVS spice lists
        # only the ports that the instances use.
        used = set()
        for _name, nodes, _leaf, _pins in insts:
            used.update(nodes)
        ports = [p for p in PORTS[cell] if p in used]
        spice_path = os.path.join(OUT, f"{cell}.spice")
        lines = open(spice_path).read().splitlines()
        for i, line in enumerate(lines):
            if line.lower().startswith(".subckt " + cell):
                lines[i] = ".subckt " + cell + " " + " ".join(ports)
                break
        open(spice_path, "w").write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
