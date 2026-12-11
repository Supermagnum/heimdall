#!/usr/bin/env python3
"""Prove one P2.7.5a leaf: DRC + KLayout LVS + netgen + fingers."""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_DRC = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py"
PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
NETGEN_SETUP = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
DENSITY = {"AFil.g", "AFil.g1", "AFil.g2", "AFil.g3", "GFil.g",
           "M1.j", "M2.j", "M3.j", "M4.j", "M5.j", "M5.k",
           "M1Fil.h", "M2Fil.h", "M3Fil.h", "M4Fil.h", "M5Fil.h",
           "TM1.c", "TM2.c", "TM1.d", "TM2.d"}

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402


def run(cmd, log, timeout=1800):
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT,
                           timeout=timeout)
    print(f"  exit {r.returncode}; log {log}", flush=True)
    return r.returncode


def parse_violated(log_path):
    txt = open(log_path, errors="ignore").read()
    m = re.search(r"Violated rules are : (\{[^}]+\})", txt)
    if not m:
        return set()
    return set(re.findall(r"'([^']+)'", m.group(1)))


def fingers(gds, cell):
    """Sorted ng list. GDS drops pcell context, so count gate poly in each
    device instance (unique finger X). Pcell ng is used when it survived."""
    ly = pya.Layout()
    ly.read(gds)
    tc = ly.cell(cell)
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    ngs = []

    def gate_ng(c):
        xs = set()
        for s in c.shapes(poly).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(dbu)
            if b.height() < 0.4 or b.width() > 3.0:
                continue
            xs.add(round(0.5 * (b.left + b.right), 3))
        return len(xs)

    def walk(c):
        # Assembled parents instantiate pll_cp_*, pll_rr_*, and pll_pfd_*
        # leaves. Strap poly on those cells is not a device; keep walking
        # to the MOS instances.
        if c.name.startswith(("pll_cp", "pll_rr", "pll_pfd")):
            for inst in c.each_inst():
                walk(inst.cell)
            return
        if c.is_pcell_variant():
            pd = c.pcell_parameters_by_name()
            if "ng" in pd:
                ngs.append(int(pd["ng"]))
                return
        n = gate_ng(c)
        if n:
            ngs.append(n)
            return
        for inst in c.each_inst():
            walk(inst.cell)

    for inst in tc.each_inst():
        walk(inst.cell)
    return sorted(ngs)


def render(cell):
    py = os.path.join(OUT, f"_klayout_shot_{cell}.py")
    open(py, "w").write(
        "import pya, os\n"
        "gds = os.path.join(out, name + '.gds')\n"
        "ly = pya.Layout(); ly.read(gds)\n"
        "bb = ly.top_cell().bbox()\n"
        "lv = pya.LayoutView(); lv.show_layout(ly, False); lv.max_hier(); "
        "lv.zoom_fit()\n"
        "png = os.path.join(out, name + '.png')\n"
        "try:\n"
        "    lv.save_image(png, 1600, 1200)\n"
        "except Exception as e:\n"
        "    open(os.path.join(out, name + '_png_err.txt'), 'w').write(str(e))\n"
        "w = max(bb.width(), 1); h = max(bb.height(), 1)\n"
        "scale = min(780.0 / w, 560.0 / h); ow, oh = w * scale, h * scale\n"
        "open(os.path.join(out, name + '.svg'), 'w').write(\n"
        "    f'<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"800\" "
        "height=\"600\">'\n"
        "    f'<rect x=\"10\" y=\"20\" width=\"{ow:.1f}\" height=\"{oh:.1f}\" '\n"
        "    f'fill=\"none\" stroke=\"black\" stroke-width=\"1\"/>'\n"
        "    f'<text x=\"10\" y=\"14\" font-size=\"12\">{name} bbox {bb} "
        "dbu</text></svg>\\n')\n"
        "print('rendered', name, 'bbox', bb)\n"
    )
    run(["klayout", "-b", "-r", py, "-rd", f"out={OUT}", "-rd", f"name={cell}"],
        os.path.join(OUT, f"render_{cell}.log"), timeout=120)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", required=True)
    ap.add_argument("--expect-ng", default="",
                    help="comma-separated expected sorted ng list")
    args = ap.parse_args()
    cell = args.cell
    expect = sorted(int(x) for x in args.expect_ng.split(",") if x.strip()) \
        if args.expect_ng else None

    gds = os.path.join(OUT, f"{cell}.gds")
    spice = os.path.join(OUT, f"{cell}.spice")
    lines = [f"# Prove {cell} [TOOL]\n\n"]

    drc_dir = os.path.join(OUT, f"drc_{cell}")
    os.makedirs(drc_dir, exist_ok=True)
    run(["python3", PDK_DRC, f"--path={gds}", f"--topcell={cell}",
         "--minimum_drc", f"--run_dir={drc_dir}", "--mp=2"],
        os.path.join(OUT, f"drc_{cell}.log"))
    rules = parse_violated(os.path.join(OUT, f"drc_{cell}.log"))
    non_d = sorted(rules - DENSITY)
    drc_ok = len(non_d) == 0
    lines.append(f"- DRC non-density: {non_d or 'none'} → "
                 f"**{'PASS' if drc_ok else 'FAIL'}** [TOOL]\n")

    lvs_dir = os.path.join(OUT, f"lvs_{cell}")
    os.makedirs(lvs_dir, exist_ok=True)
    run(["python3", PDK_LVS, f"--layout={gds}", f"--netlist={spice}",
         f"--topcell={cell}", f"--run_dir={lvs_dir}",
         "--disable_tap_extraction", "--ignore_top_ports_mismatch",
         "--combine_devices", "--top_lvl_pins"],
        os.path.join(OUT, f"lvs_klayout_{cell}.log"))
    kl = open(os.path.join(OUT, f"lvs_klayout_{cell}.log"),
              errors="ignore").read()
    outcomes = re.findall(
        r"Outcome\s+\|\s+Comparison mode:\s+(PASS|FAIL)", kl)
    if outcomes:
        kl_ok = outcomes[-1] == "PASS"
    else:
        kl_ok = "Congratulations! Netlists match" in kl
    lines.append(f"- KLayout LVS → **{'PASS' if kl_ok else 'FAIL'}** [TOOL]\n")

    ext = os.path.join(lvs_dir, f"{cell}_extracted.cir")
    if not os.path.exists(ext):
        for root, _, files in os.walk(lvs_dir):
            for f in files:
                if f.endswith("_extracted.cir"):
                    ext = os.path.join(root, f)
    ng_ok = False
    if ext and os.path.exists(ext):
        # File paths in the lvs pair. `readnet` + `{cell spice}` collapses
        # both files into one netlist ("Cannot compare") on this netgen.
        tcl = os.path.join(OUT, f"netgen_{cell}.tcl")
        log_ng = os.path.join(OUT, f"netgen_{cell}.log")
        json_out = os.path.join(OUT, f"netgen_{cell}.json")
        open(tcl, "w").write(
            f"puts \"NETGEN {cell}\"\n"
            f"lvs {{{spice} {cell}}} {{{ext} {cell}}} "
            f"{NETGEN_SETUP} {json_out}\n"
        )
        run(["netgen", "-batch", "source", tcl], log_ng)
        ngt = open(log_ng, errors="ignore").read() if os.path.exists(log_ng) else ""
        ng_ok = ("Final result: Circuits match uniquely"
                 in ngt) or ("Circuits match uniquely." in ngt)
        if not ng_ok:
            ng_ok = "circuits match uniquely" in ngt.lower()
    lines.append(f"- netgen LVS → **{'PASS' if ng_ok else 'FAIL'}** [TOOL]\n")

    ngs = fingers(gds, cell)
    if expect is not None:
        f_ok = ngs == expect
        lines.append(f"- fingers got={ngs} expect={expect} → "
                     f"**{'PASS' if f_ok else 'FAIL'}** [GDS]\n")
    else:
        f_ok = True
        lines.append(f"- fingers got={ngs} (no expect) [GDS]\n")

    try:
        render(cell)
    except Exception as e:
        lines.append(f"- render: {e}\n")

    ok = drc_ok and kl_ok and ng_ok and f_ok
    lines.append(f"\n**{'PASS' if ok else 'FAIL'}** overall\n")
    open(os.path.join(OUT, f"summary_prove_{cell}.txt"), "w").write(
        "".join(lines))
    print("".join(lines), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
