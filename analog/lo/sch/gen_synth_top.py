#!/usr/bin/env python3
"""P2.7.8c — hierarchical xschem + LVS spice for synth_top [SCH].

Instances: synth_island (design intent) + pll_analog_top + pll_dig_slow +
pll_mmd23×2 + pll_bandcal_rip.
Dig↔PLL ties: hold, up, dn shared by name; dig.div_out → pll.div0
(one net by sch naming, not an LVS equate) [decisions 2026-12-12 LVS equates].
MMD×2 local pins use instance-path names (mmd0_fin …) so flat LVS does not
collide leaf nets [decisions 2026-12-12 LVS equates].

pll_dig_slow is flattened to devices via IHP sg13g2_stdcell.spice so the
reference matches a flat layout extract [decisions 2026-12-12 top LVS method].

    python3 gen_synth_top.py
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "netlists")
sys.path.insert(0, os.path.join(REPO, "analog", "vco", "sch"))
from xsch_lib import Sch, write_sym  # noqa: E402
sys.path.insert(0, HERE)
from gen_synth_island import expand_devices  # noqa: E402

PLL_OUT = os.path.join(REPO, "analog", "pll", "layout", "p275a", "out")
LO_OUT = os.path.join(REPO, "analog", "lo", "layout", "p274b", "out")
ISLAND_SP = os.path.join(LO_OUT, "synth_island.spice")
PLL_SP = os.path.join(PLL_OUT, "pll_analog_top.spice")
DIG_SP = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_gds", "final", "spice", "pll_dig_slow.spice")
# Prefer PDK path inside the container; fall back to a local copy if present.
STDCELL_SP = os.environ.get(
    "IHP_STDCELL_SPICE",
    "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice")
MMD_SP = os.path.join(PLL_OUT, "pll_mmd23.spice")
RIP_SP = os.path.join(PLL_OUT, "pll_bandcal_rip.spice")


def extract_subckt_block(txt: str, name: str) -> str:
    """Return one .subckt … .ends block (last match) including delimiters."""
    parts = re.split(r"(?i)(?=\.subckt\s+)", txt)
    found = None
    for part in parts:
        m = re.match(rf"(?i)\.subckt\s+{re.escape(name)}\b", part)
        if not m:
            continue
        lines = []
        for ln in part.splitlines():
            lines.append(ln)
            if ln.strip().lower().startswith(".ends"):
                break
        found = "\n".join(lines) + "\n"
    if found is None:
        raise SystemExit(f"no .subckt {name} in dig spice")
    return found


def flatten_dig_subckt(dig_path: str, stdcell_path: str,
                       ports: list[str]) -> str:
    """Expand pll_dig_slow through IHP stdcell spice to device lines."""
    if not os.path.exists(stdcell_path):
        raise SystemExit(f"missing IHP stdcell spice: {stdcell_path}")
    dig_txt = open(dig_path, errors="ignore").read()
    dig_body = extract_subckt_block(dig_txt, "pll_dig_slow")
    std_txt = open(stdcell_path, errors="ignore").read()
    # Stdcell bodies overwrite empty LibreLane black-box stubs when merged
    # after dig — expand_devices keeps the last .subckt of each name.
    with tempfile.NamedTemporaryFile(
            mode="w", suffix="_dig_flat.spice", delete=False) as tf:
        tf.write("* merged dig + IHP stdcell for flatten\n")
        tf.write(dig_body)
        tf.write("\n")
        tf.write(std_txt if std_txt.endswith("\n") else std_txt + "\n")
        merged = tf.name
    try:
        port_map = {p: p for p in ports}
        # VPWR/VGND stay as dig ports; expand keeps port names.
        devices = expand_devices(merged, "pll_dig_slow", port_map, "d_")
    finally:
        try:
            os.remove(merged)
        except OSError:
            pass
    lines = [
        f"* pll_dig_slow flattened via {os.path.basename(stdcell_path)}\n",
        f".subckt pll_dig_slow {' '.join(ports)}\n",
    ]
    for ln in devices:
        lines.append(ln + "\n")
    lines.append(".ends\n")
    return "".join(lines)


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

    def netmap_analog(ports):
        """Island / PLL / customs: analogue vdd/gnd domain."""
        m = {}
        for p in ports:
            if p in ("vdd", "VPWR"):
                m[p] = "vdd"
            elif p in ("gnd", "VGND", "0"):
                m[p] = "gnd"
            else:
                m[p] = p
        return m

    def netmap_dig(ports):
        """Dig on VR_DIG / gnd_dig — not island vdd/gnd [decisions 2026-12-12]."""
        m = {}
        for p in ports:
            if p in ("VPWR", "VDD"):
                m[p] = "VR_DIG"
            elif p in ("VGND", "VSS", "0"):
                m[p] = "gnd_dig"
            elif p == "div_out":
                # Dig feedback drives PFD div0; signal crosses domains [§2].
                m[p] = "div0"
            else:
                m[p] = p
        return m

    def netmap_mmd(ports, prefix: str):
        """Instance-path names for MMD locals; vdd/gnd stay shared."""
        m = {}
        for p in ports:
            if p in ("vdd", "VPWR"):
                m[p] = "vdd"
            elif p in ("gnd", "VGND", "0"):
                m[p] = "gnd"
            else:
                m[p] = f"{prefix}_{p}"
        return m

    mmd0_map = netmap_mmd(mmd_p, "mmd0")
    mmd1_map = netmap_mmd(mmd_p, "mmd1")
    isl_map = netmap_analog(isl_p)
    pll_map = netmap_analog(pll_p)
    dig_map = netmap_dig(dig_p)
    rip_map = netmap_analog(rip_p)

    top_ports = []
    for nmap in (isl_map, pll_map, dig_map, mmd0_map, mmd1_map, rip_map):
        for n in nmap.values():
            if n not in top_ports and n not in (
                    "gnd", "vdd", "VR_DIG", "gnd_dig"):
                top_ports.append(n)
    top_ports = ["vdd", "gnd", "VR_DIG", "gnd_dig"] + top_ports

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
    sch.title("P2.7.8k synth_top (MMD path names; dig on VR_DIG)")
    sch.subckt_inst("synth_island.sym", "xisland", isl_map, x=-600, y=0)
    sch.subckt_inst("synth_pll_analog_top.sym", "xpll", pll_map, x=200, y=0)
    sch.subckt_inst("synth_pll_dig_slow.sym", "xdig", dig_map, x=600, y=0)
    sch.subckt_inst("pll_mmd23.sym", "xmmd0", mmd0_map, x=200, y=400)
    sch.subckt_inst("pll_mmd23.sym", "xmmd1", mmd1_map, x=400, y=400)
    sch.subckt_inst("pll_bandcal_rip.sym", "xrip", rip_map, x=600, y=400)
    sch.code_block(
        "ties",
        "* dig↔PLL: hold/up/dn by name; dig.div_out → div0 (sch naming)\n"
        "* MMD locals: mmd0_* / mmd1_* instance paths (no flat name collide)\n"
        "* dig VPWR/VGND → VR_DIG / gnd_dig (not island vdd/gnd)")
    sch.write()
    write_sym(os.path.join(HERE, "synth_top.sym"), "synth_top", top_ports)

    lines = [
        "* P2.7.8k synth_top LVS reference [SCH]\n",
        "* Inlined: synth_island, pll_analog_top, pll_dig_slow,\n",
        "* pll_mmd23×2, pll_bandcal_rip (deduped .subckt names).\n",
        "* Dig supply: VPWR→VR_DIG, VGND→gnd_dig [decisions 2026-12-12].\n",
        "* MMD locals: instance-path nets [decisions 2026-12-12 LVS equates].\n",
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
        (MMD_SP, "pll_mmd23"), (RIP_SP, "pll_bandcal_rip"),
    ):
        lines.append(
            f"\n* ---- begin {label} from {os.path.basename(path)} ----\n")
        body = open(path, errors="ignore").read()
        body = re.sub(r"(?m)^\s*\.include\s+\S+\s*$",
                      "* (stripped .include)\n", body)
        body = dedupe_subckts(body)
        lines.append(body if body.endswith("\n") else body + "\n")
        lines.append(f"* ---- end {label} ----\n")

    # Dig: device-level flatten (not LibreLane black-box cells).
    lines.append(
        "\n* ---- begin pll_dig_slow flattened (IHP stdcell spice) ----\n")
    dig_flat = flatten_dig_subckt(DIG_SP, STDCELL_SP, dig_p)
    seen_sub.add("PLL_DIG_SLOW")
    lines.append(dig_flat)
    lines.append("* ---- end pll_dig_slow ----\n")

    lines.append(f"\n.subckt synth_top {' '.join(top_ports)}\n")

    def xline(inst, cell, ports, nmap):
        return f"X{inst} {' '.join(nmap[p] for p in ports)} {cell}\n"

    lines.append(xline("island", "synth_island", isl_p, isl_map))
    lines.append(xline("pll", "pll_analog_top", pll_p, pll_map))
    lines.append(xline("dig", "pll_dig_slow", dig_p, dig_map))
    lines.append(xline("mmd0", "pll_mmd23", mmd_p, mmd0_map))
    lines.append(xline("mmd1", "pll_mmd23", mmd_p, mmd1_map))
    lines.append(xline("rip", "pll_bandcal_rip", rip_p, rip_map))
    lines.append(".ends\n")

    sp = os.path.join(OUT, "synth_top.spice")
    open(sp, "w").writelines(lines)
    shutil.copy2(sp, os.path.join(LO_OUT, "synth_top.spice"))

    summary = (
        "# P2.7.8k synth_top schematic [SCH]\n\n"
        f"Wrote `{os.path.relpath(sch.path, REPO)}`, "
        f"`synth_top.sym`, `{os.path.relpath(sp, REPO)}`.\n\n"
        f"| child | ports |\n|---|---:|\n"
        f"| synth_island | {len(isl_p)} |\n"
        f"| pll_analog_top | {len(pll_p)} |\n"
        f"| pll_dig_slow (flat devices) | {len(dig_p)} |\n"
        f"| pll_mmd23 ×2 (path-named locals) | {len(mmd_p)} |\n"
        f"| pll_bandcal_rip | {len(rip_p)} |\n"
        f"| synth_top | {len(top_ports)} |\n\n"
        "Ties: hold/up/dn shared; dig.div_out → div0 (sch naming).\n"
        "MMD locals: mmd0_* / mmd1_* (no flat name collision).\n"
        "Dig supply: VPWR→VR_DIG, VGND→gnd_dig (not island vdd/gnd).\n"
        "Dig LVS ref: flattened through IHP sg13g2_stdcell.spice "
        "[decisions 2026-12-12].\n"
    )
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "summary_gen_synth_top.txt"),
         "w").write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
