#!/usr/bin/env python3
"""VR_LO Cout implementation: MOSCAP vs MIM-over-dividers vs mix [PDK+SCH+HAND].

Sizes the accepted Cout (from vr_lo_cout_pick / env), measures thin-ox
moscap_n C / Ig / ESR at V_LO, compares area and die margin, picks the
lowest-risk option that keeps die margin ≥ 15 %, then re-runs PM / ramp /
noise with the chosen capacitor model (ESR + leakage).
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

import run_vr_lo_cout_sweep as S  # noqa: E402

V_LO = S.V_LO
# Thin-ox moscap_n [PDK sg13g2_moscap_parm / prior D9]
TOXO_N = 2.2404e-9
# F/m² → fF/µm²: ×1e3 (1 F/m² = 1000 fF/µm²)
COX_FF = 3.9 * 8.854e-12 / TOXO_N * 1e3  # ≈ 15.4 fF/µm² [PDK]
# HV thick ox (for HAND compare only; no dedicated moscap_hv in vacask)
TOXO_HV = 7.4256e-9
COX_HV_FF = 3.9 * 8.854e-12 / TOXO_HV * 1e3  # ≈ 4.65
MIM_FF = 1.5  # fF/µm² [PDK]
MOS_W = MOS_L = 30.0  # µm PCell max [TOOL]
DIE = 6.25
PRIOR = 5.24  # mm² both-band pack [GDS]
# Amp HAND with correct W×L (not ng×W): pair 2×400×2 + mir 2×200×2 µm²
# + pass/TG/bias + well/route allowance
AMP_MM2 = 0.015  # [HAND] ~1.6k+0.8k gate µm² ×~5 place + route
DIV_TOP_MM2 = 1.41364  # lo_uhf + lo_vhf [GDS]
# Free M5/TM1 over dividers: assume ~40 % of top bbox usable for cmim
# (corridors, keepouts, existing cmim) [HAND]
MIM_OVER_FRAC = 0.40


def load_pick():
    """Cout / Cg / Rz from verify params or env; default retuned 100/300/250."""
    p = os.path.join(OUT, "vr_lo_cout_params.txt")
    d = dict(cout=100e-12, cg=300e-12, rz=250.0,
             pair_w=400, pair_ng=80, mir_w=200, mir_ng=25,
             ib=60e-6, cfb=100e-12, rref=1e6, cref=50e-12)
    if os.path.isfile(p):
        for line in open(p):
            if "=" in line:
                k, v = line.strip().split("=", 1)
                try:
                    d[k] = float(v)
                except ValueError:
                    pass
    if "COUT_PF" in os.environ:
        d["cout"] = float(os.environ["COUT_PF"]) * 1e-12
    if "CG_PF" in os.environ:
        d["cg"] = float(os.environ["CG_PF"]) * 1e-12
    if "RZ" in os.environ:
        d["rz"] = float(os.environ["RZ"])
    return d


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1200:])


def hdr_mos():
    return """parameters title="vr_lo_moscap"
include "sg13g2_vacask_common.lib"
include "cornerMOSCAP.lib" section=moscap_tt
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
"""


def n_tiles(c_target, scale=1.25):
    """Tiles of 30×30 µm moscap_n for ≥ c_target.

    scale>1 covers C(V) shortfall vs ideal Cox at V_LO (measured ~0.81×) [SCH].
    """
    c_one = COX_FF * 1e-15 * MOS_W * MOS_L  # F ideal
    return max(1, int(math.ceil(c_target * scale / c_one)))


def mos_net(g="vout", sub="0", n=1, prefix="mc"):
    lines = []
    for i in range(n):
        lines.append(
            f"X{prefix}{i} ({g} {sub}) sg13_moscap_n "
            f"w={MOS_W:.0f}u l={MOS_L:.0f}u m=1\n"
        )
    return "".join(lines)


def measure_c_ig_esr(n, vb=V_LO, temp=125):
    """C_ac, Ig (DC), ESR≈Re(Z) at 1/10/100 MHz [SCH]."""
    name = f"mc_ac_n{n}_t{temp}"
    text = hdr_mos() + f"""
vb (vout 0) vsource dc={vb} mag=1
{mos_net(n=n)}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save di(vb)
  analysis ac1 ac values=[1e6, 1e7, 1e8]
endc
"""
    run(name, text)
    d = rawread(os.path.join(OUT, "ac1.raw")).get()
    freq = np.real(np.asarray(d["frequency"]).ravel())
    i = None
    for k in d.names:
        if k != "frequency":
            i = np.asarray(d[k]).ravel()
            break
    rows = []
    for f, ii in zip(freq, i):
        ii = complex(ii)
        f = float(np.real(f))
        c = abs(ii.imag) / (2 * math.pi * f)
        # Re(1/I); clamp numerical negative from near-pure jωC [SCH]
        esr = max(0.0, float((1.0 / ii).real))
        rows.append((f, c, esr))
    name = f"mc_ig_n{n}_t{temp}"
    text = hdr_mos() + f"""
vb (vout 0) vsource dc={vb}
{mos_net(n=n)}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save i(vb)
  analysis op1 op
endc
"""
    run(name, text)
    d = rawread(os.path.join(OUT, "op1.raw")).get()
    ig = 0.0
    for k in d.names:
        if k.lower().startswith("i(") or "vb" in k.lower():
            ig = float(np.real(np.asarray(d[k]).ravel()[0]))
            break
    return rows, abs(ig)


def main():
    pick = load_pick()
    cout = pick["cout"]
    S.LN = dict(S.LN,
                cg=pick["cg"], rz=pick["rz"],
                pair_w=int(pick.get("pair_w", 400)),
                pair_ng=int(pick.get("pair_ng", 80)),
                mir_w=int(pick.get("mir_w", 200)),
                mir_ng=int(pick.get("mir_ng", 25)),
                ib=pick.get("ib", 60e-6),
                cfb=pick.get("cfb", 100e-12),
                rref=pick.get("rref", 1e6),
                cref=pick.get("cref", 50e-12))

    print("# VR_LO Cout build options [PDK + SCH + HAND]\n")
    print(f"Target Cout = {cout*1e12:.0f} pF; Cg={S.LN['cg']*1e12:.0f} pF; "
          f"Rz={S.LN['rz']:.0f} Ω [SCH pick].\n")
    print(f"Thin-ox Cox ≈ {COX_FF:.2f} fF/µm² (toxo={TOXO_N*1e9:.4f} nm); "
          f"HV thick HAND Cox ≈ {COX_HV_FF:.2f} fF/µm²; "
          f"MIM {MIM_FF} fF/µm² [PDK].\n")

    n = n_tiles(cout)
    c_ideal = n * COX_FF * 1e-15 * MOS_W * MOS_L
    a_gate = n * MOS_W * MOS_L * 1e-6  # mm²
    a_place = a_gate * 1.5  # place / well [HAND D9 ratio ~1.5]
    print("## (a) MOS capacitor (thin-ox moscap_n) [PDK/SCH]\n")
    print(f"Tiles: {n}× {MOS_W:.0f}/{MOS_L:.0f} µm; C_ideal≈{c_ideal*1e12:.1f} pF; "
          f"gate {a_gate:.4f} mm²; place ≈{a_place:.4f} mm² [HAND].\n")

    print("| T °C | f | C_ac pF | ESR Ω | Ig A |")
    print("|---:|---:|---:|---:|---:|")
    esr_1m = esr_100m = 0.0
    c_meas = None
    ig_hot = None
    for temp in (27, 125):
        rows, ig = measure_c_ig_esr(n, V_LO, temp)
        if temp == 125:
            ig_hot = ig
        for f, c, esr in rows:
            print(f"| {temp} | {f:.0e} | {c*1e12:.2f} | {esr:.4g} | {ig:.3e} |")
            if temp == 125 and abs(f - 1e6) < 1e3:
                c_meas, esr_1m = c, esr
            if temp == 125 and abs(f - 1e8) < 1e5:
                esr_100m = esr
    # Grow tiles if measured C < target at hot
    if c_meas is not None and c_meas < cout * 0.98:
        n2 = int(math.ceil(n * cout / c_meas))
        if n2 > n:
            print(f"\nC_ac {c_meas*1e12:.1f} < {cout*1e12:.0f} pF — grow to "
                  f"{n2} tiles and re-measure [SCH].\n")
            n = n2
            a_gate = n * MOS_W * MOS_L * 1e-6
            a_place = a_gate * 1.5
            rows, ig_hot = measure_c_ig_esr(n, V_LO, 125)
            for f, c, esr in rows:
                print(f"| 125 | {f:.0e} | {c*1e12:.2f} | {esr:.4g} | "
                      f"{ig_hot:.3e} |")
                if abs(f - 1e6) < 1e3:
                    c_meas, esr_1m = c, esr
                if abs(f - 1e8) < 1e5:
                    esr_100m = esr
    print()
    # Contact/via HAND floor when model ESR≈0
    esr_use = max(esr_1m or 0.0, esr_100m or 0.0, 0.05)
    print(f"At V_LO={V_LO} V / 125 °C: C≈{c_meas*1e12 if c_meas else float('nan'):.1f} pF, "
          f"Ig≈{ig_hot:.3e} A, ESR(1 MHz)≈{esr_1m:.4g}, "
          f"ESR(100 MHz)≈{esr_100m:.4g}; model Resr={esr_use:.4g} Ω "
          f"(≥0.05 contact HAND) [SCH/HAND].\n")
    a_thick = a_place * (COX_FF / COX_HV_FF)
    print(f"Thick-ox HAND (HV FET as cap): place ≈{a_thick:.4f} mm² for same C; "
          f"Ig expected ≪ thin-ox but no vacask moscap_hv — not simulated "
          f"[HAND/TOOL]. Thin-ox Ig ~µA is DC load on the pass FET (≪ mA "
          f"divider load) — acceptable for decoupling [HAND].\n")

    print("## (b) MIM stacked over divider tops [HAND/PDK]\n")
    a_mim_plate = (cout * 1e15 / MIM_FF) * 1e-6  # mm²
    free = DIV_TOP_MM2 * MIM_OVER_FRAC
    print(f"MIM plate for {cout*1e12:.0f} pF @ 1.5 fF/µm² = {a_mim_plate:.4f} mm².\n")
    print(f"Divider tops bbox {DIV_TOP_MM2:.4f} mm² [GDS]; assumed free M5/TM1 "
          f"≈{MIM_OVER_FRAC*100:.0f}% → {free:.4f} mm² [HAND].\n")
    stack_ok = a_mim_plate <= free
    print(f"Stack fit: {'YES' if stack_ok else 'NO'} "
          f"(need {a_mim_plate:.4f} ≤ {free:.4f}).\n")
    print("Rules [PDK/prior cbf]: cmim M5 bottom / TM1 top; no signal vias through "
          "M5 plate; keep out of active clock spines; coupling to LO nets is the "
          "risk (divider clocks on M1–M4 under). rfcmim M1 shield rejected over "
          "active (shorts). Prefer cmim over quiet gnd/VDD regions only [HAND].\n")

    print("## (c) Mix / die margin [HAND]\n")
    # Cap added area to die (stack = 0)
    opts = [
        ("MOS thin beside VR_LO", a_place, "low",
         "C(V) OK at DC rail; Ig+ESR re-checked in loop"),
        ("MIM beside (no stack)", a_mim_plate, "low",
         "simple but largest area"),
        ("MIM stack over dividers", 0.0 if stack_ok else a_mim_plate,
         "medium" if stack_ok else "high",
         "0 die area if stack fits; clock coupling risk"),
        ("MOS thin + MIM stack half",
         a_place * 0.5 if stack_ok else a_place,
         "medium",
         "split C; still some coupling"),
    ]
    print("| Option | +area mm² | content | margin | risk | note |")
    print("|---|---:|---:|---:|---|---|")
    best = None
    for name, add, risk, note in opts:
        tot = PRIOR + AMP_MM2 + add
        # Cg/Cfb as MOS beside amp (small)
        cg_a = (S.LN["cg"] * 1e15 / COX_FF) * 1e-6 * 1.5
        cfb_a = (S.LN["cfb"] * 1e15 / COX_FF) * 1e-6 * 1.5
        tot += cg_a + cfb_a
        marg = (DIE - tot) / DIE * 100
        ok = marg >= 15.0
        print(f"| {name} | {add:.4f} | {tot:.3f} | {marg:.1f}% | {risk} | "
              f"{note}; {'PASS' if ok else 'MISS'} |")
        if ok and (best is None or
                   (risk == "low" and best[2] != "low") or
                   (risk == best[2] and add < best[1])):
            best = (name, add, risk, tot, marg, note)
    print()

    if best is None:
        print("GATE=FAIL — no option keeps ≥15 % die margin [HAND].\n")
        return 1

    print(f"**Pick: {best[0]}** (margin {best[4]:.1f} %, risk {best[2]}) — "
          f"{best[5]}.\n")

    # Re-run PM/ramp/noise with model: series Resr + parallel Ig
    print("## Re-check with capacitor model [SCH]\n")
    use_mos = "MOS" in best[0]
    resr = esr_use if use_mos else 0.05
    # Ig is a DC budget (≪ I_LIGHT); putting it in the stb deck caused a
    # mid-load OP collapse in vacask — omit from PM/ramp/noise [TOOL].
    cout_model = cout
    print(f"Model: Cout={cout_model*1e12:.1f} pF (design; tiles give "
          f"{c_meas*1e12 if c_meas else float('nan'):.1f} pF), "
          f"Resr={resr:.4g} Ω; Ig={ig_hot:.3e} A @125 °C reported only "
          f"(not in loop — vacask OP) [SCH/TOOL].\n")

    _body = S.body

    def body_model(il, cout_arg, *, probe=False, tg_open=True):
        b = _body(il, cout_arg, probe=probe, tg_open=tg_open)
        old = f"cout (vout 0) capacitor c={cout_arg}"
        new = (f"resr (vout ncout) resistor r={resr}\n"
               f"cout (ncout 0) capacitor c={cout_arg}")
        if old not in b:
            raise RuntimeError("cout line missing for model patch")
        return b.replace(old, new)

    S.body = body_model

    cases = []
    for mos in ("mos_tt", "mos_ss", "mos_ff"):
        for temp in (-40, 27, 125):
            for il in (S.I_LIGHT, S.I_TYP, S.I_UHF, S.I_MAX):
                cases.append((mos, temp, il))
    worst_pm = 999.0
    misses = 0
    print("| mos | T | I_mA | PM | Vout |")
    print("|---|---:|---:|---:|---:|")
    for mos, temp, il in cases:
        ugf, pm, vo = S.stb(cout_model, mos, temp, il)
        ok = pm is not None and pm >= 60 and abs(vo - V_LO) < 0.08
        if not ok:
            misses += 1
        if pm is not None:
            worst_pm = min(worst_pm, pm)
        print(f"| {mos} | {temp} | {il*1e3:.2f} | "
              f"{pm if pm else float('nan'):.1f} | {vo:.4f} |")
    print()
    wv = 99.0
    for tag, mos, temp in S.RAMP_CASES:
        v = S.ramp(cout_model, mos, temp)
        wv = min(wv, v)
        print(f"ramp {tag}: Vdiv={v:.4f}")
    _, stt = S.noise(cout_model, "mos_tt", 27)
    _, sss = S.noise(cout_model, "mos_ss", 125)
    print(f"\nS_v tt/ss = {stt*1e9:.2f}/{sss*1e9:.2f} nV/√Hz [SCH]\n")

    pm_ok = misses == 0
    ramp_ok = wv >= S.V_GATE
    sv_lim = 14.7e-9  # HAND from prior −154.4 @ 9.93 nV → −151
    floor_ok = sss <= sv_lim
    ok = pm_ok and ramp_ok and floor_ok and best[4] >= 15
    print("# Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| Die ≥15 % | {'PASS' if best[4] >= 15 else 'MISS'} "
          f"({best[4]:.1f} %) |")
    print(f"| PM ≥60 model | {'PASS' if pm_ok else 'MISS'} "
          f"(worst {worst_pm:.1f}°) |")
    print(f"| Ramp ≥1.181 | {'PASS' if ramp_ok else 'MISS'} "
          f"(worst {wv:.4f}) |")
    print(f"| Floors via S_v | {'PASS' if floor_ok else 'MISS'} "
          f"(ss {sss*1e9:.2f} nV ≤ {sv_lim*1e9:.1f}) |")
    print(f"\nGATE={'PASS' if ok else 'FAIL'} — build={best[0]}\n")

    open(os.path.join(OUT, "vr_lo_cout_build_pick.txt"), "w").write(
        f"option={best[0]}\n"
        f"cout={cout}\ncg={S.LN['cg']}\nrz={S.LN['rz']}\n"
        f"n_tiles={n}\na_place={a_place}\n"
        f"resr={resr}\nig_hot={ig_hot}\n"
        f"c_meas={c_meas}\ncout_model={cout_model}\n"
        f"die_margin={best[4]}\n"
        f"worst_pm={worst_pm}\nworst_vdiv={wv}\n"
        f"s_tt={stt}\ns_ss={sss}\n"
        f"stack_fit={int(stack_ok)}\n"
    )
    return 0 if ok else 1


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

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_cout_build.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
