#!/usr/bin/env python3
"""IR and domain Vmin for VR_LO → band-top star routes [HAND + SCH].

Uses routes_lo_div_supply_star.json (layout Manhattan lengths) and
summary_lo_stage_currents.txt domain currents.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH_OUT = os.path.abspath(os.path.join(HERE, "..", "..", "sch", "out"))

# Domain ← stage current [SCH summary_lo_stage_currents]
# VHF ss/125 and ff_m40; UHF same corners
I_SS125 = {
    "uhf": {"vbuf": 0.956e-3, "vdv": 1.044e-3, "vcv": 0.495e-3,
            "vdg": 0.316e-3, "vdd": 0.750e-3},
    "vhf": {"vbuf": 1.211e-3, "vdv": 3.958e-3, "vcv": 0.467e-3,
            "vdg": 0.350e-3, "vdd": 0.750e-3},
}
I_MAX = {
    "uhf": {"vbuf": 1.199e-3, "vdv": 1.266e-3, "vcv": 0.643e-3,
            "vdg": 0.347e-3, "vdd": 0.750e-3},  # ff_125
    "vhf": {"vbuf": 1.528e-3, "vdv": 6.360e-3, "vcv": 0.505e-3,
            "vdg": 0.408e-3, "vdd": 0.750e-3},  # ff_m40
}
# VR_LO Vout at ss/125, I≈7 mA [SCH summary_vr_lo_cout_build / accepted]
V_LO_SS125 = 1.2415  # worst ramp / accepted [SCH]
V_GATE = 1.181  # divider TB minimum [D21]


def main():
    routes = json.load(open(os.path.join(OUT, "routes_lo_div_supply_star.json")))
    rows = []
    print("# Divider supply star — route IR and domain Vmin\n")
    print(f"V_LO ss/125 = **{V_LO_SS125:.4f} V** [SCH] "
          f"(`summary_vr_lo_cout_build` / accepted ramp).\n")
    print(f"RSTM2 @125 °C = {routes['RSTM2_125']*1e3:.2f} mΩ/sq; "
          f"W = {routes['TM_W']} µm TM2 [DS×HAND].\n")
    print("| band | domain | L µm | R Ω | I_ss mA | IR_ss mV | "
          "V_dom ss | ≥1.181 | I_max mA | IR_max mV |")
    print("|---|---|---:|---:|---:|---:|---:|---|---:|---:|")
    worst_v = 99.0
    worst_key = ""
    for r in routes["routes"]:
        band, net = r["band"], r["net"]
        R = r["R_ohm_125"]
        iss = I_SS125[band][net]
        imx = I_MAX[band][net]
        ir_ss = iss * R * 1e3
        ir_mx = imx * R * 1e3
        vdom = V_LO_SS125 - iss * R
        ok = vdom >= V_GATE
        if vdom < worst_v:
            worst_v = vdom
            worst_key = f"{band}/{net}"
        print(f"| {band} | {net} | {r['L_um']:.1f} | {R:.3f} | "
              f"{iss*1e3:.3f} | {ir_ss:.2f} | **{vdom:.4f}** | "
              f"{'PASS' if ok else 'FAIL'} | {imx*1e3:.3f} | {ir_mx:.2f} |")
        rows.append(dict(band=band, net=net, R=R, vdom=vdom, ok=ok,
                         ir_ss_mV=ir_ss, ir_max_mV=ir_mx))

    all_ok = all(x["ok"] for x in rows)
    print(f"\nWorst domain Vmin: **{worst_v:.4f} V** at {worst_key} "
          f"[HAND×SCH]. Gate ≥ {V_GATE} → "
          f"**{'PASS' if all_ok else 'FAIL'}**.\n")
    print("Note: only one band active at a time; each spur carries that "
          "band's domain current. Shared west-trunk resistance is counted "
          "fully in each spur L (conservative) [HAND].\n")
    print(f"GATE={'PASS' if all_ok else 'FAIL'}")

    lines = [
        "# Divider supply star — IR / Vmin [HAND + SCH + GDS]\n",
        f"Source: `routes_lo_div_supply_star.json`, "
        f"`summary_lo_stage_currents.txt`, V_LO={V_LO_SS125} [SCH].\n",
        f"Worst Vmin **{worst_v:.4f} V** ({worst_key}) vs ≥ {V_GATE} → "
        f"**{'PASS' if all_ok else 'FAIL'}**.\n",
        f"GATE={'PASS' if all_ok else 'FAIL'}\n",
    ]
    open(os.path.join(OUT, "summary_ir_div_supply_star.txt"), "w").write(
        "\n".join(lines))
    # also copy a fuller table
    with open(os.path.join(OUT, "summary_ir_div_supply_star.txt"), "a") as fh:
        fh.write("\n| band | domain | R Ω | V_dom ss | IR_max mV |\n")
        fh.write("|---|---|---:|---:|---:|\n")
        for x in rows:
            fh.write(f"| {x['band']} | {x['net']} | {x['R']:.3f} | "
                     f"{x['vdom']:.4f} | {x['ir_max_mV']:.2f} |\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
