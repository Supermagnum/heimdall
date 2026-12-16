#!/usr/bin/env python3
"""P3.4 — TIA (switched Rf/Cf PGA) + 3rd-order AAF.

PGA is in the TIA feedback: gain1:gain0 select Rf/Cf banks for
0/−6/−12/−24 dB while keeping Rf·Cf (TIA pole) constant. Divider removed.

FD-cascode VG OTA latched / polarity-flipped across the Rf range in
vacask SCH, so the TIA core is a pseudo-diff self-biased inverter
(spec option A). Rf banks are finite-gain calibrated at tt/27:

  00 → Rf=2000  Cf=0.25p   (0 dB)
  01 → Rf=1000  Cf=0.5p    (−6 dB)
  10 → Rf=650   Cf=0.769p  (−12 dB)
  11 → Rf=300   Cf=1.667p  (−24 dB)

AAF: 3× real-pole passive RC, fc≈0.8 MHz/pole (power in TIA).
Id I+Q ≤ 3 mA.

Run: python3 -u build_tia_aaf.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
L_INV = "0.5u"
W_P = "40u"
W_N = "20u"
NG_INV = 4
# Finite-gain calibrated Rf/Cf (τ = Rf·Cf ≈ 0.5 ns); retuned for 40u/0.5u
RF0, CF0 = "2000", "0.25p"
RF6, CF6 = "1000", "0.5p"
RF12, CF12 = "650", "0.769p"
RF24, CF24 = "300", "1.667p"
W_SW = "80u"
NG_SW = 8
W_SW24 = "120u"
NG_SW24 = 12
# Passive AAF pole (impedance scaled for noise: was 200k/1p)
# Default 50k/4p (same fc≈0.8 MHz). Override via AAF_R_KOHM env.
_aaf_rk = float(os.environ.get("AAF_R_KOHM", "50"))
R_P = f"{_aaf_rk:.0f}k" if _aaf_rk >= 1 else f"{_aaf_rk*1e3:.0f}"
# C = 1p * (200/R_k) so τ = R·C fixed
C_P = f"{1.0 * (200.0 / _aaf_rk):.4g}p"


def _tg(prefix: str, a: str, b: str, en: str, enb: str, fat: bool = False) -> list[str]:
    """CMOS transmission gate a↔b; en high / enb low to pass."""
    w, ng = (W_SW24, NG_SW24) if fat else (W_SW, NG_SW)
    return [
        f"  {prefix}n ({a} {en} {b} vss) sg13_lv_nmos w={w} l={L} ng={ng}",
        f"  {prefix}p ({a} {enb} {b} vdd) sg13_lv_pmos w={w} l={L} ng={ng}",
    ]


def _tia_sw_rf() -> str:
    """Inverter TIA + one-hot CMOS-TG switched Rf/Cf."""
    lines = [
        "// rx_tia_core — pseudo-diff inverter TIA, switched Rf/Cf PGA",
        "subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)",
        f"  mp_p (outp inp vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
        f"  mn_p (outp inp vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
        f"  mp_n (outn inn vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
        f"  mn_n (outn inn vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
        "  inv0p (gain0b gain0 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv0n (gain0b gain0 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  inv1p (gain1b gain1 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv1n (gain1b gain1 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        # One-hot: en00=~g0&~g1, en01=g0&~g1, en10=~g0&g1, en11=g0&g1
        "  na00p1 (n00 gain0b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na00p2 (n00 gain1b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na00n1 (n00 gain0b mid00 vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na00n2 (mid00 gain1b vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i00p (en00 n00 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i00n (en00 n00 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i00bp (en00b en00 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i00bn (en00b en00 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na01p1 (n01 gain0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na01p2 (n01 gain1b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na01n1 (n01 gain0 mid01 vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na01n2 (mid01 gain1b vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i01p (en01 n01 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i01n (en01 n01 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i01bp (en01b en01 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i01bn (en01b en01 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na10p1 (n10 gain0b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na10p2 (n10 gain1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na10n1 (n10 gain0b mid10 vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na10n2 (mid10 gain1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i10p (en10 n10 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i10n (en10 n10 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i10bp (en10b en10 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i10bn (en10b en10 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na11p1 (n11 gain0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na11p2 (n11 gain1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  na11n1 (n11 gain0 mid11 vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  na11n2 (mid11 gain1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i11p (en11 n11 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i11n (en11 n11 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  i11bp (en11b en11 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  i11bn (en11b en11 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        # Banks: R||C, TG on input side only (out always tied)
        f"  r0p (outp n0p) resistor r={RF0}",
        f"  r0n (outn n0n) resistor r={RF0}",
        f"  c0p (outp m0p) capacitor c={CF0}",
        f"  c0n (outn m0n) capacitor c={CF0}",
        f"  r6p (outp n6p) resistor r={RF6}",
        f"  r6n (outn n6n) resistor r={RF6}",
        f"  c6p (outp m6p) capacitor c={CF6}",
        f"  c6n (outn m6n) capacitor c={CF6}",
        f"  r12p (outp n12p) resistor r={RF12}",
        f"  r12n (outn n12n) resistor r={RF12}",
        f"  c12p (outp m12p) capacitor c={CF12}",
        f"  c12n (outn m12n) capacitor c={CF12}",
        f"  r24p (outp n24p) resistor r={RF24}",
        f"  r24n (outn n24n) resistor r={RF24}",
        f"  c24p (outp m24p) capacitor c={CF24}",
        f"  c24n (outn m24n) capacitor c={CF24}",
    ]
    lines += _tg("msw0rp", "n0p", "inp", "en00", "en00b")
    lines += _tg("msw0rn", "n0n", "inn", "en00", "en00b")
    lines += _tg("msw0cp", "m0p", "inp", "en00", "en00b")
    lines += _tg("msw0cn", "m0n", "inn", "en00", "en00b")
    lines += _tg("msw6rp", "n6p", "inp", "en01", "en01b")
    lines += _tg("msw6rn", "n6n", "inn", "en01", "en01b")
    lines += _tg("msw6cp", "m6p", "inp", "en01", "en01b")
    lines += _tg("msw6cn", "m6n", "inn", "en01", "en01b")
    lines += _tg("msw12rp", "n12p", "inp", "en10", "en10b")
    lines += _tg("msw12rn", "n12n", "inn", "en10", "en10b")
    lines += _tg("msw12cp", "m12p", "inp", "en10", "en10b")
    lines += _tg("msw12cn", "m12n", "inn", "en10", "en10b")
    lines += _tg("msw24rp", "n24p", "inp", "en11", "en11b", fat=True)
    lines += _tg("msw24rn", "n24n", "inn", "en11", "en11b", fat=True)
    lines += _tg("msw24cp", "m24p", "inp", "en11", "en11b", fat=True)
    lines += _tg("msw24cn", "m24n", "inn", "en11", "en11b", fat=True)
    lines += ["ends", ""]
    return "\n".join(lines) + "\n"


def _aaf3() -> str:
    """Passive 3× real-pole RC (fc≈0.8 MHz). Differential series-R / shunt-C."""
    return "\n".join([
        "// rx_aaf3 — 3× real-pole passive RC AAF (fc≈0.8 MHz)",
        "subckt rx_aaf3 (inp inn outp outn vdd vss)",
        f"  rs1p (inp n1p) resistor r={R_P}",
        f"  rs1n (inn n1n) resistor r={R_P}",
        f"  c1p (n1p vss) capacitor c={C_P}",
        f"  c1n (n1n vss) capacitor c={C_P}",
        f"  rs2p (n1p n2p) resistor r={R_P}",
        f"  rs2n (n1n n2n) resistor r={R_P}",
        f"  c2p (n2p vss) capacitor c={C_P}",
        f"  c2n (n2n vss) capacitor c={C_P}",
        f"  rs3p (n2p outp) resistor r={R_P}",
        f"  rs3n (n2n outn) resistor r={R_P}",
        f"  c3p (outp vss) capacitor c={C_P}",
        f"  c3n (outn vss) capacitor c={C_P}",
        "ends",
        "",
    ]) + "\n"


def _top() -> str:
    return "\n".join([
        "// rx_tia_aaf — switched-Rf inverter TIA + passive AAF3",
        "subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)",
        "  xtia (inp inn tp tn vdd vss gain0 gain1) rx_tia_core",
        "  xaaf (tp tn outp outn vdd vss) rx_aaf3",
        "ends",
        "",
    ]) + "\n"


def build() -> None:
    nl = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
    open(nl, "w").write(_tia_sw_rf() + _aaf3() + _top())
    print(f"wrote {nl}")

    path = os.path.join(HERE, "rx_tia_aaf.sch")
    s = Sch("rx_tia_aaf", path)
    s.title("rx_tia_aaf_P34_invSwRf_AAF3")
    ports = ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"]
    for p in ports:
        s.iopin(
            p,
            side="left" if p.startswith("in") or p in ("vdd", "vss", "gain0", "gain1") else "right",
        )
    s.res("rfp", "outp", "inp", RF0)
    s.capa("cfp", "outp", "inp", CF0)
    s.nmos("mn_p", "outp", "inp", "vss", "vss", W_N, L_INV, NG_INV)
    s.pmos("mp_p", "outp", "inp", "vdd", "vdd", W_P, L_INV, NG_INV)
    s.write()
    write_sym(os.path.join(HERE, "rx_tia_aaf.sym"), "rx_tia_aaf", ports)
    print(f"wrote {path}")

    # Mixer-compatible fixed-Rf leaf (max gain / 0 dB bank)
    core_nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    open(core_nl, "w").write(
        "\n".join([
            "// rx_tia_core P3.4 — fixed Rf=2000 inverter TIA (0 dB bank)",
            "subckt rx_tia_core (inp inn outp outn vdd vss)",
            f"  mp_p (outp inp vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mn_p (outp inp vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  mp_n (outn inn vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mn_n (outn inn vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  rfp (outp inp) resistor r={RF0}",
            f"  rfn (outn inn) resistor r={RF0}",
            f"  cfp (outp inp) capacitor c={CF0}",
            f"  cfn (outn inn) capacitor c={CF0}",
            "ends",
            "",
        ]) + "\n"
    )
    print(f"wrote {core_nl}")


if __name__ == "__main__":
    build()
