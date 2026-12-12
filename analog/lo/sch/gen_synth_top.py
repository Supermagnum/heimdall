#!/usr/bin/env python3
"""P2.7.8b — hierarchical xschem + LVS spice for synth_top [SCH].

Instances: vco_top + lo_div_supply_star (island device set; tank feed is
metal-only), pll_analog_top, pll_dig_slow, pll_mmd23×2, pll_bandcal_rip.
Connectivity is the abutment net map for unique LVS against the GDS.

    python3 gen_synth_top.py
"""
from __future__ import annotations

import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "netlists")
sys.path.insert(0, os.path.join(REPO, "analog", "vco", "sch"))
from xsch_lib import Sch, write_sym  # noqa: E402

PLL_OUT = os.path.join(REPO, "analog", "pll", "layout", "p275a", "out")
LO_OUT = os.path.join(REPO, "analog", "lo", "layout", "p274b", "out")
VCO_SP = os.path.join(
    REPO, "analog", "vco", "layout", "p272c", "out", "vco_top.spice")
STAR_SP = os.path.join(LO_OUT, "lo_div_supply_star.spice")
PLL_SP = os.path.join(PLL_OUT, "pll_analog_top.spice")
DIG_SP = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_gds", "final", "spice", "pll_dig_slow.spice")
MMD_SP = os.path.join(PLL_OUT, "pll_mmd23.spice")
RIP_SP = os.path.join(PLL_OUT, "pll_bandcal_rip.spice")

# Dig ports from pll_dig_slow.sv (bus bits expanded for spice).
DIG_PORTS = [
    "f2", "rst_n", "run", "div_clk", "load",
    *[f"n_int[{i}]" for i in range(8)],
    *[f"n_frac[{i}]" for i in range(24)],
    "p3", "en_mash", "en_dither", "clk_su", "clk_sd", "en_lock", "up", "dn",
    "clk_cal", "start", *[f"cnt[{i}]" for i in range(16)],
    "amp_high", "amp_manual", "lodiv_ramp_done",
    "div_out", "mc", "sdm_busy", "lock",
    *[f"band[{i}]" for i in range(8)],
    *[f"vco_bias[{i}]" for i in range(5)],
    "target_nr", "cal_busy", "done", "hold", "fail", "gate", "clr",
    "VPWR", "VGND",
]


def subckt_ports(path: str, name: str) -> list[str]:
    txt = open(path, errors="ignore").read()
    ms = list(re.finditer(
        rf"\.subckt\s+{re.escape(name)}\s+([^\n]*(?:\n\+[^\n]*)*)",
        txt, re.I))
    if not ms:
        raise SystemExit(f"no .subckt {name} in {path}")
    return ms[-1].group(1).replace("\n+", " ").split()


def write_blackbox_sym_sch(name: str, ports: list[str], title: str):
    """Symbol + empty schematic shell (devices live in included spice)."""
    sch = Sch(name, os.path.join(HERE, f"{name}.sch"))
    for p in ports:
        sch.iopin(p)
    sch.title(title)
    sch.code_block(
        "inc",
        f"* device body from layout/leaf spice — see netlists/{name}_body.spice")
    sch.write()
    write_sym(os.path.join(HERE, f"{name}.sym"), name, ports)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    for path, label in [
        (VCO_SP, "vco_top"), (STAR_SP, "lo_div_supply_star"),
        (PLL_SP, "pll_analog_top"), (DIG_SP, "pll_dig_slow"),
        (MMD_SP, "pll_mmd23"), (RIP_SP, "pll_bandcal_rip"),
    ]:
        if not os.path.exists(path):
            raise SystemExit(f"missing {label} spice: {path}")

    vco_p = subckt_ports(VCO_SP, "vco_top")
    star_p = subckt_ports(STAR_SP, "lo_div_supply_star")
    pll_p = subckt_ports(PLL_SP, "pll_analog_top")
    mmd_p = subckt_ports(MMD_SP, "pll_mmd23")
    rip_p = subckt_ports(RIP_SP, "pll_bandcal_rip")
    dig_p = subckt_ports(DIG_SP, "pll_dig_slow")

    # Hierarchical top ports: union of island LO/VCO IO + PLL + dig + custom.
    # Keep names flat; buses stay bit-blasted for LVS.
    top_ports = []
    for p in (vco_p + star_p + pll_p + dig_p + mmd_p + rip_p):
        if p not in top_ports and p not in ("gnd", "vdd", "VPWR", "VGND"):
            top_ports.append(p)
    top_ports = ["vdd", "gnd"] + top_ports

    # Symbols for children that may not yet have sch/sym in lo/sch.
    write_blackbox_sym_sch("synth_vco_top", vco_p, "vco_top (LVS body)")
    write_blackbox_sym_sch("synth_pll_analog_top", pll_p, "pll_analog_top")
    write_blackbox_sym_sch("synth_pll_dig_slow", dig_p, "pll_dig_slow")
    if not os.path.exists(os.path.join(HERE, "lo_div_supply_star.sym")):
        write_blackbox_sym_sch("lo_div_supply_star", star_p, "lo_div_supply_star")
    if not os.path.exists(os.path.join(HERE, "pll_mmd23.sym")):
        write_sym(os.path.join(HERE, "pll_mmd23.sym"), "pll_mmd23", mmd_p)
    if not os.path.exists(os.path.join(HERE, "pll_bandcal_rip.sym")):
        write_sym(os.path.join(HERE, "pll_bandcal_rip.sym"),
                  "pll_bandcal_rip", rip_p)

    sch = Sch("synth_top", os.path.join(HERE, "synth_top.sch"))
    for p in top_ports:
        sch.iopin(p)
    sch.title("P2.7.8b synth_top abutment")

    def netmap(ports):
        # Shared supplies; dig VPWR/VGND alias to vdd/gnd.
        m = {}
        for p in ports:
            if p in ("vdd", "VPWR"):
                m[p] = "vdd"
            elif p in ("gnd", "VGND", "0"):
                m[p] = "gnd"
            else:
                m[p] = p
        return m

    sch.subckt_inst("synth_vco_top.sym", "xvco", netmap(vco_p), x=-600, y=0)
    sch.subckt_inst("lo_div_supply_star.sym", "xstar", netmap(star_p),
                    x=-200, y=0)
    sch.subckt_inst("synth_pll_analog_top.sym", "xpll", netmap(pll_p),
                    x=200, y=0)
    sch.subckt_inst("synth_pll_dig_slow.sym", "xdig", netmap(dig_p),
                    x=600, y=0)
    sch.subckt_inst("pll_mmd23.sym", "xmmd0", netmap(mmd_p), x=200, y=400)
    sch.subckt_inst("pll_mmd23.sym", "xmmd1", netmap(mmd_p), x=400, y=400)
    sch.subckt_inst("pll_bandcal_rip.sym", "xrip", netmap(rip_p),
                    x=600, y=400)
    # Tie dig hold to PLL hold when both exist.
    if "hold" in dig_p and "hold" in pll_p:
        sch.code_block("tie_hold", "* hold shared: dig.hold == pll.hold")
    sch.write()
    write_sym(os.path.join(HERE, "synth_top.sym"), "synth_top", top_ports)

    # Flat LVS spice: inline leaf bodies (no absolute .include — KLayout's
    # spice reader splits on '-' inside /mnt/<uuid>-... paths) [TOOL].
    lines = [
        "* P2.7.8b synth_top LVS reference [SCH]\n",
        "* Inlined: vco_top, lo_div_supply_star, pll_analog_top,\n",
        "* pll_dig_slow, pll_mmd23×2, pll_bandcal_rip.\n",
    ]
    for path, label in (
        (VCO_SP, "vco_top"), (STAR_SP, "lo_div_supply_star"),
        (PLL_SP, "pll_analog_top"), (DIG_SP, "pll_dig_slow"),
        (MMD_SP, "pll_mmd23"), (RIP_SP, "pll_bandcal_rip"),
    ):
        lines.append(f"\n* ---- begin {label} from {os.path.basename(path)} ----\n")
        body = open(path, errors="ignore").read()
        # Drop nested .include of absolute PDK paths if any.
        body = re.sub(r"(?m)^\s*\.include\s+\S+\s*$",
                      "* (stripped .include)\n", body)
        lines.append(body)
        if not body.endswith("\n"):
            lines.append("\n")
        lines.append(f"* ---- end {label} ----\n")
    lines.append(f"\n.subckt synth_top {' '.join(top_ports)}\n")

    def xline(inst, cell, ports, nmap):
        args = " ".join(nmap[p] for p in ports)
        return f"X{inst} {args} {cell}\n"

    n_vco, n_star, n_pll = netmap(vco_p), netmap(star_p), netmap(pll_p)
    n_dig, n_mmd, n_rip = netmap(dig_p), netmap(mmd_p), netmap(rip_p)
    lines.append(xline("vco", "vco_top", vco_p, n_vco))
    lines.append(xline("star", "lo_div_supply_star", star_p, n_star))
    lines.append(xline("pll", "pll_analog_top", pll_p, n_pll))
    # Dig Magick subckt name is pll_dig_slow; port order from DIG_PORTS may
    # not match extracted .subckt — LVS uses name match with top_lvl_pins.
    lines.append(xline("dig", "pll_dig_slow", dig_p, n_dig))
    lines.append(xline("mmd0", "pll_mmd23", mmd_p, n_mmd))
    lines.append(xline("mmd1", "pll_mmd23", mmd_p, n_mmd))
    lines.append(xline("rip", "pll_bandcal_rip", rip_p, n_rip))
    lines.append(".ends\n")
    sp = os.path.join(OUT, "synth_top.spice")
    open(sp, "w").writelines(lines)
    # Also drop a copy next to layout for prove scripts.
    shutil.copy2(sp, os.path.join(LO_OUT, "synth_top.spice"))

    # SVG export placeholder note.
    open(os.path.join(HERE, "out", "summary_gen_synth_top.txt"), "w").write(
        "# P2.7.8b synth_top schematic [SCH]\n\n"
        f"Wrote `{os.path.relpath(sch.path, REPO)}`, "
        f"`synth_top.sym`, `{os.path.relpath(sp, REPO)}`.\n\n"
        f"| child | ports |\n|---|---:|\n"
        f"| vco_top | {len(vco_p)} |\n"
        f"| lo_div_supply_star | {len(star_p)} |\n"
        f"| pll_analog_top | {len(pll_p)} |\n"
        f"| pll_dig_slow | {len(dig_p)} |\n"
        f"| pll_mmd23 | {len(mmd_p)} |\n"
        f"| pll_bandcal_rip | {len(rip_p)} |\n"
        f"| synth_top | {len(top_ports)} |\n"
    )
    print(open(os.path.join(HERE, "out", "summary_gen_synth_top.txt")).read())
    return 0


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    raise SystemExit(main())
