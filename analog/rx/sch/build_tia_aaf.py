#!/usr/bin/env python3
"""P3.7f — TIA + low-R AAF builder.

Topologies via TIA_TOPO:
  fdmiller — FD 2-stage Miller OTA, PMOS input, telescopic S1, PMOS-CS2
             crossed so inp→outp inverts; direct Rf/Cf; CMFB on both stages.
  starved / starved3 / twostage / cascode — prior P3.6–P3.7e (kept for compare).

Target: A0 ≳ 100–300, |Zin| ≲ 40 Ω, OS ≲ 10 %, TIA+AAF ≤ 3 mA; Vin CM ≈ 0.44 V.

Env:
  TIA_TOPO, TIA_IBIAS_UA, TIA_NG2, TIA_CM_F, TIA_RM_OHM,
  TIA_NG / TIA_WP / TIA_WN / TIA_L / TIA_L2,
  TIA_RF0/6/12/24, TIA_FP_MHZ, AAF_POLES, AAF_R_OHM, AAF_FC_MHZ,
  TIA_CF_HOLD, TIA_CAC_F.
  TIA_CF_HOLD=1 keeps one Cf bank at the Rf0 value, so the pole moves up
  when Rf is reduced.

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
L_CS = os.environ.get("TIA_LCS", "1.0u")
L2 = os.environ.get("TIA_L2", "0.5u")
W_P = os.environ.get("TIA_WP", "40u")
W_N = os.environ.get("TIA_WN", "20u")
NG_INV = int(os.environ.get("TIA_NG", "32"))  # stage-1 (noise)
NG2 = int(os.environ.get("TIA_NG2", "2"))  # stage-2 small
# fdmiller = P3.7f FD Miller; starved* = P3.7e interim
TOPO = os.environ.get("TIA_TOPO", "fdmiller").strip().lower()
FDMILLER = TOPO in ("fdmiller", "fd", "miller")
TWOSTAGE = TOPO in ("twostage", "starved", "starved3")
STARVED = TOPO in ("starved", "starved3")
STARVED2 = TOPO == "starved"
STARVED3 = TOPO == "starved3"
CASCODE = TOPO == "cascode"
IBIAS_UA = float(os.environ.get("TIA_IBIAS_UA", "400" if FDMILLER else "600"))
CM_F = float(os.environ.get("TIA_CM_F", "12e-12" if FDMILLER else "5e-12"))
RM_OHM = float(os.environ.get("TIA_RM_OHM", "500" if FDMILLER else "0"))
# P3.9c: Rf0 10 kΩ, Cf held, one passive RC pole. The series feedback
# pole did not close every PGA inside the area cap. Lower PGA Rf raises
# the TIA pole. Load L and ng are separate from the input pair so the
# NMOS load can run at lower gm.
RF0 = os.environ.get("TIA_RF0", "10000")
RF6 = os.environ.get("TIA_RF6", "5000")
RF12 = os.environ.get("TIA_RF12", "2500")
RF24 = os.environ.get("TIA_RF24", "631")
_fp = float(os.environ.get("TIA_FP_MHZ", "0.8")) * 1e6
_tau = 1.0 / (2.0 * math.pi * _fp)
AAF_POLES = int(os.environ.get("AAF_POLES", "1"))
_aaf_r = float(os.environ.get("AAF_R_OHM", "24000"))
_aaf_fc = float(os.environ.get("AAF_FC_MHZ", "0.207")) * 1e6
L_LOAD = os.environ.get("TIA_LLOAD", "2.0u")
NG_LOAD = int(os.environ.get("TIA_NGLOAD", "16"))
# Differential capacitor. Each side sees 2*C, so 16 pF matches 32 pF to vss.
AAF_CDIFF = os.environ.get("AAF_CDIFF", "16p")
CF_HOLD = os.environ.get("TIA_CF_HOLD", "1") == "1"
_aaf_c_f = 1.0 / (2.0 * math.pi * _aaf_r * _aaf_fc)
R_P = f"{_aaf_r:.0f}" if _aaf_r >= 100 else f"{_aaf_r:.4g}"
C_P = f"{_aaf_c_f * 1e12:.4g}p"


def _cf(rf_ohm: float) -> str:
    # Hold uses Rf0 so a lower PGA Rf raises the pole instead of growing Cf.
    r_use = float(RF0) if CF_HOLD else rf_ohm
    c_f = _tau / r_use
    return f"{c_f * 1e12:.4g}p"


CF0 = _cf(float(RF0))
CF6 = _cf(float(RF6))
CF12 = _cf(float(RF12))
CF24 = _cf(float(RF24))
W_SW = "120u"
NG_SW = 12
W_SW24 = "200u"
NG_SW24 = 20


def _cm_s() -> str:
    if CM_F >= 1e-12:
        return f"{CM_F * 1e12:.4g}p"
    if CM_F >= 1e-15:
        return f"{CM_F * 1e15:.4g}f"
    return f"{CM_F:.4g}"


def _refresh() -> None:
    global W_P, W_N, NG_INV, NG2, L_INV, L_CS, L2, CASCODE, TWOSTAGE, STARVED
    global STARVED2, STARVED3, FDMILLER, TOPO
    global RF0, RF6, RF12, RF24, IBIAS_UA, CM_F, RM_OHM
    global _fp, _tau, CF0, CF6, CF12, CF24, AAF_POLES, _aaf_r, _aaf_c_f, R_P, C_P
    global _aaf_fc, CF_HOLD, L_LOAD, NG_LOAD, AAF_CDIFF
    TOPO = os.environ.get("TIA_TOPO", "fdmiller").strip().lower()
    FDMILLER = TOPO in ("fdmiller", "fd", "miller")
    W_P = os.environ.get("TIA_WP", "40u")
    W_N = os.environ.get("TIA_WN", "20u")
    L_INV = os.environ.get("TIA_L", "0.5u")
    L_CS = os.environ.get("TIA_LCS", "1.0u")
    L2 = os.environ.get("TIA_L2", "0.5u")
    NG_INV = int(os.environ.get("TIA_NG", "32" if FDMILLER else "6"))
    NG2 = int(os.environ.get("TIA_NG2", "2" if FDMILLER else "1"))
    TWOSTAGE = TOPO in ("twostage", "starved", "starved3")
    STARVED = TOPO in ("starved", "starved3")
    STARVED2 = TOPO == "starved"
    STARVED3 = TOPO == "starved3"
    CASCODE = TOPO == "cascode"
    IBIAS_UA = float(os.environ.get("TIA_IBIAS_UA", "400" if FDMILLER else "600"))
    CM_F = float(os.environ.get("TIA_CM_F", "12e-12" if FDMILLER else "5e-12"))
    RM_OHM = float(os.environ.get("TIA_RM_OHM", "500" if FDMILLER else "0"))
    RF0 = os.environ.get("TIA_RF0", "10000")
    RF6 = os.environ.get("TIA_RF6", "5000")
    RF12 = os.environ.get("TIA_RF12", "2500")
    RF24 = os.environ.get("TIA_RF24", "631")
    _fp = float(os.environ.get("TIA_FP_MHZ", "0.8")) * 1e6
    _tau = 1.0 / (2.0 * math.pi * _fp)
    CF_HOLD = os.environ.get("TIA_CF_HOLD", "1") == "1"
    _aaf_fc = float(os.environ.get("AAF_FC_MHZ", "0.207")) * 1e6
    CF0, CF6, CF12, CF24 = (
        _cf(float(RF0)),
        _cf(float(RF6)),
        _cf(float(RF12)),
        _cf(float(RF24)),
    )
    AAF_POLES = int(os.environ.get("AAF_POLES", "1"))
    _aaf_r = float(os.environ.get("AAF_R_OHM", "24000"))
    L_LOAD = os.environ.get("TIA_LLOAD", "2.0u")
    NG_LOAD = int(os.environ.get("TIA_NGLOAD", "16"))
    AAF_CDIFF = os.environ.get("AAF_CDIFF", "16p")
    _aaf_c_f = 1.0 / (2.0 * math.pi * _aaf_r * _aaf_fc)
    R_P = f"{_aaf_r:.0f}" if _aaf_r >= 100 else f"{_aaf_r:.4g}"
    C_P = f"{_aaf_c_f * 1e12:.4g}p"


def _fd_miller_core() -> list[str]:
    """FD 2-stage Miller: PMOS pair + telescopic NMOS cascode, PMOS-CS2 crossed.

    Stage2 gates crossed vs stage1 drains so inp→outp is inverting → direct Rf = NFB.
    CMFB on both stages; Vcmref ≈ 0.44 V (34k/20k). Noise current in input pair.
    """
    cms = _cm_s()
    i_a = max(IBIAS_UA, 50.0) * 1e-6
    r_ohm = 0.75 / i_a
    rs = f"{r_ohm / 1e3:.4g}k" if r_ohm >= 1e3 else f"{r_ohm:.4g}"
    rms = (
        f"{RM_OHM/1e3:.4g}k"
        if RM_OHM >= 1e3
        else (f"{RM_OHM:.4g}" if RM_OHM > 0 else "1")
    )
    ng1, ng2 = max(NG_INV, 1), max(NG2, 1)
    return [
        f"  // FD Miller PMOS-in telescopic + PMOS-CS2 crossed; I≈{IBIAS_UA:.0f} µA",
        f"  rref (vdd nref) resistor r={rs}",
        f"  mref_n (nref nref vss vss) sg13_lv_nmos w={W_N} l={L_CS} ng={ng1}",
        f"  mcopy_n (nbias_p nref vss vss) sg13_lv_nmos w={W_N} l={L_CS} ng={ng1}",
        f"  mref_p (nbias_p nbias_p vdd vdd) sg13_lv_pmos w={W_P} l={L_CS} ng={ng1}",
        f"  mptail (ptail nbias_p vdd vdd) sg13_lv_pmos w={W_P} l={L_CS} ng={ng1}",
        f"  mp_p (d1 inp ptail vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={ng1}",
        f"  mp_n (d2 inn ptail vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={ng1}",
        f"  mnc_p (d1 ncas s1p vss) sg13_lv_nmos w={W_N} l={L_INV} ng={ng1}",
        f"  mnc_n (d2 ncas s1n vss) sg13_lv_nmos w={W_N} l={L_INV} ng={ng1}",
        f"  mn_l1 (s1p vcmfb1 vss vss) sg13_lv_nmos w={W_N} l={L_LOAD} ng={NG_LOAD}",
        f"  mn_l2 (s1n vcmfb1 vss vss) sg13_lv_nmos w={W_N} l={L_LOAD} ng={NG_LOAD}",
        "  rcas_h (vdd ncas) resistor r=30k",
        "  rcas_l (ncas vss) resistor r=40k",
        # Stage2 PMOS CS crossed + NMOS CMFB loads (size ng2 for ff Id budget)
        f"  mp2_p (outp d2 vdd vdd) sg13_lv_pmos w={W_P} l={L2} ng={ng2}",
        f"  mp2_n (outn d1 vdd vdd) sg13_lv_pmos w={W_P} l={L2} ng={ng2}",
        f"  mn2_p (outp vcmfb2 vss vss) sg13_lv_nmos w={W_N} l={L2} ng={ng2}",
        f"  mn2_n (outn vcmfb2 vss vss) sg13_lv_nmos w={W_N} l={L2} ng={ng2}",
        f"  rm_p (outp cmn_p) resistor r={rms}",
        f"  cm_p (cmn_p d2) capacitor c={cms}",
        f"  rm_n (outn cmn_n) resistor r={rms}",
        f"  cm_n (cmn_n d1) capacitor c={cms}",
        "  rs1_p (d1 cms1) resistor r=40k",
        "  rs1_n (d2 cms1) resistor r=40k",
        "  rs2_p (outp cms2) resistor r=40k",
        "  rs2_n (outn cms2) resistor r=40k",
        "  rdiv_h (vdd vcmref) resistor r=34k",
        "  rdiv_l (vcmref vss) resistor r=20k",
        "  mref_c (nbias_c nbias_c vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  rbias_c (vdd nbias_c) resistor r=60k",
        "  mct1 (ct1 nbias_c vss vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  me1p (n1p cms1 ct1 vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  me1n (n1n vcmref ct1 vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  mp1d (n1p n1p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1",
        "  mp1m (n1n n1p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1",
        "  rcm1 (n1n vcmfb1) resistor r=1k",
        "  cc1 (vcmfb1 vss) capacitor c=2p",
        "  mct2 (ct2 nbias_c vss vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  me2p (n2p cms2 ct2 vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  me2n (n2n vcmref ct2 vss) sg13_lv_nmos w=4u l=0.5u ng=1",
        "  mp2d (n2p n2p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1",
        "  mp2m (n2n n2p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1",
        "  rcm2 (n2n vcmfb2) resistor r=1k",
        "  cc2 (vcmfb2 vss) capacitor c=2p",
    ]


def _tg(prefix: str, a: str, b: str, en: str, enb: str, fat: bool = False) -> list[str]:
    w, ng = (W_SW24, NG_SW24) if fat else (W_SW, NG_SW)
    return [
        f"  {prefix}n ({a} {en} {b} vss) sg13_lv_nmos w={w} l={L} ng={ng}",
        f"  {prefix}p ({a} {enb} {b} vdd) sg13_lv_pmos w={w} l={L} ng={ng}",
    ]


def _bias() -> list[str]:
    """Replica bias: IREF → NMOS diode → PMOS diode. Shared nbias_n/p."""
    # R sets I ≈ (Vdd − Vgs)/R; also expose for corners via IBIAS_UA
    # At 1.2 V, Vgs≈0.45 → ΔV≈0.75 → R = 0.75 / I
    i_a = max(IBIAS_UA, 50.0) * 1e-6
    r_ohm = 0.75 / i_a
    if r_ohm >= 1e3:
        rs = f"{r_ohm / 1e3:.4g}k"
    else:
        rs = f"{r_ohm:.4g}"
    return [
        f"  // replica bias I≈{IBIAS_UA:.0f} µA (R={rs})",
        f"  rref (vdd nref) resistor r={rs}",
        f"  mref_n (nref nref vss vss) sg13_lv_nmos w={W_N} l={L_CS} ng={NG_INV}",
        "  mcopy_n (nbias_p nref vss vss) sg13_lv_nmos "
        f"w={W_N} l={L_CS} ng={NG_INV}",
        "  mref_p (nbias_p nbias_p vdd vdd) sg13_lv_pmos "
        f"w={W_P} l={L_CS} ng={NG_INV}",
        "  cbp (nbias_p vss) capacitor c=2p",
        "  cbn (nref vss) capacitor c=2p",
    ]


def _starved_inv(
    side: str, out: str, inp: str, mid_s: str, ng: int, cm: bool = False
) -> list[str]:
    """One current-starved inverter; optional Miller from out to inp_prev mid."""
    psrc, nsrc = f"ps_{side}_{mid_s}", f"ns_{side}_{mid_s}"
    lines = [
        f"  mpc_{side}_{mid_s} ({psrc} nbias_p vdd vdd) sg13_lv_pmos "
        f"w={W_P} l={L_CS} ng={ng}",
        f"  mp_{side}_{mid_s} ({out} {inp} {psrc} vdd) sg13_lv_pmos "
        f"w={W_P} l={L_INV} ng={ng}",
        f"  mn_{side}_{mid_s} ({out} {inp} {nsrc} vss) sg13_lv_nmos "
        f"w={W_N} l={L_INV} ng={ng}",
        f"  mnc_{side}_{mid_s} ({nsrc} nref vss vss) sg13_lv_nmos "
        f"w={W_N} l={L_CS} ng={ng}",
    ]
    return lines


def _inv_amp(side: str, out: str, inp: str) -> list[str]:
    """One pseudo-diff branch: starved-2 / starved-3 / plain / cascode.

    Two starved inverters are non-inverting → crossed Rf/Cf for NFB (P3.7e).
    Three stages restore overall inversion for direct Rf (P3.7d).
    """
    ng2 = max(NG_INV // 2, 1)
    ng3 = max(NG_INV // 4, 1)
    cms = _cm_s()

    def _miller(side: str, out: str, mid: str) -> list[str]:
        if RM_OHM > 0:
            rs = f"{RM_OHM/1e3:.4g}k" if RM_OHM >= 1e3 else f"{RM_OHM:.4g}"
            n = f"cmn_{side}"
            return [
                f"  rm_{side} ({out} {n}) resistor r={rs}",
                f"  cm_{side} ({n} {mid}) capacitor c={cms}",
            ]
        return [f"  cm_{side} ({out} {mid}) capacitor c={cms}"]

    if STARVED2:
        # Stage-1 fat (noise current); stage-2 skinny; Miller out→mid
        mid = f"m1_{side}"
        lines = []
        lines += _starved_inv(side, mid, inp, "1", NG_INV)
        lines += _starved_inv(side, out, mid, "2", max(NG2, 1))
        lines += _miller(side, out, mid)
        return lines
    if STARVED3:
        # Stage-1 carries noise current; stages 2/3 via TIA_NG2 / TIA_NG3 (default /2,/4)
        ng2_e = int(os.environ.get("TIA_NG2", str(ng2)))
        ng3_e = int(os.environ.get("TIA_NG3", str(ng3)))
        m1, m2 = f"m1_{side}", f"m2_{side}"
        lines = []
        lines += _starved_inv(side, m1, inp, "1", NG_INV)
        lines += _starved_inv(side, m2, m1, "2", max(ng2_e, 1))
        lines += _starved_inv(side, out, m2, "3", max(ng3_e, 1))
        lines += _miller(side, out, m2)
        return lines
    if TWOSTAGE:
        m1, m2 = f"m1_{side}", f"m2_{side}"
        return [
            f"  mp1_{side} ({m1} {inp} vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mn1_{side} ({m1} {inp} vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  mp2_{side} ({m2} {m1} vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={ng2}",
            f"  mn2_{side} ({m2} {m1} vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={ng2}",
            f"  mp3_{side} ({out} {m2} vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={ng3}",
            f"  mn3_{side} ({out} {m2} vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={ng3}",
        ] + _miller(side, out, m2)
    if CASCODE:
        return [
            f"  mp_{side} (xp_{side} {inp} vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mcp_{side} ({out} vcas_p xp_{side} vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
            f"  mcn_{side} ({out} vcas_n xn_{side} vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
            f"  mn_{side} (xn_{side} {inp} vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
        ]
    return [
        f"  mp_{side} ({out} {inp} vdd vdd) sg13_lv_pmos w={W_P} l={L_INV} ng={NG_INV}",
        f"  mn_{side} ({out} {inp} vss vss) sg13_lv_nmos w={W_N} l={L_INV} ng={NG_INV}",
    ]


def _tia_sw_rf() -> str:
    hardwire = os.environ.get("TIA_HARDWIRE_RF0", "0") not in ("0", "", "false", "False")
    if FDMILLER:
        kind = "FD 2-stage Miller PMOS-in + CMFB×2 (direct Rf)"
        hdr = (
            f"// rx_tia_core — {kind}, switched Rf PGA, Cf held at Rf0 (P3.9)"
            if CF_HOLD
            else f"// rx_tia_core — {kind}, switched Rf/Cf PGA (P3.7f)"
        )
    elif STARVED2:
        kind = "starved 2-stage Miller (crossed Rf)"
        hdr = f"// rx_tia_core — pseudo-diff {kind} TIA, switched Rf/Cf PGA (P3.7e)"
    elif STARVED3:
        kind = "starved 3-stage Miller"
        hdr = f"// rx_tia_core — pseudo-diff {kind} TIA, switched Rf/Cf PGA (P3.7e)"
    elif TWOSTAGE:
        kind = "3-stage Miller"
        hdr = f"// rx_tia_core — pseudo-diff {kind} TIA, switched Rf/Cf PGA"
    elif CASCODE:
        kind = "cascoded inverter"
        hdr = f"// rx_tia_core — pseudo-diff {kind} TIA, switched Rf/Cf PGA"
    else:
        kind = "inverter"
        hdr = f"// rx_tia_core — pseudo-diff {kind} TIA, switched Rf/Cf PGA"
    lines = [
        hdr,
        "subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)",
    ]
    if FDMILLER:
        lines += _fd_miller_core()
    else:
        if STARVED:
            lines += _bias()
        if CASCODE:
            lines += [
                "  rcp1 (vdd vcas_p) resistor r=40k",
                "  rcp2 (vcas_p vss) resistor r=20k",
                "  rcn1 (vdd vcas_n) resistor r=20k",
                "  rcn2 (vcas_n vss) resistor r=40k",
                "  ccp (vcas_p vss) capacitor c=1p",
                "  ccn (vcas_n vss) capacitor c=1p",
            ]
        lines += _inv_amp("p", "outp", "inp")
        lines += _inv_amp("n", "outn", "inn")
    # Crossed feedback for non-inverting 2-stage; direct for inverting / FD Miller
    fb_p, fb_n = ("inn", "inp") if STARVED2 else ("inp", "inn")
    lines += [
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
        lines += [
            f"  r0p (outp {fb_p}) resistor r={RF0} noisy=1",
            f"  r0n (outn {fb_n}) resistor r={RF0} noisy=1",
            f"  c0p (outp {fb_p}) capacitor c={CF0}",
            f"  c0n (outn {fb_n}) capacitor c={CF0}",
        ]
    else:
        lines += [
            f"  r0p (outp n0p) resistor r={RF0} noisy=1",
            f"  r0n (outn n0n) resistor r={RF0} noisy=1",
        ]
        if CF_HOLD:
            # One Cf bank stays on the feedback. Lower PGA Rf raises the pole.
            lines += [
                f"  c0p (outp {fb_p}) capacitor c={CF0}",
                f"  c0n (outn {fb_n}) capacitor c={CF0}",
            ]
        else:
            lines += [
                f"  c0p (outp m0p) capacitor c={CF0}",
                f"  c0n (outn m0n) capacitor c={CF0}",
            ]
    lines += [
        f"  r6p (outp n6p) resistor r={RF6} noisy=1",
        f"  r6n (outn n6n) resistor r={RF6} noisy=1",
    ]
    if not CF_HOLD:
        lines += [
            f"  c6p (outp m6p) capacitor c={CF6}",
            f"  c6n (outn m6n) capacitor c={CF6}",
        ]
    lines += [
        f"  r12p (outp n12p) resistor r={RF12} noisy=1",
        f"  r12n (outn n12n) resistor r={RF12} noisy=1",
    ]
    if not CF_HOLD:
        lines += [
            f"  c12p (outp m12p) capacitor c={CF12}",
            f"  c12n (outn m12n) capacitor c={CF12}",
        ]
    lines += [
        f"  r24p (outp n24p) resistor r={RF24} noisy=1",
        f"  r24n (outn n24n) resistor r={RF24} noisy=1",
    ]
    if not CF_HOLD:
        lines += [
            f"  c24p (outp m24p) capacitor c={CF24}",
            f"  c24n (outn m24n) capacitor c={CF24}",
        ]
    if not hardwire:
        lines += _tg("msw0rp", "n0p", fb_p, "en00", "en00b")
        lines += _tg("msw0rn", "n0n", fb_n, "en00", "en00b")
        if not CF_HOLD:
            lines += _tg("msw0cp", "m0p", fb_p, "en00", "en00b")
            lines += _tg("msw0cn", "m0n", fb_n, "en00", "en00b")
    lines += _tg("msw6rp", "n6p", fb_p, "en01", "en01b")
    lines += _tg("msw6rn", "n6n", fb_n, "en01", "en01b")
    if not CF_HOLD:
        lines += _tg("msw6cp", "m6p", fb_p, "en01", "en01b")
        lines += _tg("msw6cn", "m6n", fb_n, "en01", "en01b")
    lines += _tg("msw12rp", "n12p", fb_p, "en10", "en10b")
    lines += _tg("msw12rn", "n12n", fb_n, "en10", "en10b")
    if not CF_HOLD:
        lines += _tg("msw12cp", "m12p", fb_p, "en10", "en10b")
        lines += _tg("msw12cn", "m12n", fb_n, "en10", "en10b")
    lines += _tg("msw24rp", "n24p", fb_p, "en11", "en11b", fat=True)
    lines += _tg("msw24rn", "n24n", fb_n, "en11", "en11b", fat=True)
    if not CF_HOLD:
        lines += _tg("msw24cp", "m24p", fb_p, "en11", "en11b", fat=True)
        lines += _tg("msw24cn", "m24n", fb_n, "en11", "en11b", fat=True)
    lines += ["ends", ""]
    return "\n".join(lines) + "\n"


def _aaf() -> str:
    if AAF_POLES <= 0:
        return ""
    if AAF_POLES == 1:
        # One differential pole. Caps to vss that close ss/85 AA do not
        # fit the 0.15 mm^2 plate. The differential cap does not shunt CM.
        return "\n".join([
            f"// rx_aaf — 1× differential passive RC (R={R_P}, C={AAF_CDIFF})",
            "subckt rx_aaf (inp inn outp outn vdd vss)",
            f"  rs1p (inp outp) resistor r={R_P} noisy=1",
            f"  rs1n (inn outn) resistor r={R_P} noisy=1",
            f"  cd1 (outp outn) capacitor c={AAF_CDIFF}",
            "ends",
            "",
        ]) + "\n"
    lines = [
        f"// rx_aaf — {AAF_POLES}× real-pole passive RC "
        f"(fc≈{_aaf_fc/1e6:.2f} MHz, R={R_P})",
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
    """Optional series AC-couple (P3.6; default off in P3.6b)."""
    c = float(os.environ.get("TIA_CAC_F", "0"))
    if c <= 0:
        return "", "inp", "inn"
    if c >= 1e-9:
        cs = f"{c*1e9:.4g}n"
    elif c >= 1e-12:
        cs = f"{c*1e12:.4g}p"
    else:
        cs = f"{c:.4g}"
    lines = (
        f"  // optional AC-couple (C={cs})\n"
        f"  cac_p (inp xin_p) capacitor c={cs}\n"
        f"  cac_n (inn xin_n) capacitor c={cs}\n"
    )
    return lines, "xin_p", "xin_n"


def _top() -> str:
    cac, ip, inn = _cac()
    if FDMILLER:
        tag = "P3.7f fdmiller"
    elif STARVED2:
        tag = "P3.7e starved2"
    elif STARVED3:
        tag = "P3.7d starved3"
    elif TWOSTAGE:
        tag = "P3.6b twostage"
    elif CASCODE:
        tag = "P3.6b cascode"
    else:
        tag = "P3.6b"
    if AAF_POLES <= 0:
        return "\n".join([
            f"// rx_tia_aaf — {tag}; AAF removed",
            "subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)",
            cac.rstrip("\n"),
            f"  xtia ({ip} {inn} outp outn vdd vss gain0 gain1) rx_tia_core",
            "ends",
            "",
        ]) + "\n"
    return "\n".join([
        f"// rx_tia_aaf — {tag} + passive RC{AAF_POLES}",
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
    cac = float(os.environ.get("TIA_CAC_F", "0"))
    print(
        f"wrote {nl}  (W={W_P}/{W_N} ng={NG_INV}/{NG2} L={L_INV} topo={TOPO} "
        f"Ibias={IBIAS_UA:.0f}uA Cm={_cm_s()} "
        f"fp={_fp/1e6:.2f} MHz Cf0={CF0} AAF={AAF_POLES}×{R_P}/{C_P}"
        f"{' CAC='+str(cac) if cac > 0 else ' DC-couple'})"
    )

    path = os.path.join(HERE, "rx_tia_aaf.sch")
    s = Sch("rx_tia_aaf", path)
    s.title(
        f"rx_tia_aaf_P37f_W{W_P}_ng{NG_INV}_ng2{NG2}_{TOPO}"
        f"_I{IBIAS_UA:.0f}u_fp{_fp/1e6:.1f}M_RC{AAF_POLES}_Lload{L_LOAD}"
    )
    ports = ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"]
    for p in ports:
        s.iopin(
            p,
            side="left" if p.startswith("in") or p in ("vdd", "vss", "gain0", "gain1") else "right",
        )
    s.res("rfp", "outp", "inp", RF0)
    s.capa("cfp", "outp", "inp", CF0)
    s.nmos("mn_p", "outp", "inp", "vss", "vss", W_N, L_LOAD, NG_LOAD)
    s.pmos("mp_p", "outp", "inp", "vdd", "vdd", W_P, L_INV, NG_INV)
    s.write()
    write_sym(os.path.join(HERE, "rx_tia_aaf.sym"), "rx_tia_aaf", ports)
    print(f"wrote {path}")

    core_nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    fb_p, fb_n = ("inn", "inp") if STARVED2 else ("inp", "inn")
    core_lines = [
        f"// rx_tia_core P3.7f — fixed Rf={RF0} Cf={CF0} topo={TOPO}"
        f"{' crossed' if STARVED2 else ''}",
        "subckt rx_tia_core (inp inn outp outn vdd vss)",
    ]
    if FDMILLER:
        core_lines += _fd_miller_core()
    else:
        if STARVED:
            core_lines += _bias()
        if CASCODE:
            core_lines += [
                "  rcp1 (vdd vcas_p) resistor r=40k",
                "  rcp2 (vcas_p vss) resistor r=20k",
                "  rcn1 (vdd vcas_n) resistor r=20k",
                "  rcn2 (vcas_n vss) resistor r=40k",
            ]
        core_lines += _inv_amp("p", "outp", "inp")
        core_lines += _inv_amp("n", "outn", "inn")
    core_lines += [
        f"  rfp (outp {fb_p}) resistor r={RF0} noisy=1",
        f"  rfn (outn {fb_n}) resistor r={RF0} noisy=1",
        f"  cfp (outp {fb_p}) capacitor c={CF0}",
        f"  cfn (outn {fb_n}) capacitor c={CF0}",
        "ends",
        "",
    ]
    open(core_nl, "w").write("\n".join(core_lines) + "\n")
    print(f"wrote {core_nl}")


if __name__ == "__main__":
    build()
