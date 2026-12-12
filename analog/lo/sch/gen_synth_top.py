#!/usr/bin/env python3
"""P2.7.8c — hierarchical xschem + LVS spice for synth_top [SCH].

Instances: synth_island (design intent) + pll_analog_top + pll_dig_slow +
pll_mmd23×2 + pll_bandcal_rip.
Dig↔PLL ties: hold, up, dn shared by name; dig.div_out → pll.div0.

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
ISLAND_SP = os.path.join(LO_OUT, "synth_island.spice")
PLL_SP = os.path.join(PLL_OUT, "pll_analog_top.spice")
DIG_SP = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_gds", "final", "spice", "pll_dig_slow.spice")
MMD_SP = os.path.join(PLL_OUT, "pll_mmd23.spice")
RIP_SP = os.path.join(PLL_OUT, "pll_bandcal_rip.spice")


def subckt_ports(path: str, name: str) -> list[str]:
    txt = open(path, errors="ignore").read()
    ms = list(re.finditer(
        rf"\.subckt\s+{re.escape(name)}\s+([^\n]*(?:\n\+[^\n]*)*)",
        txt, re.I))
    if not ms:
        raise SystemExit(f"no .subckt {name} in {path}")
    return ms[-1].group(1).replace("\n+", " ").split()


def write_blackbox_sym_sch(name: str, ports: list[str], title: str):
    sch = Sch(name, os.path.join(HERE, f"{name}.sch"))
    for p in ports:
        sch.iopin(p)
    sch.title(title)
    sch.code_block(
        "inc",
        f"* device body from leaf spice — see netlists/{name}_body.spice")
    sch.write()
    write_sym(os.path.join(HERE, f"{name}.sym"), name, ports)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    # Island sch must exist (gen_synth_island.py).
    if not os.path.exists(ISLAND_SP):
        raise SystemExit(
            f"missing synth_island.spice — run gen_synth_island.py first")
    for path, label in [
        (ISLAND_SP, "synth_island"), (PLL_SP, "pll_analog_top"),
        (DIG_SP, "pll_dig_slow"), (MMD_SP, "pll_mmd23"),
        (RIP_SP, "pll_bandcal_rip"),
    ]:
        if not os.path.exists(path):
            raise SystemExit(f"missing {label} spice: {path}")

    isl_p = subckt_ports(ISLAND_SP, "synth_island")
    pll_p = subckt_ports(PLL_SP, "pll_analog_top")
    mmd_p = subckt_ports(MMD_SP, "pll_mmd23")
    rip_p = subckt_ports(RIP_SP, "pll_bandcal_rip")
    dig_p = subckt_ports(DIG_SP, "pll_dig_slow")

    def netmap(ports):
        m = {}
        for p in ports:
            if p in ("vdd", "VPWR"):
                m[p] = "vdd"
            elif p in ("gnd", "VGND", "0"):
                m[p] = "gnd"
            elif p == "div_out":
                # Dig feedback drives PFD div0 [intent].
                m[p] = "div0"
            else:
                m[p] = p
        return m

    top_ports = []
    for ports in (isl_p, pll_p, dig_p, mmd_p, rip_p):
        for p in ports:
            n = netmap(ports)[p]
            if n not in top_ports and n not in ("gnd", "vdd"):
                top_ports.append(n)
    top_ports = ["vdd", "gnd"] + top_ports

    if not os.path.exists(os.path.join(HERE, "synth_island.sym")):
        write_sym(os.path.join(HERE, "synth_island.sym"),
                  "synth_island", isl_p)
    write_blackbox_sym_sch("synth_pll_analog_top", pll_p, "pll_analog_top")
    write_blackbox_sym_sch("synth_pll_dig_slow", dig_p, "pll_dig_slow")
    if not os.path.exists(os.path.join(HERE, "pll_mmd23.sym")):
        write_sym(os.path.join(HERE, "pll_mmd23.sym"), "pll_mmd23", mmd_p)
    if not os.path.exists(os.path.join(HERE, "pll_bandcal_rip.sym")):
        write_sym(os.path.join(HERE, "pll_bandcal_rip.sym"),
                  "pll_bandcal_rip", rip_p)

    sch = Sch("synth_top", os.path.join(HERE, "synth_top.sch"))
    for p in top_ports:
        sch.iopin(p)
    sch.title("P2.7.8c synth_top (island intent + dig↔PLL)")
    sch.subckt_inst("synth_island.sym", "xisland", netmap(isl_p),
                    x=-600, y=0)
    sch.subckt_inst("synth_pll_analog_top.sym", "xpll", netmap(pll_p),
                    x=200, y=0)
    sch.subckt_inst("synth_pll_dig_slow.sym", "xdig", netmap(dig_p),
                    x=600, y=0)
    sch.subckt_inst("pll_mmd23.sym", "xmmd0", netmap(mmd_p), x=200, y=400)
    sch.subckt_inst("pll_mmd23.sym", "xmmd1", netmap(mmd_p), x=400, y=400)
    sch.subckt_inst("pll_bandcal_rip.sym", "xrip", netmap(rip_p),
                    x=600, y=400)
    sch.code_block(
        "ties",
        "* dig↔PLL: hold/up/dn by name; dig.div_out → pll.div0")
    sch.write()
    write_sym(os.path.join(HERE, "synth_top.sym"), "synth_top", top_ports)

    lines = [
        "* P2.7.8c synth_top LVS reference [SCH]\n",
        "* Inlined: synth_island, pll_analog_top, pll_dig_slow,\n",
        "* pll_mmd23×2, pll_bandcal_rip (deduped .subckt names).\n",
    ]
    seen_sub = set()

    def dedupe_subckts(body: str) -> str:
        out = []
        for part in re.split(r"(?i)(?=\.subckt\s+)", body):
            m = re.match(r"(?i)\.subckt\s+(\S+)", part)
            if not m:
                out.append(part)
                continue
            name = m.group(1).upper()
            if name in seen_sub:
                out.append(f"* (deduped duplicate .subckt {m.group(1)})\n")
                continue
            seen_sub.add(name)
            out.append(part)
        return "".join(out)

    for path, label in (
        (ISLAND_SP, "synth_island"), (PLL_SP, "pll_analog_top"),
        (DIG_SP, "pll_dig_slow"), (MMD_SP, "pll_mmd23"),
        (RIP_SP, "pll_bandcal_rip"),
    ):
        lines.append(
            f"\n* ---- begin {label} from {os.path.basename(path)} ----\n")
        body = open(path, errors="ignore").read()
        body = re.sub(r"(?m)^\s*\.include\s+\S+\s*$",
                      "* (stripped .include)\n", body)
        body = dedupe_subckts(body)
        lines.append(body if body.endswith("\n") else body + "\n")
        lines.append(f"* ---- end {label} ----\n")

    lines.append(f"\n.subckt synth_top {' '.join(top_ports)}\n")

    def xline(inst, cell, ports, nmap):
        return f"X{inst} {' '.join(nmap[p] for p in ports)} {cell}\n"

    lines.append(xline("island", "synth_island", isl_p, netmap(isl_p)))
    lines.append(xline("pll", "pll_analog_top", pll_p, netmap(pll_p)))
    lines.append(xline("dig", "pll_dig_slow", dig_p, netmap(dig_p)))
    lines.append(xline("mmd0", "pll_mmd23", mmd_p, netmap(mmd_p)))
    lines.append(xline("mmd1", "pll_mmd23", mmd_p, netmap(mmd_p)))
    lines.append(xline("rip", "pll_bandcal_rip", rip_p, netmap(rip_p)))
    lines.append(".ends\n")

    sp = os.path.join(OUT, "synth_top.spice")
    open(sp, "w").writelines(lines)
    shutil.copy2(sp, os.path.join(LO_OUT, "synth_top.spice"))

    summary = (
        "# P2.7.8c synth_top schematic [SCH]\n\n"
        f"Wrote `{os.path.relpath(sch.path, REPO)}`, "
        f"`synth_top.sym`, `{os.path.relpath(sp, REPO)}`.\n\n"
        f"| child | ports |\n|---|---:|\n"
        f"| synth_island | {len(isl_p)} |\n"
        f"| pll_analog_top | {len(pll_p)} |\n"
        f"| pll_dig_slow | {len(dig_p)} |\n"
        f"| pll_mmd23 | {len(mmd_p)} |\n"
        f"| pll_bandcal_rip | {len(rip_p)} |\n"
        f"| synth_top | {len(top_ports)} |\n\n"
        "Ties: hold/up/dn shared; dig.div_out → div0.\n"
    )
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "summary_gen_synth_top.txt"),
         "w").write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
