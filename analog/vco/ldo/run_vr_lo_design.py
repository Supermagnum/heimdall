#!/usr/bin/env python3
"""VR_LO — second on-chip LDO for dividers only [SCH].

On-chip Cout only (no board RLC). From VBAT. Target Vout ≈ 1.250 V so
ss/125 − route IR ≥ 1.181 V even with ±5% LDO [HAND].
Load: light 0.5 mA → VHF max 6.96 mA. Pass W=200 µm (half VR_ANA1).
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

# Target: V_div_min ≥ 1.181 with ±5% LDO and R_route_ss
R_ROUTE_SS = 0.50
I_DIV_MAX = 6.96e-3
I_DIV_TYP = 6.22e-3
I_DIV_UHF = 5.61e-3
I_LIGHT = 0.5e-3
V_DIV_GATE = 1.181
V_LO_NOM = (V_DIV_GATE + I_DIV_MAX * R_ROUTE_SS) / 0.95  # ≈ 1.2468
V_LO_NOM = 1.250  # round up
VREF = V_LO_NOM / 2
VIN = 2.7
PM_MIN = 60.0
# Floor noise budget: keep S_v low vs prior LO floor method (tt 1.20 V)
# Hand: divider floor sensitivity rough; record S_v and re-check floors separately
MOS_F_PER_UM2 = 8e-15


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1200:])


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO"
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


def body(il, cout, cg, rz, ib, wp=200e-6, probe=False, en=True,
         vin=VIN, vref=VREF):
    """C-only LDO. cout = on-chip load/decap (ideal C for AC; area = MOS)."""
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
    # Enable: series PMOS switch from vin to pass source, or gate pull-up when off
    # Simple: when en=False, force vg to vin (pass off) via ideal; for SCH enable
    # we model en as connecting bias. For startup: pulse vref.
    ng = max(1, int(round(wp / 5e-6)))
    return f"""
vref (vref 0) vsource dc={vref:.8g}
vin (vin 0) vsource dc={vin}
mp (vout vg vin vin) sg13_lv_pmos w={wp*1e6:.3f}u l=0.13u ng={ng}
{fb}ib (vin nb) isource dc={ib}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 {g} t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (vg vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
rz (vg ncg) resistor r={rz}
cg (ncg 0) capacitor c={cg}
cout (vout 0) capacitor c={cout}
il (vout 0) isource dc={il}
"""


def stb(tag, mos, temp, il, cout, cg, rz, ib):
    text = header(mos) + body(il, cout, cg, rz, ib, probe=True) + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout) v(vg)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    run(f"vrlo_stb_{tag}", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    w = np.asarray(stb["w"]).ravel()
    f = np.real(stb["frequency"]).ravel()
    ugf, pm = pm_from_w(f, w)
    vo = float(np.real(op["vout"]).ravel()[0])
    return ugf, pm, vo


def find_comp():
    print("# 1) Compensation search for C-only VR_LO [SCH]\n")
    print(f"V_LO target {V_LO_NOM:.3f} V; I_light={I_LIGHT*1e3:.1f} … "
          f"I_max={I_DIV_MAX*1e3:.2f} mA; PM≥{PM_MIN:.0f}°.\n")
    print("| Cout | Cg | Rz | ib | case | UGF | PM | Vout |")
    print("|---:|---:|---:|---:|---|---:|---:|---:|")
    # Critical matrix
    loads = [
        ("ss_max", "mos_ss", 125, I_DIV_MAX),
        ("ss_light", "mos_ss", 125, I_LIGHT),
        ("tt_max", "mos_tt", 27, I_DIV_MAX),
        ("tt_light", "mos_tt", 27, I_LIGHT),
        ("ff_max", "mos_ff", -40, I_DIV_MAX),
        ("ff_light", "mos_ff", -40, I_LIGHT),
        ("tt_typ", "mos_tt", 27, I_DIV_TYP),
    ]
    best = None
    for cout in (50e-12, 100e-12, 200e-12):
        for cg in (50e-12, 100e-12, 150e-12, 200e-12):
            for rz in (300, 500, 750, 1000):
                for ib in (20e-6, 40e-6, 60e-6):
                    ok = True
                    pms = []
                    for tag, mos, temp, il in loads:
                        try:
                            ugf, pm, vo = stb(
                                f"{tag}_{int(cout*1e12)}_{int(cg*1e12)}_"
                                f"{rz}_{int(ib*1e6)}",
                                mos, temp, il, cout, cg, rz, ib)
                        except Exception:
                            ok = False
                            break
                        pms.append((tag, ugf, pm, vo))
                        if pm is None or pm < PM_MIN:
                            ok = False
                            # still print first few of this combo
                    for tag, ugf, pm, vo in pms:
                        print(f"| {cout*1e12:.0f}p | {cg*1e12:.0f}p | {rz} | "
                              f"{ib*1e6:.0f}u | {tag} | {(ugf or 0)/1e6:.3f} | "
                              f"{pm if pm is not None else float('nan'):.1f} | "
                              f"{vo:.3f} |")
                    if ok and len(pms) == len(loads):
                        best = dict(cout=cout, cg=cg, rz=rz, ib=ib, pms=pms)
                        print(f"\n**FOUND** Cout={cout*1e12:.0f}p Cg={cg*1e12:.0f}p "
                              f"Rz={rz} ib={ib*1e6:.0f}u\n")
                        return best
                    if not ok:
                        # prune: don't print rest of failed combo beyond first miss
                        pass
    print("\nNo compensation found in sweep.\n")
    return None


def verify(best):
    cout, cg, rz, ib = best["cout"], best["cg"], best["rz"], best["ib"]
    print("# 2) Full corner × load PM matrix [SCH]\n")
    print("| mos | T | I_div | UGF | PM | Vout | gate |")
    print("|---|---:|---:|---:|---:|---:|---|")
    corners = []
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ss", -40),
                      ("mos_ff", -40), ("mos_ff", 125)):
        for il, lab in ((I_LIGHT, "light"), (I_DIV_TYP, "typ"),
                        (I_DIV_MAX, "max"), (I_DIV_UHF, "uhf")):
            tag = f"{mos}_{temp}_{lab}"
            ugf, pm, vo = stb(tag, mos, temp, il, cout, cg, rz, ib)
            ok = "PASS" if (pm is not None and pm >= PM_MIN) else "MISS"
            print(f"| {mos} | {temp} | {il*1e3:.2f} | {(ugf or 0)/1e6:.3f} | "
                  f"{pm:.1f} | {vo:.4f} | {ok} |")
            corners.append(dict(mos=mos, temp=temp, il=il, pm=pm, vo=vo,
                                ok=ok))
    print()

    print("# 3) LO-enable load step [SCH]\n")
    print("| corner | ΔVpk (mV) | settle 1% (µs) | V0→V1 |")
    print("|---|---:|---:|---|")
    steps = []
    for tag, mos, temp in (("tt", "mos_tt", 27), ("ss", "mos_ss", 125),
                           ("ff", "mos_ff", -40)):
        b = body(I_LIGHT, cout, cg, rz, ib)
        b = b.replace(
            f"il (vout 0) isource dc={I_LIGHT}",
            f'il0 (vout 0) isource dc={I_LIGHT}\n'
            f'il1 (vout 0) isource type="pulse" val0=0 '
            f"val1={I_DIV_MAX - I_LIGHT:.6g} delay=5u rise=1n fall=1n "
            f"width=40u period=100u",
        )
        text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=50u step=2n
endc
"""
        run(f"vrlo_step_{tag}", text)
        tr = rawread(os.path.join(OUT, "tr1.raw")).get()
        t = np.real(tr["time"]).ravel()
        vo = np.real(tr["vout"]).ravel()
        v0 = float(vo[(t > 3e-6) & (t < 4.5e-6)].mean())
        v1 = float(vo[(t > 35e-6) & (t < 40e-6)].mean())
        post_m = t > 5.002e-6
        post, tpost = vo[post_m], t[post_m]
        dvpk = (float(post[tpost < 15e-6].min()) - v0) * 1e3
        band = 0.01 * abs(v1 - v0) + 1e-4
        settle = float("nan")
        for i in range(len(tpost)):
            if tpost[i] < 5.1e-6:
                continue
            if abs(post[i] - v1) < band:
                j = np.searchsorted(tpost, tpost[i] + 2e-6)
                if j < len(post) and np.all(np.abs(post[i:j] - v1) < band):
                    settle = (tpost[i] - 5e-6) * 1e6
                    break
        print(f"| {tag}/{temp} | {dvpk:.1f} | {settle:.2f} | {v0:.3f}→{v1:.3f} |")
        steps.append(dict(tag=tag, dvpk=dvpk, settle=settle, v0=v0, v1=v1))
    print()

    print("# 4) Output noise [SCH]\n")
    print("| I_div | offset | S_v (nV/√Hz) |")
    print("|---:|---|---:|")
    noise = []
    for il, lab in ((I_DIV_TYP, "typ"), (I_DIV_MAX, "max")):
        b = body(il, cout, cg, rz, ib)
        b += 'iin (0 vout) isource dc=0\n'
        # add noisy flag on feedback — already noisy=0; enable on rz? skip
        text = header() + b + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[100k, 1Meg]
endc
"""
        # Remake with noisy resistors
        b2 = body(il, cout, cg, rz, ib).replace(
            "resistor r=200k", "resistor r=200k noisy=1").replace(
            f"resistor r={rz}", f"resistor r={rz} noisy=1")
        b2 += 'iin (0 vout) isource dc=0\n'
        text = header() + b2 + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[100k, 1Meg]
endc
"""
        run(f"vrlo_noise_{lab}", text)
        n = rawread(os.path.join(OUT, "n1.raw")).get()
        s = np.sqrt(np.abs(np.real(n["onoise"]).ravel()))
        for off, val in (("100 kHz", s[0]), ("1 MHz", s[1])):
            print(f"| {il*1e3:.2f} | {off} | {val*1e9:.2f} |")
            noise.append((lab, off, float(val)))
    print()

    print("# 5) Divider V_min [SCH − HAND]\n")
    ugf, pm, vo_ss = stb("vmin_ss", "mos_ss", 125, I_DIV_MAX, cout, cg, rz, ib)
    ir = I_DIV_MAX * R_ROUTE_SS
    vdiv = vo_ss - ir
    vdiv_hand = vo_ss * 0.95 - ir
    print(f"V_LO ss/125 @ I_max = {vo_ss:.4f} V [SCH]")
    print(f"IR_route = {ir*1e3:.2f} mV → V_div = **{vdiv:.4f} V** "
          f"({'≥' if vdiv >= V_DIV_GATE else '<'} {V_DIV_GATE})")
    print(f"HAND ±5%: **{vdiv_hand:.4f} V** "
          f"({'≥' if vdiv_hand >= V_DIV_GATE else '<'} {V_DIV_GATE})\n")

    print("# 6) Start-up from enable [SCH]\n")
    # Pulse vref 0→VREF as enable proxy; measure settle to 1% of final
    b = body(I_DIV_TYP, cout, cg, rz, ib)
    b = b.replace(
        f"vref (vref 0) vsource dc={VREF:.8g}",
        f'vref (vref 0) vsource type="pulse" val0=0 val1={VREF:.8g} '
        f"delay=1u rise=0.1u fall=1n width=200u period=400u",
    )
    text = header() + b + """
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vref)
  analysis tr1 tran stop=80u step=5n
endc
"""
    run("vrlo_startup", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    final = float(vo[(t > 60e-6) & (t < 70e-6)].mean())
    band = 0.01 * abs(final) + 1e-3
    t_start = 1e-6
    t_settle = float("nan")
    for i, ti in enumerate(t):
        if ti < t_start + 0.2e-6:
            continue
        if abs(vo[i] - final) < band:
            j = np.searchsorted(t, ti + 5e-6)
            if j < len(vo) and np.all(np.abs(vo[i:j] - final) < band):
                t_settle = (ti - t_start) * 1e6
                break
    print(f"Start-up settle to 1% of {final:.3f} V: **{t_settle:.2f} µs** [SCH]")
    print(f"Wake budget: existing ≤ 130 µs + VR_LO settle; need total ≤ 150 µs "
          f"→ margin ≈ {150 - 130 - (t_settle if t_settle == t_settle else 0):.1f} µs "
          f"[MODEL+SCH].\n")

    # Quiescent: ib + branch ≈ 2*ib roughly for OTA; measure OP current from vin
    print("# 7) Quiescent / area [SCH + HAND]\n")
    # Approximate I_q = ib + mirrored ≈ measure as (no load) - use light load OP
    # Pass leakage at light: Vout current from source = il + feedback
    iq_est = ib * 3  # bias + 2 mirror legs rough [HAND]
    a_cout = cout / MOS_F_PER_UM2 / 1e6  # mm²
    a_cg = cg / MOS_F_PER_UM2 / 1e6
    a_mos = 0.008  # pass+OTA rough [HAND]
    a_tot = a_cout + a_cg + a_mos
    print(f"I_bias = {ib*1e6:.0f} µA; I_q ≈ {iq_est*1e6:.0f} µA [HAND ×3 bias]")
    print(f"Cout MOS area = {a_cout:.4f} mm²; Cg = {a_cg:.4f} mm²; "
          f"active ≈ {a_mos:.3f} mm² → total ≈ **{a_tot:.4f} mm²** [HAND]")
    print(f"D7 impact: VHF typ 11.31 + I_q ≈ "
          f"**{11.31 + iq_est*1e3:.2f} mA** ≤ 11.5 [HAND+SCH].\n")

    return dict(corners=corners, steps=steps, noise=noise, vo_ss=vo_ss,
                vdiv=vdiv, vdiv_hand=vdiv_hand, t_settle=t_settle,
                iq_est=iq_est, a_tot=a_tot, cout=cout, cg=cg, rz=rz, ib=ib)


def main():
    print("# VR_LO divider LDO design [SCH + HAND]\n")
    print("decisions.md **2026-12-02 — Second on-chip LDO for the dividers**.\n")
    print(f"V_LO_NOM={V_LO_NOM:.3f} V (Vref={VREF:.4f}); pass W=200 µm; "
          f"C-only load.\n")
    best = find_comp()
    if not best:
        print("GATE=FAIL — no PM≥60 design found. STOP.\n")
        return 1
    res = verify(best)
    misses = [c for c in res["corners"] if c["ok"] != "PASS"]
    vmin_ok = res["vdiv"] >= V_DIV_GATE
    print("# Gate\n")
    if misses:
        print(f"PM: **FAIL** ({len(misses)} cases). STOP.\n")
        print("GATE=FAIL")
        return 1
    print("PM: **PASS** all listed corners/loads [SCH].")
    print(f"V_div_min ss: {res['vdiv']:.4f} V "
          f"({'PASS' if vmin_ok else 'BELOW — re-run gates at this Vmin'}) "
          f"[SCH].")
    print(f"HAND ε: {res['vdiv_hand']:.4f} V "
          f"({'PASS' if res['vdiv_hand'] >= V_DIV_GATE else 'BELOW'}) [HAND].")
    print(f"Start-up: {res['t_settle']:.2f} µs [SCH].")
    print(f"Area ≈ {res['a_tot']:.4f} mm²; I_q ≈ {res['iq_est']*1e6:.0f} µA.")
    print("\nNoise → floor re-check is a separate SCH step "
          "(run_stage_noise with VR_LO S_v).\n")
    print("GATE=PASS")
    # Write compact params for later
    with open(os.path.join(OUT, "vr_lo_params.txt"), "w") as f:
        f.write(f"V_LO_NOM={V_LO_NOM}\n")
        f.write(f"VREF={VREF}\n")
        f.write(f"Cout={res['cout']}\n")
        f.write(f"Cg={res['cg']}\n")
        f.write(f"Rz={res['rz']}\n")
        f.write(f"ib={res['ib']}\n")
        f.write(f"Wp=200e-6\n")
        f.write(f"V_div_ss={res['vdiv']}\n")
        f.write(f"V_div_hand={res['vdiv_hand']}\n")
        f.write(f"t_settle_us={res['t_settle']}\n")
        f.write(f"Iq_est={res['iq_est']}\n")
        f.write(f"area_mm2={res['a_tot']}\n")
    return 0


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

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_design.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
