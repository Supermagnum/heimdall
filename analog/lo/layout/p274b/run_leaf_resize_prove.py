#!/usr/bin/env python3
"""P2.7.4 — rebuild + prove resized leaves after schematic final [TOOL].

Order: tspc_dff / tspc_dff_r / lo_nand2 / inv ckbufs → VHF latch 0.35 → NOR
→ dff_vhf → div3 → fingers / DRC/LVS / PEX wiring C where scripts exist.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def run(cmd, log=None):
    print("+", " ".join(cmd), flush=True)
    if log:
        with open(log, "w") as fh:
            r = subprocess.run(cmd, cwd=HERE, stdout=fh, stderr=subprocess.STDOUT)
    else:
        r = subprocess.run(cmd, cwd=HERE)
    print(f"  exit {r.returncode}", flush=True)
    if r.returncode != 0:
        raise SystemExit(r.returncode)
    return r.returncode


def prove(cell):
    run([sys.executable, "-u", "run_drc_lvs.py", cell],
        os.path.join(OUT, f"run_drc_lvs_{cell}.log"))
    run([sys.executable, "-u", "check_fingers_cell.py", cell],
        os.path.join(OUT, f"run_fingers_{cell}.log"))


def render(cell):
    script = os.path.join(OUT, f"_render_{cell}.py")
    open(script, "w").write(
        "import pya, os\n"
        f"OUT = {OUT!r}\n"
        f"ly = pya.Layout(); ly.read(os.path.join(OUT, '{cell}.gds'))\n"
        "lv = pya.LayoutView(); lv.show_layout(ly, False); lv.max_hier()\n"
        f"png = os.path.join(OUT, '{cell}.png')\n"
        "lv.save_image(png, 1200, 900); print('PNG', os.path.exists(png))\n"
    )
    run([sys.executable, "-u", script],
        os.path.join(OUT, f"run_render_{cell}.log"))


def main():
    lines = ["# Leaf resize prove (schematic final) [TOOL]\n\n"]

    # --- TSPC / NAND / inv ---
    simple = [
        ([sys.executable, "-u", "build_tspc_dff.py",
          "--cell", "tspc_dff", "--sz", "3", "--pq", "1"], "tspc_dff"),
        ([sys.executable, "-u", "build_tspc_dff.py",
          "--cell", "tspc_dff_r", "--sz", "6", "--pq", "2"], "tspc_dff_r"),
        ([sys.executable, "-u", "build_lo_nand2.py"], "lo_nand2"),
        ([sys.executable, "-u", "build_lo_inv.py", "--wn", "2", "--wp", "4",
          "--cell", "lo_inv_2_4"], "lo_inv_2_4"),
        ([sys.executable, "-u", "build_lo_inv.py", "--wn", "3", "--wp", "6",
          "--cell", "lo_inv_3_6"], "lo_inv_3_6"),
    ]
    # lo_inv_6_12 needs 3_6 child first
    for cmd, cell in simple:
        run(cmd, os.path.join(OUT, f"run_build_{cell}.log"))
        prove(cell)
        render(cell)
        lines.append(f"- `{cell}`: build+prove+render done\n")

    run([sys.executable, "-u", "build_lo_inv_6_12.py"],
        os.path.join(OUT, "run_build_lo_inv_6_12.log"))
    prove("lo_inv_6_12")
    render("lo_inv_6_12")
    lines.append("- `lo_inv_6_12`: build+prove+render done\n")

    for cell, pex in (
        ("tspc_dff", "run_pex_tspc_dff.py"),
        ("tspc_dff_r", "run_pex_tspc_dff.py"),
        ("lo_nand2", "run_pex_lo_nand2.py"),
    ):
        p = os.path.join(HERE, pex)
        if not os.path.isfile(p):
            continue
        cmd = ([sys.executable, "-u", pex, cell] if "tspc" in pex
               else [sys.executable, "-u", pex])
        print("+", " ".join(cmd), flush=True)
        with open(os.path.join(OUT, f"run_pex_{cell}.log"), "w") as fh:
            rc = subprocess.run(cmd, cwd=HERE, stdout=fh,
                                stderr=subprocess.STDOUT).returncode
        # exit 2 = ck budget miss — report, continue [PEX-RC]
        lines.append(
            f"- `{cell}` PEX wiring C: `{pex}` exit={rc}"
            f"{' (ck budget note)' if rc == 2 else ''}\n")
        if rc not in (0, 2):
            raise SystemExit(rc)

    # --- VHF latch 0.35 + NOR + div3 ---
    run([sys.executable, "-u", "run_vhf_tl.py"],
        os.path.join(OUT, "run_vhf_tl_0p35.log"))
    lines.append("- `cml_latch_vhf_tl` 0.35: run_vhf_tl PASS path\n")

    run([sys.executable, "-u", "run_nor_vhf.py"],
        os.path.join(OUT, "run_nor_vhf_0p35.log"))
    lines.append("- `cml_nor_vhf` 0.35: run_nor_vhf PASS path\n")

    run([sys.executable, "-u", "build_cml_dff_vhf.py"],
        os.path.join(OUT, "run_build_cml_dff_vhf.log"))
    prove("cml_dff_vhf")
    render("cml_dff_vhf")
    lines.append("- `cml_dff_vhf`: rebuilt from 0.35 latch\n")

    run([sys.executable, "-u", "build_cml_div3_vhf.py"],
        os.path.join(OUT, "run_build_cml_div3_vhf.log"))
    prove("cml_div3_vhf")
    render("cml_div3_vhf")
    lines.append("- `cml_div3_vhf`: rebuilt\n")

    path = os.path.join(OUT, "summary_leaf_resize_prove.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
