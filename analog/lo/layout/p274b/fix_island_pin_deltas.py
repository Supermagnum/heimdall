#!/usr/bin/env python3
"""P2.7.8f — fix island x_r* pipe texts and en_lodiv/nbias opens [GDS].

On the fab synth_island GDS:
  1. Rename parent v_x_r* pin texts → x_r* (sch name; clears extract pipes).
  2. Add parent ties VHF↔UHF for en_lodiv and nbias (sch shares nets).
     en stays on M2 west of the LO cell edges. nbias jogs above the UHF
     en stub, then bridges over the en M2 spine on M3 (pin order swaps
     UHF→VHF so the nets cross) [P2.7.8f / GDS].

Then refresh synth_island.gds.gz / _fab and leave LVS rebuild to
build_synth_island_lvs.py.

    python3 fix_island_pin_deltas.py
"""
from __future__ import annotations

import gzip
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CELL = "synth_island"
HW = 0.20
RENAME = {
    "v_x_r1": "x_r1", "v_x_r2": "x_r2", "v_x_r3": "x_r3", "v_x_r4": "x_r4",
    "v_x_r1b": "x_r1b", "v_x_r2b": "x_r2b", "v_x_r3b": "x_r3b",
    "v_x_r4b": "x_r4b",
}

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401


def load_fab():
    fab_gz = os.path.join(OUT, f"{CELL}_fab.gds.gz")
    if not os.path.isfile(fab_gz):
        fab_gz = os.path.join(OUT, f"{CELL}.gds.gz")
    ly = pya.Layout()
    ly.dbu = 0.001
    ly.technology_name = "sg13g2"
    with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
        t.write(gzip.open(fab_gz, "rb").read())
        tmp = t.name
    ly.read(tmp)
    os.unlink(tmp)
    return ly, fab_gz


def text_name(s):
    raw = s.text
    name = raw[0] if isinstance(raw, tuple) else str(raw)
    m = re.match(r"\('([^']+)'", name)
    return m.group(1) if m else name


def child_pin(ly, top, child, pin):
    for inst in top.each_inst():
        if inst.cell.name != child:
            continue
        tr = inst.dtrans
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.datatype != 25:
                continue
            for s in inst.cell.shapes(li).each():
                if not s.is_text():
                    continue
                if text_name(s) != pin:
                    continue
                loc = s.text_dtrans.disp
                p = tr * pya.DPoint(loc.x, loc.y)
                return (p.x, p.y)
    raise SystemExit(f"missing {child}.{pin}")


def metal_box(top, layer, x0, y0, x1, y1):
    hw = HW
    if abs(x1 - x0) >= abs(y1 - y0):
        top.shapes(layer).insert(pya.DBox(
            min(x0, x1) - hw, y0 - hw, max(x0, x1) + hw, y0 + hw))
    else:
        top.shapes(layer).insert(pya.DBox(
            x0 - hw, min(y0, y1) - hw, x0 + hw, max(y0, y1) + hw))


def main():
    ly, fab_gz = load_fab()
    top = ly.cell(CELL)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
    m2txt = ly.layer(10, 25)

    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    if lib is None:
        raise SystemExit("SG13_dev library not loaded")
    lib_ly = lib.layout()
    vs23 = ly.add_pcell_variant(
        lib, lib_ly.pcell_declaration("via_stack").id(),
        {"b_layer": "Metal2", "t_layer": "Metal3",
         "vn_columns": 1, "vn_rows": 1})

    def um(v):
        return int(round(v / ly.dbu))

    def via23(x, y):
        top.insert(pya.CellInstArray(
            vs23, pya.Trans(pya.Trans.R0, um(x), um(y))))
        # landing pads
        top.shapes(m2).insert(pya.DBox(x - HW, y - HW, x + HW, y + HW))
        top.shapes(m3).insert(pya.DBox(x - HW, y - HW, x + HW, y + HW))

    # 1) Rename parent v_x_r* texts
    n_ren = 0
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        lyr = li
        for s in list(top.shapes(lyr).each()):
            if not s.is_text():
                continue
            old = text_name(s)
            if old not in RENAME:
                continue
            new = RENAME[old]
            x = s.text_dtrans.disp.x
            y = s.text_dtrans.disp.y
            top.shapes(lyr).erase(s)
            top.shapes(lyr).insert(pya.DText(new, pya.DTrans(x, y)))
            n_ren += 1
            print(f"  rename {old} -> {new} @({x:.2f},{y:.2f})", flush=True)

    # 2) en_lodiv / nbias ties. Corridor west of LO cell edges; nbias
    # bridges the en M2 spine on M3 (UHF/VHF pin order swaps) [GDS].
    uhf_en = child_pin(ly, top, "lo_uhf_top", "en_lodiv")
    vhf_en = child_pin(ly, top, "lo_vhf_top", "en_lodiv")
    uhf_nb = child_pin(ly, top, "lo_uhf_top", "nbias")
    vhf_nb = child_pin(ly, top, "lo_vhf_top", "nbias")
    lo_left = min(
        inst.dbbox().left
        for inst in top.each_inst()
        if inst.cell.name in ("lo_uhf_top", "lo_vhf_top")
    )
    x_en = lo_left - 4.0
    x_nb = x_en - 2.0
    x_bridge_e = x_en + 1.50  # M2 land east of en spine
    y_nb_jog = uhf_en[1] + 1.20  # above UHF en stub; below apron

    # en: west / north / east on M2
    metal_box(top, m2, uhf_en[0], uhf_en[1], x_en, uhf_en[1])
    metal_box(top, m2, x_en, uhf_en[1], x_en, vhf_en[1])
    metal_box(top, m2, x_en, vhf_en[1], vhf_en[0], vhf_en[1])

    # nb: north above en stub, west on M2 to bridge_e, M3 over en spine,
    # west spine + east on M2 to VHF
    metal_box(top, m2, uhf_nb[0], uhf_nb[1], uhf_nb[0], y_nb_jog)
    metal_box(top, m2, uhf_nb[0], y_nb_jog, x_bridge_e, y_nb_jog)
    via23(x_bridge_e, y_nb_jog)
    metal_box(top, m3, x_bridge_e, y_nb_jog, x_nb, y_nb_jog)
    via23(x_nb, y_nb_jog)
    metal_box(top, m2, x_nb, y_nb_jog, x_nb, vhf_nb[1])
    metal_box(top, m2, x_nb, vhf_nb[1], vhf_nb[0], vhf_nb[1])

    print(f"  tie en_lodiv via x={x_en:.2f} (lo_left={lo_left:.2f})",
          flush=True)
    print(
        f"  tie nbias via x={x_nb:.2f} jog_y={y_nb_jog:.2f} "
        f"M3 bridge {x_bridge_e:.2f}->{x_nb:.2f}",
        flush=True)

    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)
    shutil.copy2(gds + ".gz", os.path.join(OUT, f"{CELL}_fab.gds.gz"))
    shutil.copy2(gds, os.path.join(OUT, f"{CELL}_fab.gds"))

    summary = (
        "# P2.7.8f island pin-delta fix [GDS/TOOL]\n\n"
        f"Renamed parent v_x_r* texts: {n_ren}\n"
        f"en_lodiv M2 corridor x={x_en:.2f}; nbias M3 bridge over en "
        f"spine (x={x_bridge_e:.2f}->{x_nb:.2f}) at y={y_nb_jog:.2f}\n"
        f"UHF en {uhf_en} -> VHF en {vhf_en}\n"
        f"UHF nb {uhf_nb} -> VHF nb {vhf_nb}\n"
        "Refreshed synth_island.gds.gz and synth_island_fab.gds.gz.\n"
    )
    open(os.path.join(OUT, "summary_fix_island_pin_deltas.txt"), "w").write(
        summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
