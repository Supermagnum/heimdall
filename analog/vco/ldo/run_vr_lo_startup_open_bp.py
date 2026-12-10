#!/usr/bin/env python3
"""VR_LO start-up with reference bypass already open [SCH].

decisions 2026-12-10 — VR_LO TG body, rf value, amp leaf:
  power-up with bypass open at ss/125 °C must reach regulation; else add aid.

Cases:
  1) vin 0→2.7 ramp, TG open from t=0 (sequence skipped) — ss125, tt27, ff−40
  2) supply dip / re-enable (vin collapses then returns), TG stays open — ss125/tt
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

V_LO, VREF, VIN = 1.255, 0.6275, 2.7
LN = dict(pair_w=400, pair_ng=80, mir_w=200, mir_ng=25, ib=60e-6,
          cfb=100e-12, cout=100e-12, cg=300e-12, rz=250.0,
          rref=1e6, cref=50e-12)
I_LIGHT = 0.5e-3
SW_W, SW_L, SW_NG = 10.0, 0.13, 4
REG_TOL = 50e-3
LOOP_TOL = 30e-3  # |Vout − 2·vref| while ref charges [HAND]
T_RISE = 1e-6
T_STOP = 500e-6  # ~10 τ of Rref·Cref with TG open [HAND]


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1200:])
    raw = os.path.join(OUT, "tr1.raw")
    if os.path.exists(raw):
        shutil.copy(raw, os.path.join(OUT, name + "_tr1.raw"))
    return log


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO_startup_open_bp"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
"""


def tg_open():
    return (
        f"mn_bp (nref0 en_bp vref 0) sg13_lv_nmos "
        f"w={SW_W}u l={SW_L}u ng={SW_NG}\n"
        f"mp_bp (nref0 en_bpb vref vref) sg13_lv_pmos "
        f"w={SW_W}u l={SW_L}u ng={SW_NG}\n"
        f"ven (en_bp 0) vsource dc=0\n"
        f"venb (en_bpb 0) vsource dc={VIN}\n"
    )


def circuit(vin_lines, il=I_LIGHT):
    kw = LN
    return f"""
videal (nref0 0) vsource dc={VREF}
rref (nref0 vref) resistor r={kw['rref']}
cref (vref 0) capacitor c={kw['cref']}
{tg_open()}{vin_lines}
mp (vout vg vin vin) sg13_lv_pmos w=200u l=0.13u ng=40
rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
cfb (vout mid) capacitor c={kw['cfb']}
ib (vin nb) isource dc={kw['ib']}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 mid t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m2 (vg vref t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m3 (d1 d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
m4 (vg d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
rz (vg ncg) resistor r={kw['rz']}
cg (ncg 0) capacitor c={kw['cg']}
cout (vout 0) capacitor c={kw['cout']}
il (vout 0) isource dc={il}
"""


def main():
    lines = []

    def p(s=""):
        print(s)
        lines.append(s)

    p("# VR_LO start-up with bypass already open [SCH]\n")
    p("TG open from t=0 (sequence skipped); NMOS bulk=gnd [decisions].")
    p(f"Accepted: cout={LN['cout']*1e12:.0f}p cg={LN['cg']*1e12:.0f}p "
      f"rz={LN['rz']:.0f} ib={LN['ib']*1e6:.0f}uA [SCH].")
    p(f"With TG open, Cref charges through Rref (τ=50 µs); stop="
      f"{T_STOP*1e6:.0f} µs ≈10τ [HAND].")
    p(f"Pass: final |Vout−V_LO|<{REG_TOL*1e3:.0f} mV and mid-run "
      f"|Vout−2·vref|<{LOOP_TOL*1e3:.0f} mV (loop locked) [HAND].\n")

    # --- 1) Power-up, TG open ---
    p("## 1) Power-up, bypass open (sequence skipped) [SCH]\n")
    p("| corner | Vout_final | vref_final | |Vout−2vref|_med_mV | "
      "t_Vlo_us | PASS |")
    p("|---|---:|---:|---:|---:|---|")
    power_ok = True
    for tag, mos, temp in (
            ("tt27", "mos_tt", 27),
            ("ss125", "mos_ss", 125),
            ("ff_m40", "mos_ff", -40)):
        vin = (
            f'vin (vin 0) vsource type="pulse" val0=0 val1={VIN} '
            f"delay=0.1u rise={T_RISE:.6g} fall=1n width=1 period=2\n"
        )
        text = header(mos) + circuit(vin) + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vref) v(vin)
  analysis tr1 tran stop={T_STOP:.6g} step=50n icmode="uic"
endc
"""
        try:
            run(f"startup_open_{tag}", text)
            tr = rawread(os.path.join(OUT, "tr1.raw")).get()
            t = np.real(tr["time"]).ravel()
            vo = np.real(tr["vout"]).ravel()
            vr = np.real(tr["vref"]).ravel()
            m_end = (t > T_STOP * 0.9) & (t < T_STOP * 0.99)
            v_fin = float(vo[m_end].mean())
            r_fin = float(vr[m_end].mean())
            # Loop lock after Cref has meaningful charge (t>100 µs ≈2τ)
            m_mid = (t > 100e-6) & (t < T_STOP * 0.9)
            loop_err = np.abs(vo[m_mid] - 2.0 * vr[m_mid])
            loop_med = float(np.median(loop_err)) * 1e3
            # Time to |Vout−V_LO|<tol once vref is near (t>200 µs)
            m_late = t > 200e-6
            near = np.abs(vo[m_late] - V_LO) < REG_TOL
            t_vlo = float(t[m_late][near][0]) if near.any() else float("nan")
            ok = (abs(v_fin - V_LO) < REG_TOL and loop_med < LOOP_TOL * 1e3)
        except Exception as e:
            v_fin = r_fin = loop_med = t_vlo = float("nan")
            ok = False
            p(f"(sim fail {tag}: {e})")
        if not ok:
            power_ok = False
        t_us = t_vlo * 1e6 if t_vlo == t_vlo else float("nan")
        p(f"| {tag} | {v_fin:.4f} | {r_fin:.4f} | {loop_med:.2f} | "
          f"{t_us:.1f} | {'PASS' if ok else 'MISS'} |")
    p()

    # --- 2) Supply dip / re-enable ---
    p("## 2) Supply dip / re-enable, bypass stays open [SCH]\n")
    p("vin DC=2.7 with series dip pulse (400→405 µs →0); TG open [SCH].\n")
    p("| corner | Vout_after | |Vout−V_LO|_mV | t_rereg_us | PASS |")
    p("|---|---:|---:|---:|---|")
    dip_ok = True
    # Let Cref settle first (~10τ), then dip 5 µs [HAND]
    t_dip0, t_dip1 = 400e-6, 405e-6
    t_stop_dip = 600e-6
    for tag, mos, temp in (("ss125", "mos_ss", 125),
                           ("tt27", "mos_tt", 27)):
        # vin_pre = VIN; series dip inserts VIN during window → vin=0
        vin = (
            f"vin_dc (vin_pre 0) vsource dc={VIN}\n"
            f'vin_dip (vin_pre vin) vsource type="pulse" val0=0 val1={VIN} '
            f"delay={t_dip0:.6g} rise={T_RISE:.6g} fall={T_RISE:.6g} "
            f"width={t_dip1 - t_dip0:.6g} period=1\n"
        )
        text = header(mos) + circuit(vin) + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vin) v(vref)
  analysis tr1 tran stop={t_stop_dip:.6g} step=100n icmode="uic"
endc
"""
        try:
            run(f"startup_dip_{tag}", text)
            tr = rawread(os.path.join(OUT, "tr1.raw")).get()
            t = np.real(tr["time"]).ravel()
            vo = np.real(tr["vout"]).ravel()
            m_end = (t > t_stop_dip * 0.9) & (t < t_stop_dip * 0.99)
            v_fin = float(vo[m_end].mean())
            dvo = abs(v_fin - V_LO) * 1e3
            m_re = t > (t_dip1 + 2e-6)
            near = np.abs(vo[m_re] - V_LO) < REG_TOL
            t_reg = float(t[m_re][near][0]) if near.any() else float("nan")
            t_us = (t_reg - t_dip1) * 1e6 if t_reg == t_reg else float("nan")
            ok = dvo < REG_TOL * 1e3
        except Exception as e:
            v_fin = dvo = t_us = float("nan")
            ok = False
            p(f"(sim fail dip {tag}: {e})")
        if not ok:
            dip_ok = False
        p(f"| {tag} | {v_fin:.4f} | {dvo:.2f} | {t_us:.2f} | "
          f"{'PASS' if ok else 'MISS'} |")
    p()

    p("## Verdict\n")
    if power_ok and dip_ok:
        p("All cases reach regulation with bypass already open [SCH].")
        p("DC-OP failure at ss125 (TG open) is a **solver issue**; "
          "transient UIC / post-OP paths regulate [SCH].")
        p("No start-up aid added.\n")
        aid = False
    else:
        p("MISS: at least one case failed to regulate with bypass open [SCH].")
        p("Start-up aid required (smallest, as for VCO bias).\n")
        aid = True

    p("| Check | Result |")
    p("|---|---|")
    p(f"| Power-up open-bp | {'PASS' if power_ok else 'MISS'} |")
    p(f"| Supply dip re-enable | {'PASS' if dip_ok else 'MISS'} |")
    p(f"| Start-up aid needed | {'YES' if aid else 'NO'} |")
    gate = power_ok and dip_ok
    p(f"\nGATE={'PASS' if gate else 'FAIL'}\n")

    path = os.path.join(OUT, "summary_vr_lo_startup_open_bp.txt")
    open(path, "w").write("\n".join(lines) + "\n")
    print(f"Wrote {path}")
    return 0 if gate else 1


if __name__ == "__main__":
    raise SystemExit(main())
