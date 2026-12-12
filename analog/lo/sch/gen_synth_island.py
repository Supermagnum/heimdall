#!/usr/bin/env python3
"""P2.7.8d — synth_island schematic + flat device LVS reference [SCH].

Intent:
  vco_top + lo_vhf_top + lo_uhf_top + vr_lo
  shared tp/tn tank feed
  after star join: LO domain rails (vbuf/vdv/vcv/vdg/vdd) = vr_lo.vout

LVS reference flattens leaf spices to devices (same method as
pll_analog_top / vco_top unique LVS). Standard-cell dig is not in the
island. No black-boxing of analog children.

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

# LO leaf ports starred to vr_lo.vout after join [GDS/SCH].
DOMAIN_PORTS = ("vbuf", "vdv", "vcv", "vdg", "vdd")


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


def expand_devices(path: str, cell: str, port_map: dict[str, str],
                   prefix: str) -> list[str]:
    """Flatten one leaf .subckt to device lines with prefixed internals.

    Recurses into X instances that resolve to .subckt bodies in the same
    file (leaf spices already embed their children). Top-level ports map
    through port_map; everything else gets `prefix`.
    """
    txt = open(path, errors="ignore").read()
    # Index all subckts. Some leaf files (vco_top) drop intermediate
    # `.ends` when assembled — close at the next `.subckt` / `.end`.
    blocks: dict[str, tuple[list[str], list[str]]] = {}
    parts = re.split(r"(?i)(?=\.subckt\s+)", txt)
    for part in parts:
        m = re.match(
            r"(?i)\.subckt\s+(\S+)\s+([^\n]*(?:\n\+[^\n]*)*)", part)
        if not m:
            continue
        name = m.group(1)
        ports = m.group(2).replace("\n+", " ").split()
        lines = []
        for ln in part.splitlines()[1:]:
            s = ln.strip()
            if not s or s.startswith("*"):
                continue
            low = s.lower()
            if low.startswith(".ends") or low == ".end" or low.startswith(
                    ".subckt"):
                break
            lines.append(ln.rstrip())
        blocks[name.upper()] = (ports, lines)

    if cell.upper() not in blocks:
        raise SystemExit(f"no .subckt {cell} in {path}")

    out: list[str] = []

    def mapn(n: str, pmap: dict[str, str], pref: str) -> str:
        if n in pmap:
            return pmap[n]
        if n.lower() in ("0", "gnd"):
            return pmap.get("gnd", pmap.get("GND", pref + n))
        return pref + n

    def expand(cname: str, pmap: dict[str, str], pref: str, depth: int):
        if depth > 12:
            raise SystemExit(f"expand depth exceeded at {cname}")
        ports, lines = blocks[cname.upper()]
        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            parts = s.split()
            head = parts[0]
            # X instance: recurse
            if head[0] in "xX" and len(parts) >= 3:
                # Xname n1 n2 ... cell [params...]
                # Find cell name: last token without '='
                net_toks = []
                params: list[str] = []
                for t in parts[1:]:
                    if "=" in t:
                        params.append(t)
                        continue
                    if params:
                        # non-param after params — treat as more params text
                        params.append(t)
                        continue
                    net_toks.append(t)
                if not net_toks:
                    continue
                child_cell = net_toks[-1]
                child_nets = net_toks[:-1]
                if child_cell.upper() not in blocks:
                    # Device model (e.g. sg13_lv_nmos) or unknown cell —
                    # keep as X with mapped nets and size params.
                    mapped = [mapn(n, pmap, pref) for n in child_nets]
                    tail = f" {' '.join(params)}" if params else ""
                    out.append(
                        f"{head[0]}{pref}{head[1:]} "
                        f"{' '.join(mapped)} {child_cell}{tail}")
                    continue
                child_ports, _ = blocks[child_cell.upper()]
                if len(child_nets) != len(child_ports):
                    # pad / trim defensively
                    pass
                child_map = {}
                for i, cp in enumerate(child_ports):
                    if i < len(child_nets):
                        child_map[cp] = mapn(child_nets[i], pmap, pref)
                expand(child_cell, child_map, pref + head[1:].lower() + "_",
                       depth + 1)
                continue

            # Device line: D/C/R/M/Q/I/V ...
            if head[0] not in "MmCcRrQqDdLlIiVv":
                continue
            rest = parts[1:]
            ieq = next((i for i, t in enumerate(rest) if "=" in t), None)
            if ieq is None:
                # no params — last token is model
                if len(rest) < 2:
                    continue
                nets = rest[:-1]
                model = rest[-1]
                params: list[str] = []
            else:
                model = rest[ieq - 1]
                nets = rest[: ieq - 1]
                params = rest[ieq:]
            mapped = [mapn(n, pmap, pref) for n in nets]
            # Layout extract stamps A/P on cap_cmim — mirror for netgen.
            if model == "cap_cmim" and not any(
                    p.startswith("A=") for p in params):
                wm = re.search(r"\bw=([0-9.]+)u", " ".join(params))
                lm = re.search(r"\bl=([0-9.]+)u", " ".join(params))
                if wm and lm:
                    wv, lv = float(wm.group(1)), float(lm.group(1))
                    params = list(params) + [
                        f"A={wv * lv:.4f}p", f"P={2 * (wv + lv):.2f}u",
                    ]
            inst = head[0] + pref + head[1:]
            out.append(
                f"{inst} {' '.join(mapped)} {model} {' '.join(params)}".rstrip())

    expand(cell, port_map, prefix, 0)
    return out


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

    def nmap_vco(ports):
        return {p: p for p in ports}

    def nmap_lo(ports):
        # Star join: domain rails → vout (vr_lo output).
        m = {}
        for p in ports:
            if p in DOMAIN_PORTS:
                m[p] = "vout"
            else:
                m[p] = p
        return m

    def nmap_vr(ports):
        return {p: p for p in ports}

    top_ports = []
    for ports, nm in (
        (vco_p, nmap_vco), (vhf_p, nmap_lo),
        (uhf_p, nmap_lo), (vr_p, nmap_vr),
    ):
        for p in ports:
            n = nm(ports)[p]
            if n not in top_ports and n not in ("gnd",):
                top_ports.append(n)
    # vdd stays (VCO / shared); vout is the LO analogue rail.
    if "vdd" not in top_ports:
        top_ports.insert(0, "vdd")
    if "gnd" not in top_ports:
        top_ports.insert(0, "gnd")
    # Ensure gnd, vdd first
    top_ports = ["vdd", "gnd"] + [
        p for p in top_ports if p not in ("vdd", "gnd")]

    write_blackbox_sym_sch("synth_island_vco", vco_p, "vco_top (LVS body)")
    write_blackbox_sym_sch("synth_island_vhf", vhf_p, "lo_vhf_top")
    write_blackbox_sym_sch("synth_island_uhf", uhf_p, "lo_uhf_top")
    write_blackbox_sym_sch("synth_island_vr", vr_p, "vr_lo")

    sch = Sch("synth_island", os.path.join(HERE, "synth_island.sch"))
    for p in top_ports:
        sch.iopin(p)
    sch.title("P2.7.8d synth_island — star domains at vout")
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
        "* tp/tn shared (tank feed). LO domains + LO vdd = vout after star.")
    sch.write()
    write_sym(os.path.join(HERE, "synth_island.sym"), "synth_island",
              top_ports)

    # Flat device LVS reference (no hierarchical X to analog leaves).
    lines = [
        "* P2.7.8d synth_island LVS reference — flat devices [SCH]\n",
        "* Leaves flattened: vco_top, lo_vhf_top, lo_uhf_top, vr_lo.\n",
        "* Domain rails vbuf/vdv/vcv/vdg/vdd (LO) → vout.\n",
        f".subckt synth_island {' '.join(top_ports)}\n",
    ]
    for path, cell, nmap, pref in (
        (VCO_SP, "vco_top", nmap_vco(vco_p), "vco_"),
        (VHF_SP, "lo_vhf_top", nmap_lo(vhf_p), "vhf_"),
        (UHF_SP, "lo_uhf_top", nmap_lo(uhf_p), "uhf_"),
        (VR_SP, "vr_lo", nmap_vr(vr_p), "vr_"),
    ):
        lines.append(f"* ---- {cell} ----\n")
        for d in expand_devices(path, cell, nmap, pref):
            lines.append(d + "\n")
    lines.append(".ends\n")

    sp = os.path.join(OUT, "synth_island.spice")
    open(sp, "w").writelines(lines)
    shutil.copy2(sp, os.path.join(LO_OUT, "synth_island.spice"))

    n_dev = sum(1 for ln in lines if ln[:1] in "MmCcRrQqDdLl")
    summary = (
        "# P2.7.8d synth_island schematic — flat device LVS ref [SCH]\n\n"
        f"Wrote `{os.path.relpath(sch.path, REPO)}`, "
        f"`synth_island.sym`, `{os.path.relpath(sp, REPO)}`.\n\n"
        "| child | ports | intent ties |\n|---|---:|---|\n"
        f"| vco_top | {len(vco_p)} | tp/tn/vdd/gnd |\n"
        f"| lo_vhf_top | {len(vhf_p)} | tp/tn; domains→vout |\n"
        f"| lo_uhf_top | {len(uhf_p)} | tp/tn; domains→vout |\n"
        f"| vr_lo | {len(vr_p)} | vout = LO analogue rail |\n"
        f"| synth_island | {len(top_ports)} | flat devices ≈ {n_dev} |\n\n"
        "Layout must match this net map; disagreements fix the GDS.\n"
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
