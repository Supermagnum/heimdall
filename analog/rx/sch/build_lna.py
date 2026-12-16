#!/usr/bin/env python3
"""P3.1d / P3.4b — generate rx_lna.sch / .sym (D30 directed full-band).

No source follower. C_eff = Cgs + Cex ≈ 5–6 pF (Bode–Fano [HAND]);
Ls set for Re(Zin) = gm·Ls/C_eff ≈ 50 Ω. Resistive cascode load with
optional shunt-peaking inductor (P3.4b UHF Av). On-chip series attenuator
0/−6/−12/−24 into the mixer/TIA load (testbench). Two-section board match
(real inductor Q) stays in the testbench.

Env overrides: LNA_RLOAD (ohm), LNA_LPEAK (e.g. 68n or 0 for none).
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
# C_eff target ≈ 5.5 pF [HAND]; Cgs ~1.5 pF → Cex ≈ 4 pF. Ls for Re≈50.
LS = "8.2n"       # tuned P3.1d with Cex for Re(Zin)≈50
CEX = "3.3p"      # C_eff ≈ Cgs + 3.3 pF (Bode–Fano target region)
CG = "20p"
COUT = "20p"
RBIAS = "5k"
RLOAD = os.environ.get("LNA_RLOAD", "240")  # DC load; RF via Cout + atten
# Shunt peaking: vr_ana2 — R — n_ld — Lpeak — drain (Lpeak=0 → R only)
# P3.4b default 68n: UHF Friis ≤4 across corners [SCH]
LPEAK = os.environ.get("LNA_LPEAK", "68n")
W_REF = "5u"
NG_REF = 1
# Series attenuator into ~Z_mix (retuned in run_p31d)
RS6 = "820"
RS12 = "2700"
RS24 = "12000"
W_SW = "80u"
NG_SW = 16


def _has_peaking() -> bool:
    s = str(LPEAK).strip().lower()
    return s not in ("", "0", "0n", "0.0", "none", "off")


def _refresh_env() -> None:
    global RLOAD, LPEAK
    RLOAD = os.environ.get("LNA_RLOAD", RLOAD if "RLOAD" in dir() else "280")
    LPEAK = os.environ.get("LNA_LPEAK", LPEAK if "LPEAK" in dir() else "0")


def build() -> None:
    _refresh_env()
    path = os.path.join(HERE, "rx_lna.sch")
    s = Sch("rx_lna", path)
    peak = f"_Lp{LPEAK}" if _has_peaking() else ""
    s.title(f"rx_lna_P34b_R{RLOAD}{peak}")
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
    if _has_peaking():
        s.res("rload", "vr_ana2", "n_ld", RLOAD)
        s.ind("lpeak", "n_ld", "drain", LPEAK)
    else:
        s.res("rload", "vr_ana2", "drain", RLOAD)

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


def _load_lines() -> str:
    if _has_peaking():
        return (
            f"  rload (vr_ana2 n_ld) resistor r={RLOAD}\n"
            f"  lpeak (n_ld drain) inductor l={LPEAK}\n"
        )
    return f"  rload (vr_ana2 drain) resistor r={RLOAD}\n"


def _vacask() -> str:
    peak_note = f" + Lpeak={LPEAK}" if _has_peaking() else ""
    return f"""// rx_lna P3.4b — keep in sync with build_lna.py / rx_lna.sch
// Rload={RLOAD}{peak_note}
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w={W_REF} l={L} ng={NG_REF}
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r={RBIAS}
  ms (cas gate src 0) sg13_lv_nmos w={W_IN} l={L} ng={NG}
  mc (drain vcas cas 0) sg13_lv_nmos w={W_CAS} l={L} ng={NG}
  ls (src 0) inductor l={LS}
  cex (gate src) capacitor c={CEX}
  cg (rf_in gate) capacitor c={CG}
{_load_lines()}  cout (drain att_in) capacitor c={COUT}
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
