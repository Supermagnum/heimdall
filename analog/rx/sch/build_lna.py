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

W_IN = "150u"
W_CAS = "150u"
NG = 30
L = "0.13u"
LS = "8.2n"
CEX = "3.3p"
CG = "20p"
COUT = "20p"
RBIAS = "5k"
RLOAD = os.environ.get("LNA_RLOAD", "280")
# P3.9h PMOS load. Replica is 112u / 1100u, about 1/10.
# A scaled cascode stack sinks the replica so the load stays in saturation.
W_LOAD = "1100u"
NG_LOAD = 110
W_REP = "112u"
NG_REP = 11
L_LOAD = "0.5u"
W_STK = "14.5u"
NG_STK = 2
CVREP = "20p"
# Slow drain servo. The divider sets 0.85 V at 1.20 V. A fixed 0.85 V
# reference leaves the ss/85 load margin under 0.1 V.
RSNS = "2Meg"
CSNS = "10p"
RREF1 = "175k"
RREF2 = "425k"
RTRIM = "100k"
RGDRV = "20k"
CGATE = "20p"
VCAS = 1.00
LPEAK = os.environ.get("LNA_LPEAK", "").strip()
W_REF = "7.5u"
NG_REF = 1
RS6 = "820"
RS12 = "2700"
RS24 = "12000"
W_SW = "80u"
NG_SW = 16
# Junction areas summed from the Magic extract of the current layout.
# Magic writes area with a p suffix, meaning 1e-12 m^2.
J_LOAD = ("212p", "212p", "1162.4u", "1162.4u")
J_REP = ("22.48p", "22.48p", "125.6u", "125.6u")
J_REF = ("2.55p", "2.55p", "15.7u", "15.7u")
J_CORE = ("29.70p", "29.70p", "169.9u", "169.9u")
J_STK = ("3.84p", "3.84p", "22.8u", "22.8u")
J_INVP = ("0.34p", "0.34p", "2.7u", "2.7u")
J_INVN = ("0.17p", "0.17p", "1.7u", "1.7u")
J_SW = ("15.84p", "15.84p", "90.6u", "90.6u")


def _j(vals):
    ad, as_, pd, ps = vals
    return dict(ad=ad, as_=as_, pd=pd, ps=ps)


def _jtxt(vals):
    ad, as_, pd, ps = vals
    return f" ad={ad} as={as_} pd={pd} ps={ps}"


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
    s.title(f"rx_lna_P39j_DCservo_{tag}")
    ports = [
        "rf_in", "rf_out", "vr_ana2", "0",
        "iref", "vcas", "g0", "g1",
    ]
    for p in ports:
        s.iopin(p, side="left" if p != "rf_out" else "right")

    s.nmos("mref", "vbias", "vbias", "0", "0", W_REF, L, NG_REF, **_j(J_REF))
    s.res("rbias", "vbias", "gate", RBIAS)

    s.nmos("ms", "cas", "gate", "src", "0", W_IN, L, NG, **_j(J_CORE))
    s.nmos("mc", "drain", "vcas", "cas", "0", W_CAS, L, NG, **_j(J_CORE))
    s.ind("ls", "src", "0", LS)
    s.capa("cex", "gate", "src", CEX)
    s.capa("cg", "rf_in", "gate", CG)
    # Load is a PMOS current source. The replica diode and a scaled
    # cascode stack set vrep. cvrep holds vrep at AC ground.
    s.pmos("mload", "drain", "vgld", "vr_ana2", "vr_ana2", W_LOAD, L_LOAD, NG_LOAD,
           **_j(J_LOAD))
    s.pmos("mrep", "vrep", "vrep", "vr_ana2", "vr_ana2", W_REP, L_LOAD, NG_REP,
           **_j(J_REP))
    s.nmos("ms_r", "cas_r", "gate", "0", "0", W_STK, L, NG_STK, **_j(J_STK))
    s.nmos("mc_r", "vrep", "vcas", "cas_r", "0", W_STK, L, NG_STK, **_j(J_STK))
    s.capa("cvrep", "vrep", "0", CVREP)
    # Drain DC is sensed through rsns/csns. The servo trims vgld.
    # n_sns falls when the sensed drain rises, which raises vgld.
    s.res("rsns", "drain", "vsns", RSNS)
    s.capa("csns", "vsns", "0", CSNS)
    s.res("rref1", "vr_ana2", "vref", RREF1)
    s.res("rref2", "vref", "0", RREF2)
    s.capa("cgate", "vgld", "0", CGATE)
    s.res("rtrim", "vrep", "vgld", RTRIM)
    s.nmos("mt_srv", "tail_s", "vbias", "0", "0", "0.5u", "4u", 1)
    s.nmos("mn_sns", "n_sns", "vref", "tail_s", "0", "4u", "1u", 1)
    s.nmos("mn_ref", "n_ref", "vsns", "tail_s", "0", "4u", "1u", 1)
    s.pmos("mp_sns", "n_sns", "n_ref", "vr_ana2", "vr_ana2", "4u", "1u", 1)
    s.pmos("mp_ref", "n_ref", "n_ref", "vr_ana2", "vr_ana2", "4u", "1u", 1)
    s.res("rgdrv", "n_sns", "vgld", RGDRV)
    if _has_peak():
        s.ind("lpeak", "vr_ana2", "drain", LPEAK)

    s.capa("cout", "drain", "att_in", COUT)
    s.res("rbleed", "att_in", "0", "20k")
    s.res("rs6", "att_in", "n6", RS6)
    s.res("rs12", "att_in", "n12", RS12)
    s.res("rs24", "att_in", "n24", RS24)

    s.pmos("inv0p", "g0b", "g0", "vr_ana2", "vr_ana2", "1u", L, 1, **_j(J_INVP))
    s.nmos("inv0n", "g0b", "g0", "0", "0", "0.5u", L, 1, **_j(J_INVN))
    s.pmos("inv1p", "g1b", "g1", "vr_ana2", "vr_ana2", "1u", L, 1, **_j(J_INVP))
    s.nmos("inv1n", "g1b", "g1", "0", "0", "0.5u", L, 1, **_j(J_INVN))

    s.nmos("p00a", "mid00", "g0b", "att_in", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p00b", "rf_out", "g1b", "mid00", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p01a", "mid01", "g0", "n6", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p01b", "rf_out", "g1b", "mid01", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p10a", "mid10", "g0b", "n12", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p10b", "rf_out", "g1", "mid10", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p11a", "mid11", "g0", "n24", "0", W_SW, L, NG_SW, **_j(J_SW))
    s.nmos("p11b", "rf_out", "g1", "mid11", "0", W_SW, L, NG_SW, **_j(J_SW))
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
        f"  mload (drain vgld vr_ana2 vr_ana2) sg13_lv_pmos w={W_LOAD} l={L_LOAD} ng={NG_LOAD}{_jtxt(J_LOAD)}\n"
        f"  mrep (vrep vrep vr_ana2 vr_ana2) sg13_lv_pmos w={W_REP} l={L_LOAD} ng={NG_REP}{_jtxt(J_REP)}\n"
        f"  ms_r (cas_r gate 0 0) sg13_lv_nmos w={W_STK} l={L} ng={NG_STK}{_jtxt(J_STK)}\n"
        f"  mc_r (vrep vcas cas_r 0) sg13_lv_nmos w={W_STK} l={L} ng={NG_STK}{_jtxt(J_STK)}\n"
        f"  cvrep (vrep 0) capacitor c={CVREP}\n"
        f"  rsns (drain vsns) resistor r={RSNS}\n"
        f"  csns (vsns 0) capacitor c={CSNS}\n"
        f"  rref1 (vr_ana2 vref) resistor r={RREF1}\n"
        f"  rref2 (vref 0) resistor r={RREF2}\n"
        f"  cgate (vgld 0) capacitor c={CGATE}\n"
        f"  rtrim (vrep vgld) resistor r={RTRIM}\n"
        f"  mt_srv (tail_s vbias 0 0) sg13_lv_nmos w=0.5u l=4u ng=1\n"
        f"  mn_sns (n_sns vref tail_s 0) sg13_lv_nmos w=4u l=1u ng=1\n"
        f"  mn_ref (n_ref vsns tail_s 0) sg13_lv_nmos w=4u l=1u ng=1\n"
        f"  mp_sns (n_sns n_ref vr_ana2 vr_ana2) sg13_lv_pmos w=4u l=1u ng=1\n"
        f"  mp_ref (n_ref n_ref vr_ana2 vr_ana2) sg13_lv_pmos w=4u l=1u ng=1\n"
        f"  rgdrv (n_sns vgld) resistor r={RGDRV}\n"
    )
    if _has_peak():
        load += f"  lpeak (vr_ana2 drain) inductor l={LPEAK}\n"
        note = f"PMOS load + Lpeak={LPEAK} (P3.9h)"
    else:
        note = "PMOS load, stack replica, drain DC servo (P3.9j)"
    return f"""// rx_lna P3.9j — keep in sync with build_lna.py
// {note}
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}{_jtxt(J_REF)}
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r={RBIAS}
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}{_jtxt(J_CORE)}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}{_jtxt(J_CORE)}
  ls (src 0) inductor l={LS}
  cex (gate src) capacitor c={CEX}
  cg (rf_in gate) capacitor c={CG}
{load}  cout (drain att_in) capacitor c={COUT}
  rbleed (att_in 0) resistor r=20k
  rs6 (att_in n6) resistor r={RS6}
  rs12 (att_in n12) resistor r={RS12}
  rs24 (att_in n24) resistor r={RS24}
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1{_jtxt(J_INVP)}
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l={L} ng=1{_jtxt(J_INVN)}
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l={L} ng=1{_jtxt(J_INVP)}
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l={L} ng=1{_jtxt(J_INVN)}
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p01a (mid01 g0 n6 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p10a (mid10 g0b n12 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p11a (mid11 g0 n24 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}{_jtxt(J_SW)}
  rout_dc (rf_out 0) resistor r=50k
ends
"""


if __name__ == "__main__":
    build()
