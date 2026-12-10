#!/usr/bin/env python3
"""Generate vr_lo_cout xschem leaf + SVG/PDF export [decisions 2026-12-10]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gen_xschem as GX  # noqa: E402
from run_equiv_and_checks import xschem_export  # noqa: E402


def main():
    GX.write_xschemrc()
    sch = GX.gen_vr_lo_cout()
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
