#!/usr/bin/env python3
"""Generate VR_LO xschem + SVG/PDF export [SCH accepted ≈10 nV]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)

import gen_xschem as GX  # noqa: E402
from run_equiv_and_checks import xschem_export  # noqa: E402

PARAMS = os.path.join(REPO, "analog", "vco", "ldo", "out",
                      "vr_lo_accepted_params.txt")


def load_params():
    p = {}
    if not os.path.exists(PARAMS):
        return p
    for line in open(PARAMS):
        line = line.strip()
        if not line or "=" not in line or line.startswith("Sv"):
            continue
        k, v = line.split("=", 1)
        p[k] = float(v)
    # ints for ng
    for k in ("pair_ng", "mir_ng"):
        if k in p:
            p[k] = int(p[k])
    return p


def main():
    GX.write_xschemrc()
    params = load_params()
    print("VR_LO params:", params)
    sch = GX.gen_vr_lo(params)
    print(f"Wrote {sch.path} ({len(sch.devices)} devices)")
    info = xschem_export(sch.path)
    print(f"spice={info['spice']}")
    print(f"svg={info['svg']} pdf={info['pdf']}")
    print(f"netlist_rc={info['netlist_rc']} print_rc={info['print_rc']}")
    if info["print_rc"] and not info["svg"]:
        print("print_err:", info["print_err"][-300:])
    ok = bool(info["svg"] and info["pdf"])
    print(f"EXPORT={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
