#!/usr/bin/env python3
"""P3.1d / P3.4d — generate rx_lna.sch / .sym (D30 directed full-band).

No source follower. C_eff = Cgs + Cex ≈ 5–6 pF (Bode–Fano [HAND]);
Ls set for Re(Zin) = gm·Ls/C_eff ≈ 50 Ω. PMOS current-source cascode load, biased by a replica;
optional small series shunt-peaking (VDD–R–L–drain) only if P3.4d
NF corners need it (≤≈25 nH, ≤≈0.06 mm², away from L2n0). On-chip series attenuator
0/−6/−12/−24 into the mixer/TIA load (testbench). Two-section board match
(real inductor Q; VHF re-tuned P3.4c) stays in the testbench.

Env: LNA_RLOAD (ohm, default 280), LNA_LPEAK (e.g. 22n or 0 / empty = none).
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
LS = "8.2n"
CEX = "3.3p"
CG = "20p"
COUT = "20p"
RBIAS = "5k"
RLOAD = os.environ.get("LNA_RLOAD", "280")
# P3.9g PMOS load. Replica is 1/5 of the load. rrep sets the replica current.
W_LOAD = "400u"
NG_LOAD = 40
W_REP = "80u"
NG_REP = 8
L_LOAD = "0.5u"
RREP = "390"
CVREP = "20p"
LPEAK = os.environ.get("LNA_LPEAK", "").strip()
W_REF = "5u"
NG_REF = 1
RS6 = "820"
RS12 = "2700"
RS24 = "12000"
W_SW = "80u"
NG_SW = 16


def _refresh_env() -> None:
    global RLOAD, LPEAK
    RLOAD = os.environ.get("LNA_RLOAD", "280")
    LPEAK = os.environ.get("LNA_LPEAK", "").strip()
    if LPEAK in ("0", "0n", "none", "None"):
        LPEAK = ""


def _has_peak() -> bool:
    return bool(LPEAK) and not LPEAK.startswith("0")


def build() -> None:
    _refresh_env()
    path = os.path.join(HERE, "rx_lna.sch")
    s = Sch("rx_lna", path)
    tag = f"L{LPEAK}" if _has_peak() else "noPeak"
    s.title(f"rx_lna_P39g_PMOSload_{tag}")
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
    # Load is a PMOS current source. The replica diode and rrep set vrep.
    # cvrep holds vrep at AC ground so the load stays a current source.
    s.pmos("mload", "drain", "vrep", "vr_ana2", "vr_ana2", W_LOAD, L_LOAD, NG_LOAD)
    s.pmos("mrep", "vrep", "vrep", "vr_ana2", "vr_ana2", W_REP, L_LOAD, NG_REP)
    s.res("rrep", "vrep", "0", RREP)
    s.capa("cvrep", "vrep", "0", CVREP)
    if _has_peak():
        s.ind("lpeak", "vr_ana2", "drain", LPEAK)

    s.capa("cout", "drain", "att_in", COUT)
    s.res("rbleed", "att_in", "0", "20k")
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
    s.res("rout_dc", "rf_out", "0", "50k")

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
    load = (
        f"  mload (drain vrep vr_ana2 vr_ana2) sg13_lv_pmos w={W_LOAD} l={L_LOAD} ng={NG_LOAD}\n"
        f"  mrep (vrep vrep vr_ana2 vr_ana2) sg13_lv_pmos w={W_REP} l={L_LOAD} ng={NG_REP}\n"
        f"  rrep (vrep 0) resistor r={RREP} noisy=1\n"
        f"  cvrep (vrep 0) capacitor c={CVREP}\n"
    )
    if _has_peak():
        load += f"  lpeak (vr_ana2 drain) inductor l={LPEAK}\n"
        note = f"PMOS load + Lpeak={LPEAK} (P3.9g)"
    else:
        note = "PMOS current-source load, replica bias (P3.9g)"
    return f"""// rx_lna P3.9g — keep in sync with build_lna.py
// {note}
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r={RBIAS}
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}
  ls (src 0) inductor l={LS}
  cex (gate src) capacitor c={CEX}
  cg (rf_in gate) capacitor c={CG}
{load}  cout (drain att_in) capacitor c={COUT}
  rbleed (att_in 0) resistor r=20k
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
  rout_dc (rf_out 0) resistor r=50k
ends
"""


if __name__ == "__main__":
    build()
