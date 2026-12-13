#!/usr/bin/env python3
"""P3.1c — generate rx_lna.sch / .sym (D30 + Cex + active load + SF buffer).

Cascode LNA on VR_ANA2 with Cex (lower Qin), Iref tracking, PMOS load,
source-follower buffer to drive 50 Ω, then series switched attenuator
0/−6/−12/−24 dB. Off-chip Lg (real Q) + Cp in the testbench.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

W_IN = "100u"
W_CAS = "100u"
NG = 20
L = "0.13u"
LS = "5.6n"
CEX = "3.3p"
CG = "20p"
COUT = "20p"
RBIAS = "5k"
W_REF = "5u"
NG_REF = 1
# LNA PMOS load
W_P_DIO = "5u"
NG_P_DIO = 1
W_P_LOAD = "100u"
NG_P_LOAD = 20
RPAR = "2.2k"
# Source follower: ~1 mA bias (W_BUF_BIAS/W_REF ≈ 5–6)
W_BUF = "40u"
NG_BUF = 4
W_BUF_BIAS = "18u"   # ~0.6 mA → keep total Id ≤ 4.5 mA
NG_BUF_BIAS = 1
# Series attenuator into 50 Ω (retuned in run_p31c)
RS6 = "40"
RS12 = "120"
RS24 = "680"
W_SW = "80u"
NG_SW = 16


def build() -> None:
    path = os.path.join(HERE, "rx_lna.sch")
    s = Sch("rx_lna", path)
    s.title("rx_lna_P31c_D30")
    ports = [
        "rf_in", "rf_out", "vr_ana2", "0",
        "iref", "vcas", "g0", "g1",
    ]
    for p in ports:
        s.iopin(p, side="left" if p != "rf_out" else "right")

    s.nmos("mref", "vbias", "vbias", "0", "0", W_REF, L, NG_REF)
    s.res("rbias", "vbias", "gate", RBIAS)

    s.nmos("ms", "cas", "gate", "src", "0", W_IN, L, NG)
    s.nmos("mc", "drain", "vcas", "cas", "0", W_CAS, L, NG)
    s.ind("ls", "src", "0", LS)
    s.capa("cex", "gate", "src", CEX)
    s.capa("cg", "rf_in", "gate", CG)

    s.nmos("mn_pb", "n_pb", "vbias", "0", "0", W_REF, L, NG_REF)
    s.pmos("mp_d", "n_pb", "n_pb", "vr_ana2", "vr_ana2", W_P_DIO, L, NG_P_DIO)
    s.pmos("mp_l", "drain", "n_pb", "vr_ana2", "vr_ana2", W_P_LOAD, L, NG_P_LOAD)
    s.res("rpar", "vr_ana2", "drain", RPAR)

    # AC to SF gate; DC bias ~0.75 V so SF is on; SF drives att_in.
    s.capa("cout", "drain", "buf_g", COUT)
    s.res("rbu", "vr_ana2", "buf_g", "100k")
    s.res("rbd", "buf_g", "0", "150k")
    s.nmos("mbuf", "vr_ana2", "buf_g", "att_in", "0", W_BUF, L, NG_BUF)
    s.nmos("mbuf_i", "att_in", "vbias", "0", "0", W_BUF_BIAS, L, NG_BUF_BIAS)

    s.res("rs6", "att_in", "n6", RS6)
    s.res("rs12", "att_in", "n12", RS12)
    s.res("rs24", "att_in", "n24", RS24)

    s.pmos("inv0p", "g0b", "g0", "vr_ana2", "vr_ana2", "1u", L, 1)
    s.nmos("inv0n", "g0b", "g0", "0", "0", "0.5u", L, 1)
    s.pmos("inv1p", "g1b", "g1", "vr_ana2", "vr_ana2", "1u", L, 1)
    s.nmos("inv1n", "g1b", "g1", "0", "0", "0.5u", L, 1)

    s.nmos("p00a", "mid00", "g0b", "att_in", "0", W_SW, L, NG_SW)
    s.nmos("p00b", "rf_out", "g1b", "mid00", "0", W_SW, L, NG_SW)
    s.nmos("p01a", "mid01", "g0", "n6", "0", W_SW, L, NG_SW)
    s.nmos("p01b", "rf_out", "g1b", "mid01", "0", W_SW, L, NG_SW)
    s.nmos("p10a", "mid10", "g0b", "n12", "0", W_SW, L, NG_SW)
    s.nmos("p10b", "rf_out", "g1", "mid10", "0", W_SW, L, NG_SW)
    s.nmos("p11a", "mid11", "g0", "n24", "0", W_SW, L, NG_SW)
    s.nmos("p11b", "rf_out", "g1", "mid11", "0", W_SW, L, NG_SW)
    s.res("rout_dc", "rf_out", "0", "10k")

    s.res("r_iref_tie", "iref", "vbias", "1")

    s.write()
    write_sym(os.path.join(HERE, "rx_lna.sym"), "rx_lna", ports)

    nl = os.path.join(HERE, "netlists", "rx_lna_core.inc")
    os.makedirs(os.path.dirname(nl), exist_ok=True)
    with open(nl, "w") as fh:
        fh.write(_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def _vacask() -> str:
    return f"""// rx_lna P3.1c — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r={RBIAS}
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}
  ls (src 0) inductor l={LS}
  cex (gate src) capacitor c={CEX}
  cg (rf_in gate) capacitor c={CG}
  mn_pb (n_pb vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}
  mp_d (n_pb n_pb vr_ana2 vr_ana2) sg13_lv_pmos w={W_P_DIO} l={L} ng={NG_P_DIO}
  mp_l (drain n_pb vr_ana2 vr_ana2) sg13_lv_pmos w={W_P_LOAD} l={L} ng={NG_P_LOAD}
  rpar (vr_ana2 drain) resistor r={RPAR}
  cout (drain buf_g) capacitor c={COUT}
  rbu (vr_ana2 buf_g) resistor r=100k
  rbd (buf_g 0) resistor r=150k
  mbuf (vr_ana2 buf_g att_in 0) sg13_lv_nmos w={W_BUF} l={L} ng={NG_BUF}
  mbuf_i (att_in vbias 0 0) sg13_lv_nmos w={W_BUF_BIAS} l={L} ng={NG_BUF_BIAS}
  rs6 (att_in n6) resistor r={RS6}
  rs12 (att_in n12) resistor r={RS12}
  rs24 (att_in n24) resistor r={RS24}
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l={L} ng=1
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l={L} ng=1
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p01a (mid01 g0 n6 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p10a (mid10 g0b n12 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p11a (mid11 g0 n24 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}
  rout_dc (rf_out 0) resistor r=10k
ends
"""


if __name__ == "__main__":
    build()
