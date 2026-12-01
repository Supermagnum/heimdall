#!/usr/bin/env python3
"""Regenerate tspc_dff / tspc_dff_r / lo_tspc xschem leaves at W×1.5 [SCH].

Also fingerprint-check against run_step2.tspc(sz=3) device widths.
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_hier_lo import tspc_body  # noqa: E402
from gen_leaf_xschem import write_leaf  # noqa: E402

OUT = os.path.join(HERE, "out")
SZ = 3.0
SZ_R = 6.0  # UHF retimer W×2 [decisions 2026-12-01]
# Mirror run_step2.tspc widths (sz=3): PMOS 3u, NMOS 1.5u [SCH]
SIM_CORE = [3.0, 3.0, 1.5, 3.0, 1.5, 1.5, 3.0, 1.5, 1.5]
# Retimer sz=6 pq=2: PMOS 6u / NMOS 3u, output PMOS 12u
SIM_CORE_R = [6.0, 6.0, 3.0, 6.0, 3.0, 3.0, 12.0, 3.0, 3.0]


def widths_from_body(body: str) -> list[tuple[str, float]]:
    rows = []
    for m in re.finditer(
            r"^(\S+) \([^)]+\) sg13_lv_([np]mos) w=([\d.]+)u",
            body, flags=re.M):
        rows.append((m.group(1), float(m.group(3))))
    return rows


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# TSPC leaves regen [SCH]\n\n",
        "- `tspc_dff` / `lo_tspc`: sz=3, pq=1 (PMOS 3 µm, NMOS 1.5 µm).\n",
        "- `tspc_dff_r`: sz=6, pq=2 (UHF W×2 retimer; output PMOS 12 µm).\n",
        "- **No Q keepers** (2026-12-01); 100Meg on a/b/q for DC [SCH].\n\n",
    ]
    specs = [
        ("lo_tspc", SZ, 1.0, "lo_tspc_sz3_nokeep"),
        ("tspc_dff", SZ, 1.0, "tspc_dff_sz3_W1p5_nokeep"),
        ("tspc_dff_r", SZ_R, 2.0, "tspc_dff_r_sz6_pq2_nokeep"),
    ]
    for name, sz, pq, title in specs:
        body = tspc_body(sz, pq, "d", "ck", "q", "vdg")
        write_leaf(name, ["d", "ck", "q", "vdg", "0"], body, title)
        lines.append(f"## `{name}`\n\n")
        for n, w in widths_from_body(body):
            lines.append(f"- `{n}` **{w:g} µm**\n")
        if "xkq" in body:
            lines.append("- **FAIL**: keepers still present\n")
        lines.append("\n")

    leaf = tspc_body(SZ, 1.0)
    leaf_core = [
        w for n, w in widths_from_body(leaf) if not n.startswith("xkq")]
    no_kq = "xkq" not in leaf
    match = leaf_core == SIM_CORE and no_kq
    leaf_r = tspc_body(SZ_R, 2.0)
    r_core = [
        w for n, w in widths_from_body(leaf_r) if not n.startswith("xkq")]
    r_ok = r_core == SIM_CORE_R and "xkq" not in leaf_r
    lines += [
        "## Sim vs leaf fingerprint\n\n",
        f"- Expected `run_step2.tspc(sz=3)` core: {SIM_CORE}\n",
        f"- `tspc_body(sz=3)` core: {leaf_core}\n",
        f"- Keepers absent: **{'yes' if no_kq else 'no'}**\n",
        f"- Expected `tspc_dff_r` sz=6 pq=2: {SIM_CORE_R}\n",
        f"- `tspc_body(sz=6,pq=2)` core: {r_core}\n",
        f"- `tspc_dff_r` match: **{'PASS' if r_ok else 'FAIL'}**\n",
        f"- Match: **{'PASS' if match and r_ok else 'FAIL'}** "
        f"(ring TSPC_SZ=3; UHF retimer TSPC_SZ_R=6).\n",
    ]
    match = match and r_ok
    path = os.path.join(OUT, "summary_tspc_leaf_nokeep.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("TSPC_LEAF_" + ("PASS" if match else "FAIL"), flush=True)
    return 0 if match else 1


if __name__ == "__main__":
    raise SystemExit(main())
