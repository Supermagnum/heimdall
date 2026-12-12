#!/usr/bin/env python3
"""P2.7.8c — synth_island schematic from design intent [SCH].

Intent (not copied from GDS):
  vco_top + lo_vhf_top + lo_uhf_top + vr_lo
  shared tp/tn tank feed (metal-only in layout)
  shared vdd/gnd; vr_lo.vout is the LO analogue rail (star join is a
  separate proven leaf — placed later if the island GDS still lacks it)

Where layout disagrees with this net map, the layout is fixed.

    python3 gen_synth_island.py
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

LO_OUT = os.path.join(REPO, "analog", "lo", "layout", "p274b", "out")
VCO_SP = os.path.join(
    REPO, "analog", "vco", "layout", "p272c", "out", "vco_top.spice")
VHF_SP = os.path.join(LO_OUT, "lo_vhf_top.spice")
UHF_SP = os.path.join(LO_OUT, "lo_uhf_top.spice")
VR_SP = os.path.join(
    REPO, "analog", "vco", "layout", "p27_vr_lo", "out", "vr_lo.spice")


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
    for path, label in (
        (VCO_SP, "vco_top"), (VHF_SP, "lo_vhf_top"),
        (UHF_SP, "lo_uhf_top"), (VR_SP, "vr_lo"),
    ):
        if not os.path.exists(path):
            raise SystemExit(f"missing {label} spice: {path}")

    vco_p = subckt_ports(VCO_SP, "vco_top")
    vhf_p = subckt_ports(VHF_SP, "lo_vhf_top")
    uhf_p = subckt_ports(UHF_SP, "lo_uhf_top")
    vr_p = subckt_ports(VR_SP, "vr_lo")

    # Design-intent net map [SCH]:
    #   tp/tn shared across VCO + both LO buffers (tank feed)
    #   vdd/gnd shared
    #   LO domain rails (vbuf/vdv/vcv/vdg) stay distinct top ports until
    #   lo_div_supply_star is joined; do not alias them to vr_lo.vout here
    #   — that would be a schematic copied to match a missing route.
    def nmap_vco(ports):
        return {p: p for p in ports}

    def nmap_lo(ports):
        return {p: p for p in ports}

    def nmap_vr(ports):
        return {p: p for p in ports}

    top_ports = []
    for ports, nm in (
        (vco_p, nmap_vco), (vhf_p, nmap_lo),
        (uhf_p, nmap_lo), (vr_p, nmap_vr),
    ):
        for p in ports:
            n = nm(ports)[p]
            if n not in top_ports and n not in ("gnd", "vdd"):
                top_ports.append(n)
    top_ports = ["vdd", "gnd"] + top_ports

    write_blackbox_sym_sch("synth_island_vco", vco_p, "vco_top (LVS body)")
    write_blackbox_sym_sch("synth_island_vhf", vhf_p, "lo_vhf_top")
    write_blackbox_sym_sch("synth_island_uhf", uhf_p, "lo_uhf_top")
    write_blackbox_sym_sch("synth_island_vr", vr_p, "vr_lo")

    sch = Sch("synth_island", os.path.join(HERE, "synth_island.sch"))
    for p in top_ports:
        sch.iopin(p)
    sch.title("P2.7.8c synth_island design intent")
    sch.subckt_inst("synth_island_vco.sym", "xvco", nmap_vco(vco_p),
                    x=-600, y=0)
    sch.subckt_inst("synth_island_vhf.sym", "xvhf", nmap_lo(vhf_p),
                    x=-100, y=0)
    sch.subckt_inst("synth_island_uhf.sym", "xuhf", nmap_lo(uhf_p),
                    x=300, y=0)
    sch.subckt_inst("synth_island_vr.sym", "xvr", nmap_vr(vr_p),
                    x=-600, y=400)
    sch.code_block(
        "intent",
        "* tp/tn shared (tank feed). LO domain rails and vr_lo.vout stay "
        "separate until lo_div_supply_star joins them in the GDS.")
    sch.write()
    write_sym(os.path.join(HERE, "synth_island.sym"), "synth_island",
              top_ports)

    # Flat LVS spice with inlined leaf bodies (no absolute .include).
    # VHF and UHF both embed lo_bias / shared leaves — keep the first
    # definition of each .subckt name only [TOOL/KLayout].
    lines = [
        "* P2.7.8c synth_island LVS reference — design intent [SCH]\n",
        "* Inlined: vco_top, lo_vhf_top, lo_uhf_top, vr_lo (deduped).\n",
    ]
    seen_sub = set()

    def dedupe_subckts(body: str) -> str:
        out = []
        i = 0
        parts = re.split(r"(?i)(?=\.subckt\s+)", body)
        for part in parts:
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
        (VCO_SP, "vco_top"), (VHF_SP, "lo_vhf_top"),
        (UHF_SP, "lo_uhf_top"), (VR_SP, "vr_lo"),
    ):
        lines.append(f"\n* ---- begin {label} ----\n")
        body = open(path, errors="ignore").read()
        body = re.sub(r"(?m)^\s*\.include\s+\S+\s*$",
                      "* (stripped .include)\n", body)
        body = dedupe_subckts(body)
        lines.append(body if body.endswith("\n") else body + "\n")
        lines.append(f"* ---- end {label} ----\n")

    lines.append(f"\n.subckt synth_island {' '.join(top_ports)}\n")

    def xline(inst, cell, ports, nmap):
        return f"X{inst} {' '.join(nmap[p] for p in ports)} {cell}\n"

    lines.append(xline("vco", "vco_top", vco_p, nmap_vco(vco_p)))
    lines.append(xline("vhf", "lo_vhf_top", vhf_p, nmap_lo(vhf_p)))
    lines.append(xline("uhf", "lo_uhf_top", uhf_p, nmap_lo(uhf_p)))
    lines.append(xline("vr", "vr_lo", vr_p, nmap_vr(vr_p)))
    lines.append(".ends\n")

    sp = os.path.join(OUT, "synth_island.spice")
    open(sp, "w").writelines(lines)
    shutil.copy2(sp, os.path.join(LO_OUT, "synth_island.spice"))

    summary = (
        "# P2.7.8c synth_island schematic — design intent [SCH]\n\n"
        f"Wrote `{os.path.relpath(sch.path, REPO)}`, "
        f"`synth_island.sym`, `{os.path.relpath(sp, REPO)}`.\n\n"
        "| child | ports | intent ties |\n|---|---:|---|\n"
        f"| vco_top | {len(vco_p)} | tp/tn/vdd/gnd |\n"
        f"| lo_vhf_top | {len(vhf_p)} | tp/tn/vdd/gnd; domain rails open |\n"
        f"| lo_uhf_top | {len(uhf_p)} | tp/tn/vdd/gnd; domain rails open |\n"
        f"| vr_lo | {len(vr_p)} | vout open until star join |\n"
        f"| synth_island | {len(top_ports)} | |\n\n"
        "Layout must match this net map; disagreements fix the GDS. "
        "Supply-star join is the next layout fix when unique LVS is gated on it.\n"
    )
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "summary_gen_synth_island.txt"),
         "w").write(summary)
    open(os.path.join(LO_OUT, "summary_gen_synth_island.txt"),
         "w").write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
