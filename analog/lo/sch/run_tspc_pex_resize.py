#!/usr/bin/env python3
"""Resize extracted TSPC: scale MOS W and wiring C on Magic pex.spice [SCH+PEX-RC/HAND].

Baseline pex toggle ss: tspc_dff 1.60 / tspc_dff_r 1.40 GHz. Target ≥ 1.61 GHz.
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(HERE, "..", "layout", "p274b", "out")
sys.path.insert(0, os.path.join(HERE, "..", "step1"))
import run_step1 as S1  # noqa: E402
import run_tspc_pex_fmax as T  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
TARGET = 1.40e9 * 1.15
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [x * 1e9 for x in (
    1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0)]


def sanitize(n: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", n)


def pex_scaled(cell: str, w_scale: float, c_scale: float) -> str:
    path = os.path.join(LAY, f"pex_{cell}", f"{cell}.pex.spice")
    body = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line[0] in "Xx":
            m = re.match(
                r"X(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(sg13_lv_[np]mos)\s+(.*)",
                line, re.I)
            if not m:
                continue
            tag, d, g, s, b, model, rest = m.groups()
            wm = re.search(r"w=([\d.]+)u", rest, re.I)
            lm = re.search(r"l=([\d.]+)u", rest, re.I)
            w = float(wm.group(1)) * w_scale if wm else 1.0
            l = lm.group(1) if lm else "0.13"
            d, g, s, b = map(sanitize, (d, g, s, b))
            body.append(
                f"x{sanitize(tag)} ({d} {g} {s} {b}) {model} "
                f"w={w:g}u l={l}u\n")
        elif line[0] in "Cc":
            m = re.match(r"C(\S+)\s+(\S+)\s+(\S+)\s+([\d.]+)f", line, re.I)
            if not m:
                continue
            tag, a, b, c = m.groups()
            a, b = sanitize(a), sanitize(b)
            if {a, b} <= {"gnd", "vdg", "0"}:
                continue
            body.append(
                f"c{sanitize(tag)} ({a} {b}) capacitor "
                f"c={float(c)*c_scale:g}f\n")
    raw = re.sub(r"\bgnd\b", "0", "".join(body))
    raw = re.sub(r"\bd\b", "q", raw)
    raw = re.sub(r"^c\S+ \(q q\) capacitor .*\n", "", raw, flags=re.M)
    nodes = set(re.findall(r"\ba_\d+_\d+_\b", raw))
    leaks = "".join(
        f"rk{i} ({n} 0) resistor r=1G\n" for i, n in enumerate(sorted(nodes)))
    return raw + leaks


def run_toggle(cell, w_scale, c_scale, corner, f):
    _, mos, vdd, temp = corner
    body = pex_scaled(cell, w_scale, c_scale)
    body = body.replace(" ck ", " ckp ").replace("(ck ", "(ckp ").replace(
        " ck)", " ckp)")
    body = f"vdg (vdg 0) vsource dc={vdd}\n" + body
    stop = (2 * 50 + 30) / f
    name = (f"tspc_pxr_{cell}_w{w_scale:.2f}_c{c_scale:.2f}_"
            f"{corner[0]}_{f/1e9:.2f}").replace(".", "p")
    d = S1.run(name, body, f, stop, corner, vdd / 2, vdd / 2, shape=6.0)
    fo, a = S1.freq(d["time"], np.real(d["q"]) - vdd / 2)
    ok = abs(fo * 2 / f - 1) < 0.02 and a > 0.35 * vdd
    return ok, fo, a


def fmax(cell, w_scale, c_scale, corner):
    marks, runs = [], []
    for f in FREQS:
        print(f"  {cell} W×{w_scale} C×{c_scale} {corner[0]} {f/1e9:.2f}",
              flush=True)
        try:
            ok, fo, a = run_toggle(cell, w_scale, c_scale, corner, f)
            marks.append(f"{f/1e9:g}{'+' if ok else '-'}")
            runs.append(ok)
            print(f"    fo={fo/1e9:.3f} a={a:.3f} {'OK' if ok else 'FAIL'}",
                  flush=True)
        except Exception as e:
            marks.append(f"{f/1e9:g}!")
            runs.append(False)
            print(f"    EXC {e}", flush=True)
    fm, started = 0.0, False
    for f, ok in zip(FREQS, runs):
        if ok:
            fm, started = f, True
        elif started:
            break
    return fm, " ".join(marks)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(S1.OUT, exist_ok=True)
    # (w_scale, c_scale, note) — w_scale 1 = layout sz2
    opts = [
        (1.0, 1.0, "baseline extracted"),
        (1.5, 0.75, "W×1.5 (~sz3); wiring C×0.75 [HAND]"),
        (2.0, 0.70, "W×2 (~sz4); wiring C×0.70 [HAND]"),
        (2.0, 0.60, "W×2; wiring C×0.60 [HAND aggressive]"),
    ]
    lines = [
        "# Extracted TSPC resize f_max [SCH + PEX-RC/HAND]\n\n",
        f"- Target ss ≥ **{TARGET/1e9:.2f} GHz**.\n",
        "- MOS W and all pex capacitors scaled; toggle d=q; ideal ck.\n\n",
        "| Cell | W× | C× | Corner | f_max GHz | vs 1.61 | gate | note |\n",
        "|---|---:|---:|---|---:|---:|---|---|\n",
    ]
    picks = {}
    for cell in ("tspc_dff", "tspc_dff_r"):
        for ws, cs, note in opts:
            for corner in CORNERS:
                fm, pat = fmax(cell, ws, cs, corner)
                if corner[0] == "ss":
                    gate = "PASS" if fm + 1e6 >= TARGET else "FAIL"
                    if gate == "PASS" and cell not in picks:
                        picks[cell] = (ws, cs, fm, note)
                else:
                    gate = "—"
                lines.append(
                    f"| `{cell}` | {ws:.2f} | {cs:.2f} | {corner[0]} | "
                    f"{fm/1e9:.2f} | {fm/TARGET:.2f}× | **{gate}** | "
                    f"{note} |\n"
                )
                lines.append(f"  - `{pat}`\n")

    # ck C estimate
    lines += ["\n## Clock C after scale [PEX-RC×HAND]\n\n"]
    for cell, ck0 in (("tspc_dff", 11.938), ("tspc_dff_r", 12.393)):
        for cs in (0.75, 0.70, 0.60):
            lines.append(
                f"- `{cell}` C×{cs:.2f}: ck **{ck0*cs:.2f} fF** "
                f"(was {ck0:.2f}) [PEX-RC×HAND]\n"
            )

    lines += ["\n## Gate\n\n"]
    if len(picks) == 2:
        lines.append("**PASS**\n")
        for cell, (ws, cs, fm, note) in picks.items():
            lines.append(
                f"- `{cell}`: W×{ws} C×{cs} → f_max **{fm/1e9:.2f} GHz** "
                f"— {note}\n"
            )
        open(os.path.join(OUT, "tspc_pex_resize_pick.txt"), "w").write(
            "\n".join(
                f"{c} W={picks[c][0]} C={picks[c][1]} "
                f"fmax={picks[c][2]/1e9:.2f}"
                for c in ("tspc_dff", "tspc_dff_r"))
            + "\n")
        rc = 0
    else:
        lines.append(
            "**FAIL** — no option reaches 1.61 GHz on extracted netlist.\n\n"
        )
        # CML Johnson current estimate for owner
        # 8 phases × CML latch pair ≈ 16 latch tails; use 0.3 mA like VHF ÷3
        i_john = 8 * 2 * 0.30e-3  # HAND: 8 DFFs × 2 latches × 0.3 mA
        i_vhf_now = 0.30e-3 * 3  # ÷3 three latches-ish — rough
        # Existing VHF LO from prior: 9.38 mA with TSPC; delta
        i_lo_cml = 1.14e-3 + 1.57e-3 + 0.48e-3 + i_john  # buf/cml/conv + john
        total = i_lo_cml + 3.59e-3 + 0.5e-3
        lines.append(
            f"### CML-Johnson alternative (VHF) vs D7 [HAND]\n\n"
            f"- Assume 8 CML MS ÷2 stages for Johnson at **0.30 mA**/latch "
            f"→ Johnson **{i_john*1e3:.2f} mA** [HAND].\n"
            f"- LO chain rough total + VCO/PLL ≈ **{total*1e3:.2f} mA** "
            f"vs ≤ 10 mA (D7); margin **{10-total*1e3:.2f} mA** [HAND].\n"
            f"- Uncertain without a full sch current run [TOOL not run].\n"
            f"\n**STOP for owner**.\n"
        )
        rc = 1

    path = os.path.join(OUT, "summary_tspc_pex_resize.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
