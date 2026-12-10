#!/usr/bin/env python3
"""Generate VR_LO leaf schematics + hierarchical top; device/net compare; SVG/PDF.

[decisions 2026-12-10 — VR_LO rebuilt from leaf cells]
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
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
    for k in ("pair_ng", "mir_ng"):
        if k in p:
            p[k] = int(p[k])
    return p


def main():
    GX.write_xschemrc()
    params = load_params()
    print("VR_LO params:", params)

    accepted = GX.gen_vr_lo_flat_accepted(params)
    sch = GX.gen_vr_lo(params)
    leaves = sch.leaves
    ok, lines = GX.compare_vr_lo_devices(sch.devices, accepted.devices)
    for ln in lines:
        print(ln)
    summary = {
        "device_net_compare": "PASS" if ok else "FAIL",
        "n_devices": len(sch.devices),
        "n_accepted": len(accepted.devices),
        "lines": lines,
        "leaves": {},
        "exports": {},
    }
    for name, leaf in leaves.items():
        summary["leaves"][name] = {
            "path": leaf.path,
            "n_devices": len(leaf.devices),
            "ports": list(leaf.ports) if hasattr(leaf, "ports") else None,
            "device_names": [d.name for d in leaf.devices],
        }
        info = xschem_export(leaf.path)
        summary["exports"][name] = {
            "spice": info["spice"],
            "svg": info["svg"],
            "pdf": info["pdf"],
            "netlist_rc": info["netlist_rc"],
            "print_rc": info["print_rc"],
        }
        print(f"{name}: devices={len(leaf.devices)} "
              f"svg={bool(info['svg'])} pdf={bool(info['pdf'])} "
              f"netlist_rc={info['netlist_rc']} print_rc={info['print_rc']}")

    info_top = xschem_export(sch.path)
    summary["exports"]["vr_lo"] = {
        "spice": info_top["spice"],
        "svg": info_top["svg"],
        "pdf": info_top["pdf"],
        "netlist_rc": info_top["netlist_rc"],
        "print_rc": info_top["print_rc"],
    }
    print(f"vr_lo hier: svg={bool(info_top['svg'])} pdf={bool(info_top['pdf'])} "
          f"netlist_rc={info_top['netlist_rc']} print_rc={info_top['print_rc']}")

    path = os.path.join(OUT, "summary_vr_lo_leaves.json")
    with open(path, "w") as fh:
        json.dump(summary, fh, indent=2)
    print(f"Wrote {path}")

    exports_ok = all(
        summary["exports"][k].get("svg") and summary["exports"][k].get("pdf")
        for k in list(leaves) + ["vr_lo"]
    )
    print(f"COMPARE={'PASS' if ok else 'FAIL'} EXPORT={'PASS' if exports_ok else 'FAIL'}")
    return 0 if ok and exports_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
