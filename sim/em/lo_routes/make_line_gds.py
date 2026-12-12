#!/usr/bin/env python3
"""Straight TopMetal1 line for Palace, same port style as tapped L2n0.

Port rectangles (layers 201 and 202, purpose 0) sit on the trace.
The solver treats them as vertical ports SUBGND -> TopMetal1.
Length and width are the tank-feed cross-section (w = 2 µm [HAND],
the island tn/tp rule). This GDS is a uniform sample, not the
floorplan polyline.
"""
import os
import sys

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
L_UM = float(sys.argv[1]) if len(sys.argv) > 1 else 400.0
W_UM = 2.0
# gds2palace via-ports (direction z) turn the GDS rectangle into a
# vertical sheet at xmin, spanning y, when size_y > size_x. The sheet
# must cross the trace (normal along +x) or the ports do not launch
# into the line. Same SUBGND->TopMetal1 port as tapped L2n0.


def um(layout, u):
    return int(round(u / layout.dbu))


def box(layout, cell, layer, x0, y0, x1, y1):
    cell.shapes(layer).insert(pya.Box(
        um(layout, x0), um(layout, y0), um(layout, x1), um(layout, y1)))


def main():
    ly = pya.Layout()
    ly.dbu = 0.001
    top = ly.create_cell("lo_tm1_line")
    tm1 = ly.layer(126, 0)
    gnd = ly.layer(210, 0)  # SUBGND, same layer as tapped L2n0
    p1 = ly.layer(201, 0)
    p2 = ly.layer(202, 0)
    h = 0.5 * W_UM
    box(ly, top, tm1, 0.0, -h, L_UM, h)
    # Return plane under the trace. L2n0 ports do not transmit without it.
    box(ly, top, gnd, -30.0, -40.0, L_UM + 30.0, 40.0)
    # size_y > size_x so the via-port sheet sits at xmin, normal +x.
    box(ly, top, p1, 0.0, -6.0, 4.0, 6.0)
    box(ly, top, p2, L_UM, -6.0, L_UM + 4.0, 6.0)
    tag = f"{L_UM:.0f}"
    out = os.path.join(HERE, f"lo_tm1_line_{tag}.gds")
    ly.write(out)
    print(f"wrote {out} L={L_UM} w={W_UM}")


if __name__ == "__main__":
    main()
