#!/usr/bin/env python3
"""P2.7.4c — Magic RC wiring C for lo_uhf_top (y/x_clk + LO phases) [PEX-RC]."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
sys.path.insert(0, HERE)
import wiring_c_method as W  # noqa: E402

CELL = "lo_uhf_top"
# y and x_clk are one net in sch/layout; Magic may keep either name [SCH/LVS].
INTEREST = (
    "x_clk", "y",
    "x_p0", "x_p1", "x_p2", "x_p3",
    "ckp", "ckn",
    "gnd",
)
Y_GATE_FF = 240.0  # UHF assembled y/x_clk [HAND / decisions]
# UHF LO at mixer ~480 MHz max; edge ~50 ps used for Δφ HAND estimate
F_LO_HZ = 480e6
T_EDGE_S = 50e-12
IQ_GATE_DEG = 0.46


def stamp_xclk_label(gds: str) -> None:
    """Name the internal y↔x_clk net for Magic (PEX GDS only) [TOOL].

    Child pin texts are stripped at assemble time. Re-read leaf pin coords,
    apply the same placement as the top, and stamp x_clk on the john x_clk
    pin metal so Magic binds the joined net.
    """
    sys.path[:0] = [
        "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
        "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
        "pycell4klayout-api/source/python",
        HERE,
    ]
    import pya  # noqa: WPS433
    import pin_face as PF  # noqa: WPS433

    def leaf_pins(path: str, cell: str) -> dict:
        src = pya.Layout()
        src.read(path)
        c = src.cell(src.cell_by_name(cell))
        li = src.layer(8, 25)
        out = {}
        for s in c.shapes(li).each():
            if s.is_text():
                out[s.text.string] = (
                    s.text_dtrans.disp.x, s.text_dtrans.disp.y)
        return out

    ly = pya.Layout()
    ly.read(gds)
    top = ly.cell(ly.cell_by_name(CELL))
    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    john_inst = None
    for inst in top.each_inst():
        if inst.cell.name == "lo_johnson_uhf":
            john_inst = inst
            break
    if john_inst is None:
        raise SystemExit("stamp_xclk_label: no lo_johnson_uhf instance")
    jgds = os.path.join(OUT, "lo_johnson_uhf.gds")
    if not os.path.isfile(jgds) and os.path.isfile(jgds + ".gz"):
        import gzip
        with gzip.open(jgds + ".gz", "rb") as z, open(jgds, "wb") as f:
            shutil.copyfileobj(z, f)
    jpins = leaf_pins(jgds, "lo_johnson_uhf")
    if "x_clk" not in jpins:
        raise SystemExit("stamp_xclk_label: leaf missing x_clk pin text")
    px, py = jpins["x_clk"]
    # dcplx_trans is in µm; cplx_trans×DPoint wrongly yields dbu-scale coords
    pt = john_inst.dcplx_trans * pya.DPoint(px, py)
    x, y = pt.x, pt.y
    PF.place_pin(top, m1, m1pin, m1txt, x, y, "x_clk")
    ly.write(gds)
    print(f"stamped x_clk label at ({x:.3f},{y:.3f})", flush=True)


def run_magic() -> str:
    pex = os.path.join(OUT, f"pex_{CELL}")
    gds_src = os.path.join(OUT, f"{CELL}.gds")
    if not os.path.exists(gds_src):
        raise SystemExit(f"missing {gds_src}")
    os.makedirs(pex, exist_ok=True)
    gds = os.path.join(pex, f"{CELL}.gds")
    shutil.copy2(gds_src, gds)
    stamp_xclk_label(gds)
    spice = os.path.join(pex, f"{CELL}.pex.spice")
    tcl = os.path.join(pex, "pex.tcl")
    open(tcl, "w").write(f"""
crashbackups stop
drc off
gds read {gds}
load {CELL}
select top cell
flatten {CELL}_flat
load {CELL}_flat
cellname delete {CELL}
cellname rename {CELL}_flat {CELL}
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
    ext = os.path.join(pex, f"{CELL}.ext")
    print(f"magic exit={r.returncode} ext={os.path.exists(ext)}", flush=True)
    if r.returncode != 0 or not os.path.exists(ext):
        raise SystemExit("Magic PEX failed")
    return ext


def main() -> int:
    ext = run_magic()
    # Prefer whichever of y/x_clk Magic bound; alias both to the live root
    rows = W.wiring_per_net(ext, INTEREST)
    y_name = None
    for cand in ("x_clk", "y"):
        if rows.get(cand, {}).get("bound"):
            y_name = cand
            break
    if y_name is None:
        # try unbound with non-zero C
        for cand in ("x_clk", "y"):
            if rows.get(cand, {}).get("wire_ff", 0) > 0:
                y_name = cand
                break

    lines = [
        f"# {CELL} wiring C — substrate + coupling [PEX-RC]\n\n",
        W.METHOD_BLURB,
        "\n",
        "| net | substrate | coupling | wiring C | unit | tag | note |\n",
        "|---|---:|---:|---:|---|---|---|\n",
    ]
    for p in INTEREST:
        r = rows.get(p)
        if r is None:
            lines.append(f"| {p} | — | — | — | fF | [PEX-RC] | missing |\n")
            continue
        note = r.get("note") or ("bound" if r.get("bound") else "unbound")
        lines.append(
            f"| {p} | {r['sub_ff']:.3f} | {r['coup_ff']:.3f} | "
            f"**{r['wire_ff']:.3f}** | fF | [PEX-RC] | {note} |\n"
        )

    cy = rows[y_name]["wire_ff"] if y_name else float("nan")
    y_pass = y_name is not None and cy <= Y_GATE_FF
    lines.append(
        f"\n## y / x_clk gate\n\n"
        f"- Magic net name used: **{y_name}** [PEX-RC]\n"
        f"- C(y/x_clk) = **{cy:.2f} fF** [PEX-RC] vs ≤ **{Y_GATE_FF:.0f} fF** "
        f"→ **{'PASS' if y_pass else 'FAIL'}**\n"
    )
    if not y_pass and y_name is not None:
        lines.append(
            f"- Over budget by **{cy - Y_GATE_FF:.2f} fF**; compaction needed "
            f"before accept [PEX-RC].\n"
        )

    phases = ["x_p0", "x_p1", "x_p2", "x_p3"]
    pcs = [rows[p]["wire_ff"] for p in phases]
    c_nom = sum(pcs) / len(pcs)
    c_max, c_min = max(pcs), min(pcs)
    d_c = c_max - c_min
    t_lo = 1.0 / F_LO_HZ
    # Δφ ≈ 180° × (ΔC / C_nom) × (t_edge / T_lo) [HAND]
    d_phi = 180.0 * (d_c / c_nom) * (T_EDGE_S / t_lo) if c_nom > 0 else float("nan")
    phi_pass = d_phi <= IQ_GATE_DEG
    lines.append(
        "\n## LO phase outputs\n\n"
        f"| phase | wiring C | unit | tag |\n"
        f"|---|---:|---|---|\n"
    )
    for p, c in zip(phases, pcs):
        lines.append(f"| {p} | **{c:.3f}** | fF | [PEX-RC] |\n")
    lines.append(
        f"\n- C_nom = **{c_nom:.3f} fF**, |ΔC|_max = **{d_c:.3f} fF** "
        f"(|ΔC|/C = **{100 * d_c / c_nom:.2f} %**) [PEX-RC]\n"
        f"- Estimated Δφ = 180° × (ΔC/C_nom) × (t_edge/T_lo) with "
        f"t_edge=**{T_EDGE_S * 1e12:.0f} ps**, f_LO=**{F_LO_HZ / 1e6:.0f} MHz** "
        f"→ **{d_phi:.3f}°** [HAND] vs I/Q ≤ **{IQ_GATE_DEG}°** → "
        f"**{'PASS' if phi_pass else 'FAIL'}**\n"
    )

    path = os.path.join(OUT, f"summary_wiring_c_{CELL}.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)

    if not y_pass:
        return 2
    if not phi_pass:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
