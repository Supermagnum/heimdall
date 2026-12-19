#!/usr/bin/env python3
"""P3.9b — stage probe of schematic and PEX LNA [SCH+PEX-RC].

Voltages are AC magnitudes at the window centre, referred to the RF
source. PEX node names follow the Magic mesh: source a_34830_3686,
cascode node a_34736_3686, drain a_34736_6722.

Run inside the container from analog/rx/sch:
  python3 -u run_p39b_lna_probe.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39b_lna_probe.txt")
# P3.9 schematic chip-NF match, and the P3.9b PEX match.
SCH_MATCH = {
    "vhf": {"L1": 47e-9, "C1": 3.3e-12, "L2": 220e-9, "C2": 1.0e-12, "Q": 35.0},
    "uhf": {"L1": 15e-9, "C1": 1.5e-12, "L2": 22e-9, "C2": 0.5e-12, "Q": 40.0},
}
PEX_MATCH = {
    "vhf": {"L1": 68e-9, "C1": 15e-12, "L2": 330e-9, "C2": 0.30e-12, "Q": 35.0},
    "uhf": {"L1": 3.9e-9, "C1": 0.05e-12, "L2": 27e-9, "C2": 0.0, "Q": 40.0},
}
PEX_NODES = [
    ("rf_in", "rf_in"),
    ("gate", "xlna:res_drive_"),
    ("gate_finger", "xlna:rx_lna_core_0_gate_t0"),
    ("source", "xlna:a_34830_3686_t4"),
    ("cascode", "xlna:a_34736_3686_t0"),
    ("drain", "xlna:a_34736_6722_t3"),
    ("att_in", "xlna:rx_lna_att_0_att_in"),
    ("rf_out", "rf_out"),
]
SCH_NODES = [
    ("rf_in", "rf_in"),
    ("gate", "xlna:gate"),
    ("source", "xlna:src"),
    ("cascode", "xlna:cas"),
    ("drain", "xlna:drain"),
    ("att_in", "xlna:att_in"),
    ("rf_out", "rf_out"),
]


def db20(x: complex) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def match_block(m: dict, band: str) -> str:
    f0 = L.BANDS[band]["f0"]
    r1 = L.rg_of(m["L1"], m["Q"], f0)
    r2 = L.rg_of(m["L2"], m["Q"], f0)
    c2 = "" if m["C2"] == 0.0 else f"c2 (rf_in 0) capacitor c={m['C2']}\n"
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={L.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={r1:.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={r2:.6g}
{c2}"""


def deck(kind: str, band: str, f_hz: float) -> str:
    header = L.header("mos_tt") if kind == "sch" else P.header("mos_tt")
    match = SCH_MATCH[band] if kind == "sch" else PEX_MATCH[band]
    return (
        header
        + L.bias_sources(1.20, 0.95, 0.0, 0.0)
        + match_block(match, band)
        + """
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save all
  analysis ac1 ac values=[{f_hz:.6e}]
endc
"""
    )


def main() -> int:
    lines = ["# P3.9b LNA stage probe, tt/27", ""]
    ok = True
    for kind in ("sch", "pex"):
        for band, f0 in (("vhf", 152.5e6), ("uhf", 440.0e6)):
            name = f"p39b_probe_{kind}_{band}"
            try:
                L.run_vacask(name, deck(kind, band, f0))
                raw = L.raw("ac1")
                nodes = SCH_NODES if kind == "sch" else PEX_NODES
                have = set(str(n) for n in raw.names)
                missing = [n for _, n in nodes if n not in have]
                if missing:
                    sample = [n for n in have if "drive" in n or "gate" in n or "att_in" in n][:16]
                    raise RuntimeError(f"missing {missing}; sample {sample}")
                lines.append(f"## {kind} {band} {f0/1e6:.1f} MHz")
                lines.append("")
                lines.append("| Node | |V| dB re source |")
                lines.append("|---|---:|")
                prev = None
                for label, node in nodes:
                    v = complex(np.asarray(raw[node]).ravel()[0])
                    gdb = db20(v)
                    step = "" if prev is None else f"  step {gdb - prev:+.2f} dB"
                    lines.append(f"| {label} | {gdb:.2f} |")
                    print(f"{kind} {band} {label} {gdb:.2f}{step}", flush=True)
                    prev = gdb
                lines.append("")
            except Exception as exc:
                ok = False
                print(f"{kind} {band} FAIL {exc}", flush=True)
                lines.append(f"{kind} {band} FAIL {exc}")
                lines.append("")
    open(OUT, "w").write("\n".join(lines) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
