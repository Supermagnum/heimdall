#!/usr/bin/env python3
"""P3.1 — generate rx_lna.sch / .sym (D30 inductively degenerated cascode).

On-chip cell: cascode NMOS, source Ls, resistive load to VR_ANA2, AC-coupled
out, bias ports. Gain steps 0/−6/−12/−24 dB are a switched pad attenuator
after the cell in the P3.1 testbench (on-chip mux later). Off-chip per-band
input match is testbench-only (Lg + Cp).
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

# Sizing tuned in run_p31_lna.py for Id ≈ 3.4 mA typ ≤ 4.5 mA [SCH].
W_IN = "100u"
W_CAS = "100u"
NG = 20
L = "0.13u"
LS = "1.5n"
RLOAD = "250"
CG = "50p"
COUT = "10p"
RBIAS = "20k"


def build() -> None:
    path = os.path.join(HERE, "rx_lna.sch")
    s = Sch("rx_lna", path)
    s.title("rx_lna_P31_D30")
    ports = ["rf_in", "rf_out", "vr_ana2", "0", "vbias", "vcas"]
    for p in ports:
        s.iopin(p, side="left" if p != "rf_out" else "right")

    s.nmos("ms", "cas", "gate", "src", "0", W_IN, L, NG)
    s.nmos("mc", "drain", "vcas", "cas", "0", W_CAS, L, NG)
    s.ind("ls", "src", "0", LS)
    s.capa("cg", "rf_in", "gate", CG)
    s.res("rbias", "gate", "vbias", RBIAS)
    s.res("rload", "vr_ana2", "drain", RLOAD)
    s.capa("cout", "drain", "rf_out", COUT)
    s.res("rout_dc", "rf_out", "0", "10k")

    s.write()
    write_sym(os.path.join(HERE, "rx_lna.sym"), "rx_lna", ports)

    nl = os.path.join(HERE, "netlists", "rx_lna_core.inc")
    os.makedirs(os.path.dirname(nl), exist_ok=True)
    with open(nl, "w") as fh:
        fh.write(
            f"""// rx_lna core — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 vbias vcas)
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}
  ls (src 0) inductor l={LS}
  cg (rf_in gate) capacitor c={CG}
  rbias (gate vbias) resistor r={RBIAS}
  rload (vr_ana2 drain) resistor r={RLOAD}
  cout (drain rf_out) capacitor c={COUT}
  rout_dc (rf_out 0) resistor r=10k
ends
"""
        )
    print(f"wrote {path}")
    print(f"wrote {os.path.join(HERE, 'rx_lna.sym')}")
    print(f"wrote {nl}")


if __name__ == "__main__":
    build()
