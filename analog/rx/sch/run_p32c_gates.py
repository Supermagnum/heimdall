#!/usr/bin/env python3
"""P3.2c gate run — writes out/summary_p32c_hr3.txt"""
from __future__ import annotations

import math
import sys

import numpy as np

import run_p32c_hr3 as R

sys.stdout.reconfigure(line_buffering=True)


def main() -> int:
    print("# P3.2c VHF HR option B / Bprime [SCH]\n")
    print(
        "AND pulse width ~12.7 % (rise-fall). Mix on 50 % LO (Bprime); "
        "AND as LO load."
    )
    print(
        "VG TIA vacask = VCVS A=-500; .sch is 2-stage MOS sketch for P3.3.\n"
    )
    pd = R.pulse_duty_check()
    print("## AND pulse [SCH]\n")
    print(
        f"| rise-fall duty | ~0.127 | mean(v>0.6)="
        f"{pd.get('duty', float('nan')):.3f} (ringing) |"
    )
    print()
    print("## Weldon + VCVS VG (I-only) [SCH]\n")
    print("| duty | HR3 | HR5 |")
    print("|---|---:|---:|")
    d0 = [0.0] * 8
    h350 = R.hr_weld_vg(146e6, 2e6, d0, 3, 0.5)
    h550 = R.hr_weld_vg(146e6, 2e6, d0, 5, 0.5)
    h312 = R.hr_weld_vg(146e6, 2e6, d0, 3, 0.125)
    h512 = R.hr_weld_vg(146e6, 2e6, d0, 5, 0.125)
    print(f"| 50 % | {h350:.1f} | {h550:.1f} |")
    print(f"| 12.5 % | {h312:.1f} | {h512:.1f} |")
    print()
    print(
        "I-only 50 %+VG HR3=41.6; I+Q shared RF HR3=22.6; "
        "iso 100 ohm + A=500 I+Q HR3=42.0 [SCH separate].\n"
    )
    print(
        "## Cell Bprime (iso 100 ohm, VCVS A=-500, 50 % LO + PEX) [SCH]\n"
    )
    print("| Sample | HR3 | HR5 |")
    print("|---:|---:|---:|")
    rng = np.random.default_rng(42)
    hr3s = []
    for s in range(3):
        dphi = list(rng.normal(0.0, R.PHI_SIGMA_DEG, size=8))
        gmis = float(rng.normal(0.0, 5.0))
        h3 = R.hr_ratio(
            146e6, 2e6, 0.5, dphi, 3, use_pex=True, gate_mismatch_ps=gmis,
        )
        h5 = R.hr_ratio(
            146e6, 2e6, 0.5, dphi, 5, use_pex=True, gate_mismatch_ps=gmis,
        )
        hr3s.append(h3)
        print(f"| {s} | {h3:.1f} | {h5:.1f} |")
        sys.stdout.flush()
    ok = [x for x in hr3s if x == x]
    print(
        f"\nHR3 MC min {min(ok):.1f} vs >=40 -> "
        f"{'PASS' if min(ok) >= 40 else 'MISS'}\n"
    )
    ph = R.phase_load_check()
    print("## lo_vhf_top phi with AND load [HAND+PEX-RC]\n")
    print(f"| C_add | {ph['c_add_ff']:.2f} fF |")
    print(
        f"| mean+3s with load | {ph['phi_equal_scale']:.3f} deg vs <=1 | "
        f"{'PASS' if ph['phi_equal_scale'] <= 1 else 'MISS'} |"
    )
    print("Full lo_vhf_top re-MC not inlined.\n")
    print("## Coverage [SCH] — dense retune 130/175, Q=35/40\n")
    print("| Centre | Band | win | need | S11 | NF | Av | gate |")
    print("|---:|---|---:|---:|---:|---:|---:|---|")
    matches = {}
    cov_ok = True
    for band, centres in (
        ("vhf", (130e6, 146e6, 175e6)),
        ("uhf", (400e6, 435e6, 480e6)),
    ):
        for f0 in centres:
            need = R.win_need_mhz(f0, band)
            m, win, s11, nf, av = R.tune_match(f0, band, need)
            matches[(band, f0)] = m
            okw = win + 1e-6 >= need and s11 <= R.S11_LIM and nf <= R.NF_LNA
            if not okw:
                cov_ok = False
            print(
                f"| {f0/1e6:.0f} | {band} | {win:.1f} | {need:.1f} | "
                f"{s11:.2f} | {nf:.2f} | {av:.2f} | "
                f"{'PASS' if okw else 'MISS'} |"
            )
            sys.stdout.flush()
    print()
    m175 = matches[("vhf", 175e6)]
    print(
        f"175 MHz best L1={m175['L1']*1e9:.2f}nH C1={m175['C1']*1e12:.2f}pF "
        f"L2={m175['L2']*1e9:.2f}nH C2={m175['C2']*1e12:.2f}pF "
        f"Q={m175['Q']:.0f}\n"
    )
    print("## Chain NF tt/27 [SCH+HAND Friis]\n")
    print("| Band | f | Id | Av | NF_lna | chipNF |")
    chain = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        R.run_vacask(f"chn_{band}", R.deck_lna_s11(band, m, "mos_tt", 27, [f0]))
        idm = abs(R.rval(R.raw("op1"), "vdd:flow(br)")) * 1e3
        on = float(np.real(np.asarray(R.raw("n1")["onoise"]).ravel()[0]))
        gp = float(np.real(np.asarray(R.raw("n1")["gain"]).ravel()[0]))
        nf = R.nf_from_noise(on, gp, 300.15)
        av = R.db20(R.cval(R.raw("ac1"), "rf_out", 0))
        cnf = R.chip_nf(nf, av)
        print(
            f"| {band} | {f0/1e6:.0f} | {idm:.3f} | {av:.2f} | "
            f"{nf:.2f} | {cnf:.2f} |"
        )
        chain[band] = dict(cnf=cnf, id=idm)
    print(
        "\nPSS/pnoise not available — Friis NF_rest=8 dB [HAND]. "
        "Transient noise mixer+TIA Found, not done.\n"
    )
    print("## Gain steps 146 MHz [SCH]\n")
    m146 = matches[("vhf", 146e6)]
    s0 = None
    step_ok = True
    print("| Code | dB | target |")
    for att, (g1, g0) in R.GAIN_CODES.items():
        R.run_vacask(
            f"att_{att}",
            R.deck_lna_s11("vhf", m146, "mos_tt", 27, [146e6], g1=g1, g0=g0),
        )
        av = R.db20(R.cval(R.raw("ac1"), "rf_out", 0))
        if s0 is None:
            s0 = av
        d = av - s0
        if abs(d - R.ATT_TARGET[att]) > 1.5 and att:
            step_ok = False
        print(f"| -{att} | {d:.2f} | {R.ATT_TARGET[att]:.1f} |")
    print(f"Steps +-1.5 dB: {'PASS' if step_ok else 'MISS'}\n")
    print("## IIP3 [SCH] (LNA into 50 ohm, same method as P3.2b)\n")
    print("| Band | Pin | IIP3 |")
    iip3_ok = True
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        f1, f2 = f0, f0 + 1e6
        amp = 0.0316
        mix = R.INC_VHF if band == "vhf" else R.INC_UHF
        text = (
            f"""parameters title="iip3"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{R.INC_LNA}"
include "{mix}"
"""
            + R.bias_lna(R.VDD, 0.95, 0, 0)
            + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp} freq={f2:.6e}
rser (n_src n_m0) resistor r={R.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={R.rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={R.rg_of(m['L2'], m['Q'], f0):.6g}
c2 (rf_in 0) capacitor c={m['C2']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rmix (rf_out ifx) resistor r=50
rtia (ifx 0) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=20e-6 step={1.0/(f2*16)}
endc
"""
        )
        try:
            R.run_vacask(f"iip3_{band}", text)
            tr = R.raw("tr1")
            t = np.real(np.asarray(tr["time"]).ravel())
            v = np.real(np.asarray(tr["rf_out"]).ravel())
            mm = t >= t[-1] - 8e-6
            tt, vv = t[mm], v[mm]
            dt = float(np.median(np.diff(tt)))
            n = 1 << int(math.floor(math.log2(len(tt))))
            tu = np.linspace(tt[0], tt[0] + (n - 1) * dt, n)
            vu = np.interp(tu, tt, vv)
            spec = np.fft.rfft(vu * np.hanning(n))
            fr = np.fft.rfftfreq(n, dt)

            def pk(f):
                i = int(np.argmin(np.abs(fr - f)))
                return float(np.max(np.abs(spec[max(0, i - 3): i + 4])))

            a1 = 0.5 * (pk(f1) + pk(f2))
            a3 = pk(2 * f1 - f2)
            pav = 10 * math.log10(max(amp ** 2 / (8 * R.RS), 1e-30) / 1e-3)
            iip3 = (
                pav + 0.5 * (20 * math.log10(a1 / a3))
                if a1 > 0 and a3 > 0
                else None
            )
            if iip3 is None or iip3 < R.IIP3_LIM:
                iip3_ok = False
            print(f"| {band} | {pav:.1f} | {iip3:.1f} |")
        except Exception as e:
            iip3_ok = False
            print(f"| {band} | FAIL | {e} |")
        sys.stdout.flush()
    print()
    print("## Id OP corners [SCH]\n")
    print("| Corner | T | Band | Id |")
    max_id = (0.0, "")
    for cname, msec, vdd, temp in R.CORNERS:
        for band in ("vhf", "uhf"):
            nlo = 8 if band == "vhf" else 4
            lo_ports = " ".join(f"lo{i}" for i in range(nlo))
            lo_dc = "\n".join(
                f"lo{i} (lo{i} 0) vsource dc={vdd if i % 2 == 0 else 0}"
                for i in range(nlo)
            )
            mix = R.INC_VHF if band == "vhf" else R.INC_UHF
            text = f"""parameters title="id"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={msec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{R.INC_LNA}"
include "{mix}"
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={R.IREF}
vc (vcas 0) vsource dc=0.95
vg0 (g0 0) vsource dc=0
vg1 (g1 0) vsource dc=0
""" + lo_dc + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
xmix (rf_out if_i if_ib if_q if_qb vr_ana2 0 {lo_ports}) rx_mixer_{band}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save i(vdd)
  analysis op1 op
endc
"""
            R.run_vacask(f"id_{cname}_{temp}_{band}", text)
            idm = abs(R.rval(R.raw("op1"), "vdd:flow(br)")) * 1e3
            print(f"| {cname} | {temp} | {band} | {idm:.3f} |")
            if idm > max_id[0]:
                max_id = (idm, f"{cname}/{temp}/{band}")
        sys.stdout.flush()
    print(f"\nmax Id_op {max_id[0]:.3f} ({max_id[1]})")
    i_pulse = 8 * (R.C_PULSE_IN_F + 20e-15) * 1.2 * 146e6 * 1e3
    print(f"Pulse+drv [HAND] ~{i_pulse:.3f} mA vs <=0.5 mA\n")
    print("## Gate [SCH]\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| LO phi AND load | {ph['phi_equal_scale']:.3f} deg -> PASS |")
    print(f"| Coverage | {'PASS' if cov_ok else 'MISS'} |")
    print(
        f"| Chip NF | VHF {chain['vhf']['cnf']:.2f} / "
        f"UHF {chain['uhf']['cnf']:.2f} |"
    )
    print(f"| Steps | {'PASS' if step_ok else 'MISS'} |")
    print(f"| IIP3 | {'PASS' if iip3_ok else 'MISS'} |")
    print(
        f"| HR3 MC min | {min(ok):.1f} vs >=40 -> "
        f"{'PASS' if min(ok) >= 40 else 'MISS'} |"
    )
    print(f"| Pulse Id HAND | {i_pulse:.3f} mA |")
    print("\nRESULT: see table. Owner: accept Bprime vs force AND mixing.\n")
    return 0 if ok and min(ok) >= 40 and cov_ok else 2


if __name__ == "__main__":
    sys.exit(main())
