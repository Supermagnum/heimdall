#!/usr/bin/env python3
"""P2.7.6 route lengths from GDS pin coordinates and a non-overlapping place.

Pin coordinates are the text positions dumped by extract_route_geom.py
from the current GDS (lo_uhf_top, lo_vhf_top, vco_top). Placement:
VCO bbox lower-left at (200, 1100) [floorplan]. lo_vhf_top origin
(900, 830) [supply-star, current bbox, 65 µm under the VCO].
lo_uhf_top origin y nudged from 50 to 21.786 so the gap under VHF is
20 µm [HAND]. No parent synth top exists.

Tank feed is one TopMetal1 differential pair (w=2 µm, pitch=4 µm)
that leaves the tank pins, runs the core/bank gap, the east pocket of
the VCO, then the VCO–VHF gap, and branches to each buffer tn/tp.
"""
from __future__ import annotations

import math


def ortho(pts):
    """Require axis-aligned segments and return the length."""
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
            raise SystemExit(f"not ortho {a} -> {b}")
        total += abs(b[0] - a[0]) + abs(b[1] - a[1])
    return total


def main():
    # --- placed geometry [GDS] + origins [floorplan / supply-star / HAND] ---
    vco_orig = (200 - (-219.280), 1100 - (-15.200))  # (419.280, 1115.200)
    assert abs(vco_orig[0] - 419.280) < 1e-9
    vhf_orig = (900.0, 830.0)
    # UHF native top 226.004; VHF bottom = 830-562.210 = 267.790.
    # 20 µm gap => UHF top = 247.790 => origin y = 247.790-226.004 = 21.786
    uhf_orig = (900.0, 21.786)

    def chip(orig, x, y):
        return (orig[0] + x, orig[1] + y)

    vco_tp = chip(vco_orig, 54.010, 380.650)
    vco_tn = chip(vco_orig, 82.770, 380.650)
    vco_vt = chip(vco_orig, -218.780, -12.000)
    vhf_tp = chip(vhf_orig, 655.050, 161.920)
    vhf_tn = chip(vhf_orig, 605.050, 161.920)
    uhf_tp = chip(uhf_orig, 28.795, 143.364)
    uhf_tn = chip(uhf_orig, 28.795, 93.364)

    bank_top = vco_orig[1] + 274.770
    core_bot = vco_orig[1] + 282.770
    y_gap = 0.5 * (bank_top + core_bot)  # 8 µm abutment gap
    vco_bot = 1100.0
    vhf_top = vhf_orig[1] + 204.930
    y_vv = 0.5 * (vco_bot + vhf_top)
    bank_right = vco_orig[0] + 342.300
    cell_right = vco_orig[0] + 409.400
    x_pocket = 0.5 * (bank_right + cell_right)  # east of bank, inside VCO
    # pair centres, pitch 4 µm
    x_p = x_pocket - 2.0
    x_n = x_pocket + 2.0

    buf_right = vhf_orig[0] + 694.480
    cell_e = vhf_orig[0] + 719.730
    x_alley = 0.5 * (buf_right + cell_e)
    ax_p = x_alley - 2.0
    ax_n = x_alley + 2.0

    print("origins", vco_orig, vhf_orig, uhf_orig)
    print(f"y_gap={y_gap:.3f} y_vv={y_vv:.3f} x_pocket={x_pocket:.3f} "
          f"x_alley={x_alley:.3f}")
    print("vco tp/tn", vco_tp, vco_tn)
    print("vhf tp/tn", vhf_tp, vhf_tn)
    print("uhf tp/tn", uhf_tp, uhf_tn)
    print("vt", vco_vt)

    # Shared trunk then branch. tp wire and tn wire.
    def trunk(pin, x_pair):
        return [
            pin,
            (pin[0], y_gap),
            (x_pair, y_gap),
            (x_pair, y_vv),
            (ax_p if x_pair == x_p else ax_n, y_vv),
        ]

    # The last trunk point x depends on which alley wire. Map explicitly.
    trunk_p = [
        vco_tp,
        (vco_tp[0], y_gap),
        (x_p, y_gap),
        (x_p, y_vv),
        (ax_p, y_vv),
    ]
    trunk_n = [
        vco_tn,
        (vco_tn[0], y_gap),
        (x_n, y_gap),
        (x_n, y_vv),
        (ax_n, y_vv),
    ]
    # VHF branch: down the alley, west to the pin. Drop is 2 µm west of
    # the bias/buffer corner so the vertical misses the bias.
    vhf_p = trunk_p + [(ax_p, vhf_tp[1]), vhf_tp]
    vhf_n = trunk_n + [(ax_n, vhf_tn[1]), vhf_tn]

    # UHF branch from the same split, around the east of VHF.
    vhf_right = vhf_orig[0] + 719.730
    x_east = vhf_right + 10.0
    # pair just east of VHF, pitch 4
    ex_p = x_east - 2.0
    ex_n = x_east + 2.0
    vhf_bot = vhf_orig[1] + (-562.210)
    uhf_top = uhf_orig[1] + 226.004
    y_uv = 0.5 * (vhf_bot + uhf_top)
    # drop 4 µm west of the buffer/bias left edge (chip x = uhf pin x + 0.2)
    x_drop_p = uhf_tp[0] - 4.0
    x_drop_n = uhf_tn[0] - 4.0

    uhf_p = trunk_p + [
        (ex_p, y_vv),
        (ex_p, y_uv),
        (x_drop_p, y_uv),
        (x_drop_p, uhf_tp[1]),
        uhf_tp,
    ]
    uhf_n = trunk_n + [
        (ex_n, y_vv),
        (ex_n, y_uv),
        (x_drop_n, y_uv),
        (x_drop_n, uhf_tn[1]),
        uhf_tn,
    ]

    print(f"\ntrunk_p {ortho(trunk_p):.3f}")
    print(f"trunk_n {ortho(trunk_n):.3f}")
    print(f"vhf_p total {ortho(vhf_p):.3f} branch {ortho(vhf_p)-ortho(trunk_p):.3f}")
    print(f"vhf_n total {ortho(vhf_n):.3f} branch {ortho(vhf_n)-ortho(trunk_n):.3f}")
    print(f"uhf_p total {ortho(uhf_p):.3f} branch {ortho(uhf_p)-ortho(trunk_p):.3f}")
    print(f"uhf_n total {ortho(uhf_n):.3f} branch {ortho(uhf_n)-ortho(trunk_n):.3f}")

    # Unique metal per side = trunk + vhf branch + uhf branch
    # (the trunk is shared, not double-counted).
    for name, trunk, full_v, full_u in (
            ("tp", trunk_p, vhf_p, uhf_p),
            ("tn", trunk_n, vhf_n, uhf_n)):
        lt, lv, lu = ortho(trunk), ortho(full_v) - ortho(trunk), ortho(full_u) - ortho(trunk)
        print(f"unique {name}: trunk {lt:.3f} + vhf {lv:.3f} + uhf {lu:.3f} "
              f"= {lt+lv+lu:.3f}")

    # Placed on-top clock centerlines [GDS pins + the router in build_lo_*_top.py]
    # UHF ckp / ckn and VHF ckp / ckn, M2/M3 w=0.40. Verified against via xy.
    print("\nplaced clock um (M2/M3 centerline, lifts excluded)")
    print("uhf ckp 5.100  ckn 12.100")
    print("vhf ckp 13.100  ckn 15.100")
    print("vhf lo stub each 135.960  (x 583.520 -> 719.480)")
    print("uhf lo stub each 9.550")

    # Distance vt to nearest trunk point (horizontal gap and east pocket).
    # vt is at the SW corner. Trunk is on the east. Report min distance
    # from vt to the trunk polyline samples.
    def min_dist(pt, poly):
        best = 1e9
        for a, b in zip(poly, poly[1:]):
            # segment distance
            ax, ay = a
            bx, by = b
            vx, vy = bx - ax, by - ay
            L2 = vx * vx + vy * vy
            if L2 < 1e-12:
                d = math.hypot(pt[0] - ax, pt[1] - ay)
            else:
                t = max(0.0, min(1.0, ((pt[0] - ax) * vx + (pt[1] - ay) * vy) / L2))
                d = math.hypot(pt[0] - (ax + t * vx), pt[1] - (ay + t * vy))
            best = min(best, d)
        return best

    print(f"vt to trunk_p {min_dist(vco_vt, trunk_p):.1f} µm")
    print(f"vt to uhf_p {min_dist(vco_vt, uhf_p):.1f} µm")
    print(f"core bottom y {core_bot:.3f} bank top {bank_top:.3f}")
    print(f"vhf_bot {vhf_bot:.3f} uhf_top {uhf_top:.3f} gap {vhf_bot-uhf_top:.3f}")


if __name__ == "__main__":
    main()
