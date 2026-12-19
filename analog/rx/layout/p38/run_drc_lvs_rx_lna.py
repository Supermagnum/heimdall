#!/usr/bin/env python3
"""P3.8 — DRC + unique LVS (KLayout lvsdb + netgen) for rx_lna."""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CELL = "rx_lna"
PDK_DRC = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py"
PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
NETGEN_SETUP = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
DENSITY = {
    "AFil.g", "AFil.g1", "AFil.g2", "AFil.g3", "GFil.g",
    "M1.j", "M2.j", "M3.j", "M4.j", "M5.j", "M5.k",
    "M1Fil.h", "M2Fil.h", "M3Fil.h", "M4Fil.h", "M5Fil.h",
    "TM1.c", "TM2.c", "TM1.d", "TM2.d",
}

sys.path.insert(0, os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo")))
from lvs_sub_alias import find_lvsdb, klayout_pass_from_lvsdb  # noqa: E402


def run(cmd, log, timeout=3600):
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


def _for_netgen(txt: str) -> str:
    out = []
    for ln in txt.splitlines():
        s = ln.lstrip()
        pad = ln[: len(ln) - len(s)]
        if s.startswith("R") and (" rhigh " in f" {s} " or " rppd " in f" {s} "):
            ln = pad + "X" + s[1:]
        elif s.startswith("M") and " sg13_lv_" in f" {s} ":
            # Extract emits M$… primitives; sch + netgen setup use X subckts
            ln = pad + "X" + s[1:]
        elif s.startswith("C") and " rfcmim " in f" {s} ":
            # extract often uses rfcmim; netgen wants cap_rfcmim + X prefix
            ln = pad + "X" + s[1:].replace(" rfcmim ", " cap_rfcmim ")
        elif " rfcmim " in f" {s} ":
            ln = ln.replace(" rfcmim ", " cap_rfcmim ")
        out.append(ln)
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")


def render(cell: str) -> None:
    py = os.path.join(OUT, f"_klayout_shot_{cell}.py")
    open(py, "w").write(
        "import pya, os\n"
        "gds = os.path.join(out, name + '.gds')\n"
        "ly = pya.Layout(); ly.read(gds)\n"
        "cell = ly.cell(name)\n"
        "if cell is None:\n"
        "    raise RuntimeError('missing cell ' + name)\n"
        "bb = cell.bbox()\n"
        "lv = pya.LayoutView(); lv.show_layout(ly, False)\n"
        "lv.active_cellview().cell = cell\n"
        "lv.max_hier(); lv.zoom_fit()\n"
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


def main() -> int:
    gds = os.path.join(OUT, f"{CELL}.gds")
    gds_lvs = os.path.join(OUT, f"{CELL}_lvs.gds")
    spice = os.path.join(OUT, f"{CELL}.spice")
    if not os.path.isfile(gds) or not os.path.isfile(spice):
        print("missing gds/spice", flush=True)
        return 1
    lvs_layout = gds_lvs if os.path.isfile(gds_lvs) else gds

    lines = [f"# P3.8b prove {CELL} [TOOL]\n\n"]

    drc_dir = os.path.join(OUT, f"drc_{CELL}")
    os.makedirs(drc_dir, exist_ok=True)
    run(["python3", PDK_DRC, f"--path={gds}", f"--topcell={CELL}",
         "--minimum_drc", f"--run_dir={drc_dir}", "--mp=2"],
        os.path.join(OUT, f"drc_{CELL}.log"))
    rules = parse_violated(os.path.join(OUT, f"drc_{CELL}.log"))
    non_d = sorted(rules - DENSITY)
    dens = sorted(rules & DENSITY)
    drc_ok = len(non_d) == 0
    lines.append(
        f"- DRC non-density: {non_d or 'none'} → "
        f"**{'PASS' if drc_ok else 'FAIL'}** [TOOL]\n"
        f"- DRC density (waived at leaf): {dens or 'none'}\n"
        f"- LVS layout: `{os.path.basename(lvs_layout)}`\n"
    )

    lvs_dir = os.path.join(OUT, f"lvs_{CELL}")
    os.makedirs(lvs_dir, exist_ok=True)
    run(["python3", PDK_LVS, f"--layout={lvs_layout}", f"--netlist={spice}",
         f"--topcell={CELL}", f"--run_dir={lvs_dir}",
         "--disable_tap_extraction", "--ignore_top_ports_mismatch",
         "--combine_devices", "--top_lvl_pins"],
        os.path.join(OUT, f"lvs_klayout_{CELL}.log"))

    db = find_lvsdb(lvs_dir)
    if db:
        kl_ok, kl_det = klayout_pass_from_lvsdb(db)
        kl_note = f"{os.path.basename(db)}: {kl_det}"
    else:
        kl = open(os.path.join(OUT, f"lvs_klayout_{CELL}.log"),
                  errors="ignore").read()
        kl_ok = "Congratulations! Netlists match" in kl
        kl_note = "log fallback (no lvsdb)"
    lines.append(
        f"- KLayout LVS (lvsdb): **{'PASS' if kl_ok else 'FAIL'}** "
        f"({kl_note}) [TOOL]\n"
    )

    # Prefer newest extract (LVS GDS writes {cell}_lvs_extracted.cir)
    candidates = []
    for root, _, files in os.walk(lvs_dir):
        for f in files:
            if f.endswith("_extracted.cir") and "dummy" not in f.lower():
                candidates.append(os.path.join(root, f))
    if candidates:
        candidates.sort(key=os.path.getmtime, reverse=True)
        ext = candidates[0]
        # Drop stale extracts so the next run cannot pick them
        for old in candidates[1:]:
            try:
                os.remove(old)
            except OSError:
                pass
    else:
        ext = os.path.join(lvs_dir, f"{CELL}_extracted.cir")

    ng_ok = False
    ng_log = os.path.join(OUT, f"netgen_{CELL}.log")
    if ext and os.path.exists(ext):
        lay = _for_netgen(open(ext, errors="ignore").read())
        sch = _for_netgen(open(spice).read())
        lay_p = os.path.join(OUT, f"{CELL}_lay_netgen.spice")
        sch_p = os.path.join(OUT, f"{CELL}_sch_netgen.spice")
        open(lay_p, "w").write(lay)
        open(sch_p, "w").write(sch)
        tcl = os.path.join(OUT, f"netgen_{CELL}.tcl")
        open(tcl, "w").write(
            f"set layout [readnet spice {lay_p}]\n"
            f"set schem [readnet spice {sch_p}]\n"
            f"lvs \"$layout {CELL}\" \"$schem {CELL}\" "
            f"{NETGEN_SETUP} {ng_log}\n"
        )
        run(["netgen", "-batch", "source", tcl],
            os.path.join(OUT, f"netgen_{CELL}_wrap.log"))
        ngt = open(ng_log, errors="ignore").read() if os.path.isfile(ng_log) else ""
        ng_ok = "Circuits match uniquely" in ngt
    lines.append(
        f"- netgen unique: **{'PASS' if ng_ok else 'FAIL'}** [TOOL]\n"
    )

    render(CELL)
    lines.append(f"- render: `{CELL}.png` / `{CELL}.svg` [TOOL]\n")

    open(os.path.join(OUT, f"summary_drc_lvs_{CELL}.txt"), "w").write(
        "".join(lines))
    print("".join(lines), flush=True)
    return 0 if drc_ok and kl_ok and ng_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
