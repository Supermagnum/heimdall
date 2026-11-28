#!/usr/bin/env python3
"""P2.7.4d step 1 — Magic RC → lumped C/R + couplings ≥ 1 fF for band tops [PEX-RC].

Method matches VCO P2.7.3a: schematic PDK devices stay in the sch netlist;
wiring C/R and C_ij ≥ 1 fF come from Magic flatten extract. Writes:
  out/pex_<cell>/pex_lumped.json
  out/summary_pex_lumped_bandtops.txt
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
sys.path.insert(0, HERE)
import wiring_c_method as W  # noqa: E402

CELLS = {
    "lo_uhf_top": (
        "x_clk", "y",
        "x_p0", "x_p1", "x_p2", "x_p3",
        "tp", "tn", "ckp", "ckn", "gnd", "vbuf", "vdv", "vcv", "vdg", "vdd",
    ),
    "lo_vhf_top": (
        "x_clk", "y",
        "x_r1", "x_r2", "x_r3", "x_r4",
        "x_r1b", "x_r2b", "x_r3b", "x_r4b",
        "tp", "tn", "ckp", "ckn", "gnd", "vbuf", "vdv", "vcv", "vdg", "vdd",
        "vref",
    ),
}
COUP_MIN_FF = 1.0
EXT_THRESHOLD = 100  # mOhm
EXT_MINRES = 50


def ensure_gds(cell: str) -> str:
    gds = os.path.join(OUT, f"{cell}.gds")
    gz = gds + ".gz"
    if not os.path.isfile(gds):
        if not os.path.isfile(gz):
            raise SystemExit(f"missing {gds} / {gz}")
        with gzip.open(gz, "rb") as z, open(gds, "wb") as f:
            shutil.copyfileobj(z, f)
    return gds


def stamp_xclk_for_cell(cell: str, gds: str) -> None:
    """Stamp x_clk on the Johnson pin (PEX GDS only) — same as band-top PEX.

    Child pin texts are stripped at assemble; without this Magic leaves
    x_clk / y unbound [TOOL / run_pex_lo_*_top].
    """
    if cell == "lo_uhf_top":
        import run_pex_lo_uhf_top as U  # noqa: WPS433
        U.stamp_xclk_label(gds)
    elif cell == "lo_vhf_top":
        import run_pex_lo_vhf_top as V  # noqa: WPS433
        V.stamp_xclk_label(gds)
    else:
        raise SystemExit(f"no x_clk stamp for {cell}")


def run_magic_rc(cell: str) -> tuple[str, str]:
    """Full RC extract; keep .ext. Returns (ext_path, spice_path)."""
    pex = os.path.join(OUT, f"pex_lumped_{cell}")
    # Clean prior extract so Magic does not reuse stale unbound .ext
    if os.path.isdir(pex):
        for name in os.listdir(pex):
            if name.endswith((".ext", ".res.ext", ".pex.spice", ".nodes")):
                try:
                    os.remove(os.path.join(pex, name))
                except OSError:
                    pass
    os.makedirs(pex, exist_ok=True)
    gds_src = ensure_gds(cell)
    gds = os.path.join(pex, f"{cell}.gds")
    shutil.copy2(gds_src, gds)
    stamp_xclk_for_cell(cell, gds)
    spice = os.path.join(pex, f"{cell}.pex.spice")
    tcl = os.path.join(pex, "pex_rc.tcl")
    open(tcl, "w").write(f"""
crashbackups stop
drc off
gds read {gds}
load {cell}
select top cell
flatten {cell}_flat
load {cell}_flat
cellname delete {cell}
cellname rename {cell}_flat {cell}
select top cell
extract path {pex}
ext2spice lvs
extresist threshold {EXT_THRESHOLD}
extresist mindelay 0
extresist minres {EXT_MINRES}
extract do resistance
extract do unique
extract all
ext2spice extresist on
ext2spice cthresh 0.01
ext2spice -p {pex} -o {spice}
quit -noprompt
""")
    log = os.path.join(pex, "magic_pex_rc.log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl],
            cwd=pex, stdout=fh, stderr=subprocess.STDOUT)
    ext = os.path.join(pex, f"{cell}.ext")
    print(f"{cell}: magic exit={r.returncode} ext={os.path.exists(ext)} "
          f"spice={os.path.exists(spice)}", flush=True)
    if r.returncode != 0 or not os.path.exists(ext):
        raise SystemExit(f"Magic RC PEX failed for {cell}; see {log}")
    return ext, spice


def count_devices(path: str) -> dict:
    pref = Counter()
    models = Counter()
    if not os.path.isfile(path):
        return {"pref": {}, "models": {}, "lines": 0}
    n = 0
    for ln in open(path, errors="ignore"):
        s = ln.strip()
        if not s or s[0] in "*+.":
            continue
        n += 1
        pref[s.split()[0][0].upper()] += 1
        low = s.lower()
        for key in (
            "sg13_lv_nmos", "sg13_lv_pmos", "sg13_hv_nmos", "sg13_hv_pmos",
            "rhigh", "rppd", "cap_cmim", "cap_rfcmim",
        ):
            if key in low:
                models[key] += 1
                break
    return {"pref": dict(pref), "models": dict(models), "lines": n}


def series_r_ohm(spice: str, ports: tuple[str, ...]) -> dict[str, float]:
    """Min metal stub R from bare port name to port.* [PEX-RC].

    VCO tank pads had < 5 Ω stubs; LO phase / x_clk first hops are tens of
    ohms (long M1/M2 escapes). Take the minimum first-hop R with no 5 Ω
    cap so the JSON is non-empty [PEX-RC].
    """
    pat = re.compile(
        r"^R\S+\s+(\S+)\s+(\S+)\s+([0-9.eE+-]+)", re.I)
    best: dict[str, float] = {p: float("nan") for p in ports}
    if not os.path.isfile(spice):
        return best
    for ln in open(spice, errors="ignore"):
        m = pat.match(ln.strip())
        if not m:
            continue
        a, b, val = m.group(1), m.group(2), float(m.group(3))
        for p in ports:
            if (a == p and b.startswith(p + ".")) or (
                    b == p and a.startswith(p + ".")):
                cur = best[p]
                if cur != cur or val < cur:
                    best[p] = val
    return best


def couplings_ge(ext: str, interest: tuple[str, ...],
                 min_ff: float) -> list[tuple[str, str, float]]:
    find, _node_c, caps, _sub, _ports = W.parse_ext(
        ext, interest + ("vdd", "gnd", "sub!", "0"))
    roots = {p: find(p) for p in interest}
    inv = defaultdict(list)
    for p, r in roots.items():
        inv[r].append(p)
    out = []
    seen = set()
    for a, b, caf in caps:
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        ff = W.to_ff(caf)
        if ff < min_ff:
            continue
        pa = inv.get(ra, [a])[0]
        pb = inv.get(rb, [b])[0]
        key = tuple(sorted((pa, pb)))
        if key in seen:
            continue
        # Only keep if at least one end is an interest port root
        if ra not in inv and rb not in inv:
            continue
        if ra not in inv or rb not in inv:
            # one side anonymous — still report if other is interest
            pa = inv[ra][0] if ra in inv else a
            pb = inv[rb][0] if rb in inv else b
        seen.add(key)
        out.append((pa, pb, round(ff, 3)))
    out.sort(key=lambda t: -t[2])
    return out


def lvs_device_count(cell: str) -> tuple[int | None, int | None]:
    """Return (devices, nets) from netgen log if present."""
    log = os.path.join(OUT, f"netgen_{cell}.log")
    if not os.path.isfile(log):
        return None, None
    txt = open(log, errors="ignore").read()
    ms = re.findall(
        r"Circuit 1 contains (\d+) devices, Circuit 2 contains (\d+) devices\.\s*"
        r"Circuit 1 contains (\d+) nets,\s*Circuit 2 contains (\d+) nets",
        txt)
    if not ms:
        return None, None
    d1, d2, n1, n2 = map(int, ms[-1])
    return d1, n1


def process_cell(cell: str, interest: tuple[str, ...]) -> dict:
    ext, spice = run_magic_rc(cell)
    rows = W.wiring_per_net(ext, interest)
    coup = couplings_ge(ext, interest, COUP_MIN_FF)
    rser = series_r_ohm(spice, interest)
    sch = os.path.join(OUT, f"{cell}.spice")
    lvs = os.path.join(OUT, f"lvs_{cell}", f"{cell}_extracted.cir")
    cnt_pex = count_devices(spice)
    cnt_sch = count_devices(sch)
    cnt_lvs = count_devices(lvs)
    ndev, nnet = lvs_device_count(cell)
    # Headline loads for sch sims
    cy = None
    for cand in ("x_clk", "y"):
        if rows.get(cand, {}).get("bound") and rows[cand]["wire_ff"] > 0:
            cy = rows[cand]["wire_ff"]
            break
    phases = [p for p in interest if p.startswith("x_p") or p.startswith("x_r")]
    phase_c = {p: rows[p]["wire_ff"] for p in phases if p in rows}
    data = {
        "cell": cell,
        "method": "sch devices + Magic wiring C/R lumped; C_ij >= 1 fF",
        "tag": "[PEX-RC]",
        "cy_ff": cy,
        "phase_c_ff": phase_c,
        "r_series_ohm": {k: (None if v != v else round(v, 4))
                         for k, v in rser.items() if k in phases or k in (
                             "x_clk", "tp", "tn", "ckp", "ckn")},
        "couplings_ge_1fF": [
            {"a": a, "b": b, "ff": ff} for a, b, ff in coup[:80]
        ],
        "wiring_rows": {
            p: {"sub_ff": rows[p]["sub_ff"], "coup_ff": rows[p]["coup_ff"],
                "wire_ff": rows[p]["wire_ff"], "bound": rows[p]["bound"]}
            for p in interest if p in rows
        },
        "device_map": {
            "lvs_unique_devices": ndev,
            "lvs_unique_nets": nnet,
            "magic_pex_mos": (
                cnt_pex["models"].get("sg13_lv_nmos", 0)
                + cnt_pex["models"].get("sg13_lv_pmos", 0)
                + cnt_pex["models"].get("sg13_hv_nmos", 0)
                + cnt_pex["models"].get("sg13_hv_pmos", 0)
            ),
            "sch_spice_lines": cnt_sch["lines"],
            "lvs_cir_lines": cnt_lvs["lines"],
            "pex_spice_lines": cnt_pex["lines"],
            "note": (
                "LVS unique device count is hierarchical match; Magic flatten "
                "PEX expands geometry — MOS count compared for presence, not "
                "1:1 identity [TOOL]."
            ),
        },
        "paths": {"ext": ext, "spice": spice},
    }
    jpath = os.path.join(OUT, f"pex_lumped_{cell}", "pex_lumped.json")
    open(jpath, "w").write(json.dumps(data, indent=2) + "\n")
    open(os.path.join(OUT, f"pex_lumped_{cell}.json"), "w").write(
        json.dumps(data, indent=2) + "\n")
    print(f"WROTE {jpath}", flush=True)
    return data


def write_summary(results: dict[str, dict]) -> None:
    lines = [
        "# P2.7.4d — lumped PEX for lo_uhf_top / lo_vhf_top [PEX-RC]\n\n",
        "## Method\n\n",
        "- Magic flatten + `extract do resistance` + `ext2spice extresist on` "
        "(same family as VCO P2.7.3a) [TOOL].\n",
        "- **Wiring C** per port from `.ext` (substrate + coupling) "
        "[decisions 2026-11-20].\n",
        f"- Couplings listed if ≥ **{COUP_MIN_FF:.0f} fF** [PEX-RC].\n",
        "- Series R: min first-hop metal stub from bare port to `port.*` "
        "(LO escapes are tens–hundreds of Ω; not the VCO <5 Ω filter) "
        "[PEX-RC].\n",
        "- Post-layout sims use **schematic PDK devices** + these lumped "
        "C/R (not the full flattened RC graph) [PEX-RC lumped].\n\n",
    ]
    for cell, d in results.items():
        dm = d["device_map"]
        lines += [
            f"## {cell}\n\n",
            f"- C(y/x_clk) = **{d['cy_ff']:.2f} fF** [PEX-RC]\n"
            if d["cy_ff"] is not None else
            "- C(y/x_clk): **missing** [PEX-RC]\n",
            f"- LVS unique: {dm['lvs_unique_devices']} devices / "
            f"{dm['lvs_unique_nets']} nets [TOOL]\n",
            f"- Magic PEX MOS count (flat): **{dm['magic_pex_mos']}** "
            f"[PEX-RC]\n",
            f"- sch/LVS/PEX spice lines: {dm['sch_spice_lines']} / "
            f"{dm['lvs_cir_lines']} / {dm['pex_spice_lines']}\n\n",
            "### Phase / LO wiring C\n\n",
            "| net | wiring C | unit | tag |\n|---|---:|---|---|\n",
        ]
        for p, c in sorted(d["phase_c_ff"].items()):
            lines.append(f"| {p} | **{c:.3f}** | fF | [PEX-RC] |\n")
        lines.append("\n### Series R (first hop)\n\n")
        lines.append("| net | R | unit | tag |\n|---|---:|---|---|\n")
        for p, r in sorted(d["r_series_ohm"].items()):
            if r is None:
                lines.append(f"| {p} | — | Ω | [PEX-RC] unbound |\n")
            else:
                lines.append(f"| {p} | **{r:.2f}** | Ω | [PEX-RC] |\n")
        lines.append("\n### Couplings ≥ 1 fF (top 15)\n\n")
        for row in d["couplings_ge_1fF"][:15]:
            lines.append(
                f"- `{row['a']}`−`{row['b']}`: **{row['ff']:.2f} fF** "
                f"[PEX-RC]\n"
            )
        lines.append("\n")
    path = os.path.join(OUT, "summary_pex_lumped_bandtops.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)


def main() -> int:
    results = {}
    for cell, interest in CELLS.items():
        print(f"=== {cell} ===", flush=True)
        results[cell] = process_cell(cell, interest)
    write_summary(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
