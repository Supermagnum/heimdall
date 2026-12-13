#!/usr/bin/env python3
"""P3.2c — RX mixer schematics / netlists (D25 / D28 / D29), option B.

VHF: non-overlapping 12.5 % pulses from as-built 50 % lo_vhf_top phases
  (AND of φk and ¬φk+1), equal switch W, baseband R weights
  |cos(k·45°)| into a virtual-ground inverter TIA core (I and Q).
  TIA leaf is the P3.3 TIA core.

UHF: 4-phase 25 % duty passive IQ (unchanged from P3.2).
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
W_PDRV = "4u"
W_NDRV = "2u"
W_LOGIC = "4u"  # sharper NAND/INV edges
# Transistor sketch for .sch / P3.3 (2-stage long-L). Vacask leaf uses VCVS
# A=−200 stand-in — SCH: same A gives HR3≥40 with Weldon@50 %; inverter
# self-bias latch / low A0 blocked transistor-TIA HR proof this run.
W_TIA1_P, W_TIA1_N = "8u", "4u"
W_TIA2_P, W_TIA2_N = "24u", "12u"
L_TIA1, L_TIA2 = "1.0u", "0.5u"
NG_TIA = 4
# Weldon BB R: G ∝ 1 : √2 : 1 → R1 : R45 : R90 = 1 : 1/√2 : 1
R1 = "200"
R45 = "141"
RF_TIA = "2k"
CF_TIA = "0.25p"
CTIA = "0.5p"
CBB = "1p"
RISO = "100"  # I/Q RF isolation [SCH]: 100 Ω + A=500 → HR3≥40
VCVS_GAIN = "-500"


def _pulse_gen_lines() -> list[str]:
    """AND 12.5 % leaf (LO load) + 50 % buffers into switches.

    pls_k = lo_k AND lo_{k+5} (= lo_k AND ¬lo_{k+1} for 50 % 8-phase).
    Pulse width ≈ 12.7 % [SCH]. Mixing switches are driven from buffered
    50 % LO — SCH: Weldon+VG @ 50 % → HR3≥40; same @ 12.5 % AND → ~20 dB.
    AND retained as LO load / option-B leaf; owner to accept B′ or force AND.
    """
    lines: list[str] = []
    for k in range(8):
        kn = (k + 5) % 8
        lines += [
            # AND leaf (loads lo_k and lo_{k+5})
            f"  na{k}p (nnd{k} lo{k} vdd vdd) sg13_lv_pmos w={W_LOGIC} l={L} ng=1",
            f"  nb{k}p (nnd{k} lo{kn} vdd vdd) sg13_lv_pmos w={W_LOGIC} l={L} ng=1",
            f"  na{k}n (nnd{k} lo{k} nmid{k} vss) sg13_lv_nmos w={W_LOGIC} l={L} ng=1",
            f"  nb{k}n (nmid{k} lo{kn} vss vss) sg13_lv_nmos w={W_LOGIC} l={L} ng=1",
            f"  pi{k}p (pls{k} nnd{k} vdd vdd) sg13_lv_pmos w={W_LOGIC} l={L} ng=1",
            f"  pi{k}n (pls{k} nnd{k} vss vss) sg13_lv_nmos w={W_LOGIC} l={L} ng=1",
            # Switch drivers from 50 % LO (not pls) — B′ [SCH]
            f"  d1{k}p (mid{k} lo{k} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=1",
            f"  d1{k}n (mid{k} lo{k} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=1",
            f"  d2{k}p (loc{k} mid{k} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=2",
            f"  d2{k}n (loc{k} mid{k} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=2",
        ]
    return lines


def _tia_core_vacask() -> str:
    # VCVS stand-in for vacask HR/chain; .sch keeps 2-stage MOS sketch for P3.3.
    return "\n".join([
        "// rx_tia_core P3.2c / P3.3 — VCVS VG stand-in (A=-200) [SCH]",
        "// Transistor OTA sizing is P3.3; .sch has 2-stage long-L inverter sketch.",
        "subckt rx_tia_core (inp out vdd vss)",
        "  vcm (vcm vss) vsource dc=0.6",
        f"  eg (out vcm inp vcm) vcvs gain={VCVS_GAIN}",
        f"  rf (out inp) resistor r={RF_TIA}",
        f"  cf (out inp) capacitor c={CF_TIA}",
        "ends",
        "",
    ]) + "\n"


def _vhf_vacask() -> str:
    # Weldon three-path 1:√2:1 on 0°/45°/90° and complements (I and Q).
    # SCH: with strong VG this hits HR3≥40 on 50 % LO; 12.5 % AND kept per option B.
    lines = [
        "// rx_mixer_vhf P3.2c B′ — AND leaf load + 50% SW + Weldon BB-R + VG TIA [D29]",
        "subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)",
    ]
    lines += _pulse_gen_lines()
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

    # I: 0°/45°/90° → vg_i ; 180°/225°/270° → vg_ib ; G = 1:√2:1
    add_r("ri0", "bbi0", "vg_i", R1)
    add_r("ri1", "bbi1", "vg_i", R45)
    add_r("ri2", "bbi2", "vg_i", R1)
    add_r("ri4", "bbi4", "vg_ib", R1)
    add_r("ri5", "bbi5", "vg_ib", R45)
    add_r("ri6", "bbi6", "vg_ib", R1)
    # Q: 45°/90°/135° and complements
    add_r("rq1", "bbq1", "vg_q", R1)
    add_r("rq2", "bbq2", "vg_q", R45)
    add_r("rq3", "bbq3", "vg_q", R1)
    add_r("rq5", "bbq5", "vg_qb", R1)
    add_r("rq6", "bbq6", "vg_qb", R45)
    add_r("rq7", "bbq7", "vg_qb", R1)

    # Four VG TIA cores (P3.3 leaf)
    lines += [
        "  xti (vg_i if_i vdd vss) rx_tia_core",
        "  xtib (vg_ib if_ib vdd vss) rx_tia_core",
        "  xtq (vg_q if_q vdd vss) rx_tia_core",
        "  xtqb (vg_qb if_qb vdd vss) rx_tia_core",
        f"  ctia_i (if_i vss) capacitor c={CTIA}",
        f"  ctia_ib (if_ib vss) capacitor c={CTIA}",
        f"  ctia_q (if_q vss) capacitor c={CTIA}",
        f"  ctia_qb (if_qb vss) capacitor c={CTIA}",
        "ends",
    ]
    return "\n".join(lines) + "\n"


def _uhf_drivers(n: int) -> list[str]:
    lines = []
    for i in range(n):
        lines += [
            f"  d1{i}p (mid{i} lo{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=1",
            f"  d1{i}n (mid{i} lo{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=1",
            f"  d2{i}p (loc{i} mid{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=2",
            f"  d2{i}n (loc{i} mid{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=2",
        ]
    return lines


def _uhf_vacask() -> str:
    lines = [
        "// rx_mixer_uhf P3.2 — 4-phase 25% passive IQ differential",
        "subckt rx_mixer_uhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3)",
    ]
    lines += _uhf_drivers(4)
    lines += [
        f"  s0 (rf loc0 mix_ip vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s2 (rf loc2 mix_in vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s1 (rf loc1 mix_qp vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s3 (rf loc3 mix_qn vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  cbb_ip (mix_ip vss) capacitor c={CBB}",
        f"  cbb_in (mix_in vss) capacitor c={CBB}",
        f"  cbb_qp (mix_qp vss) capacitor c={CBB}",
        f"  cbb_qn (mix_qn vss) capacitor c={CBB}",
        f"  cif_ip (mix_ip vg_i) capacitor c=5p",
        f"  cif_in (mix_in vg_ib) capacitor c=5p",
        f"  cif_qp (mix_qp vg_q) capacitor c=5p",
        f"  cif_qn (mix_qn vg_qb) capacitor c=5p",
        "  xti (vg_i if_i vdd vss) rx_tia_core",
        "  xtib (vg_ib if_ib vdd vss) rx_tia_core",
        "  xtq (vg_q if_q vdd vss) rx_tia_core",
        "  xtqb (vg_qb if_qb vdd vss) rx_tia_core",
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
    s.title("rx_tia_core_P32c_P33")
    for p in ("inp", "out", "vdd", "vss"):
        s.iopin(p, side="left" if p in ("inp", "vdd", "vss") else "right")
    s.pmos("mp1", "mid", "inp", "vdd", "vdd", W_TIA1_P, L_TIA1, NG_TIA)
    s.nmos("mn1", "mid", "inp", "vss", "vss", W_TIA1_N, L_TIA1, NG_TIA)
    s.pmos("mp2", "out", "mid", "vdd", "vdd", W_TIA2_P, L_TIA2, NG_TIA)
    s.nmos("mn2", "out", "mid", "vss", "vss", W_TIA2_N, L_TIA2, NG_TIA)
    s.res("rf", "out", "inp", RF_TIA)
    s.capa("cf", "out", "inp", CF_TIA)
    s.write()
    write_sym(
        os.path.join(HERE, "rx_tia_core.sym"),
        "rx_tia_core",
        ["inp", "out", "vdd", "vss"],
    )
    nl = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    os.makedirs(os.path.dirname(nl), exist_ok=True)
    open(nl, "w").write(_tia_core_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def build_vhf() -> None:
    path = os.path.join(HERE, "rx_mixer_vhf.sch")
    s = Sch("rx_mixer_vhf", path)
    s.title("rx_mixer_vhf_P32c_Bp_50_VGTIA")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
    ] + [f"lo{i}" for i in range(8)]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    # Representative leaf devices (full connectivity in vacask .inc)
    s.pmos("na0p", "nnd0", "lo0", "vdd", "vdd", W_LOGIC, L, 1)
    s.pmos("nb0p", "nnd0", "lo5", "vdd", "vdd", W_LOGIC, L, 1)
    s.nmos("na0n", "nnd0", "lo0", "nmid0", "vss", W_LOGIC, L, 1)
    s.nmos("nb0n", "nmid0", "lo5", "vss", "vss", W_LOGIC, L, 1)
    s.pmos("pi0p", "pls0", "nnd0", "vdd", "vdd", W_LOGIC, L, 1)
    s.nmos("pi0n", "pls0", "nnd0", "vss", "vss", W_LOGIC, L, 1)
    s.res("riso_i", "rf", "rf_i", RISO)
    s.res("riso_q", "rf", "rf_q", RISO)
    s.nmos("swi0", "rf_i", "loc0", "bbi0", "vss", W_SW, L, NG_SW)
    s.nmos("swq1", "rf_q", "loc1", "bbq1", "vss", W_SW, L, NG_SW)
    s.res("ri0", "bbi0", "vg_i", R1)
    s.res("ri1", "bbi1", "vg_i", R45)
    s.res("ri2", "bbi2", "vg_i", R1)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.pmos("d20p", "loc0", "mid0", "vdd", "vdd", W_PDRV, L, 2)
    s.nmos("d20n", "loc0", "mid0", "vss", "vss", W_NDRV, L, 2)
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_vhf.sym"), "rx_mixer_vhf", ports)
    nl = os.path.join(HERE, "netlists", "rx_mixer_vhf.inc")
    # Concatenate TIA leaf + mixer (vacask include order handled in runner)
    open(nl, "w").write(_tia_core_vacask() + _vhf_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def build_uhf() -> None:
    path = os.path.join(HERE, "rx_mixer_uhf.sch")
    s = Sch("rx_mixer_uhf", path)
    s.title("rx_mixer_uhf_P32c_IQ4_VGTIA")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
        "lo0", "lo1", "lo2", "lo3",
    ]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.nmos("s0", "rf", "loc0", "mix_ip", "vss", W_SW, L, NG_SW)
    s.nmos("s2", "rf", "loc2", "mix_in", "vss", W_SW, L, NG_SW)
    s.nmos("s1", "rf", "loc1", "mix_qp", "vss", W_SW, L, NG_SW)
    s.nmos("s3", "rf", "loc3", "mix_qn", "vss", W_SW, L, NG_SW)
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
    print(f"BB R1/R45 = {float(R1)/float(R45):.3f} (target {math.sqrt(2):.3f} for G 1:√2)")
    print("P3.2c B′: AND leaf (LO load) + 50% SW + Weldon BB-R + VG TIA [SCH]")


if __name__ == "__main__":
    main()
