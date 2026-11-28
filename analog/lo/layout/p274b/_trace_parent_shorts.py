#!/usr/bin/env python3
"""Parent-level metal flood including via *instances* [LVS]."""
from __future__ import annotations

import sys
from collections import defaultdict

import pya

sys.path.insert(0, ".")
import build_lo_uhf_top as B  # noqa: E402


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "buffer"
    B.build(stage)

    ly = pya.Layout()
    ly.read("out/lo_uhf_top.gds")
    tc = ly.cell(ly.cell_by_name("lo_uhf_top"))
    dbu = ly.dbu

    def layer_index(lnum, dt=0):
        for li in ly.layer_indices():
            info = ly.get_info(li)
            if info.layer == lnum and info.datatype == dt:
                return li
        return None

    # Collect shapes from top cell + direct child via-like instances only
    # (via cells are small; leaf cells are large — skip large instances)
    def collect(lnum, dt=0):
        li = layer_index(lnum, dt)
        r = pya.Region()
        if li is None:
            return r
        for s in tc.shapes(li).each():
            if s.is_box():
                r.insert(s.box)
            elif s.is_polygon():
                r.insert(s.polygon)
        # Instance shapes: only cells whose bbox is via-sized (< 2 µm)
        for inst in tc.each_inst():
            ci = inst.cell
            bb = inst.bbox()
            if bb.empty():
                continue
            w = (bb.right - bb.left) * dbu
            h = (bb.top - bb.bottom) * dbu
            if w > 2.0 or h > 2.0:
                continue  # leaf / big cell
            tr = inst.cplx_trans
            for s in ci.shapes(li).each():
                if s.is_box():
                    r.insert(s.box.transformed(tr))
                elif s.is_polygon():
                    r.insert(s.polygon.transformed(tr))
        return r

    m1 = collect(8, 0)
    m2 = collect(10, 0)
    m3 = collect(30, 0)
    m4 = collect(50, 0)
    # IHP via_stack pcells in this PDK: M1-M2 via=19, M2-M3 via=29, M3-M4 via=49
    v12 = collect(19, 0)
    v23 = collect(29, 0)
    v34 = collect(49, 0)

    print(
        f"areas M1={m1.area()*dbu*dbu:.1f} M2={m2.area()*dbu*dbu:.1f} "
        f"M3={m3.area()*dbu*dbu:.1f} M4={m4.area()*dbu*dbu:.1f}"
    )
    print(f"via counts V12={v12.count()} V23={v23.count()} V34={v34.count()}")

    class UF:
        def __init__(self):
            self.p = {}

        def find(self, x):
            self.p.setdefault(x, x)
            while self.p[x] != x:
                self.p[x] = self.p[self.p[x]]
                x = self.p[x]
            return x

        def union(self, a, b):
            ra, rb = self.find(a), self.find(b)
            if ra != rb:
                self.p[rb] = ra

    uf = UF()
    polys = []

    def add_layer(name, region):
        for p in region.merged().each():
            idx = len(polys)
            polys.append((name, pya.Region(p)))
            uf.find(idx)

    add_layer("M1", m1)
    add_layer("M2", m2)
    add_layer("M3", m3)
    add_layer("M4", m4)
    print("poly count", len(polys))

    def bridge(via_region, la, lb):
        n = 0
        if via_region.is_empty():
            return 0
        for v in via_region.merged().each():
            vr = pya.Region(v)
            hits_a = [
                i for i, (nm, rg) in enumerate(polys)
                if nm == la and not (rg & vr).is_empty()
            ]
            hits_b = [
                i for i, (nm, rg) in enumerate(polys)
                if nm == lb and not (rg & vr).is_empty()
            ]
            for a in hits_a:
                for b in hits_b:
                    uf.union(a, b)
                    n += 1
        return n

    print("bridges", bridge(v12, "M1", "M2"), bridge(v23, "M2", "M3"),
          bridge(v34, "M3", "M4"))

    pins = {}
    for li in ly.layer_indices():
        for s in tc.shapes(li).each():
            if s.is_text():
                t = s.text
                pins[t.string] = (t.x * dbu, t.y * dbu)
    print("pins:", {k: (round(v[0], 3), round(v[1], 3))
                    for k, v in sorted(pins.items())})

    def pin_roots(name):
        x, y = pins[name]
        box = pya.Region(pya.Box(
            int((x - 0.6) / dbu), int((y - 0.6) / dbu),
            int((x + 0.6) / dbu), int((y + 0.6) / dbu)))
        roots = set()
        for i, (nm, rg) in enumerate(polys):
            if not (rg & box).is_empty():
                roots.add(uf.find(i))
        return roots

    comp_pins = defaultdict(set)
    for name in pins:
        for root in pin_roots(name):
            comp_pins[root].add(name)

    print("\nMulti-pin parent components:")
    for _root, names in sorted(comp_pins.items(), key=lambda x: -len(x[1])):
        if len(names) > 1:
            print(" ", sorted(names))


if __name__ == "__main__":
    main()
