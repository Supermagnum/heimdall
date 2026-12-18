#!/usr/bin/env python3
"""P3.8j — Diagnose KLayout extract mega-merge vs M2/M3 flood isolation.

1) All-layer flood: Activ, Poly, Cont, M1, Via1, M2, Via2, M3
2) Optional: rebuild with STREET gap / strip-or-uniquify child labels; re-LVS

IHP SG13G2: Cont=6/0, Via1=19/0, Via2=29/0, M1=8/0, M2=10/0, M3=30/0,
Activ=1/0, Poly=5/0. Pin text often 10/25.
"""
from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)

import pya  # noqa: E402


LAYERS = {
    "Activ": (1, 0),
    "Poly": (5, 0),
    "Cont": (6, 0),
    "M1": (8, 0),
    "Via1": (19, 0),
    "M2": (10, 0),
    "Via2": (29, 0),
    "M3": (30, 0),
}
# Conductor stack for connectivity (ordered for reporting)
STACK = ["Activ", "Poly", "Cont", "M1", "Via1", "M2", "Via2", "M3"]
VIAS = {"Cont", "Via1", "Via2"}
METALS = {"Activ", "Poly", "M1", "M2", "M3"}


def load_pins(path: str) -> dict[str, tuple[float, float]]:
    out = {}
    with open(path) as fh:
        for line in fh:
            n, xs, ys = line.split()
            out[n] = (float(xs), float(ys))
    return out


def region(ly, top, name: str) -> pya.Region:
    layer, dt = LAYERS[name]
    return pya.Region(top.begin_shapes_rec(ly.layer(layer, dt)))


def seed_box(dbu, x, y, r=0.6) -> pya.Region:
    return pya.Region(
        pya.Box(pya.DBox(x - r, y - r, x + r, y + r).to_itype(dbu))
    )


def flood_all(ly, top, pins: dict) -> dict[str, list[str]]:
    """Grow through all conducting layers; report which top pins share a net."""
    dbu = ly.dbu
    regs = {n: region(ly, top, n) for n in STACK}
    results = {}
    for pname, (px, py) in pins.items():
        # seed on any metal that covers the pin
        cur = {n: pya.Region() for n in STACK}
        seed = seed_box(dbu, px, py)
        for n in METALS:
            cur[n] = regs[n].interacting(seed)
        for _ in range(200):
            changed = False
            # vias touching current metals
            # Cont bridges Activ/Poly <-> M1
            cont = regs["Cont"].interacting(cur["Activ"] + cur["Poly"] + cur["M1"])
            if cont.area() != cur["Cont"].area():
                cur["Cont"] = cont
                changed = True
            a = regs["Activ"].interacting(cur["Activ"] + cont)
            p = regs["Poly"].interacting(cur["Poly"] + cont)
            m1 = regs["M1"].interacting(cur["M1"] + cont)
            # Via1 bridges M1 <-> M2
            v1 = regs["Via1"].interacting(cur["M1"] + cur["M2"] + m1)
            if v1.area() != cur["Via1"].area():
                cur["Via1"] = v1
                changed = True
            m1 = regs["M1"].interacting(m1 + v1)
            m2 = regs["M2"].interacting(cur["M2"] + v1)
            # Via2 bridges M2 <-> M3
            v2 = regs["Via2"].interacting(m2 + cur["M3"])
            if v2.area() != cur["Via2"].area():
                cur["Via2"] = v2
                changed = True
            m2 = regs["M2"].interacting(m2 + v2)
            m3 = regs["M3"].interacting(cur["M3"] + v2)
            for key, val in (
                ("Activ", a), ("Poly", p), ("M1", m1), ("M2", m2), ("M3", m3),
            ):
                if val.area() != cur[key].area():
                    cur[key] = val
                    changed = True
            if not changed:
                break
        hit = []
        for qn, (qx, qy) in pins.items():
            s = seed_box(dbu, qx, qy)
            if any(cur[n].interacting(s).area() > 0 for n in METALS):
                hit.append(qn)
        results[pname] = sorted(hit)
    return results


def flood_m2_only(ly, top, pins: dict) -> dict[str, list[str]]:
    """Prior P3.8i check: M2 + Via2 + M3 only (Via2=29)."""
    dbu = ly.dbu
    r2 = region(ly, top, "M2")
    r3 = region(ly, top, "M3")
    v2 = region(ly, top, "Via2")
    out = {}
    for pname, (px, py) in pins.items():
        seed = seed_box(dbu, px, py)
        cur2 = r2.interacting(seed)
        cur3 = pya.Region()
        for _ in range(100):
            v = v2.interacting(cur2)
            n3 = r3.interacting(v + cur3)
            v = v2.interacting(n3)
            n2 = r2.interacting(v + cur2)
            if n2.area() == cur2.area() and n3.area() == cur3.area():
                break
            cur2, cur3 = n2, n3
        hit = []
        for qn, (qx, qy) in pins.items():
            s = seed_box(dbu, qx, qy)
            if cur2.interacting(s).area() > 0 or cur3.interacting(s).area() > 0:
                hit.append(qn)
        out[pname] = sorted(hit)
    return out


def list_child_pin_texts(ly) -> list[tuple[str, str, int, int]]:
    rows = []
    for cell in ly.each_cell():
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.datatype not in (2, 25):
                continue
            for s in cell.shapes(li).each():
                if s.is_text():
                    rows.append(
                        (cell.name, s.text.string, info.layer, info.datatype)
                    )
    return rows


def strip_or_unique_labels(gds_in: str, gds_out: str, mode: str) -> None:
    """mode=strip: remove child pin texts; unique: rename to cell_pin."""
    ly = pya.Layout()
    ly.read(gds_in)
    kill = {"rin", "out", "ga", "gb", "gnd", "att_in", "rf_out",
            "g0", "g1", "vr_ana2"}
    for cell in ly.each_cell():
        if cell.name == "rx_lna_att":
            continue
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.datatype not in (2, 25):
                continue
            to_del = []
            to_add = []
            for s in cell.shapes(li).each():
                if not s.is_text():
                    continue
                t = s.text.string
                if t not in kill and not any(
                    t.startswith(p + "_") for p in kill
                ):
                    continue
                if mode == "strip":
                    to_del.append(s)
                else:
                    # uniquify: cellname_oldname
                    nt = f"{cell.name}_{t}"
                    to_del.append(s)
                    to_add.append((s.text_dtrans, nt))
            for s in to_del:
                cell.shapes(li).erase(s)
            for tr, nt in to_add:
                cell.shapes(li).insert(pya.DText(nt, tr))
    ly.write(gds_out)
    print(f"wrote {gds_out} mode={mode}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gds", default=os.path.join(OUT, "rx_lna_att.gds"))
    ap.add_argument("--pins", default=os.path.join(OUT, "rx_lna_att_pins.txt"))
    ap.add_argument("--labels", choices=("none", "strip", "unique"),
                    default="none")
    args = ap.parse_args()

    gds = args.gds
    if args.labels != "none":
        out_gds = os.path.join(
            OUT, f"rx_lna_att_lab_{args.labels}.gds")
        strip_or_unique_labels(gds, out_gds, args.labels)
        gds = out_gds

    ly = pya.Layout()
    ly.read(gds)
    top = ly.top_cell()
    pins = load_pins(args.pins)

    print(f"## GDS `{os.path.basename(gds)}` top={top.name}", flush=True)
    print("### Child pin texts (layer/dt)", flush=True)
    for row in list_child_pin_texts(ly)[:40]:
        print(f"  {row[0]} {row[1]} {row[2]}/{row[3]}", flush=True)

    print("\n### M2+Via2+M3 flood (corrected Via2=29)", flush=True)
    for k, v in flood_m2_only(ly, top, pins).items():
        print(f"  {k} -> {v}", flush=True)

    print("\n### All-layer flood (Activ/Poly/Cont/M1/Via1/M2/Via2/M3)", flush=True)
    allf = flood_all(ly, top, pins)
    for k, v in allf.items():
        print(f"  {k} -> {v}", flush=True)

    merged = any(len(v) > 1 for v in allf.values())
    print(
        f"\nall-layer merge: {'YES' if merged else 'NO'}",
        flush=True,
    )
    return 0 if not merged else 1


if __name__ == "__main__":
    raise SystemExit(main())
