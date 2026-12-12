#!/usr/bin/env python3
"""Magic PEX-RC of the drawn tank feed (tp/tn TM1 trees).

Run inside hpretl/iic-osic-tools. Writes out/tank_feed_magic.json.
"""
from __future__ import annotations

import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pex_tank_feed")
GDS = os.path.join(HERE, "tank_feed.gds")
PDK_MAGICRC = "/foss/pdks/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc"
os.makedirs(OUT, exist_ok=True)


def run_magic():
    spice = os.path.join(OUT, "tank_feed.pex.spice")
    tcl = os.path.join(OUT, "pex_tank_feed.tcl")
    # Copy GDS next to the tcl so magic's cwd is the extract dir.
    local_gds = os.path.join(OUT, "tank_feed.gds")
    if os.path.abspath(GDS) != os.path.abspath(local_gds):
        open(local_gds, "wb").write(open(GDS, "rb").read())
    open(tcl, "w").write(f"""
crashbackups stop
drc off
gds read {local_gds}
load tank_feed
select top cell
flatten tank_feed_flat
load tank_feed_flat
cellname delete tank_feed
cellname rename tank_feed_flat tank_feed
select top cell
extract path {OUT}
ext2spice lvs
extresist threshold 0
extresist mindelay 0
extresist minres 0
extract do resistance
extract do coupling
extract all
ext2spice extresist on
ext2spice cthresh 0.0
ext2spice -p {OUT} -o {spice}
quit -noprompt
""")
    log = os.path.join(OUT, "magic_pex.log")
    cmd = ["magic", "-dnull", "-noconsole", "-rcfile", PDK_MAGICRC, tcl]
    print("+", " ".join(cmd), flush=True)
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=OUT, stdout=fh, stderr=subprocess.STDOUT)
    print(f"magic exit={r.returncode}", flush=True)
    if r.returncode != 0 or not os.path.exists(spice):
        raise SystemExit(f"Magic PEX failed, see {log}")
    return spice


def parse(spice):
    text = open(spice).read()
    caps = []
    ress = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s[0] in "*+.":
            continue
        parts = s.split()
        kind = parts[0][0].upper()
        if kind == "C" and len(parts) >= 4:
            caps.append((parts[1], parts[2], float(parts[3])))
        elif kind == "R" and len(parts) >= 4:
            # r value may be r= form
            val = None
            for p in parts[3:]:
                if p.startswith("r="):
                    val = float(p.split("=")[1])
                elif re.fullmatch(r"[0-9.eE+-]+", p):
                    val = float(p)
                    break
            if val is not None:
                ress.append((parts[1], parts[2], val))
    return text, caps, ress


def farad_to_fF(c):
    # Magic writes farads (1.2e-14) or with a suffix. float() of "10f"
    # fails; handle suffix.
    return c


def cap_value(token_or_float):
    if isinstance(token_or_float, float):
        v = token_or_float
        # If someone passed an already-float farad number.
        if v < 1e-6:
            return v * 1e15
        return v
    s = token_or_float.lower()
    mult = 1.0
    if s.endswith("ff"):
        return float(s[:-2])
    if s.endswith("pf"):
        return float(s[:-2]) * 1e3
    if s.endswith("f"):
        return float(s[:-1]) * 1e15
    return float(s) * 1e15


def main():
    spice = run_magic()
    text = open(spice).read()
    print("--- spice head ---")
    print("\n".join(text.splitlines()[:80]))
    caps_fF = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s[0] in "*+.":
            continue
        parts = s.split()
        if not parts[0].lower().startswith("c"):
            continue
        if len(parts) < 4:
            continue
        try:
            c = cap_value(parts[3])
        except ValueError:
            continue
        caps_fF.append({"a": parts[1], "b": parts[2], "c_fF": c, "raw": s})
    # Group by endpoint names containing tp / tn / 0 / substrate.
    summary = {
        "n_caps": len(caps_fF),
        "caps": caps_fF,
        "spice": spice,
    }
    out = os.path.join(HERE, "out", "tank_feed_magic.json")
    json.dump(summary, open(out, "w"), indent=2)
    open(out, "a").write("\n")
    print(f"caps {len(caps_fF)} -> {out}")


if __name__ == "__main__":
    main()
