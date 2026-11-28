#!/usr/bin/env python3
"""m-weighted device inventory: flattened sch vs extracted [LVS]."""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def join_lines(text: str) -> list[str]:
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
    return lines


def parse_subckts(path: str) -> dict:
    subs: dict = {}
    cur = None
    pins = None
    body: list[str] = []
    for s in join_lines(open(path, errors="ignore").read()):
        low = s.lower()
        if low.startswith(".subckt"):
            toks = s.split()
            cur = toks[1]
            pins = toks[2:]
            body = []
            continue
        if low.startswith(".ends"):
            if cur is not None:
                subs[cur] = (pins, body)
            cur = None
            continue
        if cur is not None:
            body.append(s)
    return subs


def prop_f(s: str, k: str):
    m = re.search(rf"\b{k}=([0-9.eE+-]+)", s, re.I)
    return float(m.group(1)) if m else None


def expand(subs, name, pinmap, prefix, mos, caps, nets):
    pins, body = subs[name]
    local = {p: a for p, a in zip(pins, pinmap)}

    def ren(n: str) -> str:
        if n.lower() in ("0", "gnd"):
            return "gnd"
        if n in local:
            return local[n]
        return f"{prefix}{n}" if prefix else n

    for s in body:
        toks = s.replace("(", " ").replace(")", " ").split()
        if not toks:
            continue
        if toks[0][0] in "Xx":
            subname = None
            for t in reversed(toks[1:]):
                if t in subs:
                    subname = t
                    break
            if subname is None:
                continue
            idx = toks.index(subname)
            expand(
                subs,
                subname,
                [ren(x) for x in toks[1:idx]],
                f"{prefix}{toks[0]}.",
                mos,
                caps,
                nets,
            )
            continue
        low = s.lower()
        if "sg13_lv_nmos" in low or "sg13_lv_pmos" in low:
            typ = "nmos" if "sg13_lv_nmos" in low else "pmos"
            d, g, sn, b = map(ren, toks[1:5])
            for n in (d, g, sn, b):
                nets.add(n)
            w = prop_f(s, "w")
            m = prop_f(s, "m") or 1.0
            mos.append(
                dict(
                    name=prefix + toks[0],
                    typ=typ,
                    w=w,
                    l=prop_f(s, "l"),
                    m=m,
                    ng=prop_f(s, "ng") or 1.0,
                    mw=(w or 0) * m,
                    nets=(d, g, sn, b),
                    sd=(d == sn),
                )
            )
        elif "cap_cmim" in low:
            nets.update(ren(toks[1]), ren(toks[2]))
            caps.append(dict(name=prefix + toks[0], m=prop_f(s, "m") or 1))


def parse_extract(path: str):
    mos, caps, nets = [], [], set()
    in_sub = False
    for s in join_lines(open(path, errors="ignore").read()):
        low = s.lower()
        if low.startswith(".subckt"):
            in_sub = True
            nets.update(s.split()[2:])
            continue
        if low.startswith(".ends"):
            break
        if not in_sub:
            continue
        toks = s.replace("(", " ").replace(")", " ").split()
        if "sg13_lv_nmos" in low or "sg13_lv_pmos" in low:
            typ = "nmos" if "nmos" in low else "pmos"
            d, g, sn, b = toks[1:5]
            nets.update((d, g, sn, b))
            w = prop_f(s, "w")
            m = prop_f(s, "m") or 1.0
            mos.append(
                dict(
                    name=toks[0],
                    typ=typ,
                    w=w,
                    l=prop_f(s, "l"),
                    m=m,
                    ng=prop_f(s, "ng") or 1.0,
                    mw=(w or 0) * m,
                    nets=(d, g, sn, b),
                    sd=(d == sn),
                )
            )
        elif "cap_cmim" in low:
            nets.update(toks[1:3])
            caps.append(dict(name=toks[0], m=prop_f(s, "m") or 1))
    return mos, caps, nets


def summary(tag: str, mos, caps):
    n = [x for x in mos if x["typ"] == "nmos"]
    p = [x for x in mos if x["typ"] == "pmos"]
    print(f"{tag}: instances n={len(n)} p={len(p)} cap={len(caps)}")
    print(f"  m-sum n={sum(x['m'] for x in n):.0f} p={sum(x['m'] for x in p):.0f}")
    print(
        f"  m*W  n={sum(x['mw'] for x in n):.4g} p={sum(x['mw'] for x in p):.4g}"
    )
    print(f"  S==D instances: {sum(1 for x in mos if x['sd'])}")
    key = lambda x: (x["typ"], round(x["w"] or 0, 4), round(x["l"] or 0, 4))
    cnt: collections.Counter = collections.Counter()
    mw: collections.Counter = collections.Counter()
    for x in mos:
        cnt[key(x)] += x["m"]
        mw[key(x)] += x["mw"]
    return cnt, mw


def main() -> int:
    sch_path = os.path.join(OUT, "lo_uhf_top.spice")
    lay_path = os.path.join(OUT, "lvs_lo_uhf_top", "lo_uhf_top_extracted.cir")
    if not os.path.isfile(sch_path) or not os.path.isfile(lay_path):
        print("missing sch or extract", file=sys.stderr)
        return 1

    subs = parse_subckts(sch_path)
    top_pins, _ = subs["lo_uhf_top"]
    mos: list = []
    caps: list = []
    nets = set(top_pins) | {"gnd"}
    expand(subs, "lo_uhf_top", top_pins, "", mos, caps, nets)
    print("--- SCH flattened ---")
    sc, sm = summary("SCH", mos, caps)
    print(f"  nets_touched={len(nets)}")
    for x in mos:
        if x["sd"]:
            print(
                f"  SD {x['name']} {x['typ']} W={x['w']} "
                f"D=S={x['nets'][0]} G={x['nets'][1]}"
            )

    lay_mos, lay_caps, lay_nets = parse_extract(lay_path)
    print("--- LAY extracted ---")
    lc, lm = summary("LAY", lay_mos, lay_caps)
    print(f"  nets_in_extract≈{len(lay_nets)}")
    for x in lay_mos:
        if x["sd"]:
            print(
                f"  SD {x['name']} {x['typ']} W={x['w']} "
                f"D=S={x['nets'][0]} G={x['nets'][1]}"
            )

    print("--- delta m-count (sch - lay) by (typ,W,L) ---")
    for k in sorted(set(sc) | set(lc)):
        ds = sc[k] - lc[k]
        dw = sm[k] - lm[k]
        if abs(ds) > 0.01 or abs(dw) > 1e-6:
            print(
                f"  {k}: sch_m={sc[k]:.0f} lay_m={lc[k]:.0f} d_m={ds:.0f}  "
                f"mW_sch={sm[k]:.4g} mW_lay={lm[k]:.4g} d_mW={dw:.4g}"
            )
    wn = sum(x["mw"] for x in mos if x["typ"] == "nmos")
    wp = sum(x["mw"] for x in mos if x["typ"] == "pmos")
    wnl = sum(x["mw"] for x in lay_mos if x["typ"] == "nmos")
    wpl = sum(x["mw"] for x in lay_mos if x["typ"] == "pmos")
    print(f"total m*W nmos sch={wn:.4g} lay={wnl:.4g} d={wn - wnl:.4g}")
    print(f"total m*W pmos sch={wp:.4g} lay={wpl:.4g} d={wp - wpl:.4g}")
    if abs(wn - wnl) < 1e-6 and abs(wp - wpl) < 1e-6:
        print(
            "m*W match → instance-count gap is parallel/S==D merge "
            "representation, not a missing drawn device [LVS]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
