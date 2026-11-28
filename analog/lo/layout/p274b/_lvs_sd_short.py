#!/usr/bin/env python3
"""List S==D MOS in sch leaves and layout extract [LVS]."""
from __future__ import annotations

import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def parse_mos(path: str):
    text = open(path, errors="ignore").read()
    lines: list[str] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s.startswith("*"):
            continue
        if s.startswith("+"):
            if lines:
                lines[-1] += " " + s[1:].strip()
            continue
        lines.append(s)
    out = []
    for s in lines:
        low = s.lower()
        if "sg13_lv_nmos" not in low and "sg13_lv_pmos" not in low:
            continue
        toks = s.replace("(", " ").replace(")", " ").split()
        if len(toks) < 5:
            continue
        name, d, g, snet, b = toks[0], toks[1], toks[2], toks[3], toks[4]
        typ = "nmos" if "sg13_lv_nmos" in low else "pmos"

        def prop(k: str):
            m = re.search(rf"\b{k}=([0-9.eE+-]+)", s, re.I)
            return float(m.group(1)) if m else None

        out.append(
            dict(
                name=name,
                typ=typ,
                d=d,
                g=g,
                s=snet,
                b=b,
                w=prop("w"),
                l=prop("l"),
                m=prop("m") or 1.0,
            )
        )
    return out


def main() -> int:
    print("=== S==D in sch leaves ===")
    total_sd = []
    for leaf in (
        "lo_bias",
        "lo_buffer",
        "cml_dff_uhf",
        "cml_conv",
        "lo_johnson_uhf",
        "cml_latch_uhf",
    ):
        p = os.path.join(OUT, f"{leaf}.spice")
        if not os.path.isfile(p):
            print(f"{leaf}: missing spice")
            continue
        mos = parse_mos(p)
        sd = [x for x in mos if x["d"] == x["s"]]
        print(f"{leaf}: {len(sd)} S==D of {len(mos)}")
        for x in sd:
            print(
                f"  {x['name']} {x['typ']} W={x['w']} L={x['l']} "
                f"D=S={x['d']} G={x['g']} B={x['b']}"
            )
            total_sd.append((leaf, x))

    print("=== S==D in layout extract ===")
    mos = parse_mos(os.path.join(OUT, "lvs_lo_uhf_top", "lo_uhf_top_extracted.cir"))
    sd = [x for x in mos if x["d"] == x["s"]]
    print(f"extract: {len(sd)} S==D of {len(mos)}")
    for x in sd[:30]:
        print(f"  {x['name']} {x['typ']} W={x['w']} D=S={x['d']} G={x['g']}")

    print(
        f"\nSch S==D count={len(total_sd)} — layout extract typically drops these "
        f"(netgen device gap) [LVS]"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
