#!/usr/bin/env python3
"""D21 amended — dividers pre-R, VCO+CP after 10 Ω [SCH].

Architecture (2026-12-02 decision):
  VBAT → LDO (vout) ─┬─ C_div → divider domains (I_div)
                     └─ R=10 Ω → pad → bond → 100 nF → VCO + CP (I_vco)

Retarget: V_pad ≈ 1.20 V at I_vco = 5.09 mA → V_LDO = 1.2509 V.
Checks: PM over corners / C_div / load; LO-enable load step; noise at
100 kHz and 1 MHz on vout (div) and pad (VCO); Vmin tables.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

R_SER = 10.0
# VCO 3.59 + PLL/CP 1.5 [HAND] — only these after R
I_VCO = 5.09e-3
# Divider chain maxima [SCH summary_lo_current_d7_basis]: I_LO − VCO − PLL
I_DIV_UHF = 5.61e-3   # 10.70 − 5.09
I_DIV_VHF = 6.96e-3   # 12.05 − 5.09
I_DIV_TYP_VHF = 6.22e-3  # 11.31 − 5.09
I_DIV_PRE = 0.0       # before en_lodiv
# Retarget pad to 1.20 V at I_VCO [HAND]
V_PAD_TYP = 1.20
V_LDO_NOM = V_PAD_TYP + I_VCO * R_SER  # 1.2509
VREF = V_LDO_NOM / 2
VIN = 2.7
LIMIT_PAD = 11e-9     # VCO pad noise limit [D21]
# Divider rail: quieter preferred; record vs same 11 nV for comparison
PM_MIN = 60.0

# Thin-oxide MOS dens. ≈ 8 fF/µm² [HAND p27-layout-notes]; MIM 1.5 fF/µm²
MOS_DENS = 8e-3       # fF/µm² → pF/µm² = 0.008 pF/µm²; use F/m² below
MOS_F_PER_UM2 = 8e-15  # F/µm²
MIM_F_PER_UM2 = 1.5e-15

# Route IR to divider taps (pre-R LDO out → LO south) [HAND]
# Similar length to prior pad→LO; use same R_route class
R_ROUTE_SS = 0.50
R_ROUTE_FF = 0.35


def run(name, text):
    path = os.path.join(OUT, name + ".sim")
    open(path, "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["vacask", name + ".sim"], cwd=OUT,
            stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1500:])
    return log


def sc_mim(c):
    return math.sqrt(c * 1e15 / 1.5)


def header(mos="mos_tt", cap="cap_typ", res="res_typ"):
    return f"""parameters title="D21 preR divider"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section={cap}
include "cornerRES.lib" section={res}
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
"""


def ldo_net(c_div, i_div, i_vco, probe=False, cboard=100e-9,
            vin=VIN, cout=100e-12, noisy=False):
    """LDO + C_div at vout + RLC to pad with I_vco; I_div on vout."""
    g = "sense" if probe else "mid"
    if probe:
        fb = """rf1 (vout fb) resistor r=200k
rf2 (fb 0) resistor r=200k
vprobe (sense fb) vsource dc=0
"""
    else:
        fb = """rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
"""
    nflag = "noisy=1" if noisy else "noisy=0"
    s_out = sc_mim(cout)
    # Ideal C_div for AC/step sizing (MOS equiv later by area)
    c_div_line = f"cdiv (vout 0) capacitor c={c_div:.6g}\n" if c_div > 0 else ""
    cboard_line = ""
    if cboard and cboard > 0:
        cboard_line = (
            "resr (pin cbot) resistor r=0.05\n"
            f"cboard (cbot 0) capacitor c={cboard:.6g}\n"
        )
    return f"""
vref (vref 0) vsource dc={VREF:.8g}
vin (vin 0) vsource dc={vin}
mp (vout vg vin vin) sg13_lv_pmos w=400u l=0.13u ng=80
{fb}ib (vin nb) isource dc=40u
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 {g} t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (vg vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
rz (vg ncg) resistor r=500
cg (ncg 0) capacitor c=100p
xout (vout 0 0) cap_rfcmim w={s_out:.3f}u l={s_out:.3f}u
{c_div_line}rser (vout pad) resistor r={R_SER} {nflag}
cpad (pad 0) capacitor c=2p
cesd (pad 0) capacitor c=1p
lbond (pad pin) inductor l=1.5n
{cboard_line}il_vco (pad 0) isource dc={i_vco}
il_div (vout 0) isource dc={i_div}
"""


def pm_from_w(freq, w):
    mag = np.abs(w)
    ang = np.unwrap(np.angle(w)) * 180 / np.pi
    ugf = pm = None
    for i in range(len(mag) - 1):
        if (mag[i] - 1) * (mag[i + 1] - 1) <= 0 and mag[i] >= mag[i + 1]:
            t = (1 - mag[i]) / (mag[i + 1] - mag[i] + 1e-30)
            f = freq[i] + t * (freq[i + 1] - freq[i])
            a = ang[i] + t * (ang[i + 1] - ang[i])
            aa = ((a + 180) % 360) - 180
            p = 180.0 - abs(aa)
            if ugf is None or f > ugf:
                ugf, pm = f, p
    return ugf, pm


def area_table():
    print("# 1) Divider on-chip decoupling size [HAND]\n")
    print("MOS dens. ≈ 8 fF/µm²; MIM ≈ 1.5 fF/µm² [HAND p27-layout-notes].")
    print("Target: |Z_div| low at LO edges + LO-enable step droop ≤ ~50 mV.\n")
    print("| C_div | MOS area | MIM area | |Z|@200 MHz | |Z|@1 GHz |")
    print("|---|---:|---:|---:|---:|")
    for c in (50e-12, 100e-12, 200e-12, 400e-12):
        a_mos = c / MOS_F_PER_UM2 / 1e6  # mm²
        a_mim = c / MIM_F_PER_UM2 / 1e6
        z200 = 1 / (2 * math.pi * 200e6 * c)
        z1g = 1 / (2 * math.pi * 1e9 * c)
        print(f"| {c*1e12:.0f} pF | {a_mos:.4f} mm² | {a_mim:.4f} mm² | "
              f"{z200:.2f} Ω | {z1g:.2f} Ω |")
    print("\nProposal: **C_div = 100 pF MOS** (0.0125 mm²) at LDO out, plus")
    print("existing per-tap MIM at CML/TSPC (D21 layout). Candidate for SCH.\n")
    return 100e-12


def section_stab(c_div):
    print("# 2) LDO stability with pre-R divider load [SCH]\n")
    print(f"V_LDO set {V_LDO_NOM:.4f} V (pad≈{V_PAD_TYP:.2f} @ I_vco={I_VCO*1e3:.2f} mA).")
    print(f"C_div={c_div*1e12:.0f} pF. Gate PM ≥ {PM_MIN:.0f}°.\n")
    print("| case | mos | T | I_div | I_vco | board C | UGF | PM | gate |")
    print("|---|---|---:|---:|---:|---|---:|---:|---|")
    rows = []
    cases = [
        ("tt_typ", "mos_tt", 27, I_DIV_TYP_VHF, I_VCO, 100e-9),
        ("tt_max", "mos_tt", 27, I_DIV_VHF, I_VCO, 100e-9),
        ("ss_max", "mos_ss", 125, I_DIV_VHF, I_VCO, 100e-9),
        ("ff_max", "mos_ff", -40, I_DIV_VHF, I_VCO, 100e-9),
        ("tt_noc", "mos_tt", 27, I_DIV_VHF, I_VCO, 0.0),
        ("ss_noc", "mos_ss", 125, I_DIV_VHF, I_VCO, 0.0),
        ("tt_light", "mos_tt", 27, 0.5e-3, I_VCO, 100e-9),
        ("tt_c50", "mos_tt", 27, I_DIV_VHF, I_VCO, 100e-9),
        ("tt_c200", "mos_tt", 27, I_DIV_VHF, I_VCO, 100e-9),
    ]
    c_override = {"tt_c50": 50e-12, "tt_c200": 200e-12}
    for tag, mos, temp, idiv, ivco, cb in cases:
        cd = c_override.get(tag, c_div)
        body = ldo_net(cd, idiv, ivco, probe=True, cboard=cb)
        text = header(mos) + body + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout) v(pad) v(vg)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
        try:
            run(f"pr_stb_{tag}", text)
            stb = rawread(os.path.join(OUT, "stb1.raw")).get()
            op = rawread(os.path.join(OUT, "op1.raw")).get()
            w = np.asarray(stb["w"]).ravel()
            f = np.real(stb["frequency"]).ravel()
            ugf, pm = pm_from_w(f, w)
            vo = float(np.real(op["vout"]).ravel()[0])
            vp = float(np.real(op["pad"]).ravel()[0])
            ok = "PASS" if (pm is not None and pm >= PM_MIN) else "MISS"
            cb_s = "100n" if cb else "none"
            print(f"| {tag} | {mos} | {temp} | {idiv*1e3:.2f} | {ivco*1e3:.2f} | "
                  f"{cb_s} | {(ugf or 0)/1e6:.3f} | "
                  f"{pm if pm is not None else float('nan'):.1f} | {ok} |")
            rows.append(dict(tag=tag, pm=pm, ugf=ugf, vo=vo, vp=vp, ok=ok,
                             c_div=cd))
        except Exception as e:
            print(f"| {tag} | {mos} | {temp} | FAIL | | | | | "
                  f"{str(e).splitlines()[-1][:50]} |")
            rows.append(dict(tag=tag, pm=None, ok="FAIL", err=str(e)[:80]))
    print()
    return rows


def section_step(c_div):
    print("# 3) LO-enable load step on divider rail [SCH]\n")
    print("I_div: 0 → VHF max 6.96 mA at vout; I_vco fixed 5.09 mA on pad.\n")
    print("| corner | ΔV_vout pk (mV) | settle to 1% (µs) | V0→V1 | ΔV_pad pk (mV) |")
    print("|---|---:|---:|---|---:|")
    results = []
    for tag, mos, temp in (("tt", "mos_tt", 27),
                           ("ss", "mos_ss", 125),
                           ("ff", "mos_ff", -40)):
        body = ldo_net(c_div, I_DIV_PRE, I_VCO, cboard=100e-9)
        body = body.replace(
            f"il_div (vout 0) isource dc={I_DIV_PRE}",
            f'il_div0 (vout 0) isource dc={I_DIV_PRE}\n'
            f'il_div1 (vout 0) isource type="pulse" val0=0 '
            f"val1={I_DIV_VHF:.6g} delay=5u rise=1n fall=1n "
            f"width=40u period=100u",
        )
        text = header(mos) + body + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(pad)
  analysis tr1 tran stop=50u step=2n
endc
"""
        try:
            run(f"pr_step_{tag}", text)
            tr = rawread(os.path.join(OUT, "tr1.raw")).get()
            t = np.real(tr["time"]).ravel()
            vo = np.real(tr["vout"]).ravel()
            vp = np.real(tr["pad"]).ravel()
            v0 = float(vo[(t > 3e-6) & (t < 4.5e-6)].mean())
            v1 = float(vo[(t > 35e-6) & (t < 40e-6)].mean())
            post_m = t > 5.002e-6
            post = vo[post_m]
            tpost = t[post_m]
            dvpk = (float(post[tpost < 15e-6].min()) - v0) * 1e3
            # 1% settle of final step
            band = 0.01 * abs(v1 - v0) + 1e-4
            settle_us = float("nan")
            for i in range(len(tpost)):
                if tpost[i] < 5.1e-6:
                    continue
                if abs(post[i] - v1) < band:
                    # require staying in band for 2 µs
                    j = np.searchsorted(tpost, tpost[i] + 2e-6)
                    if j < len(post) and np.all(np.abs(post[i:j] - v1) < band):
                        settle_us = (tpost[i] - 5e-6) * 1e6
                        break
            dvp_pad = (float(vp[post_m][tpost < 15e-6].min()) -
                       float(vp[(t > 3e-6) & (t < 4.5e-6)].mean())) * 1e3
            print(f"| {tag}/{temp} | {dvpk:.1f} | {settle_us:.2f} | "
                  f"{v0:.3f}→{v1:.3f} | {dvp_pad:.1f} |")
            results.append(dict(tag=tag, dvpk=dvpk, settle=settle_us,
                                v0=v0, v1=v1, dvp_pad=dvp_pad))
        except Exception as e:
            print(f"| {tag} | FAIL | | | {str(e).splitlines()[-1][:40]} |")
            results.append(dict(tag=tag, ok="FAIL"))
    print()
    return results


def section_noise(c_div):
    print("# 4) Output noise at 100 kHz / 1 MHz [SCH]\n")
    print("| node | I_div | offset | S_v (nV/√Hz) | vs 11 nV (VCO pad) |")
    print("|---|---:|---|---:|---|")
    rows = []
    for idiv, lab in ((I_DIV_TYP_VHF, "typ"), (I_DIV_VHF, "max")):
        body = ldo_net(c_div, idiv, I_VCO, noisy=True)
        body += 'iin_pad (0 pad) isource dc=0\niin_vo (0 vout) isource dc=0\n'
        text = header() + body + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout) v(pad)
  analysis op1 op
  analysis n_pad noise in="iin_pad" out=["pad"] values=[100k, 1Meg]
  analysis n_vo noise in="iin_vo" out=["vout"] values=[100k, 1Meg]
endc
"""
        try:
            run(f"pr_noise_{lab}", text)
            n_pad = rawread(os.path.join(OUT, "n_pad.raw")).get()
            n_vo = rawread(os.path.join(OUT, "n_vo.raw")).get()
            # values order matches
            sp = np.sqrt(np.abs(np.real(n_pad["onoise"]).ravel()))
            sv = np.sqrt(np.abs(np.real(n_vo["onoise"]).ravel()))
            for node, sarr in (("pad", sp), ("vout", sv)):
                for off, s in (("100 kHz", sarr[0]), ("1 MHz", sarr[1])):
                    gate = "PASS" if (node == "pad" and s <= LIMIT_PAD) else (
                        "—" if node == "vout" else "MISS")
                    if node == "pad":
                        gate = "PASS" if s <= LIMIT_PAD else "MISS"
                    print(f"| {node} ({lab}) | {idiv*1e3:.2f} | {off} | "
                          f"{s*1e9:.2f} | {gate} |")
                    rows.append((node, lab, off, float(s), gate))
        except Exception as e:
            print(f"| FAIL {lab} | | | | {str(e).splitlines()[-1][:50]} |")
    print()
    return rows


def section_vmin(c_div):
    print("# 5) Supply minima [SCH − HAND]\n")
    print("| corner | I_div | I_vco | V_LDO | V_pad | IR_route_div | "
          "V_div_min | V_vco_pad |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    table = []
    for tag, mos, temp, idiv, rr in (
        ("ss_vhf", "mos_ss", 125, I_DIV_VHF, R_ROUTE_SS),
        ("ss_uhf", "mos_ss", 125, I_DIV_UHF, R_ROUTE_SS),
        ("tt_vhf", "mos_tt", 27, I_DIV_TYP_VHF, 0.40),
        ("ff_vhf", "mos_ff", -40, I_DIV_VHF, R_ROUTE_FF),
    ):
        body = ldo_net(c_div, idiv, I_VCO)
        text = header(mos) + body + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout) v(pad)
  analysis op1 op
endc
"""
        run(f"pr_vmin_{tag}", text)
        op = rawread(os.path.join(OUT, "op1.raw")).get()
        vo = float(np.real(op["vout"]).ravel()[0])
        vp = float(np.real(op["pad"]).ravel()[0])
        ir = idiv * rr
        vdiv = vo - ir
        print(f"| {tag} | {idiv*1e3:.2f} | {I_VCO*1e3:.2f} | {vo:.4f} | "
              f"{vp:.4f} | {ir*1e3:.2f} mV | **{vdiv:.4f}** | {vp:.4f} |")
        table.append(dict(tag=tag, vo=vo, vp=vp, vdiv=vdiv, ir=ir))
    # HAND ε stack on divider rail (LDO ±5%)
    vo_ss = next(r["vo"] for r in table if r["tag"] == "ss_vhf")
    vdiv_hand = vo_ss * 0.95 - I_DIV_VHF * R_ROUTE_SS
    print(f"\nHAND stack: V_div_min ≈ V_LDO_ss·0.95 − I_div·R_route "
          f"= {vo_ss:.4f}·0.95 − {I_DIV_VHF*R_ROUTE_SS*1e3:.2f} mV "
          f"= **{vdiv_hand:.4f} V** [HAND].")
    print(f"Prior TB V_min was 1.181 V (shared pad). New divider V_min "
          f"(ss SCH−route) = **{table[0]['vdiv']:.4f} V**.\n")
    # VCO pad with ε on R (±20%) and LDO (±5%)
    vp_hand = V_LDO_NOM * 0.95 - I_VCO * R_SER * 1.20
    print(f"VCO pad HAND min (±5% LDO / ±20% R): "
          f"{V_LDO_NOM:.4f}·0.95 − {I_VCO*1e3:.2f}·10·1.2 = "
          f"**{vp_hand:.4f} V** [HAND] (prior shared-rail 1.087 at 12.05 mA).\n")
    return table, vdiv_hand, vp_hand


def second_ldo_option():
    print("# Fallback — second on-chip LDO for dividers [HAND]\n")
    print("If pre-R LDO fails PM / step: small replica LDO from VBAT → dividers.")
    print("| item | estimate | tag |")
    print("|---|---|---|")
    print("| I_q | ≈ 40–80 µA (same bias class) | [HAND] |")
    print("| Pass device | W≈200 µm LV PMOS (half of main) | [HAND] |")
    print("| Comp Cg | ≈ 50 pF MOS ≈ 0.006 mm² | [HAND] |")
    print("| Area total | ≈ 0.015–0.025 mm² | [HAND] |")
    print("| Die impact | ≪ 1 % of 6.25 mm² | [HAND] |")
    print()


def main():
    print("# D21 amended — pre-R divider supply check [SCH + HAND]\n")
    print("decisions.md **2026-12-02 — Divider supply separated from the "
          "VCO rail (D21 amended)**.\n")
    print(f"Retarget: V_LDO={V_LDO_NOM:.4f} V so V_pad≈{V_PAD_TYP:.2f} V at "
          f"I_vco={I_VCO*1e3:.2f} mA (VCO+CP only).\n")
    c_div = area_table()
    stab = section_stab(c_div)
    step = section_step(c_div)
    noise = section_noise(c_div)
    vmin, vdiv_hand, vp_hand = section_vmin(c_div)

    fails = [r for r in stab if r.get("ok") not in ("PASS",)]
    step_bad = [r for r in step if r.get("dvpk", 0) < -100]  # >100 mV droop
    print("# Gate\n")
    if fails:
        print(f"Stability: **FAIL** ({len(fails)} cases). Second-LDO option:")
        second_ldo_option()
        print("**STOP for owner** — pre-R LDO not accepted.\n")
        gate = "FAIL"
    else:
        print("Stability: **PASS** (all listed cases PM ≥ 60°) [SCH].")
        if step_bad:
            print(f"Load step: **CHECK** large droop {[r['tag'] for r in step_bad]}.")
        else:
            print("Load step: droop recorded; no hard FAIL threshold in decision "
                  "(report numbers) [SCH].")
        pad_noise_ok = all(
            s <= LIMIT_PAD for (node, lab, off, s, g) in noise
            if node == "pad" and off == "1 MHz")
        print(f"Pad noise @ 1 MHz: "
              f"{'PASS' if pad_noise_ok else 'MISS'} vs 11 nV [SCH].")
        print(f"Divider V_min (ss−route): {vmin[0]['vdiv']:.4f} V; "
              f"HAND ε ≈ {vdiv_hand:.4f} V.")
        print(f"VCO pad (ss SCH): {vmin[0]['vp']:.4f} V; "
              f"HAND ε ≈ {vp_hand:.4f} V.")
        print("\n**Continue** to VCO re-confirm and P2.7.4d at new divider V_min.\n")
        gate = "PASS"
        second_ldo_option()
        print("(Second LDO not required if gate PASS.)\n")

    print(f"GATE={gate}")
    return 0 if gate == "PASS" else 1


if __name__ == "__main__":
    class Tee:
        def __init__(self, path):
            self.f = open(path, "w")
            self.o = sys.stdout

        def write(self, x):
            self.o.write(x)
            self.f.write(x)

        def flush(self):
            self.o.flush()
            self.f.flush()

    sys.stdout = Tee(os.path.join(OUT, "summary_d21_preR_div.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
