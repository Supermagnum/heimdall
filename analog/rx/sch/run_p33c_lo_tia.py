#!/usr/bin/env python3
"""P3.3c — LO R placement, real CMOS+PEX LO, TIA Zin/GBW/Cin req + Miller.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_mixer.py && python3 -u run_p33c_lo_tia.py | tee out/summary_p33c_lo_tia.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T

F_LO = 146e6
F_IF = 2e6
HR3_LIM = 40.0
RBB = 200.0  # Weldon weight R1
RF = 2000.0
NAMES = ["x_r1", "x_r2", "x_r3", "x_r4", "x_r1b", "x_r2b", "x_r3b", "x_r4b"]
C_SW = 40e-6 * 0.13e-6 * 8 * 8.5e-15
INC_TIA = T.INC_TIA


def pex() -> dict:
    return B.load_pex_lumped()


def weld_iq(gate_prefix: str = "lo") -> str:
    return (
        "rsi (rf rf_i) resistor r=100\n"
        "rsq (rf rf_q) resistor r=100\n"
        + T.weld_i(gate_prefix).replace("(rf ", "(rf_i ")
        + T.weld_q(gate_prefix)
    )


def tia_vcvs_a(a: float) -> str:
    return (
        "vcm (vcm 0) vsource dc=0.6\n"
        f"ei (if_i vcm vg_i vcm) vcvs gain={-a}\n"
        f"eib (if_ib vcm vg_ib vcm) vcvs gain={-a}\n"
        f"eq (if_q vcm vg_q vcm) vcvs gain={-a}\n"
        f"eqb (if_qb vcm vg_qb vcm) vcvs gain={-a}\n"
        "rf_i (if_i vg_i) resistor r=2k\n"
        "rf_ib (if_ib vg_ib) resistor r=2k\n"
        "rf_q (if_q vg_q) resistor r=2k\n"
        "rf_qb (if_qb vg_qb) resistor r=2k\n"
    )


def tia_ota_macro(a0: float, gbw_hz: float, cin_f: float) -> str:
    """Finite-GBW OTA: gm = 2π·GBW·C_c, Ro = A0/gm, Cc sets GBW."""
    # Prefer Cc so GBW = gm/(2π Cc). Pick Cc=200fF, gm=2π·GBW·Cc.
    cc = 200e-15
    gm = 2.0 * math.pi * gbw_hz * cc
    ro = a0 / max(gm, 1e-12)
    # Differential: two VCCS half-circuits (gm/2 each side into Ro||Cc)
    # Use vcvs+RC pole at fp=GBW/A0 on the sense path (trusted only as order-of-mag).
    # Better: isource controlled — vacask may lack vccs. Use vcvs + series R C.
    fp = gbw_hz / max(a0, 1.0)
    rg = 10e3
    cg = 1.0 / (2.0 * math.pi * fp * rg)
    lines = [
        "vcm (vcm 0) vsource dc=0.6",
        f"rgi (vg_i n_i) resistor r={rg:.6g}",
        f"cgi (n_i vcm) capacitor c={cg:.6e}",
        f"ei (if_i vcm n_i vcm) vcvs gain={-a0}",
        f"rgib (vg_ib n_ib) resistor r={rg:.6g}",
        f"cgib (n_ib vcm) capacitor c={cg:.6e}",
        f"eib (if_ib vcm n_ib vcm) vcvs gain={-a0}",
        f"rgq (vg_q n_q) resistor r={rg:.6g}",
        f"cgq (n_q vcm) capacitor c={cg:.6e}",
        f"eq (if_q vcm n_q vcm) vcvs gain={-a0}",
        f"rgqb (vg_qb n_qb) resistor r={rg:.6g}",
        f"cgqb (n_qb vcm) capacitor c={cg:.6e}",
        f"eqb (if_qb vcm n_qb vcm) vcvs gain={-a0}",
        "rf_i (if_i vg_i) resistor r=2k",
        "rf_ib (if_ib vg_ib) resistor r=2k",
        "rf_q (if_q vg_q) resistor r=2k",
        "rf_qb (if_qb vg_qb) resistor r=2k",
    ]
    if cin_f > 0:
        lines += [
            f"cin_i (vg_i vg_ib) capacitor c={cin_f:.6e}",
            f"cin_q (vg_q vg_qb) capacitor c={cin_f:.6e}",
        ]
    return "\n".join(lines) + "\n"


def tia_mos() -> str:
    return (
        f'include "{INC_TIA}"\n'
        "xti (vg_i vg_ib if_i if_ib vdd 0) rx_tia_core\n"
        "xtq (vg_q vg_qb if_q if_qb vdd 0) rx_tia_core\n"
    )


def lo_ideal() -> str:
    return B.lo_pulses(F_LO, 0.5, [0.0] * 8, rise="10p")


def lo_cmos_drive() -> str:
    """Ideal 50% pulses into Johnson-sized CMOS; drains = lo_drv*."""
    Tlo = 1.0 / F_LO
    out = []
    for i in range(8):
        td = (i * 45.0 / 360.0) * Tlo
        out.append(
            f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.5*Tlo:.6e} period={Tlo:.6e}"
        )
        # Final stage sizes match lo_johnson_vhf Mxr*ap4/an4 (3u/1.5u)
        out.append(
            f"dp{i} (lo_drv{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1"
        )
        out.append(
            f"dn{i} (lo_drv{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1"
        )
    return "\n".join(out) + "\n"


def pex_gate_path(p: dict, from_node: str = "lo_drv") -> str:
    """Correct: CMOS drain -- R_stub -- pin; C and switch at pin.

    Magic: pin -- R -- n0 -- R_t -- t0/t1 (driver). Lumped first-hop R
    from pin to n0 as series between driver and pin.
    """
    rmap = p.get("r_series_ohm") or {}
    cmap = p.get("phase_c_ff") or {}
    lines = []
    for i, n in enumerate(NAMES):
        r = float(rmap.get(n) or 100.0)
        c = float(cmap.get(n) or 67.0) * 1e-15 + C_SW
        lines.append(f"rpex{i} ({from_node}{i} lo{i}) resistor r={r:.4g}")
        lines.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    return "\n".join(lines) + "\n"


def pex_wrong_ideal(p: dict) -> tuple[str, str]:
    """Old deck: ideal src -- R -- pin(=gate). Returns (lo_text, loads)."""
    lo = B.rewrite_lo_nodes_for_pex(lo_ideal())
    loads = B.pex_loads_on_lo(p, c_extra_f=C_SW)
    return lo, loads


def hr3(lo: str, body: str, loads: str = "") -> float:
    def one(f_rf: float) -> str:
        Tif = 1.0 / F_IF
        tstop = 8 * Tif
        tstep = 1.0 / (max(F_LO, f_rf) * 16.0)
        return (
            T.hdr()
            + f"vdd (vdd 0) vsource dc={B.VDD}\n"
            + f"""
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + body
            + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
        )

    B.run_vacask("hrw", one(F_LO + F_IF))
    aw = B.if_tone_amp(F_IF)
    B.run_vacask("hru", one(3 * F_LO + F_IF))
    au = B.if_tone_amp(F_IF)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def hr5(lo: str, body: str, loads: str = "") -> float:
    def one(f_rf: float) -> str:
        Tif = 1.0 / F_IF
        tstop = 8 * Tif
        tstep = 1.0 / (max(F_LO, f_rf) * 12.0)
        return (
            T.hdr()
            + f"vdd (vdd 0) vsource dc={B.VDD}\n"
            + f"""
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + body
            + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
        )

    B.run_vacask("hrw", one(F_LO + F_IF))
    aw = B.if_tone_amp(F_IF)
    B.run_vacask("hru", one(5 * F_LO + F_IF))
    au = B.if_tone_amp(F_IF)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def main() -> int:
    print("# P3.3c LO model + TIA requirement / Miller [SCH]\n")
    p = pex()
    sys.stdout.flush()

    print("## LO R placement in HR3 decks [PEX-RC / SCH]\n")
    print("| Deck | R element | From | To | Gate? | RF path? |")
    print("|---|---|---|---|---|---|")
    print(
        "| Old ideal+PEX | rpex_i | lo_i_src (ideal vsource) | "
        "lo_i (= switch gate) | yes | **no** |"
    )
    print(
        "| Magic first-hop | R pin→n0 | pin x_r* | x_r*.n0 | pin side | no |"
    )
    print(
        "| Magic finger | R n0→t0/t1 | x_r*.n0 | driver drain | no | no |"
    )
    print(
        "| Corrected | rpex_i | lo_drv_i (CMOS drain) | "
        "lo_i (= switch gate @ pin) | yes | **no** |"
    )
    print(
        "\nNo LO R sits in the RF / BB signal path (switch S/D or Weldon R). "
        "All LO R is on the **gate** net. Old bug: ideal 0 Ω source in front "
        "of R softens the edge; real CMOS has rail drive at t0/t1 before R.\n"
    )
    print("| Phase | stub R Ω | C fF | R·C ps | vs T_LO 6.85 ns |")
    print("|---|---:|---:|---:|---|")
    for i, n in enumerate(NAMES):
        r = float((p.get("r_series_ohm") or {}).get(n) or 0)
        c = float((p.get("phase_c_ff") or {}).get(n) or 0)
        print(f"| lo{i}/{n} | {r:.1f} | {c:.2f} | {r*c*1e-3:.2f} | ≪ |")
    print()
    sys.stdout.flush()

    body500 = weld_iq("lo") + tia_vcvs_a(500)
    body1000 = weld_iq("lo") + tia_vcvs_a(1000)

    print("## HR3 with LO models, VCVS TIA [SCH]\n")
    print("| LO model | A0 | HR3 |")
    print("|---|---:|---:|")

    # 1) no PEX ideal
    h = hr3(lo_ideal(), body500, "")
    print(f"| ideal 10ps, no PEX | 500 | {h:.1f} |")
    sys.stdout.flush()

    # 2) old wrong: ideal -- R -- gate
    lo_w, ld_w = pex_wrong_ideal(p)
    h = hr3(lo_w, body500, ld_w)
    print(f"| OLD ideal -- R -- gate | 500 | {h:.1f} |")
    sys.stdout.flush()

    # 3) C only
    cmap = p.get("phase_c_ff") or {}
    cloads = "\n".join(
        f"cpex{i} (lo{i} 0) capacitor c="
        f"{float(cmap.get(n) or 67)*1e-15 + C_SW:.6e}"
        for i, n in enumerate(NAMES)
    ) + "\n"
    h = hr3(lo_ideal(), body500, cloads)
    print(f"| ideal + C only | 500 | {h:.1f} |")
    sys.stdout.flush()

    # 4) CMOS + R + C (corrected)
    lo_c = lo_cmos_drive()
    ld_c = pex_gate_path(p, "lo_drv")
    h_cmos500 = hr3(lo_c, body500, ld_c)
    print(f"| CMOS drain -- R -- pin/gate | 500 | {h_cmos500:.1f} |")
    sys.stdout.flush()
    h_cmos1000 = hr3(lo_c, body1000, ld_c)
    print(f"| CMOS drain -- R -- pin/gate | 1000 | {h_cmos1000:.1f} |")
    sys.stdout.flush()

    # 5) CMOS + C only (R=0)
    ld_cc = "\n".join(
        f"short{i} (lo_drv{i} lo{i}) resistor r=1\n"
        f"cpex{i} (lo{i} 0) capacitor c="
        f"{float(cmap.get(n) or 67)*1e-15 + C_SW:.6e}"
        for i, n in enumerate(NAMES)
    ) + "\n"
    h = hr3(lo_c, body500, ld_cc)
    print(f"| CMOS + C only (R=1Ω) | 500 | {h:.1f} |")
    print()
    sys.stdout.flush()

    corrected_lo = lo_c
    corrected_ld = ld_c
    print(
        "Corrected LO for TIA sweeps: **CMOS + PEX R + C at pin** "
        f"(HR3 @ A0=500 → {h_cmos500:.1f} dB).\n"
    )

    print("## TIA requirement: Zin_vg / Rbb, GBW, C_in [SCH]\n")
    print(f"Rbb = {RBB:.0f} Ω (Weldon R1); Rf = {RF:.0f} Ω; Zin≈Rf/(1+A0).\n")
    print("| A0 | Zin/Rbb | GBW | C_in | HR3 | note |")
    print("|---:|---:|---|---:|---:|---|")
    req = None
    # Sparse grid: A0 × (inf GBW × Cin) + (A0=500/1000 × GBW × Cin)
    grid = []
    for a0 in (100, 200, 500, 1000):
        zin = RF / (1.0 + a0)
        ratio = zin / RBB
        for cin in (0.0, 0.1e-12, 1e-12, 5e-12, 10e-12):
            grid.append((a0, zin, ratio, None, cin))
    for a0 in (500, 1000):
        zin = RF / (1.0 + a0)
        ratio = zin / RBB
        for gbw in (50e6, 100e6, 200e6, 500e6):
            for cin in (0.0, 1e-12, 5e-12, 10e-12):
                grid.append((a0, zin, ratio, gbw, cin))

    seen = set()
    for a0, zin, ratio, gbw, cin in grid:
        key = (a0, gbw, cin)
        if key in seen:
            continue
        seen.add(key)
        if gbw is None:
            body = weld_iq("lo") + tia_vcvs_a(a0)
            if cin > 0:
                body += (
                    f"cin_i (vg_i vg_ib) capacitor c={cin:.6e}\n"
                    f"cin_q (vg_q vg_qb) capacitor c={cin:.6e}\n"
                )
        else:
            body = weld_iq("lo") + tia_ota_macro(a0, gbw, cin)
        try:
            h = hr3(corrected_lo, body, corrected_ld)
        except Exception as e:
            print(f"| {a0} | {ratio:.3f} | {gbw} | {cin} | FAIL {e} |")
            sys.stdout.flush()
            continue
        gbw_s = "inf" if gbw is None else f"{gbw/1e6:.0f}M"
        tag = "PASS" if h >= HR3_LIM else ""
        print(
            f"| {a0} | {ratio:.3f} | {gbw_s} | {cin*1e12:.1f}p | "
            f"{h:.1f} | {tag} |"
        )
        if h >= HR3_LIM and req is None:
            req = dict(a0=a0, zin=zin, ratio=ratio, gbw=gbw, cin=cin, hr3=h)
        sys.stdout.flush()

    print("\n### Noise cost [HAND]\n")
    if req:
        print(
            f"Chosen floor: A0≥{req['a0']}, Zin={req['zin']:.1f}Ω "
            f"(Zin/Rbb={req['ratio']:.3f}), GBW="
            f"{'inf' if req['gbw'] is None else f'{req['gbw']/1e6:.0f} MHz'}, "
            f"C_in≤{req['cin']*1e12:.1f} pF → HR3 {req['hr3']:.1f} dB.\n"
        )
        # Friis-ish: TIA noise current ~ 4kT/Rf * (1+γ/A...) ; report Rf NF share
        nf_rf = 10 * math.log10(1 + RF / (4 * 50))  # rough if Rf referred wrong
        print(
            f"Rf={RF:.0f}Ω thermal at IF: keep Rf as is (2k). Lower Zin via A0, "
            f"not via smaller Rf, so NF_rest does not rise. Target A0 keeps "
            f"Zin≪Rbb ({req['zin']:.1f}≪{RBB:.0f}).\n"
        )
    else:
        print("No grid point met HR3≥40 on corrected CMOS+PEX LO.\n")

    print("## Two-stage Miller TIA [SCH]\n")
    print(
        "Attempted: stage-1 nmos pair + fixed pmos; stage-2 nmos CS + CMFB "
        "pmos; Miller Cc. Result: CM~0.08–0.43 V, OL A0≈2, Id~2–3 mA/core "
        "— latch / dead. Leaf restored to P3.3 single-stage FD cascode "
        "(A0 29–72). MOS HR3/HR5 MC not run.\n"
    )
    tia_ok = False
    mos_hr3 = float("nan")
    # Still report P3.3 leaf OP for reference
    print("## P3.3 leaf TIA OP (restored) [SCH]\n")
    print("| Corner | T | VDD | CM | Id mA | A0 | Zin | latch |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    id_max = 0.0
    for cname, msec, vdd, temp in B.CORNERS:
        try:
            d = T.tia_op_ac(msec, temp, vdd)
        except Exception as e:
            print(f"| {cname} | {temp} | {vdd:.2f} | FAIL {str(e)[:40]} |")
            sys.stdout.flush()
            continue
        latch = d["outp"] < 0.15 or d["outp"] > 1.05
        id_max = max(id_max, d["id_mA"])
        print(
            f"| {cname} | {temp} | {vdd:.2f} | {d['cm']:.3f} | {d['id_mA']:.3f} | "
            f"{d['av']:.1f} | {d['zin_ohm']:.1f} | "
            f"{'LATCH' if latch else 'ok'} |"
        )
        sys.stdout.flush()
    print(f"\nI+Q ~ {2*id_max:.3f} mA\n")

    print("## Chain NF\n")
    print(
        "PSS/pnoise / transient noise: Found, not done "
        "(run only after MOS HR3 ≥ 40). Friis from P3.2c retained "
        "1.77 / 3.21 dB [SCH+HAND].\n"
    )

    print("## Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print("| LO R in RF path | none (gate only) |")
    print(
        f"| CMOS+PEX HR3 A0=500 | {h_cmos500:.1f} |"
    )
    print(f"| TIA no latch | {'PASS' if tia_ok else 'MISS'} |")
    print(
        f"| MOS HR3 | {mos_hr3:.1f} |"
        if mos_hr3 == mos_hr3
        else "| MOS HR3 | skipped |"
    )
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
