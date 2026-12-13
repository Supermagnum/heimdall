#!/usr/bin/env python3
"""P2.7.4b — DRC + KLayout LVS + netgen for cml_latch_uhf."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_DRC = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py"
PDK_LVS = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"
MOSCAP_LVS = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo",
    "lvs_moscap_metal_bulk.py"))
NETGEN_SETUP = "/foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl"
DENSITY = {"AFil.g", "AFil.g2", "GFil.g", "M1.j", "M2.j", "M3.j", "M4.j", "M5.j",
           "M1Fil.h", "M2Fil.h", "M3Fil.h", "M4Fil.h", "M5Fil.h",
           "TM1.c", "TM2.c", "TM1.d", "TM2.d"}
# Top M1.b inside SVaricap — covered by the SVaricap decision
# [decisions 2026-12-12 dig landing / 2026-12-13 shorts cleared].
SVARICAP_M1B = {"M1.b"}
# Residual SUB→gnd only when TEXT-63 remains; Cont+M1 + metal-bulk deck
# is preferred [decisions 2026-12-13].
SUB_ALIAS_CELLS = {"lo_div_supply_star", "synth_island", "synth_top"}
# synth_top: also gnd_dig → gnd for LVS (substrate taps; no DNW)
# [decisions 2026-12-12 ground domains]. Metal-only check must pass.
GND_DIG_ALIAS_CELLS = {"synth_top"}
# Cells with moscap: use Cont+M1 metal-bulk soft-connect deck.
MOSCAP_METAL_CELLS = {"synth_island", "synth_top", "lo_div_supply_star"}
# Flat extract for synth_top — dig is flattened to devices in the LVS
# reference via IHP stdcell spice [decisions 2026-12-12 top LVS method].
DEEP_LVS_CELLS: set[str] = set()
sys.path.insert(0, os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo")))
from lvs_sub_alias import (  # noqa: E402
    alias_sub_to_gnd,
    alias_sub_and_gnd_dig_to_gnd,
    find_lvsdb,
    klayout_pass_from_lvsdb,
)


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


def _join_spice_continuations(text: str) -> list[str]:
    lines: list[str] = []
    buf = ""
    for ln in text.splitlines():
        if ln.startswith("+"):
            buf += " " + ln[1:].strip()
            continue
        if buf:
            lines.append(buf)
        buf = ln
    if buf:
        lines.append(buf)
    return lines


def _extract_subckt(txt: str, name: str) -> tuple[list[str], list[str]]:
    """Return (ports, body_lines) for .subckt name (case-insensitive)."""
    lines = _join_spice_continuations(txt)
    ports: list[str] = []
    body: list[str] = []
    grab = False
    for ln in lines:
        s = ln.lstrip()
        m = re.match(r"\.subckt\s+(\S+)\s*(.*)$", s, re.I)
        if m and m.group(1).lower() == name.lower():
            ports = m.group(2).split()
            grab = True
            continue
        if grab:
            if s.lower().startswith(".ends"):
                break
            if s.startswith("*") or not s:
                continue
            body.append(ln)
    if not ports:
        raise ValueError(f"no .subckt {name}")
    return ports, body


def _inline_x_instances(
        lines: list[str], cell: str, prefix: str) -> list[str]:
    """Inline X<inst> … <cell> as flat devices; internal nets → $prefixN.

    Matches the rip leaf flat compare: no INSTANCE.net hierarchy that
    forces named-net mismatches against anonymous extract nets [P2.7.8p].
    """
    text = "\n".join(lines) + "\n"
    try:
        ports, body = _extract_subckt(text, cell)
    except ValueError:
        return lines
    models = {
        "sg13_lv_nmos", "sg13_lv_pmos", "sg13_hv_nmos", "sg13_hv_pmos",
        "sg13_moscap_n", "sg13_moscap_p", "sg13_hv_svaricap",
        "cap_cmim", "rfcmim", "cap_rfcmim", "rhigh", "rppd",
    }
    out: list[str] = []
    n_inline = 0
    n_inst = 0
    anon_total = 0

    for ln in lines:
        s = ln.lstrip()
        xm = re.match(
            rf"^(\s*)X(\S+)\s+(.+)\s+{re.escape(cell)}\s*$", s, re.I)
        if not xm:
            out.append(ln)
            continue
        args = xm.group(3).split()
        if len(args) != len(ports):
            out.append(ln)
            continue
        # Fresh anon map per instance — mmd0/mmd1 must not share nets.
        pmap = {ports[i].lower(): args[i] for i in range(len(ports))}
        anon: dict[str, str] = {}
        anon_i = 0
        tag = f"{prefix}{n_inst}"

        def map_net(tok: str, pmap=pmap, anon=anon) -> str:
            nonlocal anon_i
            tl = tok.lower()
            if tl in pmap:
                return pmap[tl]
            if tl in anon:
                return anon[tl]
            anon[tl] = f"${tag}_{anon_i}"
            anon_i += 1
            return anon[tl]

        out.append(f"* inlined {cell} as {xm.group(2)} [P2.7.8p]")
        for bl in body:
            bs = bl.lstrip()
            parts = bs.split()
            if not parts:
                continue
            mi = None
            for i, p in enumerate(parts[1:], 1):
                if p.lower() in models:
                    mi = i
                    break
            if mi is None:
                continue
            inst = parts[0]
            # Mx… → M… so reader treats as MOSFET [TOOL]
            if inst[0] in "Xx" and any(
                    parts[mi].lower() == m for m in (
                        "sg13_lv_nmos", "sg13_lv_pmos",
                        "sg13_hv_nmos", "sg13_hv_pmos")):
                inst = "M" + inst[1:]
            nets = [map_net(p) for p in parts[1:mi]]
            rest = parts[mi:]
            pad = ln[:len(ln) - len(s)] if ln.endswith(s) else ""
            out.append(pad + " ".join(
                [f"{inst}_{tag}_{n_inline}"] + nets + rest))
            n_inline += 1
        anon_total += len(anon)
        n_inst += 1
    if n_inline:
        print(f"  inlined {n_inline} devices from {cell} "
              f"x{n_inst} (anon nets {anon_total})", flush=True)
    return out


def for_klayout_synth_top(txt: str) -> str:
    """Prep synth_top schematic for KLayout --layout_netlist compare [TOOL].

    Dig flatten emits X… sg13_lv_*mos with w/l in nanometres. The spice
    reader drops those params unless the instance is M-prefix and w/l use
    micron units — otherwise W/L default to 100 and ~20k dig FETs never
    match. Rip (and MMD) are inlined flat like the leaf prove so combine
    sees the same device parallel groups without RIP.* name forcing
    [P2.7.8p / decisions 2026-12-13]. Also casefold + gnd_dig/SUB alias.
    """
    mos_x = re.compile(
        r"^(\s*)X(\S+)(\s+.+?\s+)(sg13_(?:lv|hv)_(?:n|p)mos)(\b.*)$",
        re.I,
    )

    def n_to_u(val: str) -> str:
        m = re.fullmatch(r"([0-9.]+)n", val, re.I)
        if not m:
            return val
        return f"{float(m.group(1)) / 1000.0:g}u"

    lines = _join_spice_continuations(txt)
    # Inline small analog children before casefold (ports stay as written).
    for cell, pref in (
            ("pll_bandcal_rip", "r"),
            ("pll_mmd23", "m"),
    ):
        lines = _inline_x_instances(lines, cell, pref)

    out: list[str] = []
    for ln in lines:
        if ln.lstrip().startswith("*"):
            out.append(ln)
            continue
        m = mos_x.match(ln)
        if m:
            ln = (
                f"{m.group(1)}M{m.group(2)}{m.group(3)}"
                f"{m.group(4)}{m.group(5)}"
            )
        if re.match(r"^\s*[Mm]\S+", ln) and re.search(
                r"sg13_(?:lv|hv)_(?:n|p)mos", ln, re.I):
            ln = re.sub(
                r"\b([wWlL]=)([0-9.]+n)\b",
                lambda mm: mm.group(1) + n_to_u(mm.group(2)),
                ln,
                flags=re.I,
            )
            # Extract snaps 20u → 19.98u; match leaf rip tolerance [TOOL].
            ln = re.sub(r"\bw=19\.98u\b", "w=20u", ln, flags=re.I)
            ln = re.sub(r"\bw=19\.98\b", "w=20", ln, flags=re.I)
        out.append(ln.lower())
    body = "\n".join(out) + "\n"
    return alias_sub_and_gnd_dig_to_gnd(body)


def for_klayout_extract(txt: str) -> str:
    """Casefold + gnd_dig/SUB alias; snap 19.98u→20u like leaf rip [TOOL]."""
    out = []
    for ln in _join_spice_continuations(txt):
        if ln.lstrip().startswith("*"):
            out.append(ln)
            continue
        ln = ln.lower()
        ln = re.sub(r"\bw=19\.98u\b", "w=20u", ln)
        ln = re.sub(r"\bw=19\.98\b", "w=20", ln)
        out.append(ln)
    return alias_sub_and_gnd_dig_to_gnd("\n".join(out) + "\n")


def prove(cell: str) -> dict:
    gds = os.path.join(OUT, f"{cell}.gds")  # fab (spiral) — DRC
    # Pin-only inductor LVS GDS when present (synth_island / same as vco_top)
    gds_lvs = os.path.join(OUT, f"{cell}_lvs.gds")
    if not os.path.exists(gds_lvs):
        gds_lvs = gds
    spice = os.path.join(OUT, f"{cell}.spice")
    res = {"cell": cell, "gds_lvs": gds_lvs}
    drc_dir = os.path.join(OUT, f"drc_{cell}")
    os.makedirs(drc_dir, exist_ok=True)
    res["drc"] = run([
        "python3", PDK_DRC, f"--path={gds}", f"--topcell={cell}",
        "--minimum_drc", f"--run_dir={drc_dir}", "--mp=2",
    ], os.path.join(OUT, f"drc_{cell}.log"))
    res["drc_rules"] = parse_violated(os.path.join(OUT, f"drc_{cell}.log"))
    res["drc_non_density"] = sorted(res["drc_rules"] - DENSITY)
    waived = set()
    if cell in {"synth_top", "synth_island"}:
        waived |= (set(res["drc_non_density"]) & SVARICAP_M1B)
    res["drc_svaricap_m1b"] = sorted(waived)
    leftover = set(res["drc_non_density"]) - waived
    res["drc_clean"] = len(leftover) == 0
    res["drc_non_density_unwaived"] = sorted(leftover)

    lvs_dir = os.path.join(OUT, f"lvs_{cell}")
    os.makedirs(lvs_dir, exist_ok=True)
    # PDK run_lvs names extract from layout basename (synth_island_lvs.gds
    # → synth_island_lvs_extracted.cir). Prefer that over a stale
    # {cell}_extracted.cir from a prior fab-GDS run [TOOL].
    gds_stem = os.path.splitext(os.path.basename(gds_lvs))[0]
    stale_ext = os.path.join(lvs_dir, f"{cell}_extracted.cir")
    if gds_stem != cell and os.path.isfile(stale_ext):
        os.remove(stale_ext)
    for stale_log in (
            os.path.join(lvs_dir, f"{gds_stem}.log"),
            os.path.join(lvs_dir, f"{cell}.log"),
            os.path.join(lvs_dir, "__layout_netlist_dummy__.log"),
    ):
        if os.path.exists(stale_log):
            open(stale_log, "w").close()
    lvs_bin = (MOSCAP_LVS if cell in MOSCAP_METAL_CELLS
               and os.path.isfile(MOSCAP_LVS) else PDK_LVS)
    lvs_cmd = [
        "python3", lvs_bin, f"--layout={gds_lvs}", f"--netlist={spice}",
        f"--topcell={cell}", f"--run_dir={lvs_dir}",
        "--disable_tap_extraction", "--ignore_top_ports_mismatch",
        "--combine_devices", "--top_lvl_pins",
    ]
    if cell in DEEP_LVS_CELLS:
        lvs_cmd.append("--run_mode=deep")
    # No --implicit_nets=SUB* when metal-bulk deck names bulk via M1 text.
    res["klayout_lvs"] = run(
        lvs_cmd, os.path.join(OUT, f"lvs_klayout_{cell}.log"))
    # Arbiter is the lvsdb, not the PDK Status/Outcome table
    # [decisions 2026-12-13 synth_top unique LVS].
    db0 = find_lvsdb(lvs_dir)
    if db0:
        ok0, det0 = klayout_pass_from_lvsdb(db0)
        res["klayout_pass"] = ok0
        res["klayout_lvsdb"] = f"{os.path.basename(db0)}: {det0}"
    else:
        kl = open(os.path.join(OUT, f"lvs_klayout_{cell}.log"),
                  errors="ignore").read()
        res["klayout_pass"] = (
            "Congratulations! Netlists match" in kl and
            kl.rfind("Congratulations! Netlists match") >
            kl.rfind("ERROR : Netlists don't match"))
        res["klayout_lvsdb"] = "log fallback (no lvsdb)"

    ext_candidates = [
        os.path.join(lvs_dir, f"{gds_stem}_extracted.cir"),
        os.path.join(lvs_dir, f"{cell}_extracted.cir"),
    ]
    ext = next((p for p in ext_candidates if os.path.isfile(p)), None)
    if ext is None:
        for root, _, files in os.walk(lvs_dir):
            for f in files:
                if f.endswith("_extracted.cir") and "dummy" not in f.lower():
                    ext = os.path.join(root, f)
                    break
            if ext:
                break
    res["extracted"] = ext

    def lvs_alias(txt: str) -> str:
        if cell in GND_DIG_ALIAS_CELLS:
            return alias_sub_and_gnd_dig_to_gnd(txt)
        if cell in SUB_ALIAS_CELLS:
            return alias_sub_to_gnd(txt)
        return txt

    def _snap_w1998(txt: str) -> str:
        out = []
        for ln in txt.splitlines():
            if ln.lstrip().startswith("*"):
                out.append(ln)
                continue
            ln2 = re.sub(r"\b([Ww]=)19\.98u\b", r"\g<1>20u", ln)
            ln2 = re.sub(r"\b([Ww]=)19\.98\b", r"\g<1>20", ln2)
            out.append(ln2)
        return "\n".join(out) + ("\n" if txt.endswith("\n") else "")

    res["klayout_sub_alias"] = False
    # On first-compare FAIL: layout_netlist retry with W 19.98→20 snap and
    # optional SUB/gnd_dig alias. Arbiter stays the lvsdb [P2.7.8q / 8r].
    if ext and not res["klayout_pass"]:
        ext_txt = open(ext).read()
        spice_txt = open(spice).read()
        if cell in SUB_ALIAS_CELLS:
            ext_txt = lvs_alias(ext_txt)
            spice_txt = lvs_alias(spice_txt)
            aliased = os.path.join(OUT, f"{cell}_extracted_sub_as_gnd.cir")
            open(aliased, "w").write(ext_txt)
            if cell in GND_DIG_ALIAS_CELLS:
                spice_alias = os.path.join(
                    OUT, f"{cell}_spice_sub_as_gnd.spice")
                open(spice_alias, "w").write(spice_txt)
        alias_dir = os.path.join(OUT, f"lvs_{cell}_alias")
        if os.path.isdir(alias_dir):
            shutil.rmtree(alias_dir)
        os.makedirs(alias_dir, exist_ok=True)
        alias_log = os.path.join(alias_dir, f"{cell}.log")
        open(alias_log, "w").close()
        if cell == "synth_top":
            spice_kl = os.path.join(OUT, f"{cell}_klayout.spice")
            ext_kl = os.path.join(OUT, f"{cell}_extracted_klayout.cir")
            open(spice_kl, "w").write(
                for_klayout_synth_top(open(spice).read()))
            open(ext_kl, "w").write(
                for_klayout_extract(open(ext).read()))
            lay_nl, sch_nl = ext_kl, spice_kl
            res["spice_klayout"] = spice_kl
            res["extracted_klayout"] = ext_kl
        else:
            # Casefold + W snap: spice reader maps gnd→GND while extract
            # keeps gnd; same prep as synth_top leaf path [P2.7.9].
            ext_kl = os.path.join(OUT, f"{cell}_extracted_klayout.cir")
            sp_kl = os.path.join(OUT, f"{cell}_klayout.spice")
            open(ext_kl, "w").write(for_klayout_extract(ext_txt))
            open(sp_kl, "w").write(for_klayout_extract(spice_txt))
            lay_nl, sch_nl = ext_kl, sp_kl
            res["spice_klayout"] = sp_kl
            res["extracted_klayout"] = ext_kl
        run([
            "python3", PDK_LVS, f"--layout_netlist={lay_nl}",
            f"--netlist={sch_nl}", f"--topcell={cell}",
            f"--run_dir={alias_dir}",
            "--ignore_top_ports_mismatch", "--combine_devices",
            "--top_lvl_pins",
        ], os.path.join(OUT, f"lvs_klayout_{cell}_alias.log"))
        db_a = find_lvsdb(alias_dir)
        if db_a:
            ok_a, det_a = klayout_pass_from_lvsdb(db_a)
            res["klayout_pass"] = ok_a
            res["klayout_lvsdb"] = (
                f"{os.path.basename(db_a)}: {det_a} (casefold/W-snap)")
        else:
            kl_al = open(os.path.join(OUT, f"lvs_klayout_{cell}_alias.log"),
                         errors="ignore").read()
            last_ok = kl_al.rfind("Congratulations! Netlists match")
            last_bad = kl_al.rfind("ERROR : Netlists don't match")
            res["klayout_pass"] = last_ok > last_bad and last_ok >= 0
            res["klayout_lvsdb"] = "alias log fallback (no lvsdb)"
        res["klayout_sub_alias"] = cell in SUB_ALIAS_CELLS

    if ext and os.path.exists(NETGEN_SETUP):
        # Same prep as vco_top / vr_lo: multi-terminal C/R need X-prefix
        # or netgen treats the 3rd node as the model name (gnd / vco_vgn
        # showed up as device classes) [P2.7.8g / TOOL].
        def for_netgen(txt: str) -> str:
            txt = txt.replace(" rfcmim ", " cap_rfcmim ")
            if cell in SUB_ALIAS_CELLS:
                txt = lvs_alias(txt)
            out = []
            for ln in txt.splitlines():
                s = ln.lstrip()
                if ((s.startswith("C") and (
                        " cap_cmim " in f" {s} " or
                        " cap_rfcmim " in f" {s} " or
                        " sg13_hv_svaricap " in f" {s} " or
                        " sg13_moscap_n " in f" {s} ")) or
                        (s.startswith("R") and " rhigh " in f" {s} ")):
                    i = len(ln) - len(s)
                    ln = ln[:i] + "X" + s[1:]
                out.append(ln)
            return "\n".join(out) + ("\n" if txt.endswith("\n") else "")

        spice_ng = os.path.join(OUT, f"{cell}_netgen.spice")
        ext_ng = os.path.join(OUT, f"{cell}_extracted_netgen.cir")
        open(spice_ng, "w").write(for_netgen(open(spice).read()))
        src = ext
        if cell in SUB_ALIAS_CELLS:
            aliased = os.path.join(OUT, f"{cell}_extracted_sub_as_gnd.cir")
            if os.path.exists(aliased):
                src = aliased
        open(ext_ng, "w").write(for_netgen(open(src).read()))
        tcl = os.path.join(OUT, f"netgen_{cell}.tcl")
        json_out = os.path.join(OUT, f"netgen_{cell}.json")
        open(tcl, "w").write(
            f'lvs {{{spice_ng} {cell}}} {{{ext_ng} {cell}}} '
            f'{NETGEN_SETUP} {json_out}\n')
        res["netgen"] = run(
            ["netgen", "-batch", "source", tcl],
            os.path.join(OUT, f"netgen_{cell}.log"), timeout=600)
        ng = open(os.path.join(OUT, f"netgen_{cell}.log"),
                  errors="ignore").read()
        res["netgen_pass"] = "Circuits match uniquely" in ng or \
            "Final result: Circuits match" in ng
    else:
        res["netgen"] = None
        res["netgen_pass"] = False
    return res


def main():
    cell = sys.argv[1] if len(sys.argv) > 1 else "cml_latch_uhf"
    r = prove(cell)
    dens = "deferred to Phase 5 fill"
    lines = [
        f"# P2.7.4b DRC/LVS — {cell}\n",
        f"- DRC clean ({dens}): **{'PASS' if r['drc_clean'] else 'FAIL'}** "
        f"non-density={r.get('drc_non_density_unwaived', r['drc_non_density'])}"
        + (f" (waived SVaricap M1.b={r['drc_svaricap_m1b']})"
           if r.get("drc_svaricap_m1b") else ""),
        f"- KLayout LVS: **{'PASS' if r['klayout_pass'] else 'FAIL'}**"
        + (f" ({r['klayout_lvsdb']})" if r.get("klayout_lvsdb") else ""),
        f"- netgen unique: **{'PASS' if r['netgen_pass'] else 'FAIL'}**",
        f"- extracted: `{r.get('extracted')}`",
        "",
    ]
    path = os.path.join(OUT, f"summary_drc_lvs_{cell}.txt")
    open(path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    print("WROTE", path, flush=True)
    ok = r["drc_clean"] and r["klayout_pass"] and r["netgen_pass"]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
