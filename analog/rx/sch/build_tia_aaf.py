#!/usr/bin/env python3
"""P3.4d — TIA (switched Rf/Cf PGA) + shrunk low-R AAF.

PGA is in the TIA feedback: gain1:gain0 select Rf/Cf banks for
0/−6/−12/−24 dB while keeping Rf·Cf (TIA AA pole) constant.

P3.4d vs P3.4:
  - Main AA pole in TIA Cf (fp ≈ 1.5 MHz); STF covers the rest.
  - Separate AAF shrunk to 2 real poles at low R (default 2 kΩ / 100 pF,
    fc≈0.8 MHz) so AAF thermal does not dominate after the TIA.
  - Inverter ~2× width (W 40/20 → 80/40, ng=4) for lower inoise / higher A0
    using D26 spare current.

Rf banks (finite-gain calibrated later if needed):

  00 → Rf=4000  Cf≈26.5p  (0 dB)
  01 → Rf=2000  Cf≈53.1p  (−6 dB)
  10 → Rf=1000  Cf≈106.1p (−12 dB)
  11 → Rf=380   Cf≈279.3p (−24 dB)

Env:
  TIA_NG (default 8), TIA_WP / TIA_WN (default 80u / 40u),
  TIA_RF0/6/12/24, TIA_FP_MHZ (default 1.5), AAF_POLES (0|2|3, default 2),
  AAF_R_OHM (default 2000).

Run: python3 -u build_tia_aaf.py
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
L_INV = os.environ.get("TIA_L", "0.5u")
W_P = os.environ.get("TIA_WP", "80u")
W_N = os.environ.get("TIA_WN", "40u")
NG_INV = int(os.environ.get("TIA_NG", "8"))
# Higher Rf → more closed-loop Zt / lower Rf noise (R1 headroom checked in run)
RF0 = os.environ.get("TIA_RF0", "4000")
RF6 = os.environ.get("TIA_RF6", "2000")
RF12 = os.environ.get("TIA_RF12", "1000")
RF24 = os.environ.get("TIA_RF24", "380")
_fp = float(os.environ.get("TIA_FP_MHZ", "1.5")) * 1e6
_tau = 1.0 / (2.0 * math.pi * _fp)
AAF_POLES = int(os.environ.get("AAF_POLES", "2"))
_aaf_r = float(os.environ.get("AAF_R_OHM", "2000"))
# C so fc≈0.8 MHz: C = 1/(2π R fc)
_aaf_fc = 0.8e6
_aaf_c_f = 1.0 / (2.0 * math.pi * _aaf_r * _aaf_fc)
R_P = f"{_aaf_r:.0f}" if _aaf_r >= 100 else f"{_aaf_r:.4g}"
C_P = f"{_aaf_c_f * 1e12:.4g}p"


def _cf(rf_ohm: float) -> str:
    c_f = _tau / rf_ohm
    return f"{c_f * 1e12:.4g}p"


CF0 = _cf(float(RF0))
CF6 = _cf(float(RF6))
CF12 = _cf(float(RF12))
CF24 = _cf(float(RF24))
W_SW = "120u"
NG_SW = 12
W_SW24 = "200u"
NG_SW24 = 20


def _refresh() -> None:
    global W_P, W_N, NG_INV, L_INV, RF0, RF6, RF12, RF24, _fp, _tau, CF0, CF6, CF12, CF24
    global AAF_POLES, _aaf_r, _aaf_c_f, R_P, C_P
    W_P = os.environ.get("TIA_WP", "80u")
    W_N = os.environ.get("TIA_WN", "40u")
    L_INV = os.environ.get("TIA_L", "0.5u")
    NG_INV = int(os.environ.get("TIA_NG", "8"))
    RF0 = os.environ.get("TIA_RF0", "4000")
    RF6 = os.environ.get("TIA_RF6", "2000")
    RF12 = os.environ.get("TIA_RF12", "1000")
    RF24 = os.environ.get("TIA_RF24", "380")
    _fp = float(os.environ.get("TIA_FP_MHZ", "1.5")) * 1e6
    _tau = 1.0 / (2.0 * math.pi * _fp)
    CF0, CF6, CF12, CF24 = (
        _cf(float(RF0)),
        _cf(float(RF6)),
        _cf(float(RF12)),
        _cf(float(RF24)),
    )
    AAF_POLES = int(os.environ.get("AAF_POLES", "2"))
    _aaf_r = float(os.environ.get("AAF_R_OHM", "2000"))
    _aaf_c_f = 1.0 / (2.0 * math.pi * _aaf_r * _aaf_fc)
    R_P = f"{_aaf_r:.0f}" if _aaf_r >= 100 else f"{_aaf_r:.4g}"
    C_P = f"{_aaf_c_f * 1e12:.4g}p"


def _tg(prefix: str, a: str, b: str, en: str, enb: str, fat: bool = False) -> list[str]:
    w, ng = (W_SW24, NG_SW24) if fat else (W_SW, NG_SW)
    return [
        f"  {prefix}n ({a} {en} {b} vss) sg13_lv_nmos w={w} l={L} ng={ng}",
        f"  {prefix}p ({a} {enb} {b} vdd) sg13_lv_pmos w={w} l={L} ng={ng}",
    ]


def _tia_sw_rf() -> str:
    hardwire = os.environ.get("TIA_HARDWIRE_RF0", "0") not in ("0", "", "false", "False")
    hdr = (
        "// rx_tia_core — pseudo-diff inverter TIA, switched Rf/Cf PGA (P3.4d)"
        + (" + hardwired Rf0/Cf0 (P3.6)" if hardwire else "")
    )
    lines = [
        hdr,
        "subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)",
        f"  mp_p (outp inp vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
        f"  mn_p (outp inp vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
        f"  mp_n (outn inn vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
        f"  mn_n (outn inn vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
        "  inv0p (gain0b gain0 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv0n (gain0b gain0 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  inv1p (gain1b gain1 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv1n (gain1b gain1 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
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
    ]
    if hardwire:
        # P3.6: always-on Rf0/Cf0 so Zin≈Rf/(1+A0) independent of en00
        lines += [
            f"  r0p (outp inp) resistor r={RF0} noisy=1",
            f"  r0n (outn inn) resistor r={RF0} noisy=1",
            f"  c0p (outp inp) capacitor c={CF0}",
            f"  c0n (outn inn) capacitor c={CF0}",
        ]
    else:
        lines += [
            f"  r0p (outp n0p) resistor r={RF0} noisy=1",
            f"  r0n (outn n0n) resistor r={RF0} noisy=1",
            f"  c0p (outp m0p) capacitor c={CF0}",
            f"  c0n (outn m0n) capacitor c={CF0}",
        ]
    lines += [
        f"  r6p (outp n6p) resistor r={RF6} noisy=1",
        f"  r6n (outn n6n) resistor r={RF6} noisy=1",
        f"  c6p (outp m6p) capacitor c={CF6}",
        f"  c6n (outn m6n) capacitor c={CF6}",
        f"  r12p (outp n12p) resistor r={RF12} noisy=1",
        f"  r12n (outn n12n) resistor r={RF12} noisy=1",
        f"  c12p (outp m12p) capacitor c={CF12}",
        f"  c12n (outn m12n) capacitor c={CF12}",
        f"  r24p (outp n24p) resistor r={RF24} noisy=1",
        f"  r24n (outn n24n) resistor r={RF24} noisy=1",
        f"  c24p (outp m24p) capacitor c={CF24}",
        f"  c24n (outn m24n) capacitor c={CF24}",
    ]
    if not hardwire:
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


def _aaf() -> str:
    if AAF_POLES <= 0:
        return ""
    lines = [
        f"// rx_aaf — {AAF_POLES}× real-pole passive RC (fc≈0.8 MHz, low-R P3.4d)",
        "subckt rx_aaf (inp inn outp outn vdd vss)",
    ]
    prev_p, prev_n = "inp", "inn"
    for i in range(1, AAF_POLES + 1):
        np_, nn = (f"n{i}p", f"n{i}n") if i < AAF_POLES else ("outp", "outn")
        lines += [
            f"  rs{i}p ({prev_p} {np_}) resistor r={R_P} noisy=1",
            f"  rs{i}n ({prev_n} {nn}) resistor r={R_P} noisy=1",
            f"  c{i}p ({np_} vss) capacitor c={C_P}",
            f"  c{i}n ({nn} vss) capacitor c={C_P}",
        ]
        prev_p, prev_n = np_, nn
    lines += ["ends", ""]
    return "\n".join(lines) + "\n"


def _cac() -> tuple[str, str, str]:
    """P3.6: series AC-couple at TIA input (blocks LNA/mixer DC into VG).

    Without C, LNA rf_out DC through Ron+Rpath into virtual ground forces
    I_dc·Rf ≫ Vdd and saturates the inverter — RF→BB Av collapses (~6 dB).
    """
    c = float(os.environ.get("TIA_CAC_F", "10e-9"))
    if c <= 0:
        return "", "inp", "inn"
    if c >= 1e-9:
        cs = f"{c*1e9:.4g}n"
    elif c >= 1e-12:
        cs = f"{c*1e12:.4g}p"
    else:
        cs = f"{c:.4g}"
    lines = (
        f"  // P3.6 AC-couple (C={cs}) — block mixer/LNA DC into TIA\n"
        f"  cac_p (inp xin_p) capacitor c={cs}\n"
        f"  cac_n (inn xin_n) capacitor c={cs}\n"
    )
    return lines, "xin_p", "xin_n"


def _top() -> str:
    cac, ip, inn = _cac()
    if AAF_POLES <= 0:
        return "\n".join([
            "// rx_tia_aaf — switched-Rf inverter TIA; AAF removed",
            "subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)",
            cac.rstrip("\n"),
            f"  xtia ({ip} {inn} outp outn vdd vss gain0 gain1) rx_tia_core",
            "ends",
            "",
        ]) + "\n"
    return "\n".join([
        f"// rx_tia_aaf — switched-Rf inverter TIA + AAF{AAF_POLES} (P3.4d/P3.6)",
        "subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)",
        cac.rstrip("\n"),
        f"  xtia ({ip} {inn} tp tn vdd vss gain0 gain1) rx_tia_core",
        "  xaaf (tp tn outp outn vdd vss) rx_aaf",
        "ends",
        "",
    ]) + "\n"


def build() -> None:
    _refresh()
    nl = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
    open(nl, "w").write(_tia_sw_rf() + _aaf() + _top())
    hw = os.environ.get("TIA_HARDWIRE_RF0", "0") not in ("0", "", "false", "False")
    print(
        f"wrote {nl}  (W={W_P}/{W_N} ng={NG_INV} fp={_fp/1e6:.2f} MHz "
        f"Cf0={CF0} AAF={AAF_POLES}×{R_P}/{C_P}"
        f"{' HARDWIRE_RF0' if hw else ''})"
    )

    path = os.path.join(HERE, "rx_tia_aaf.sch")
    s = Sch("rx_tia_aaf", path)
    s.title(
        f"rx_tia_aaf_P34d_W{W_P}_ng{NG_INV}_fp{_fp/1e6:.1f}M_AAF{AAF_POLES}"
    )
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

    core_nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    open(core_nl, "w").write(
        "\n".join([
            f"// rx_tia_core P3.4d — fixed Rf={RF0} Cf={CF0} (0 dB bank)",
            "subckt rx_tia_core (inp inn outp outn vdd vss)",
            f"  mp_p (outp inp vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mn_p (outp inp vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  mp_n (outn inn vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mn_n (outn inn vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  rfp (outp inp) resistor r={RF0} noisy=1",
            f"  rfn (outn inn) resistor r={RF0} noisy=1",
            f"  cfp (outp inp) capacitor c={CF0}",
            f"  cfn (outn inn) capacitor c={CF0}",
            "ends",
            "",
        ]) + "\n"
    )
    print(f"wrote {core_nl}")


if __name__ == "__main__":
    build()
