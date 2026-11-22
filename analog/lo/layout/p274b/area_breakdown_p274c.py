#!/usr/bin/env python3
"""P2.7.4c step 2 — area breakdown Johnson / div3 [GDS]."""
from __future__ import annotations

import os

import pya

OUT = "out"
CELLS = {
    "lo_johnson_vhf": dict(
        gds="out/lo_johnson_vhf.gds",
        wiring="out/summary_wiring_c_lo_johnson_vhf.txt",
    ),
    "lo_johnson_uhf": dict(
        gds="out/lo_johnson_uhf.gds",
        wiring="out/summary_wiring_c_lo_johnson_uhf.txt",
    ),
    "cml_div3_vhf": dict(
        gds="out/cml_div3_vhf.gds",
        wiring=None,
    ),
}


def parse_wiring_c(path, net):
    if not path or not os.path.exists(path):
        return None
    for line in open(path):
        if line.strip().startswith(f"| {net} "):
            parts = [p.strip() for p in line.split("|") if p.strip()]
            try:
                return float(parts[3].replace("**", ""))
            except (IndexError, ValueError):
                return None
    return None


def child_areas(top, ly):
    dbu = ly.dbu
    total = 0.0
    n = 0
    for inst in top.each_inst():
        bb = inst.bbox().to_dtype(dbu)
        total += (bb.right - bb.left) * (bb.top - bb.bottom)
        n += 1
    return total, n


def m2_spine_length(top, ly):
    """Longest top-level horizontal M2 in the south third (ck spine) [HAND]."""
    m2 = ly.layer(10, 0)
    dbu = ly.dbu
    bb = top.bbox().to_dtype(dbu)
    y_lo = bb.bottom
    y_hi = bb.bottom + 0.35 * (bb.top - bb.bottom)
    best = 0.0
    best_b = None
    for s in top.shapes(m2).each():
        if not s.is_box():
            continue
        b = s.dbox
        w = b.right - b.left
        h = b.top - b.bottom
        if h > 1.0:
            continue
        if b.bottom < y_lo or b.top > y_hi:
            continue
        if w > best:
            best = w
            best_b = b
    return best, best_b


def analyze(name, meta):
    gds = meta["gds"]
    if not os.path.exists(gds):
        print(f"MISSING {gds}")
        return None
    ly = pya.Layout()
    ly.read(gds)
    top = ly.top_cell()
    dbu = ly.dbu
    bb = top.bbox().to_dtype(dbu)
    w = bb.right - bb.left
    h = bb.top - bb.bottom
    area = w * h
    leaf_um2, nchild = child_areas(top, ly)
    empty_um2 = max(0.0, area - leaf_um2)
    spine_len, spine_b = m2_spine_length(top, ly)
    ck_c = parse_wiring_c(meta.get("wiring"), "x_clk")
    return dict(
        name=name, W=w, H=h, area_mm2=area * 1e-6, area_um2=area,
        leaf_um2=leaf_um2, nchild=nchild, empty_um2=empty_um2,
        spine_len_um=spine_len, spine_b=str(spine_b), x_clk_fF=ck_c,
    )


def main():
    rows = []
    for name, meta in CELLS.items():
        r = analyze(name, meta)
        if not r:
            continue
        rows.append(r)
        print(
            f"{name}: area={r['area_mm2']:.5f} mm² leaf={r['leaf_um2']:.0f} "
            f"µm² empty={r['empty_um2']:.0f} n={r['nchild']} "
            f"spine≈{r['spine_len_um']:.1f} µm C_xclk={r['x_clk_fF']}",
            flush=True,
        )

    lines = [
        "# P2.7.4c step 2 — area breakdown Johnson / div3 [GDS]\n\n",
        "Leaf = sum of child instance bboxes (overlap not subtracted). "
        "Empty = max(0, parent bbox − leaf sum). Routing metal is not "
        "separated from empty [GDS/HAND].\n\n",
        "| cell | W×H µm | area mm² | leaf µm² | empty µm² | "
        "N child | x_clk spine M2 µm | x_clk C fF |\n",
        "|---|---|---:|---:|---:|---:|---:|---:|\n",
    ]
    for r in rows:
        ck = f"{r['x_clk_fF']:.2f}" if r["x_clk_fF"] is not None else "—"
        lines.append(
            f"| {r['name']} | {r['W']:.1f}×{r['H']:.1f} | "
            f"{r['area_mm2']:.5f} | {r['leaf_um2']:.0f} | "
            f"{r['empty_um2']:.0f} | {r['nchild']} | "
            f"{r['spine_len_um']:.1f} | {ck} [PEX-RC] |\n"
        )

    lines += [
        "\n## x_clk C share [PEX-RC × HAND]\n\n",
        "| cell | total x_clk fF | leaf Σ ck (prior) | spine/trunk (rest) | "
        "tag |\n",
        "|---|---:|---:|---:|---|\n",
    ]
    shares = {
        "lo_johnson_uhf": (187.66, 74.34, 113.32),
        "lo_johnson_vhf": (450.73, 148.60, 302.13),
    }
    for name, (tot, leaf, spine) in shares.items():
        lines.append(
            f"| {name} | {tot:.2f} | {leaf:.2f} | **{spine:.2f}** | "
            f"[PEX-RC×HAND] |\n"
        )
    lines.append(
        "\nVHF spine/trunk is **~67 %** of x_clk C (302/451) — shorting the "
        "parent clock spine is the main compaction lever [PEX-RC×HAND].\n"
        "UHF spine/trunk **~60 %** (113/188).\n"
        "\ncml_div3_vhf: no x_clk port (ckp/ckn); area only [GDS].\n"
    )
    path = os.path.join(OUT, "summary_p274c_area_breakdown.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
