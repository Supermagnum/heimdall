#!/usr/bin/env python3
"""Prove lo_div_supply_star DRC + both LVS tools [TOOL]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run_drc_lvs import prove  # noqa: E402


def main():
    r = prove("lo_div_supply_star")
    ok = r["drc_clean"] and r["klayout_pass"] and r["netgen_pass"]
    path = os.path.join(HERE, "out", "summary_drc_lvs_lo_div_supply_star.txt")
    open(path, "w").write(
        "# lo_div_supply_star DRC/LVS\n"
        f"- DRC: {'PASS' if r['drc_clean'] else 'FAIL'} "
        f"{r.get('drc_non_density')}\n"
        f"- KLayout: {'PASS' if r['klayout_pass'] else 'FAIL'}\n"
        f"- netgen: {'PASS' if r['netgen_pass'] else 'FAIL'}\n"
        f"- gate: {'PASS' if ok else 'FAIL'}\n"
    )
    print(f"GATE={'PASS' if ok else 'FAIL'}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
