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


def for_klayout_synth_top(txt: str) -> str:
    """Prep synth_top schematic for KLayout --layout_netlist compare [TOOL].

    Dig flatten emits X… sg13_lv_*mos with w/l in nanometres. The spice
    reader drops those params unless the instance is M-prefix and w/l use
    micron units — otherwise W/L default to 100 and ~20k dig FETs never
    match. Also casefold + gnd_dig/SUB alias (same as netgen path).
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

    out: list[str] = []
    for ln in _join_spice_continuations(txt):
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
        out.append(ln.lower())
    body = "\n".join(out) + "\n"
    return alias_sub_and_gnd_dig_to_gnd(body)


def for_klayout_extract(txt: str) -> str:
    """Casefold + gnd_dig/SUB alias on a KLayout extract [TOOL]."""
    out = []
    for ln in _join_spice_continuations(txt):
        out.append(ln if ln.lstrip().startswith("*") else ln.lower())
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
    kl = open(os.path.join(OUT, f"lvs_klayout_{cell}.log"),
              errors="ignore").read()
    # Prefer the last Outcome line (log can retain older Status rows).
    outcomes = re.findall(
        r"Outcome\s+\|\s+Comparison mode:\s+(PASS|FAIL)", kl)
    if outcomes:
        res["klayout_pass"] = outcomes[-1] == "PASS"
    else:
        res["klayout_pass"] = "Congratulations! Netlists match" in kl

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

    res["klayout_sub_alias"] = False
    if ext and cell in SUB_ALIAS_CELLS:
        aliased = os.path.join(OUT, f"{cell}_extracted_sub_as_gnd.cir")
        open(aliased, "w").write(lvs_alias(open(ext).read()))
        # Schematic LVS copy: same substrate equate (gnd_dig → gnd on top).
        spice_alias = spice
        if cell in GND_DIG_ALIAS_CELLS:
            spice_alias = os.path.join(OUT, f"{cell}_spice_sub_as_gnd.spice")
            open(spice_alias, "w").write(lvs_alias(open(spice).read()))
        if not res["klayout_pass"]:
            alias_dir = os.path.join(OUT, f"lvs_{cell}_alias")
            if os.path.isdir(alias_dir):
                shutil.rmtree(alias_dir)
            os.makedirs(alias_dir, exist_ok=True)
            alias_log = os.path.join(alias_dir, f"{cell}.log")
            open(alias_log, "w").close()
            # synth_top: vco_top-style spice-reader compare. Dig X→M +
            # n→u on sch; casefold both sides. Without this, dig FETs
            # land at W=L=100 and layout after simplify looks ~1.2k
            # devices vs 21k sch [P2.7.8o].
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
                lay_nl, sch_nl = aliased, spice_alias
            alias_cmd = [
                "python3", PDK_LVS, f"--layout_netlist={lay_nl}",
                f"--netlist={sch_nl}", f"--topcell={cell}",
                f"--run_dir={alias_dir}",
                "--ignore_top_ports_mismatch", "--combine_devices",
                "--top_lvl_pins",
            ]
            run(alias_cmd, os.path.join(OUT, f"lvs_klayout_{cell}_alias.log"))
            kl_a = open(alias_log, errors="ignore").read()
            kl_al = open(os.path.join(OUT, f"lvs_klayout_{cell}_alias.log"),
                         errors="ignore").read()
            # Prefer Status table (cumulative logs can retain old ERROR).
            blob = kl_al if kl_al.strip() else kl_a
            st_pass = blob.rfind("| Status           | PASS")
            st_fail = blob.rfind("| Status           | FAIL")
            if st_pass >= 0 or st_fail >= 0:
                res["klayout_pass"] = st_pass > st_fail
            else:
                last_ok = max(
                    kl_a.rfind("Congratulations! Netlists match"),
                    kl_al.rfind("Congratulations! Netlists match"))
                last_bad = max(
                    kl_a.rfind("ERROR : Netlists don't match"),
                    kl_al.rfind("ERROR : Netlists don't match"))
                res["klayout_pass"] = last_ok > last_bad and last_ok >= 0
            res["klayout_sub_alias"] = True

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
        f"- KLayout LVS: **{'PASS' if r['klayout_pass'] else 'FAIL'}**",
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
