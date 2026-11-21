#!/usr/bin/env python3
"""Net-trace lo_inv W=0.5 NMOS in lo_johnson_uhf extract [LVS].

Reports whether each W=0.5 sg13_lv_nmos has S==D (netgen drops shorted
devices) or drain tied to vdg/gnd (supply short via routing). Cause of the
nand-stage loss: signal M3 rise at bb.right+2 shared the vdg supply spine.
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
EXT = os.path.join(OUT, "lvs_lo_johnson_uhf", "lo_johnson_uhf_extracted.cir")


def parse_mos(path: str):
    lines = open(path, errors="ignore").read().splitlines()
    mos, cur = [], None
    for ln in lines:
        if ln.startswith("M$"):
            if cur:
                mos.append(cur)
            cur = ln
        elif cur and ln.startswith("+"):
            cur += " " + ln[1:].strip()
        elif cur:
            mos.append(cur)
            cur = ln if ln.startswith("M$") else None
    if cur:
        mos.append(cur)
    out = []
    for m in mos:
        t = m.split()
        if len(t) < 6:
            continue
        # M$name d g s b model ... W=...
        d, g, s, b, model = t[1], t[2], t[3], t[4], t[5]
        wm = re.search(r"W=([0-9.eE+-]+)u?", m)
        w = float(wm.group(1)) if wm else None
        out.append({"raw": m, "d": d, "g": g, "s": s, "b": b,
                     "model": model, "w": w})
    return out


def main():
    if not os.path.exists(EXT):
        print(f"MISSING {EXT}", flush=True)
        return 1
    mos = parse_mos(EXT)
    w05 = [m for m in mos if m["w"] is not None and abs(m["w"] - 0.5) < 1e-6
           and "nmos" in m["model"]]
    sd = [m for m in mos if m["d"] == m["s"]]
    lines = [
        "# lo_johnson_uhf inv NMOS net trace [LVS]",
        f"- extracted: `{EXT}`",
        f"- total MOSFET: {len(mos)}",
        f"- W=0.5 NMOS count: {len(w05)} (expect 2 = Xi1+Xi2)",
        f"- S=D shorted devices: {len(sd)}",
        "",
    ]
    for i, m in enumerate(w05):
        drain_supply = m["d"] in ("vdg", "gnd", "vcv")
        lines.append(
            f"- invNMOS[{i}]: D={m['d']} G={m['g']} S={m['s']} "
            f"S==D={m['d']==m['s']} drain_is_supply={drain_supply}")
    if sd:
        lines.append("")
        lines.append("## Shorted devices (S=D) — netgen would drop these")
        for m in sd[:20]:
            lines.append(f"- W={m['w']} {m['model']}: D=G=S nets {m['d']}")
    lines.append("")
    lines.append(
        "## Root cause (nand stage) [LVS × HAND]\n"
        "1. Supply-spine collision: trunk rise at `src_bb.right+2` shared the "
        "vdg M3 spine (gnd at +4.5). Fix: rise at `right+7`.\n"
        "2. Phase-net short (observed): all four NAND rows reused the same "
        "drop X (`pin_a-2` / `pin_b-4`), so q1 and q1b shared one M3 column "
        "and merged. Net tracer: inv W=0.5 NMOS had D=G (a↔y), not S=D. "
        "Fix: one drop X per phase net west of the decode stack; keep "
        "floorplan.")
    path = os.path.join(OUT, "summary_trace_johnson_inv_nmos.txt")
    open(path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    print("WROTE", path, flush=True)
    # Pass criteria for proved nand+: both W=0.5 present, no S=D
    ok = len(w05) >= 2 and len(sd) == 0
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
