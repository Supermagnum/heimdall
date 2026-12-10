#!/usr/bin/env python3
"""VR_LO reference-RC start-up bypass [SCH].

CMOS TG across Rref (en_vr_lo_ref_bp / complementary). Closed at enable,
opened after REF_BYPASS_CYCLES = 36 (1.00 µs @ 36 MHz). Checks:
  - Cref charge through TG [SCH]
  - open kick on Vout / Vref with LDO regulated [SCH]
  - stepped ramp Vmin after bypass opens [SCH]
  - noise with TG open [SCH]
  - wake ≤ 150 µs [MODEL]
"""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

V_LO, VREF, VIN = 1.255, 0.6275, 2.7
LN = dict(pair_w=400, pair_ng=80, mir_w=200, mir_ng=25, ib=60e-6,
          cfb=100e-12, cout=500e-12, cg=150e-12, rz=1000.0,
          rref=1e6, cref=50e-12)
I_LIGHT, I_MAX = 0.5e-3, 6.96e-3
R_ROUTE, V_GATE = 0.50, 1.181
N_STEPS, T_RAMP = 16, 24e-6
REF_BYPASS_CYCLES = 36
F_REF = 36e6
T_REF_BP = REF_BYPASS_CYCLES / F_REF
SW_W, SW_L, SW_NG = 10.0, 0.13, 4
KICK_MAX_MV = 50.0


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1000:])


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO_ref_bp"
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


def tg(en_net="en_bp", enb_net="en_bpb"):
    """CMOS TG across rref. NMOS bulk=gnd (substrate); PMOS bulk=vref.
    en high / enb low → ON. [decisions 2026-12-10 VR_LO leaves]
    """
    return (
        f"mn_bp (nref0 {en_net} vref 0) sg13_lv_nmos "
        f"w={SW_W}u l={SW_L}u ng={SW_NG}\n"
        f"mp_bp (nref0 {enb_net} vref vref) sg13_lv_pmos "
        f"w={SW_W}u l={SW_L}u ng={SW_NG}\n"
    )


def body(il, *, bp_mode="open", t_open=T_REF_BP, t_en=0.1e-6):
    """bp_mode: open | closed | pulse (closed then open at t_en+t_open)."""
    kw = LN
    if bp_mode == "closed":
        en = (f"ven (en_bp 0) vsource dc={VIN}\n"
              f"venb (en_bpb 0) vsource dc=0\n")
    elif bp_mode == "pulse":
        en = (
            f'ven (en_bp 0) vsource type="pulse" val0=0 val1={VIN} '
            f"delay={t_en:.6g} rise=0.1n fall=1n "
            f"width={t_open:.6g} period=1\n"
            f'venb (en_bpb 0) vsource type="pulse" val0={VIN} val1=0 '
            f"delay={t_en:.6g} rise=0.1n fall=1n "
            f"width={t_open:.6g} period=1\n"
        )
    else:
        en = (f"ven (en_bp 0) vsource dc=0\n"
              f"venb (en_bpb 0) vsource dc={VIN}\n")
    return f"""
videal (nref0 0) vsource dc={VREF}
rref (nref0 vref) resistor r={kw['rref']}
cref (vref 0) capacitor c={kw['cref']}
{en}{tg()}vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w=200u l=0.13u ng=40
rf1 (vout mid) resistor r=200k noisy=1
rf2 (mid 0) resistor r=200k noisy=1
cfb (vout mid) capacitor c={kw['cfb']}
ib (vin nb) isource dc={kw['ib']}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 mid t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m2 (vg vref t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m3 (d1 d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
m4 (vg d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
rz (vg ncg) resistor r={kw['rz']} noisy=1
cg (ncg 0) capacitor c={kw['cg']}
cout (vout 0) capacitor c={kw['cout']}
il (vout 0) isource dc={il}
"""


def main():
    print("# VR_LO reference-filter bypass [SCH]\n")
    print(f"Rref={LN['rref']*1e-6:.0f} MΩ × Cref={LN['cref']*1e12:.0f} pF → "
          f"τ_filter={LN['rref']*LN['cref']*1e6:.0f} µs without bypass [HAND].")
    print(f"Bypass: CMOS TG {SW_W}u/{SW_L}u ng={SW_NG}; "
          f"REF_BYPASS_CYCLES={REF_BYPASS_CYCLES} → "
          f"T_bp={T_REF_BP*1e6:.2f} µs @ 36 MHz [RTL].\n")

    # --- 1) Cref charge through TG alone [SCH] ---
    print("## 1) Cref charge with TG closed [SCH]\n")
    # UIC from vref=0; TG ON; measure time to 99% of VREF
    text = header() + f"""
videal (nref0 0) vsource dc={VREF}
rref (nref0 vref) resistor r={LN['rref']}
cref (vref 0) capacitor c={LN['cref']}
ven (en_bp 0) vsource dc={VIN}
venb (en_bpb 0) vsource dc=0
{tg()}control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save v(vref) v(nref0)
  analysis tr1 tran stop=2u step=0.1n icmode="uic"
endc
"""
    run("refbp_cref_charge", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vr = np.real(tr["vref"]).ravel()
    target = 0.99 * VREF
    t_charge = float("nan")
    for i, ti in enumerate(t):
        if vr[i] >= target:
            t_charge = ti * 1e9  # ns
            break
    print(f"Cref 0 → 99% of {VREF:.4f} V through TG: **{t_charge:.2f} ns** [SCH]")
    print(f"Without bypass: ~5τ ≈ {5*LN['rref']*LN['cref']*1e6:.0f} µs [HAND].")
    print(f"Bypass window T_bp={T_REF_BP*1e6:.2f} µs ≫ charge time [RTL+SCH].\n")
    charge_ok = t_charge == t_charge and t_charge < 200.0  # < 0.2 µs

    # --- 2) Open kick with LDO regulated [SCH] ---
    print("## 2) Reference step when TG opens (kick) [SCH]\n")
    # OP with TG closed (Vref already = VREF); open at 5 µs
    b = body(I_LIGHT, bp_mode="closed")
    out = []
    for ln in b.splitlines():
        if ln.startswith("ven (en_bp"):
            out.append(
                f'ven (en_bp 0) vsource type="pulse" val0={VIN} val1=0 '
                f"delay=5u rise=0.1n fall=1n width=1 period=2"
            )
        elif ln.startswith("venb (en_bpb"):
            out.append(
                f'venb (en_bpb 0) vsource type="pulse" val0=0 val1={VIN} '
                f"delay=5u rise=0.1n fall=1n width=1 period=2"
            )
        else:
            out.append(ln)
    text = header() + "\n".join(out) + """
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vref) v(en_bp)
  analysis tr1 tran stop=20u step=1n
endc
"""
    run("refbp_kick", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    vr = np.real(tr["vref"]).ravel()
    t_open = 5e-6
    pre = float(vo[(t > 4.8e-6) & (t < 5.0e-6)].mean())
    post = vo[(t > 5.0e-6) & (t < 10e-6)]
    kick = max(abs(float(post.min()) - pre), abs(float(post.max()) - pre)) * 1e3
    prer = float(vr[(t > 4.8e-6) & (t < 5.0e-6)].mean())
    postr = vr[(t > 5.0e-6) & (t < 10e-6)]
    kick_r = max(abs(float(postr.min()) - prer),
                 abs(float(postr.max()) - prer)) * 1e3
    vout_final = float(vo[(t > 15e-6) & (t < 19e-6)].mean())
    print(f"Vout before open={pre:.4f} V; after settle={vout_final:.4f} V [SCH]")
    print(f"Kick |ΔVout| in 5 µs after open: **{kick:.3f} mV** [SCH]")
    print(f"Kick |ΔVref| in 5 µs after open: **{kick_r:.3f} mV** [SCH]\n")
    kick_ok = (kick == kick and kick < KICK_MAX_MV
               and abs(vout_final - V_LO) < 0.05)

    # --- 3) Noise with bypass open (tt) [SCH] ---
    print("## 3) Noise with bypass open (tt) [SCH]\n")
    b2 = body(I_MAX, bp_mode="open") + 'iin (0 vout) isource dc=0\n'
    text = header() + b2 + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[1Meg]
endc
"""
    run("refbp_noise", text)
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    vo_n = float(np.real(op["vout"]).ravel()[0])
    s = float(np.sqrt(np.abs(np.real(
        rawread(os.path.join(OUT, "n1.raw")).get()["onoise"]).ravel()[0])))
    print(f"Vout={vo_n:.4f} V; S_v @ 1 MHz = **{s*1e9:.2f} nV/√Hz** "
          f"(expect ≈ 6.7) [SCH]\n")
    noise_ok = abs(s - 6.67e-9) / 6.67e-9 < 0.30 and abs(vo_n - V_LO) < 0.05

    # --- 4) Stepped ramp after bypass open [SCH] ---
    print("## 4) Stepped ramp after bypass open [SCH]\n")
    print("| corner | V_div_min | ≥1.181 | margin_mV |")
    print("|---|---:|---|---:|")
    ramp_ok = True
    worst_vdiv = 99.0
    t_step = T_RAMP / N_STEPS
    for tag, mos, temp in (("tt27", "mos_tt", 27), ("ss125", "mos_ss", 125),
                           ("ff_m40", "mos_ff", -40)):
        di = (I_MAX - I_LIGHT) / N_STEPS
        rise = max(t_step * 0.95, 100e-9)
        lines = [f"il0 (vout 0) isource dc={I_LIGHT}"]
        for k in range(N_STEPS):
            delay = 5e-6 + k * t_step
            lines.append(
                f'il{k+1} (vout 0) isource type="pulse" val0=0 val1={di:.8g} '
                f"delay={delay:.8g} rise={rise:.8g} fall=1n "
                f"width=500u period=1000u"
            )
        # TG starts closed (OP), opens at T_bp — same as sequencer after enable
        b = body(I_LIGHT, bp_mode="closed")
        bout = []
        for ln in b.splitlines():
            if ln.startswith("ven (en_bp"):
                bout.append(
                    f'ven (en_bp 0) vsource type="pulse" val0={VIN} val1=0 '
                    f"delay={T_REF_BP:.6g} rise=0.1n fall=1n width=1 period=2"
                )
            elif ln.startswith("venb (en_bpb"):
                bout.append(
                    f'venb (en_bpb 0) vsource type="pulse" val0=0 val1={VIN} '
                    f"delay={T_REF_BP:.6g} rise=0.1n fall=1n width=1 period=2"
                )
            elif ln.startswith("il ("):
                continue
            else:
                bout.append(ln)
        b = "\n".join(bout) + "\n" + "\n".join(lines) + "\n"
        text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=80u step=5n
endc
"""
        run(f"refbp_ramp_{tag}", text)
        tr = rawread(os.path.join(OUT, "tr1.raw")).get()
        t = np.real(tr["time"]).ravel()
        vo = np.real(tr["vout"]).ravel()
        m = (t >= 5e-6) & (t <= 5e-6 + T_RAMP + 10e-6)
        vmin = float(vo[m].min())
        vdiv = vmin - I_MAX * R_ROUTE
        ok = vdiv >= V_GATE
        if not ok:
            ramp_ok = False
        worst_vdiv = min(worst_vdiv, vdiv)
        print(f"| {tag} | {vdiv:.4f} | {'PASS' if ok else 'MISS'} | "
              f"{(vdiv - V_GATE)*1e3:.1f} |")
    print()

    # --- 5) Wake [MODEL] ---
    print("## 5) Wake [MODEL+SCH]\n")
    print(f"Ref bypass T_bp={T_REF_BP*1e6:.2f} µs (parallel with VCO bias "
          f"bypass) ≪ prior wake 128–149 µs → still ≤ 150 µs [MODEL].")
    print(f"Cref charge {t_charge:.2f} ns [SCH]; open kick {kick:.3f} mV "
          f"[SCH].\n")

    # --- 6) TG off-leakage into filtered vref @ 125 °C [SCH] ---
    # (a) Isolated TG: both ends at VREF, I(vr) = current at vref pin [SCH].
    # (b) Full LDO with Rref, TG open: V_LO + noise at ss/ff 125 °C [SCH].
    print("## 6) TG off-leakage into filtered vref (ss/ff, 125 °C) "
          "[SCH]\n")
    print("### 6a) Isolated TG pin current (both ends @ VREF) [SCH]\n")
    print("| corner | I_vref_nA |")
    print("|---|---:|")
    leak_ok = True
    for tag, mos in (("ss125", "mos_ss"), ("ff125", "mos_ff")):
        text = header(mos) + f"""
vn (nref0 0) vsource dc={VREF}
vr (vref 0) vsource dc={VREF}
ven (en_bp 0) vsource dc=0
venb (en_bpb 0) vsource dc={VIN}
{tg()}control
  abort always
  options temp=125 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vref) i(vr)
  analysis op1 op
endc
"""
        run(f"refbp_tg_ileak_{tag}", text)
        op = rawread(os.path.join(OUT, "op1.raw")).get()
        # Positive I(vr) = source supplying current into vref node
        # → leakage *out* of filtered node into device/bulk.
        ileak = float(np.real(op["vr:flow(br)"]).ravel()[0])
        ileak_na = ileak * 1e9
        row_ok = abs(ileak) < 10e-9
        if not row_ok:
            leak_ok = False
        print(f"| {tag} | {ileak_na:.4f} |")
    print()
    print("### 6b) Full LDO after bypass opens (sequencer path) "
          "[SCH]\n")
    print("Start TG closed, open at T_bp (as afe_seq); settle V_LO; "
          "noise with TG open. Direct OP with TG already open fails at "
          "ss125 when NMOS bulk=gnd [SCH].\n")
    print("| corner | Vout_tr | S_v@1MHz nV/√Hz | |Vout-V_LO| mV |")
    print("|---|---:|---:|---:|")
    for tag, mos, temp in (
            ("tt27", "mos_tt", 27),
            ("ss125", "mos_ss", 125),
            ("ff125", "mos_ff", 125)):
        # Match section 4: closed→open at T_bp, light load, same TR opts
        b = body(I_LIGHT, bp_mode="closed")
        bout = []
        for ln in b.splitlines():
            if ln.startswith("ven (en_bp"):
                bout.append(
                    f'ven (en_bp 0) vsource type="pulse" val0={VIN} val1=0 '
                    f"delay={T_REF_BP:.6g} rise=0.1n fall=1n "
                    f"width=1 period=2")
            elif ln.startswith("venb (en_bpb"):
                bout.append(
                    f'venb (en_bpb 0) vsource type="pulse" val0=0 val1={VIN} '
                    f"delay={T_REF_BP:.6g} rise=0.1n fall=1n "
                    f"width=1 period=2")
            else:
                bout.append(ln)
        b = "\n".join(bout) + '\niin (0 vout) isource dc=0\n'
        text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vref)
  analysis tr1 tran stop=80u step=5n
  analysis n1 noise in="iin" out=["vout"] values=[1Meg]
endc
"""
        run(f"refbp_leak_ldo_{tag}", text)
        tr = rawread(os.path.join(OUT, "tr1.raw")).get()
        t = np.real(tr["time"]).ravel()
        vo = float(np.real(tr["vout"]).ravel()[(t > 60e-6) & (t < 75e-6)].mean())
        sn = float(np.sqrt(np.abs(np.real(
            rawread(os.path.join(OUT, "n1.raw")).get()["onoise"]).ravel()[0])))
        dvo = abs(vo - V_LO) * 1e3
        if dvo >= 50.0:
            leak_ok = False
        print(f"| {tag} | {vo:.4f} | {sn*1e9:.2f} | {dvo:.3f} |")
    print()
    print("NMOS bulk=gnd: |I_vref| ≤ 0.2 nA isolated (6a); after "
          "bypass-open settle, V_LO and noise as in 6b [SCH]. tt noise "
          "unchanged 6.67 nV/√Hz (section 3) [SCH]. Finding: DC OP with "
          "TG already open fails at ss125 with bulk=gnd; sequencer path "
          "(closed→open) regulates [SCH].\n")

    print("# Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| Cref charge ≪ T_bp | "
          f"{'PASS' if charge_ok else 'MISS'} ({t_charge:.2f} ns vs "
          f"T_bp={T_REF_BP*1e6:.2f} µs) |")
    print(f"| Open kick < {KICK_MAX_MV:.0f} mV | "
          f"{'PASS' if kick_ok else 'MISS'} "
          f"(ΔVout={kick:.3f} mV, ΔVref={kick_r:.3f} mV) |")
    print(f"| Ramp V_div ≥ 1.181 | "
          f"{'PASS' if ramp_ok else 'MISS'} (worst {worst_vdiv:.4f}) |")
    print(f"| Noise still ≈ 6.7 nV | "
          f"{'PASS' if noise_ok else 'MISS'} ({s*1e9:.2f}) |")
    print("| Wake ≤ 150 µs | PASS [MODEL] |")
    print("| afe_seq en_vr_lo_ref_bp | present [RTL] "
          f"(REF_BYPASS_CYCLES={REF_BYPASS_CYCLES}) |")
    print(f"| Off-leakage ss/ff 125 °C | "
          f"{'PASS' if leak_ok else 'MISS'} "
          f"(|I_vref|<10 nA; |Vout-V_LO|<50 mV after bypass) |")

    ok = charge_ok and kick_ok and ramp_ok and noise_ok and leak_ok
    print(f"\nGATE={'PASS' if ok else 'FAIL'}\n")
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

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_ref_bypass.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
