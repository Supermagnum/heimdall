#!/usr/bin/env python3
"""Negative test for lvs_moscap_metal_bulk.py [decisions 2026-12-13].

Duplicate one moscap_p instance, strip Cont∩nactiv on that cell, and sever
parent/local M1 over its bulk bar so a neighbour Cont on the shared M1 strap
cannot name the net (same as a real missing tap on an isolated island).
Expect: Cont-only overlay LVS FAIL. Positive pll_lf with Cont must PASS.
"""
from __future__ import annotations

import os
import subprocess
import sys

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
NEG = os.path.join(OUT, "neg_moscap_tap")
MOSCAP_LVS = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo",
    "lvs_moscap_metal_bulk.py"))


def _run_lvs(gds: str, spice: str, run_dir: str, log: str) -> bool:
    os.makedirs(run_dir, exist_ok=True)
    cmd = [
        "python3", MOSCAP_LVS,
        f"--layout={gds}", f"--netlist={spice}",
        "--topcell=pll_lf", f"--run_dir={run_dir}",
        "--disable_tap_extraction", "--ignore_top_ports_mismatch",
        "--combine_devices", "--top_lvl_pins",
    ]
    with open(log, "w") as fh:
        subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT)
    # Arbiter is the lvsdb [P2.7.9].
    _VR = os.path.abspath(os.path.join(
        HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
    if _VR not in sys.path:
        sys.path.insert(0, _VR)
    from lvs_sub_alias import klayout_pass_from_run_dir
    ok, _det = klayout_pass_from_run_dir(run_dir)
    return ok


def build_neg_gds(src_gds: str, dst_gds: str) -> None:
    ly = pya.Layout()
    ly.read(src_gds)
    dbu = ly.dbu
    top = ly.cell(ly.cell_by_name("pll_lf"))
    cont_li = ly.layer(6, 0)
    act_li = ly.layer(1, 0)
    psd_li = ly.layer(14, 0)
    m1_li = ly.layer(8, 0)
    target = None
    for inst in top.each_inst():
        if inst.cell.name == "moscap_p":
            target = inst
            break
    if target is None:
        raise SystemExit("no moscap_p instance")
    src = target.cell
    dup = ly.create_cell("moscap_p_neg_tap")
    dup.copy_tree(src)
    psd = pya.Region(dup.begin_shapes_rec(psd_li))
    act = pya.Region(dup.begin_shapes_rec(act_li))
    nact = act - psd
    for sh in [s for s in dup.shapes(cont_li).each()
               if not pya.Region(s.bbox()).and_(nact).is_empty()]:
        dup.shapes(cont_li).erase(sh)
    for sh in [s for s in dup.shapes(m1_li).each()
               if not pya.Region(s.bbox()).and_(nact).is_empty()]:
        dup.shapes(m1_li).erase(sh)
    tr = target.dcplx_trans
    ibb = tr * src.bbox().to_dtype(dbu)
    y_bulk_lo = ibb.top - 3.0
    for sh in list(top.shapes(m1_li).each()):
        b = sh.bbox().to_dtype(dbu)
        if b.top < y_bulk_lo or b.bottom > ibb.top + 0.5:
            continue
        if b.right < ibb.left or b.left > ibb.right:
            continue
        top.shapes(m1_li).erase(sh)
    target.delete()
    top.insert(pya.DCellInstArray(dup.cell_index(), tr))
    os.makedirs(os.path.dirname(dst_gds), exist_ok=True)
    ly.write(dst_gds)


def main() -> int:
    src_gds = os.path.join(OUT, "pll_lf.gds")
    if not os.path.isfile(src_gds):
        gz = src_gds + ".gz"
        if os.path.isfile(gz):
            import gzip
            open(src_gds, "wb").write(gzip.open(gz).read())
        else:
            print("missing", src_gds, file=sys.stderr)
            return 2
    spice = os.path.join(OUT, "pll_lf.spice")
    os.makedirs(NEG, exist_ok=True)
    pos_ok = _run_lvs(
        src_gds, spice,
        os.path.join(NEG, "lvs_positive"),
        os.path.join(NEG, "lvs_positive.log"))
    neg_gds = os.path.join(NEG, "pll_lf_one_tap_removed.gds")
    build_neg_gds(src_gds, neg_gds)
    open(os.path.join(NEG, "pll_lf.spice"), "w").write(open(spice).read())
    neg_ok = _run_lvs(
        neg_gds, os.path.join(NEG, "pll_lf.spice"),
        os.path.join(NEG, "lvs_negative"),
        os.path.join(NEG, "lvs_negative.log"))
    lines = [
        "moscap metal-bulk overlay negative test\n",
        f"positive_pll_lf_LVS={'PASS' if pos_ok else 'FAIL'}\n",
        f"one_tap_removed_LVS={'PASS' if neg_ok else 'FAIL'} "
        f"(expect FAIL)\n",
        f"overlay={MOSCAP_LVS}\n",
        "result="
        + ("PASS\n" if pos_ok and not neg_ok else "FAIL\n"),
    ]
    summary = os.path.join(NEG, "summary_moscap_bulk_neg_test.txt")
    open(summary, "w").writelines(lines)
    print("".join(lines), end="")
    return 0 if (pos_ok and not neg_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
