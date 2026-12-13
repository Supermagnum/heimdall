#!/usr/bin/env python3
"""P3.1b — generate rx_lna.sch / .sym (D30 cascode + Cex + on-chip gain).

On-chip: inductively degenerated cascode, Cex gate–source, constant-current
mirror bias from iref, resistive load, AC-coupled output, 2-bit attenuator
(0 / −6 / −12 / −24 dB). Off-chip Lg (real Q) + Cp stay in the testbench.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

# Core RF [HAND → tune in run_p31b_lna.py].
W_IN = "100u"
W_CAS = "100u"
NG = 20
L = "0.13u"
LS = "2.2n"
CEX = "1.2p"      # sets input Q / Re(Zin)=gm*Ls/Cgs_tot (tuned P3.1b)
RLOAD = "280"
CG = "20p"
COUT = "8p"
RBIAS = "5k"
# Mirror: Ms / Mref = 20 → I_LNA ≈ 20 * Iref (Iref set in testbench ≈ 175 µA).
W_REF = "5u"
NG_REF = 1


def build() -> None:
    path = os.path.join(HERE, "rx_lna.sch")
    s = Sch("rx_lna", path)
    s.title("rx_lna_P31b_D30")
    ports = [
        "rf_in", "rf_out", "vr_ana2", "0",
        "iref", "vcas", "g0", "g1",
    ]
    for p in ports:
        s.iopin(p, side="left" if p != "rf_out" else "right")

    # Constant-current bias: diode Mref; iref into vbias (= gate of Ms).
    s.nmos("mref", "vbias", "vbias", "0", "0", W_REF, L, NG_REF)
    s.res("rbias", "vbias", "gate", RBIAS)  # small R; AC isolation from bias

    # Inductively degenerated cascode + Cex.
    s.nmos("ms", "cas", "gate", "src", "0", W_IN, L, NG)
    s.nmos("mc", "drain", "vcas", "cas", "0", W_CAS, L, NG)
    s.ind("ls", "src", "0", LS)
    s.capa("cex", "gate", "src", CEX)
    s.capa("cg", "rf_in", "gate", CG)
    s.res("rload", "vr_ana2", "drain", RLOAD)

    # AC couple into on-chip attenuator (D30 gain steps).
    s.capa("cout", "drain", "att_in", COUT)
    s.res("ra1", "att_in", "t1", "70.7")
    s.res("ra2", "t1", "t2", "100")
    s.res("ra3", "t2", "t3", "200")
    s.res("ra4", "t3", "0", "50")

    # Local inverters for g0/g1 (1.2 V CMOS levels).
    s.pmos("inv0p", "g0b", "g0", "vr_ana2", "vr_ana2", "1u", L, 1)
    s.nmos("inv0n", "g0b", "g0", "0", "0", "0.5u", L, 1)
    s.pmos("inv1p", "g1b", "g1", "vr_ana2", "vr_ana2", "1u", L, 1)
    s.nmos("inv1n", "g1b", "g1", "0", "0", "0.5u", L, 1)

    # 00 → att_in (0 dB), 01 → t1 (−6), 10 → t2 (−12), 11 → t3 (−24).
    s.nmos("p00a", "mid00", "g0b", "att_in", "0", "40u", L, 8)
    s.nmos("p00b", "rf_out", "g1b", "mid00", "0", "40u", L, 8)
    s.nmos("p01a", "mid01", "g0", "t1", "0", "40u", L, 8)
    s.nmos("p01b", "rf_out", "g1b", "mid01", "0", "40u", L, 8)
    s.nmos("p10a", "mid10", "g0b", "t2", "0", "40u", L, 8)
    s.nmos("p10b", "rf_out", "g1", "mid10", "0", "40u", L, 8)
    s.nmos("p11a", "mid11", "g0", "t3", "0", "40u", L, 8)
    s.nmos("p11b", "rf_out", "g1", "mid11", "0", "40u", L, 8)
    s.res("rout_dc", "rf_out", "0", "10k")

    # Tie iref port to vbias (current into diode).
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
    return f"""// rx_lna P3.1b — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r={RBIAS}
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}
  ls (src 0) inductor l={LS}
  cex (gate src) capacitor c={CEX}
  cg (rf_in gate) capacitor c={CG}
  rload (vr_ana2 drain) resistor r={RLOAD}
  cout (drain att_in) capacitor c={COUT}
  ra1 (att_in t1) resistor r=70.7
  ra2 (t1 t2) resistor r=100
  ra3 (t2 t3) resistor r=200
  ra4 (t3 0) resistor r=50
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l={L} ng=1
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l={L} ng=1
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w=40u l={L} ng=8
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w=40u l={L} ng=8
  p01a (mid01 g0 t1 0) sg13_lv_nmos w=40u l={L} ng=8
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w=40u l={L} ng=8
  p10a (mid10 g0b t2 0) sg13_lv_nmos w=40u l={L} ng=8
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w=40u l={L} ng=8
  p11a (mid11 g0 t3 0) sg13_lv_nmos w=40u l={L} ng=8
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w=40u l={L} ng=8
  rout_dc (rf_out 0) resistor r=10k
ends
"""


if __name__ == "__main__":
    build()
