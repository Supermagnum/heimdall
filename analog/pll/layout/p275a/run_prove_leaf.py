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
# Moscap bulk_port is a derived layer; stock PDK only soft-connects it via
# TEXT-63 NW*/SUB*. Real Cont+M1 taps need metal1_con soft-connect so
# Metal1 pin text names the bulk [decisions 2026-12-13].
MOSCAP_LVS = os.path.join(
    os.path.abspath(os.path.join(HERE, "..", "..", "..", "vco",
                                 "layout", "p27_vr_lo")),
    "lvs_moscap_metal_bulk.py",
)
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


def _alias_port(p):
    """SUB → gnd only for real substrate taps [decisions 2026-12-13].

    NW → vdd is forbidden: moscap_p must have a real n+→vdd tap and
    Metal1 pin text, not a TEXT-63 NW label + equate.
    """
    if re.fullmatch(r"SUB(?:\$\d+)?", p):
        return "gnd"
    return p


# Prefer shared lvsdb arbiter when the module is importable (container).
try:
    _VR = os.path.abspath(os.path.join(
        HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
    if _VR not in sys.path:
        sys.path.insert(0, _VR)
    from lvs_sub_alias import (  # noqa: E402
        find_lvsdb as _find_lvsdb,
        klayout_pass_from_lvsdb as _klayout_pass_from_lvsdb,
    )
except Exception:  # pragma: no cover
    _find_lvsdb = None
    _klayout_pass_from_lvsdb = None


def alias_sub_to_gnd(txt):
    """SUB / SUB$n → gnd. Does not map NW → vdd [decisions 2026-12-13]."""
    out = []
    for ln in txt.splitlines():
        s = ln.lstrip()
        if s.upper().startswith(".SUBCKT"):
            parts = ln.split()
            head = parts[:2]
            ports = []
            for p in parts[2:]:
                p2 = _alias_port(p)
                if p2 not in ports:
                    ports.append(p2)
            ln = " ".join(head + ports)
        else:
            ln = re.sub(r"(?<![\w.])SUB(?:\$\d+)?(?![\w])", "gnd", ln)
        out.append(ln)
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")


def _for_netgen(txt):
    """rhigh and moscap compare as X. cap_cmim stays C (OTA already proved)."""
    out = []
    for ln in txt.splitlines():
        s = ln.lstrip()
        pad = ln[:len(ln) - len(s)]
        if s.startswith("R") and " rhigh " in f" {s} ":
            ln = pad + "X" + s[1:]
        elif s[:1] in ("C", "X") and (
                " sg13_moscap_n " in f" {s} " or " sg13_moscap_p " in f" {s} "):
            if s.startswith("C"):
                ln = pad + "X" + s[1:]
        out.append(ln)
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")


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
            # A finger is a short poly bar. L > 3 µm is still one finger;
            # a tall bus is not.
            if b.height() < 0.4:
                continue
            if b.width() > 3.0 and b.height() > 1.2:
                continue
            xs.add(round(0.5 * (b.left + b.right), 3))
        return len(xs)

    def walk(c):
        # Assembled parents instantiate pll_cp_*, pll_rr_*, and pll_pfd_*
        # leaves. Strap poly on those cells is not a device; keep walking
        # to the MOS instances.
        low = c.name.lower()
        if any(s in low for s in ("rhigh", "moscap", "cmim", "mim")):
            return
        # Strap poly on assembled pll_* cells is not a device.
        if c.name.startswith("pll_"):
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
    spice_txt = open(spice).read()
    moscap = "sg13_moscap" in spice_txt
    # Prefer the metal-bulk deck for moscap leaves so Cont+M1 taps name
    # bulk via Metal1 pin text (no TEXT-63 NW/SUB).
    lvs_runner = MOSCAP_LVS if moscap and os.path.isfile(MOSCAP_LVS) else PDK_LVS
    run(["python3", lvs_runner, f"--layout={gds}", f"--netlist={spice}",
         f"--topcell={cell}", f"--run_dir={lvs_dir}",
         "--disable_tap_extraction", "--ignore_top_ports_mismatch",
         "--combine_devices", "--top_lvl_pins"],
        os.path.join(OUT, f"lvs_klayout_{cell}.log"))
    # Arbiter is the lvsdb, not the PDK Status/Outcome table
    # [decisions 2026-12-13 synth_top unique LVS].
    def _kl_ok_from_dir(d):
        if _find_lvsdb is None or _klayout_pass_from_lvsdb is None:
            return None, "no lvsdb helper"
        path = _find_lvsdb(d)
        if not path:
            return None, f"no lvsdb in {d}"
        ok, detail = _klayout_pass_from_lvsdb(path)
        return ok, f"{os.path.basename(path)}: {detail}"

    kl_ok, kl_detail = _kl_ok_from_dir(lvs_dir)
    if kl_ok is None:
        # Fallback only if lvsdb missing (should not happen on a real run).
        kl = open(os.path.join(OUT, f"lvs_klayout_{cell}.log"),
                  errors="ignore").read()
        kl_ok = "Congratulations! Netlists match" in kl and \
            "ERROR : Netlists don't match" not in kl.split(
                "Congratulations! Netlists match")[-1]
        kl_detail = "log fallback (no lvsdb)"
    ext = os.path.join(lvs_dir, f"{cell}_extracted.cir")
    if not os.path.exists(ext):
        for root, _, files in os.walk(lvs_dir):
            for f in files:
                if f.endswith("_extracted.cir") and "dummy" not in f.lower():
                    ext = os.path.join(root, f)
    ext_txt = open(ext, errors="ignore").read() if ext and os.path.exists(ext) else ""
    moscap = moscap or ("sg13_moscap" in ext_txt)

    def _snap_w1998(txt: str) -> str:
        # Extract often snaps 20u → 19.98u; normalize both sides [TOOL].
        out = []
        for ln in txt.splitlines():
            if ln.lstrip().startswith("*"):
                out.append(ln)
                continue
            ln2 = re.sub(r"\b([Ww]=)19\.98u\b", r"\g<1>20u", ln)
            ln2 = re.sub(r"\b([Ww]=)19\.98\b", r"\g<1>20", ln2)
            out.append(ln2)
        return "\n".join(out) + ("\n" if txt.endswith("\n") else "")

    # If first compare fails, retry layout_netlist with W snap + optional
    # SUB alias (lvsdb arbiter). Covers rip CK/CKB/VDD from 19.98 vs 20
    # [P2.7.8q].
    if ext and os.path.exists(ext) and not kl_ok:
        import shutil
        prep_ext = _snap_w1998(ext_txt)
        if moscap and re.search(r"(?<![\w.])SUB(?:\$\d+)?(?![\w])", prep_ext):
            prep_ext = alias_sub_to_gnd(prep_ext)
        prep_sch = _snap_w1998(spice_txt)
        ext_kl = os.path.join(OUT, f"{cell}_extracted_klayout.cir")
        sp_kl = os.path.join(OUT, f"{cell}_klayout.spice")
        open(ext_kl, "w").write(prep_ext)
        open(sp_kl, "w").write(prep_sch)
        alias_dir = os.path.join(OUT, f"lvs_{cell}_alias")
        if os.path.isdir(alias_dir):
            shutil.rmtree(alias_dir)
        os.makedirs(alias_dir, exist_ok=True)
        run(["python3", PDK_LVS, f"--layout_netlist={ext_kl}",
             f"--netlist={sp_kl}", f"--topcell={cell}",
             f"--run_dir={alias_dir}",
             "--ignore_top_ports_mismatch", "--combine_devices",
             "--top_lvl_pins"],
            os.path.join(OUT, f"lvs_klayout_{cell}_alias.log"))
        a_ok, a_detail = _kl_ok_from_dir(alias_dir)
        if a_ok is not None:
            kl_ok, kl_detail = a_ok, a_detail + " (W-snap prep)"
        if moscap:
            ext_txt = alias_sub_to_gnd(ext_txt) if re.search(
                r"(?<![\w.])SUB(?:\$\d+)?(?![\w])", ext_txt) else ext_txt
            ext = os.path.join(OUT, f"{cell}_extracted_sub_as_gnd.cir") \
                if "SUB" in ext_txt.upper() else ext
            if ext.endswith("_sub_as_gnd.cir"):
                open(ext, "w").write(ext_txt)
    lines.append(
        f"- KLayout LVS → **{'PASS' if kl_ok else 'FAIL'}** "
        f"({kl_detail}) [TOOL]\n")

    ng_ok = False
    if ext and os.path.exists(ext):
        # File paths in the lvs pair. `readnet` + `{cell spice}` collapses
        # both files into one netlist ("Cannot compare") on this netgen.
        sp_ng, ex_ng = spice, ext
        if (" rhigh " in spice_txt) or moscap:
            sp_ng = os.path.join(OUT, f"{cell}_netgen.spice")
            ex_ng = os.path.join(OUT, f"{cell}_extracted_netgen.cir")
            open(sp_ng, "w").write(_for_netgen(
                alias_sub_to_gnd(spice_txt) if moscap else spice_txt))
            open(ex_ng, "w").write(_for_netgen(
                alias_sub_to_gnd(ext_txt) if moscap else ext_txt))
        tcl = os.path.join(OUT, f"netgen_{cell}.tcl")
        log_ng = os.path.join(OUT, f"netgen_{cell}.log")
        json_out = os.path.join(OUT, f"netgen_{cell}.json")
        open(tcl, "w").write(
            f"puts \"NETGEN {cell}\"\n"
            f"lvs {{{sp_ng} {cell}}} {{{ex_ng} {cell}}} "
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
