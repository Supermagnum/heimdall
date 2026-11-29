#!/usr/bin/env python3
"""Resized TSPC (W×1.5) f_max at C×1.0 and C×0.75 [SCH+PEX-RC×HAND].

Pass: ss ≥ 2.21 GHz (UHF) and ≥ 1.61 GHz (VHF) with C×1.0.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_tspc_pex_resize as R  # noqa: E402

NEED_UHF = 1.92e9 * 1.15  # 2.208 GHz
NEED_VHF = 1.40e9 * 1.15  # 1.610 GHz
W = 1.5
OPTS = [
    (1.0, "W×1.5; wiring C×1.0 (today's extract) [PEX-RC]"),
    (0.75, "W×1.5; wiring C×0.75 [PEX-RC×HAND]"),
]
CK0 = {"tspc_dff": 11.938, "tspc_dff_r": 12.393}


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(R.S1.OUT, exist_ok=True)
    lines = [
        "# Resized TSPC W×1.5 f_max [SCH + PEX-RC / HAND]\n\n",
        f"- Need ss ≥ **{NEED_UHF/1e9:.2f} GHz** (UHF) and "
        f"**{NEED_VHF/1e9:.2f} GHz** (VHF) at **C×1.0**.\n",
        "- Also report C×0.75 (layout tighten target).\n\n",
        "| Cell | W× | C× | Corner | f_max GHz | vs UHF | vs VHF | gate | note |\n",
        "|---|---:|---:|---|---:|---:|---:|---|---|\n",
    ]
    fails = []
    ss_c1 = {}
    for cell in ("tspc_dff", "tspc_dff_r"):
        for cs, note in OPTS:
            for corner in R.CORNERS:
                fm, pat = R.fmax(cell, W, cs, corner)
                if corner[0] == "ss":
                    if cs == 1.0:
                        ss_c1[cell] = fm
                        # tspc_dff must cover UHF; tspc_dff_r covers UHF retimer
                        need = NEED_UHF
                        gate = "PASS" if fm + 1e6 >= need else "FAIL"
                        if gate != "PASS":
                            fails.append(f"{cell} C×1.0 ss {fm/1e9:.2f}")
                    else:
                        need = NEED_VHF
                        gate = "PASS" if fm + 1e6 >= need else "FAIL"
                else:
                    gate = "—"
                lines.append(
                    f"| `{cell}` | {W:.2f} | {cs:.2f} | {corner[0]} | "
                    f"{fm/1e9:.2f} | {fm/NEED_UHF:.2f}× | {fm/NEED_VHF:.2f}× | "
                    f"**{gate}** | {note} |\n"
                )
                lines.append(f"  - `{pat}`\n")

    lines += ["\n## Clock C [PEX-RC×HAND]\n\n"]
    for cell, ck0 in CK0.items():
        for cs in (1.0, 0.75):
            lines.append(
                f"- `{cell}` C×{cs:.2f}: ck **{ck0*cs:.2f} fF** "
                f"(was {ck0:.2f}) [PEX-RC×HAND]\n"
            )
    # Current: dynamic CMOS — report HAND C·V·f scale vs sz2
    lines += [
        "\n## Added clock C / current [HAND]\n\n",
        "- vs sz2 extract: ck C ×1.0 → **same wiring fF**; MOS gate C "
        "scales ≈ W×1.5 in the sch devices [HAND].\n",
        "- Dynamic current scale ≈ W×1.5 (same f, V) vs size-2 [HAND]; "
        "measured chain currents in the tree run [SCH].\n",
    ]

    ok = (ss_c1.get("tspc_dff", 0) + 1e6 >= NEED_UHF
          and ss_c1.get("tspc_dff_r", 0) + 1e6 >= NEED_UHF)
    lines += [
        "\n## Gate (C×1.0 ss)\n\n",
        f"**{'PASS' if ok else 'FAIL'}** — "
        f"tspc_dff {ss_c1.get('tspc_dff', 0)/1e9:.2f} GHz, "
        f"tspc_dff_r {ss_c1.get('tspc_dff_r', 0)/1e9:.2f} GHz "
        f"vs ≥ {NEED_UHF/1e9:.2f} (covers VHF {NEED_VHF/1e9:.2f}).\n",
    ]
    if fails:
        lines.append("Fails: " + ", ".join(fails) + "\n")

    path = os.path.join(OUT, "summary_tspc_sz3_fmax.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print(f"TSPC_SZ3_{'PASS' if ok else 'FAIL'}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
