#!/usr/bin/env python3
"""P3.3 — RX mixer + MOS VG TIA (D25 / D28 / D29), mixer B-prime.

VHF: Weldon 1:√2:1 on as-built 50 % lo_vhf_top phases, equal switch W,
  100 Ω I/Q RF split, local LO buffers (no AND gates).
  TIA: FD cascode OTA + CMFB (P3.3 leaf; Miller P3.3c latched — see summary).

UHF: 4-phase 25 % duty passive IQ into the same TIA core.
Run: python3 -u build_mixer.py
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
W_SW = "40u"
NG_SW = 8
# P3.3d mixer LO driver (symmetric chain final stage); was 4u/2u
# Selected from P3.3d sweep: wp24/wn12 ng4 (upsizing did not raise HR3)
W_PDRV = "24u"
W_NDRV = "12u"
NG_DRV = 4
W_PDRV1 = "4u"
W_NDRV1 = "2u"
W_PDRV2 = "12u"
W_NDRV2 = "6u"
R1 = "200"
R45 = "141"
RF_TIA = "2k"
CF_TIA = "0.25p"
CTIA = "0.5p"
CBB = "1p"
RISO = "100"

# TIA MOS — P3.3 single-stage FD cascode (Miller attempt latched, A0~2)
L_OTA = "2.0u"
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


def _lo_buf_lines(n: int) -> list[str]:
    """3-stage symmetric LO driver from lo_vhf_top pin to switch gate."""
    lines: list[str] = []
    for k in range(n):
        lines += [
            f"  d1{k}p (mid{k} lo{k} vdd vdd) sg13_lv_pmos w={W_PDRV1} l={L} ng=1",
            f"  d1{k}n (mid{k} lo{k} vss vss) sg13_lv_nmos w={W_NDRV1} l={L} ng=1",
            f"  d2{k}p (n{k} mid{k} vdd vdd) sg13_lv_pmos w={W_PDRV2} l={L} ng=2",
            f"  d2{k}n (n{k} mid{k} vss vss) sg13_lv_nmos w={W_NDRV2} l={L} ng=2",
            f"  d3{k}p (loc{k} n{k} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng={NG_DRV}",
            f"  d3{k}n (loc{k} n{k} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng={NG_DRV}",
        ]
    return lines


def _tia_core_vacask() -> str:
    """Single-stage FD cascode OTA + CMFB (P3.3). Miller P3.3c latched."""
    return "\n".join([
        "// rx_tia_core P3.3 — FD cascode OTA + CMFB VG TIA",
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


def _vhf_vacask() -> str:
    lines = [
        "// rx_mixer_vhf P3.3 — B-prime 50% Weldon + 100ohm I/Q + MOS VG TIA",
        "subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)",
    ]
    lines += _lo_buf_lines(8)
    lines += [
        f"  riso_i (rf rf_i) resistor r={RISO}",
        f"  riso_q (rf rf_q) resistor r={RISO}",
    ]
    for k in range(8):
        lines.append(
            f"  swi{k} (rf_i loc{k} bbi{k} vss) sg13_lv_nmos "
            f"w={W_SW} l={L} ng={NG_SW}"
        )
        lines.append(f"  cbbi{k} (bbi{k} vss) capacitor c={CBB}")
        lines.append(
            f"  swq{k} (rf_q loc{k} bbq{k} vss) sg13_lv_nmos "
            f"w={W_SW} l={L} ng={NG_SW}"
        )
        lines.append(f"  cbbq{k} (bbq{k} vss) capacitor c={CBB}")

    def add_r(name: str, n1: str, n2: str, r: str) -> None:
        lines.append(f"  {name} ({n1} {n2}) resistor r={r}")

    add_r("ri0", "bbi0", "vg_i", R1)
    add_r("ri1", "bbi1", "vg_i", R45)
    add_r("ri2", "bbi2", "vg_i", R1)
    add_r("ri4", "bbi4", "vg_ib", R1)
    add_r("ri5", "bbi5", "vg_ib", R45)
    add_r("ri6", "bbi6", "vg_ib", R1)
    add_r("rq1", "bbq1", "vg_q", R1)
    add_r("rq2", "bbq2", "vg_q", R45)
    add_r("rq3", "bbq3", "vg_q", R1)
    add_r("rq5", "bbq5", "vg_qb", R1)
    add_r("rq6", "bbq6", "vg_qb", R45)
    add_r("rq7", "bbq7", "vg_qb", R1)
    lines += [
        "  xti (vg_i vg_ib if_i if_ib vdd vss) rx_tia_core",
        "  xtq (vg_q vg_qb if_q if_qb vdd vss) rx_tia_core",
        f"  ctia_i (if_i vss) capacitor c={CTIA}",
        f"  ctia_ib (if_ib vss) capacitor c={CTIA}",
        f"  ctia_q (if_q vss) capacitor c={CTIA}",
        f"  ctia_qb (if_qb vss) capacitor c={CTIA}",
        "ends",
    ]
    return "\n".join(lines) + "\n"


def _uhf_vacask() -> str:
    lines = [
        "// rx_mixer_uhf P3.3 — 4-phase 25% IQ into MOS VG TIA",
        "subckt rx_mixer_uhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3)",
    ]
    lines += _lo_buf_lines(4)
    lines += [
        f"  s0 (rf loc0 mix_ip vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s2 (rf loc2 mix_in vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s1 (rf loc1 mix_qp vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s3 (rf loc3 mix_qn vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  cbb_ip (mix_ip vss) capacitor c={CBB}",
        f"  cbb_in (mix_in vss) capacitor c={CBB}",
        f"  cbb_qp (mix_qp vss) capacitor c={CBB}",
        f"  cbb_qn (mix_qn vss) capacitor c={CBB}",
        "  cif_ip (mix_ip vg_i) capacitor c=5p",
        "  cif_in (mix_in vg_ib) capacitor c=5p",
        "  cif_qp (mix_qp vg_q) capacitor c=5p",
        "  cif_qn (mix_qn vg_qb) capacitor c=5p",
        "  xti (vg_i vg_ib if_i if_ib vdd vss) rx_tia_core",
        "  xtq (vg_q vg_qb if_q if_qb vdd vss) rx_tia_core",
        f"  ctia_i (if_i vss) capacitor c={CTIA}",
        f"  ctia_ib (if_ib vss) capacitor c={CTIA}",
        f"  ctia_q (if_q vss) capacitor c={CTIA}",
        f"  ctia_qb (if_qb vss) capacitor c={CTIA}",
        "ends",
    ]
    return "\n".join(lines) + "\n"


def build_tia() -> None:
    path = os.path.join(HERE, "rx_tia_core.sch")
    s = Sch("rx_tia_core", path)
    s.title("rx_tia_core_P33_FD_cascode_CMFB")
    for p in ("inp", "inn", "outp", "outn", "vdd", "vss"):
        s.iopin(p, side="left" if p in ("inp", "inn", "vdd", "vss") else "right")
    s.nmos("mtail", "tail", "nbias", "vss", "vss", W_TAIL, L_OTA, NG_TAIL)
    s.nmos("minp", "xip", "inp", "tail", "vss", W_IN, L_OTA, NG_IN)
    s.nmos("minn", "xin", "inn", "tail", "vss", W_IN, L_OTA, NG_IN)
    s.nmos("mcn_p", "outp", "vncas", "xip", "vss", W_IN, L_OTA, NG_IN)
    s.nmos("mcn_n", "outn", "vncas", "xin", "vss", W_IN, L_OTA, NG_IN)
    s.pmos("mlp", "outp", "vcmfb", "vdd", "vdd", W_LOAD, L_OTA, NG_LOAD)
    s.pmos("mln", "outn", "vcmfb", "vdd", "vdd", W_LOAD, L_OTA, NG_LOAD)
    s.res("rfp", "outp", "inp", RF_TIA)
    s.res("rfn", "outn", "inn", RF_TIA)
    s.capa("cfp", "outp", "inp", CF_TIA)
    s.write()
    write_sym(
        os.path.join(HERE, "rx_tia_core.sym"),
        "rx_tia_core",
        ["inp", "inn", "outp", "outn", "vdd", "vss"],
    )
    nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    os.makedirs(os.path.dirname(nl), exist_ok=True)
    open(nl, "w").write(_tia_core_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def build_vhf() -> None:
    path = os.path.join(HERE, "rx_mixer_vhf.sch")
    s = Sch("rx_mixer_vhf", path)
    s.title("rx_mixer_vhf_P33_Bp_noAND")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
    ] + [f"lo{i}" for i in range(8)]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.res("riso_i", "rf", "rf_i", RISO)
    s.res("riso_q", "rf", "rf_q", RISO)
    s.nmos("swi0", "rf_i", "loc0", "bbi0", "vss", W_SW, L, NG_SW)
    s.nmos("swq1", "rf_q", "loc1", "bbq1", "vss", W_SW, L, NG_SW)
    s.res("ri0", "bbi0", "vg_i", R1)
    s.res("ri1", "bbi1", "vg_i", R45)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.pmos("d20p", "loc0", "mid0", "vdd", "vdd", W_PDRV, L, 2)
    s.nmos("d20n", "loc0", "mid0", "vss", "vss", W_NDRV, L, 2)
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_vhf.sym"), "rx_mixer_vhf", ports)
    nl = os.path.join(HERE, "netlists", "rx_mixer_vhf.inc")
    open(nl, "w").write(_tia_core_vacask() + _vhf_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def build_uhf() -> None:
    path = os.path.join(HERE, "rx_mixer_uhf.sch")
    s = Sch("rx_mixer_uhf", path)
    s.title("rx_mixer_uhf_P33_IQ4_MOSTIA")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
        "lo0", "lo1", "lo2", "lo3",
    ]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.nmos("s0", "rf", "loc0", "mix_ip", "vss", W_SW, L, NG_SW)
    s.nmos("s2", "rf", "loc2", "mix_in", "vss", W_SW, L, NG_SW)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.capa("cif_ip", "mix_ip", "vg_i", "5p")
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_uhf.sym"), "rx_mixer_uhf", ports)
    open(os.path.join(HERE, "netlists", "rx_mixer_uhf.inc"), "w").write(
        _tia_core_vacask() + _uhf_vacask()
    )
    print(f"wrote {path}")


def main() -> None:
    build_tia()
    build_vhf()
    build_uhf()
    print(
        f"BB R1/R45 = {float(R1)/float(R45):.3f} "
        f"(target {math.sqrt(2):.3f} for G 1:sqrt2)"
    )
    print("P3.3: no AND; 50% Weldon + MOS FD TIA [SCH]")


if __name__ == "__main__":
    main()
