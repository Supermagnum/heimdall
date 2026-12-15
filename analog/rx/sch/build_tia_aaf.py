#!/usr/bin/env python3
"""P3.4 — TIA + PGA + 3rd-order OTA-RC AAF (D25 / D31 AA split).

Keeps proven single-stage FD cascode VG TIA (Miller set aside). Adds:
  - resistive PGA 0/−6/−12/−24 dB (g0,g1)
  - 3rd-order Butterworth-ish OTA-RC AAF, fc ≈ 1.5 MHz
Current target: TIA+AAF I+Q ≤ 3 mA.

Run: python3 -u build_tia_aaf.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
L_OTA = "2.0u"
# TIA (reuse P3.3 sizes)
W_TAIL = "20u"
NG_TAIL = 2
W_IN = "80u"
NG_IN = 8
W_LOAD = "80u"
NG_LOAD = 4
W_CM = "8u"
NG_CM = 1
RCM = "200k"
RBIAS = "15k"
RF_TIA = "2k"
CF_TIA = "0.25p"
# AAF OTA: ~1/3 current of TIA (~0.1 mA/core → 3× ≈ 0.3 mA/path)
W_TAIL_A = "6u"
NG_TAIL_A = 1
W_IN_A = "20u"
NG_IN_A = 2
W_LOAD_A = "20u"
NG_LOAD_A = 1
W_CM_A = "4u"
# Three cascaded real-pole VG stages, fc ≈ 0.8 MHz each (stopband for AA
# share ≥25/45 dB). τ=1/(2π·0.8e6)≈199 ns; C=1p → R=200k.
R_P = "200k"
C_P = "1p"
# PGA: resistive divider to CM (Rser / (Rser+Rshunt)); Rshunt=2k
RSH = "2k"
RS6 = "1.2k"    # ≈ −6 dB
RS12 = "3.6k"   # ≈ −12 dB
RS24 = "14k"    # ≈ −24 dB
W_SW = "10u"
NG_SW = 2


def _ota_fd(name: str, *, small: bool = False) -> str:
    """FD cascode OTA + CMFB, no Rf (building block)."""
    if small:
        wt, nt = W_TAIL_A, NG_TAIL_A
        wi, ni = W_IN_A, NG_IN_A
        wl, nl = W_LOAD_A, NG_LOAD_A
        wc, rb = W_CM_A, "40k"
    else:
        wt, nt = W_TAIL, NG_TAIL
        wi, ni = W_IN, NG_IN
        wl, nl = W_LOAD, NG_LOAD
        wc, rb = W_CM, RBIAS
    return "\n".join([
        f"// {name}",
        f"subckt {name} (inp inn outp outn vdd vss)",
        "  rcmh (vdd vcm) resistor r=20k",
        "  rcml (vcm vss) resistor r=20k",
        "  ccm (vcm vss) capacitor c=1p",
        f"  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  rbias (vdd nbias) resistor r={rb}",
        f"  mtail (tail nbias vss vss) sg13_lv_nmos w={wt} l={L_OTA} ng={nt}",
        f"  minp (xip inp tail vss) sg13_lv_nmos w={wi} l={L_OTA} ng={ni}",
        f"  minn (xin inn tail vss) sg13_lv_nmos w={wi} l={L_OTA} ng={ni}",
        "  rnd1 (vdd vncas) resistor r=12k",
        "  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  mcn_p (outp vncas xip vss) sg13_lv_nmos w={wi} l={L_OTA} ng={ni}",
        f"  mcn_n (outn vncas xin vss) sg13_lv_nmos w={wi} l={L_OTA} ng={ni}",
        f"  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w={wl} l={L_OTA} ng={nl}",
        f"  mln (outn vcmfb vdd vdd) sg13_lv_pmos w={wl} l={L_OTA} ng={nl}",
        f"  rcm1 (outp vsense) resistor r={RCM}",
        f"  rcm2 (outn vsense) resistor r={RCM}",
        "  csense (vsense vss) capacitor c=0.2p",
        f"  mct (ctail nbias vss vss) sg13_lv_nmos w={wc} l={L_OTA} ng=1",
        f"  mep (nplus vsense ctail vss) sg13_lv_nmos w={wc} l={L_OTA} ng=1",
        f"  men (nminus vcm ctail vss) sg13_lv_nmos w={wc} l={L_OTA} ng=1",
        f"  mpd (nplus nplus vdd vdd) sg13_lv_pmos w={wc} l={L_OTA} ng=1",
        f"  mpm (nminus nplus vdd vdd) sg13_lv_pmos w={wc} l={L_OTA} ng=1",
        "  rcmfb (nminus vcmfb) resistor r=1k",
        "  ccmfb (vcmfb vss) capacitor c=0.5p",
        "ends",
        "",
    ]) + "\n"


def _tia_core() -> str:
    """VG TIA = OTA + Rf/Cf."""
    return (
        _ota_fd("rx_ota_tia", small=False)
        + "\n".join([
            "// rx_tia_core P3.4 — FD cascode VG TIA (Rf 2k)",
            "subckt rx_tia_core (inp inn outp outn vdd vss)",
            "  xota (inp inn outp outn vdd vss) rx_ota_tia",
            f"  rfp (outp inp) resistor r={RF_TIA}",
            f"  rfn (outn inn) resistor r={RF_TIA}",
            f"  cfp (outp inp) capacitor c={CF_TIA}",
            f"  cfn (outn inn) capacitor c={CF_TIA}",
            "ends",
            "",
        ])
        + "\n"
    )


def _pga() -> str:
    """Divider PGA 0/−6/−12/−24 into AAF (g1 g0); shunt to vcm."""
    return "\n".join([
        "// rx_pga_bb — resistive divider PGA into AAF",
        "subckt rx_pga_bb (inp inn outp outn vdd vss g0 g1)",
        "  rcmh (vdd vcm) resistor r=20k",
        "  rcml (vcm vss) resistor r=20k",
        "  inv0p (g0b g0 vdd vdd) sg13_lv_pmos w=1u l=0.13u ng=1",
        "  inv0n (g0b g0 vss vss) sg13_lv_nmos w=0.5u l=0.13u ng=1",
        "  inv1p (g1b g1 vdd vdd) sg13_lv_pmos w=1u l=0.13u ng=1",
        "  inv1n (g1b g1 vss vss) sg13_lv_nmos w=0.5u l=0.13u ng=1",
        # Always present shunt at out (sets divider load)
        f"  rshp (outp vcm) resistor r={RSH}",
        f"  rshn (outn vcm) resistor r={RSH}",
        # 00: through (0 dB) — both selects active
        f"  t00a (m00 g0b inp vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t00b (outp g1b m00 vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t00c (m00n g0b inn vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t00d (outn g1b m00n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        # 01: −6 (g0=1,g1=0)
        f"  r6p (inp x6p) resistor r={RS6}",
        f"  r6n (inn x6n) resistor r={RS6}",
        f"  t01a (m01 g0 x6p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t01b (outp g1b m01 vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t01c (m01n g0 x6n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t01d (outn g1b m01n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        # 10: −12
        f"  r12p (inp x12p) resistor r={RS12}",
        f"  r12n (inn x12n) resistor r={RS12}",
        f"  t10a (m10 g0b x12p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t10b (outp g1 m10 vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t10c (m10n g0b x12n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t10d (outn g1 m10n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        # 11: −24
        f"  r24p (inp x24p) resistor r={RS24}",
        f"  r24n (inn x24n) resistor r={RS24}",
        f"  t11a (m11 g0 x24p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t11b (outp g1 m11 vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t11c (m11n g0 x24n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  t11d (outn g1 m11n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        "ends",
        "",
    ]) + "\n"


def _aaf3() -> str:
    """3 cascaded real-pole VG stages, fc≈1.5 MHz each."""
    return (
        _ota_fd("rx_ota_aaf", small=True)
        + "\n".join([
            "// rx_aaf3 — 3× real-pole OTA-RC (fc≈1.5 MHz) AAF",
            "subckt rx_aaf3 (inp inn outp outn vdd vss)",
            "  x1 (inp inn n1p n1n vdd vss) rx_ota_aaf",
            f"  rf1p (n1p inp) resistor r={R_P}",
            f"  rf1n (n1n inn) resistor r={R_P}",
            f"  c1p (n1p inp) capacitor c={C_P}",
            f"  c1n (n1n inn) capacitor c={C_P}",
            "  x2 (n1p n1n n2p n2n vdd vss) rx_ota_aaf",
            f"  rf2p (n2p n1p) resistor r={R_P}",
            f"  rf2n (n2n n1n) resistor r={R_P}",
            f"  c2p (n2p n1p) capacitor c={C_P}",
            f"  c2n (n2n n1n) capacitor c={C_P}",
            "  x3 (n2p n2n outp outn vdd vss) rx_ota_aaf",
            f"  rf3p (outp n2p) resistor r={R_P}",
            f"  rf3n (outn n2n) resistor r={R_P}",
            f"  c3p (outp n2p) capacitor c={C_P}",
            f"  c3n (outn n2n) capacitor c={C_P}",
            "ends",
            "",
        ])
        + "\n"
    )


def _top() -> str:
    return "\n".join([
        "// rx_tia_aaf — TIA + PGA + AAF3 (one BB path, differential)",
        "subckt rx_tia_aaf (inp inn outp outn vdd vss g0 g1)",
        "  xtia (inp inn tp tn vdd vss) rx_tia_core",
        "  xpga (tp tn ap an vdd vss g0 g1) rx_pga_bb",
        "  xaaf (ap an outp outn vdd vss) rx_aaf3",
        "ends",
        "",
    ]) + "\n"


def build() -> None:
    nl = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
    open(nl, "w").write(_tia_core() + _pga() + _aaf3() + _top())
    print(f"wrote {nl}")

    # xschem leaf: TIA+AAF symbol
    path = os.path.join(HERE, "rx_tia_aaf.sch")
    s = Sch("rx_tia_aaf", path)
    s.title("rx_tia_aaf_P34_TIA_PGA_AAF3")
    ports = ["inp", "inn", "outp", "outn", "vdd", "vss", "g0", "g1"]
    for p in ports:
        s.iopin(p, side="left" if p.startswith("in") or p in ("vdd", "vss", "g0", "g1") else "right")
    s.res("rfp", "outp", "inp", RF_TIA)
    s.res("rfn", "outn", "inn", RF_TIA)
    s.nmos("mtail", "tail", "nbias", "vss", "vss", W_TAIL, L_OTA, NG_TAIL)
    s.write()
    write_sym(os.path.join(HERE, "rx_tia_aaf.sym"), "rx_tia_aaf", ports)
    print(f"wrote {path}")

    # Also refresh rx_tia_core.inc standalone for mixer include compatibility
    core_nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    # Keep previous flat TIA for mixer (with Rf inside) — write compatible leaf
    open(core_nl, "w").write(
        "\n".join([
            "// rx_tia_core P3.4 — FD cascode OTA + CMFB VG TIA (flat, mixer-compatible)",
            "subckt rx_tia_core (inp inn outp outn vdd vss)",
            "  rcmh (vdd vcm) resistor r=20k",
            "  rcml (vcm vss) resistor r=20k",
            "  ccm (vcm vss) capacitor c=1p",
            "  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
            f"  rbias (vdd nbias) resistor r={RBIAS}",
            f"  mtail (tail nbias vss vss) sg13_lv_nmos w={W_TAIL} l={L_OTA} ng={NG_TAIL}",
            f"  minp (xip inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
            f"  minn (xin inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
            "  rnd1 (vdd vncas) resistor r=12k",
            "  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
            "  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1",
            f"  mcn_p (outp vncas xip vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
            f"  mcn_n (outn vncas xin vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
            f"  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
            f"  mln (outn vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
            f"  rcm1 (outp vsense) resistor r={RCM}",
            f"  rcm2 (outn vsense) resistor r={RCM}",
            "  csense (vsense vss) capacitor c=0.2p",
            f"  mct (ctail nbias vss vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
            f"  mep (nplus vsense ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
            f"  men (nminus vcm ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
            f"  mpd (nplus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng={NG_CM}",
            f"  mpm (nminus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng={NG_CM}",
            "  rcmfb (nminus vcmfb) resistor r=1k",
            "  ccmfb (vcmfb vss) capacitor c=0.5p",
            f"  rfp (outp inp) resistor r={RF_TIA}",
            f"  rfn (outn inn) resistor r={RF_TIA}",
            f"  cfp (outp inp) capacitor c={CF_TIA}",
            f"  cfn (outn inn) capacitor c={CF_TIA}",
            "ends",
            "",
        ]) + "\n"
    )
    print(f"wrote {core_nl}")


if __name__ == "__main__":
    build()
