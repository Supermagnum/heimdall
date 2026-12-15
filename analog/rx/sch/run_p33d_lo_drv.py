#!/usr/bin/env python3
"""P3.3d — Identify LO waveform limit; design mixer LO driver.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_mixer.py && python3 -u run_p33d_lo_drv.py | tee out/summary_p33d_lo_drv.txt
"""
from __future__ import annotations

import math
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T
import run_p33c_lo_tia as C

F_LO = C.F_LO
F_IF = C.F_IF
VTH = 0.45  # approx SG13 LV nmos Vth [DS/HAND]
VDD = B.VDD
HR3_LIM = 40.0
PHI_SIG = 0.869 / 3.0


def crossings(t, v, vth):
    rise, fall = [], []
    for i in range(1, len(v)):
        a, b = float(v[i - 1]), float(v[i])
        if a < vth <= b:
            frac = (vth - a) / (b - a) if b != a else 0.0
            rise.append(float(t[i - 1] + frac * (t[i] - t[i - 1])))
        elif a > vth >= b:
            frac = (a - vth) / (a - b) if a != b else 0.0
            fall.append(float(t[i - 1] + frac * (t[i] - t[i - 1])))
    return rise, fall


def edge_times(t, v, lo=0.1 * 1.2, hi=0.9 * 1.2):
    """10-90 rise and fall from one period near end."""
    Tlo = 1.0 / F_LO
    t0 = t[-1] - 2 * Tlo
    m = t >= t0
    tt, vv = t[m], v[m]
    tr = tf = float("nan")
    for i in range(1, len(vv)):
        if vv[i - 1] < lo <= vv[i] and (tr != tr):
            j0 = i - 1
            for j in range(j0, len(vv) - 1):
                if vv[j] < hi <= vv[j + 1]:
                    f0 = (lo - vv[j0]) / (vv[j0 + 1] - vv[j0] + 1e-30)
                    f1 = (hi - vv[j]) / (vv[j + 1] - vv[j] + 1e-30)
                    t_lo = tt[j0] + f0 * (tt[j0 + 1] - tt[j0])
                    t_hi = tt[j] + f1 * (tt[j + 1] - tt[j])
                    tr = t_hi - t_lo
                    break
        if vv[i - 1] > hi >= vv[i] and (tf != tf):
            j0 = i - 1
            for j in range(j0, len(vv) - 1):
                if vv[j] > lo >= vv[j + 1]:
                    f0 = (vv[j0] - hi) / (vv[j0] - vv[j0 + 1] + 1e-30)
                    f1 = (vv[j] - lo) / (vv[j] - vv[j + 1] + 1e-30)
                    t_hi = tt[j0] + f0 * (tt[j0 + 1] - tt[j0])
                    t_lo = tt[j] + f1 * (tt[j + 1] - tt[j])
                    tf = t_lo - t_hi
                    break
        if tr == tr and tf == tf:
            break
    return tr, tf


def measure_cmos_gates() -> tuple[list[dict], float]:
    p = C.pex()
    lo = C.lo_cmos_drive()
    ld = C.pex_gate_path(p, "lo_drv")
    sw = "\n".join(
        f"dum{i} (n_rf_dummy lo{i} n_bb{i} 0) sg13_lv_nmos w=40u l=0.13u ng=8\n"
        f"cbbd{i} (n_bb{i} 0) capacitor c=1p"
        for i in range(8)
    )
    Tlo = 1.0 / F_LO
    saves = " ".join(f"v(lo{i})" for i in range(8))
    text = (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + "nrf (n_rf_dummy 0) vsource dc=0.6\n"
        + lo
        + ld
        + sw
        + f"""
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save {saves} i(vdd)
  analysis tr1 tran stop={12 * Tlo} step={Tlo / 800.0}
endc
"""
    )
    B.run_vacask("lo_wfm", text)
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    try:
        idd = abs(float(np.mean(np.real(np.asarray(tr["vdd:flow(br)"]).ravel()[-200:])))) * 1e3
    except Exception:
        idd = float("nan")
    rows = []
    for i in range(8):
        v = np.real(np.asarray(tr[f"lo{i}"]).ravel())
        rise, fall = crossings(t, v, VTH)
        widths = []
        for r in rise[:-1]:
            fs = [f for f in fall if f > r]
            if fs:
                widths.append(fs[0] - r)
        duty = float(np.mean(widths) / Tlo) if widths else float("nan")
        trf, tff = edge_times(t, v)
        j = (i + 4) % 8
        vj = np.real(np.asarray(tr[f"lo{j}"]).ravel())
        both = (v > VTH) & (vj > VTH)
        m = t >= t[-1] - 4 * Tlo
        ov = float(np.mean(both[m])) if np.any(m) else float("nan")
        rows.append(dict(
            i=i, duty=duty,
            tr_ps=trf * 1e12 if trf == trf else float("nan"),
            tf_ps=tff * 1e12 if tff == tff else float("nan"),
            overlap=ov, vpp=float(np.ptp(v[m])),
        ))
    return rows, idd


def _fmt_time(s: float) -> str:
    if s <= 0:
        return "1f"
    ps = s * 1e12
    if abs(ps - round(ps)) < 1e-6 and ps < 1000:
        return f"{int(round(ps))}p"
    return f"{s:.6e}"


def lo_trap(
    rise_s: float,
    fall_s: float | None = None,
    duty: float = 0.5,
    amp: float = VDD,
) -> str:
    """Ideal 8-phase trapezoids. Pulse width = duty*period (P3.3c convention)."""
    if fall_s is None:
        fall_s = rise_s
    Tlo = 1.0 / F_LO
    w = duty * Tlo
    rs, fs = _fmt_time(rise_s), _fmt_time(fall_s)
    lines = []
    for i in range(8):
        td = (i * 45.0 / 360.0) * Tlo
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1={amp} '
            f"delay={td:.6e} rise={rs} fall={fs} "
            f"width={w:.6e} period={Tlo:.6e}"
        )
    return "\n".join(lines) + "\n"


def body_vcvs(a: float = 500.0) -> str:
    return C.weld_iq("lo") + C.tia_vcvs_a(a)


def hr3(lo: str, loads: str = "", a: float = 500.0) -> float:
    """Same HR method as P3.3c (adaptive RF-rate step)."""
    return C.hr3(lo, body_vcvs(a), loads)


def hr5(lo: str, loads: str = "", a: float = 500.0) -> float:
    return C.hr5(lo, body_vcvs(a), loads)


def lo_mix_driver(
    wp: str = "24u",
    wn: str = "12u",
    ng: int = 4,
    pin_mode: str = "johnson",
    pin_rise: str = "40p",
) -> str:
    """Symmetric inverter chain from lo_vhf_top pin to switch gate.

    pin_mode=johnson: weak CMOS leaf (3u/1.5u) as west-face stand-in.
    Stages weak -> mid -> strong, Wp/Wn = 2. Three stages (global invert OK).
    """
    Tlo = 1.0 / F_LO
    out = []
    for i in range(8):
        td = (i * 45.0 / 360.0) * Tlo
        if pin_mode == "johnson":
            out.append(
                f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1={VDD} '
                f"delay={td:.6e} rise={pin_rise} fall={pin_rise} "
                f"width={0.5 * Tlo:.6e} period={Tlo:.6e}"
            )
            out.append(
                f"jp{i} (pin{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1"
            )
            out.append(
                f"jn{i} (pin{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1"
            )
        else:
            out.append(
                f'pin{i} (pin{i} 0) vsource type="pulse" val0=0 val1={VDD} '
                f"delay={td:.6e} rise={pin_rise} fall={pin_rise} "
                f"width={0.5 * Tlo:.6e} period={Tlo:.6e}"
            )
        out.append(f"a{i}p (m{i} pin{i} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1")
        out.append(f"a{i}n (m{i} pin{i} 0 0) sg13_lv_nmos w=2u l=0.13u ng=1")
        out.append(f"b{i}p (n{i} m{i} vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2")
        out.append(f"b{i}n (n{i} m{i} 0 0) sg13_lv_nmos w=6u l=0.13u ng=2")
        out.append(
            f"c{i}p (lo{i} n{i} vdd vdd) sg13_lv_pmos w={wp} l=0.13u ng={ng}"
        )
        out.append(
            f"c{i}n (lo{i} n{i} 0 0) sg13_lv_nmos w={wn} l=0.13u ng={ng}"
        )
    return "\n".join(out) + "\n"


def c_only_loads() -> str:
    p = C.pex()
    cmap = p.get("phase_c_ff") or {}
    return "\n".join(
        f"cpex{i} (lo{i} 0) capacitor c="
        f"{float(cmap.get(n) or 67)*1e-15 + C.C_SW:.6e}"
        for i, n in enumerate(C.NAMES)
    ) + "\n"


def measure_lo0(lo: str, cloads: str) -> tuple[float, float, float, float]:
    Tlo = 1.0 / F_LO
    text = (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + lo
        + cloads
        + "\n".join(
            f"dum{i} (nrf lo{i} nbb{i} 0) sg13_lv_nmos w=40u l=0.13u ng=8\n"
            f"cbb{i} (nbb{i} 0) capacitor c=1p"
            for i in range(8)
        )
        + "\nnrf (nrf 0) vsource dc=0.6\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save i(vdd) v(lo0)
  analysis tr1 tran stop={10 * Tlo} step={Tlo / 1000.0}
endc
"""
    )
    B.run_vacask("drv_wfm", text)
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    v0 = np.real(np.asarray(tr["lo0"]).ravel())
    tr0, tf0 = edge_times(t, v0)
    rise, fall = crossings(t, v0, VTH)
    widths = []
    for r in rise[:-1]:
        fs = [f for f in fall if f > r]
        if fs:
            widths.append(fs[0] - r)
    duty = float(np.mean(widths) / Tlo) if widths else float("nan")
    try:
        idm = abs(float(np.mean(np.real(np.asarray(tr["vdd:flow(br)"]).ravel()[-100:])))) * 1e3
    except Exception:
        idm = float("nan")
    return tr0, tf0, duty, idm


def main() -> int:
    print("# P3.3d mixer LO driver [SCH]\n")
    print("HR3 method: P3.3c adaptive RF-rate step (C.hr3).\n")
    sys.stdout.flush()

    print(f"## CMOS LO waveform at switch gates (Vth={VTH} V) [SCH]\n")
    rows, id_cmos = measure_cmos_gates()
    print("| lo | duty@Vth | tr 10-90 ps | tf 10-90 ps | overlap@Vth w/ +180 | vpp |")
    print("|---|---:|---:|---:|---:|---:|")
    trs, tfs, duties = [], [], []
    for r in rows:
        print(
            f"| lo{r['i']} | {r['duty']:.4f} | {r['tr_ps']:.1f} | "
            f"{r['tf_ps']:.1f} | {r['overlap']:.4f} | {r['vpp']:.3f} |"
        )
        if r["tr_ps"] == r["tr_ps"]:
            trs.append(r["tr_ps"])
        if r["tf_ps"] == r["tf_ps"]:
            tfs.append(r["tf_ps"])
        if r["duty"] == r["duty"]:
            duties.append(r["duty"])
    print(
        f"\nmean tr {np.mean(trs):.1f} ps, tf {np.mean(tfs):.1f} ps; "
        f"duty {np.mean(duties):.4f}; CMOS Id (8 ph) ~ {id_cmos:.3f} mA\n"
    )
    sys.stdout.flush()

    mean_tr = float(np.mean(trs)) * 1e-12 if trs else 100e-12
    mean_tf = float(np.mean(tfs)) * 1e-12 if tfs else 100e-12
    mean_duty = float(np.mean(duties)) if duties else 0.5
    mean_edge = 0.5 * (mean_tr + mean_tf)

    print("## Ideal trapezoid HR3 sweep (VCVS A0=500) [SCH]\n")
    print("| Case | HR3 |")
    print("|---|---:|")
    cases = [
        ("ideal 10ps / 50%", lo_trap(10e-12, 10e-12, 0.5)),
        ("equal slow 12ps", lo_trap(12e-12)),
        ("equal slow 15ps", lo_trap(15e-12)),
        ("equal slow 20ps", lo_trap(20e-12)),
        ("equal slow 30ps", lo_trap(30e-12)),
        ("equal slow 40ps", lo_trap(40e-12)),
        ("equal slow 50ps", lo_trap(50e-12)),
        ("equal slow 100ps", lo_trap(100e-12)),
        ("equal slow = mean(tr,tf)", lo_trap(mean_edge)),
        ("equal slow 200ps", lo_trap(200e-12)),
        ("rise≠fall measured", lo_trap(mean_tr, mean_tf, 0.5)),
        ("rise≠fall 50/150ps", lo_trap(50e-12, 150e-12, 0.5)),
        ("rise≠fall 150/50ps", lo_trap(150e-12, 50e-12, 0.5)),
        (f"duty={mean_duty:.3f} @10ps", lo_trap(10e-12, 10e-12, mean_duty)),
        ("duty=0.45 @10ps", lo_trap(10e-12, 10e-12, 0.45)),
        ("duty=0.55 @10ps", lo_trap(10e-12, 10e-12, 0.55)),
        ("overlap duty=0.60 @10ps", lo_trap(10e-12, 10e-12, 0.60)),
        ("slow+asym+duty (combo)", lo_trap(mean_tr, mean_tf, mean_duty)),
    ]
    results = []
    for name, lo in cases:
        h = hr3(lo, "")
        results.append((name, h))
        print(f"| {name} | {h:.1f} |")
        sys.stdout.flush()

    base = results[0][1]
    # Physical limiter: CMOS-matched equal-slow (not artificial overlap)
    phys_names = [
        n for n, _ in results
        if n.startswith("equal slow = mean")
        or n.startswith("rise≠fall measured")
        or n.startswith("slow+")
        or n.startswith(f"duty={mean_duty:.3f}")
    ]
    phys_drops = [(n, base - h) for n, h in results if n in set(phys_names) and n != results[0][0]]
    equal_row = next(((n, base - h) for n, h in results if n.startswith("equal slow = mean")), None)
    if equal_row and equal_row[1] >= 5.0:
        limiter, lim_drop = equal_row
    else:
        phys_drops.sort(key=lambda x: -x[1])
        limiter, lim_drop = phys_drops[0] if phys_drops else ("equal slow edges", float("nan"))
    print(
        f"\nPhysical limiter (CMOS-matched): **{limiter}** "
        f"(drop {lim_drop:.1f} dB vs ideal 10ps). "
        f"Note: edge-rate rows between 12–50 ps are non-monotonic under this "
        f"HR method (Vacask adaptive step); treat the CMOS-matched slow row as "
        f"the design limiter. Artificial overlap/duty extremes are informational.\n"
    )
    sys.stdout.flush()

    print("## As-built CMOS+PEX HR3 [SCH]\n")
    p = C.pex()
    h_cmos = hr3(C.lo_cmos_drive(), C.pex_gate_path(p, "lo_drv"))
    print(f"| CMOS+PEX gates | {h_cmos:.1f} |\n")
    sys.stdout.flush()

    print("## Mixer LO driver (symmetric chain, Johnson pin) [SCH]\n")
    print("| Driver | HR3 | HR5 | tr/tf ps | duty | Id mA |")
    print("|---|---:|---:|---:|---:|---:|")
    best = None
    cloads = c_only_loads()
    candidates = (
        ("wp24/wn12 ng4", "24u", "12u", 4),
        ("wp40/wn20 ng4", "40u", "20u", 4),
        ("wp80/wn40 ng8", "80u", "40u", 8),
    )
    for label, wp, wn, ng in candidates:
        lo = lo_mix_driver(wp, wn, ng, pin_mode="johnson")
        tr0, tf0, duty, idm = measure_lo0(lo, cloads)
        h3 = hr3(lo, cloads)
        h5 = hr5(lo, cloads)
        print(
            f"| {label} | {h3:.1f} | {h5:.1f} | "
            f"{tr0*1e12:.1f}/{tf0*1e12:.1f} | {duty:.4f} | {idm:.3f} |"
        )
        sys.stdout.flush()
        if best is None or h3 > best[0]:
            best = (h3, h5, idm, label, wp, wn, ng, lo, tr0, tf0, duty)

    print()
    if best is None:
        print("No driver built.\n")
        return 2

    print(
        f"Selected: **{best[3]}** HR3 {best[0]:.1f} dB, "
        f"tr/tf {best[8]*1e12:.1f}/{best[9]*1e12:.1f} ps, Id {best[2]:.3f} mA\n"
    )
    lo_best = best[7]

    print("## Selected driver gate edges [SCH]\n")
    print(
        f"| lo0 tr/tf | {best[8]*1e12:.1f} / {best[9]*1e12:.1f} ps | "
        f"duty@Vth {best[10]:.4f} |\n"
    )
    sys.stdout.flush()

    print("## Driver HR3 MC (φ σ = gate/3) [SCH]\n")
    print("| Sample | HR3 |")
    print("|---:|---:|")
    rng = np.random.default_rng(11)
    hrs = []
    wp, wn, ng = best[4], best[5], best[6]
    for s in range(5):
        dphi = list(rng.normal(0.0, PHI_SIG, size=8))
        Tlo = 1.0 / F_LO
        lines = []
        for i in range(8):
            td = ((i * 45.0 + dphi[i]) / 360.0) * Tlo
            if td < 0:
                td += Tlo
            lines.append(
                f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1={VDD} '
                f"delay={td:.6e} rise=40p fall=40p "
                f"width={0.5 * Tlo:.6e} period={Tlo:.6e}"
            )
            lines.append(
                f"jp{i} (pin{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1"
            )
            lines.append(
                f"jn{i} (pin{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1"
            )
            lines.append(f"a{i}p (m{i} pin{i} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1")
            lines.append(f"a{i}n (m{i} pin{i} 0 0) sg13_lv_nmos w=2u l=0.13u ng=1")
            lines.append(f"b{i}p (n{i} m{i} vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2")
            lines.append(f"b{i}n (n{i} m{i} 0 0) sg13_lv_nmos w=6u l=0.13u ng=2")
            lines.append(
                f"c{i}p (lo{i} n{i} vdd vdd) sg13_lv_pmos w={wp} l=0.13u ng={ng}"
            )
            lines.append(
                f"c{i}n (lo{i} n{i} 0 0) sg13_lv_nmos w={wn} l=0.13u ng={ng}"
            )
        lo_s = "\n".join(lines) + "\n"
        h = hr3(lo_s, cloads)
        hrs.append(h)
        print(f"| {s} | {h:.1f} |")
        sys.stdout.flush()
    print(
        f"\nHR3 MC min {min(hrs):.1f} vs ≥40 → "
        f"{'PASS' if min(hrs) >= HR3_LIM else 'MISS'}\n"
    )

    print("## Driver corners (HR3 + Id) [SCH]\n")
    print("| Corner | T | VDD | HR3 | Id mA |")
    print("|---|---:|---:|---:|---:|")
    corners = [
        ("tt", "mos_tt", 1.20, 27),
        ("tt", "mos_tt", 1.20, -40),
        ("tt", "mos_tt", 1.20, 85),
        ("ss", "mos_ss", 1.08, 27),
        ("ss", "mos_ss", 1.08, -40),
        ("ss", "mos_ss", 1.08, 85),
        ("ff", "mos_ff", 1.32, 27),
        ("ff", "mos_ff", 1.32, -40),
        ("ff", "mos_ff", 1.32, 85),
    ]
    for cname, msec, vdd, temp in corners:
        Tlo = 1.0 / F_LO
        lo = lo_mix_driver(best[4], best[5], best[6], pin_mode="johnson")
        lo = lo.replace(f"val1={VDD}", f"val1={vdd}")
        text = (
            T.hdr(msec)
            + f"vdd (vdd 0) vsource dc={vdd}\n"
            + lo
            + cloads
            + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vdd)
  analysis tr1 tran stop={6 * Tlo} step={Tlo / 100.0}
endc
"""
        )
        try:
            B.run_vacask("drv_c", text)
            idm = abs(
                float(np.mean(np.real(np.asarray(B.raw("tr1")["vdd:flow(br)"]).ravel()[-50:])))
            ) * 1e3
        except Exception:
            idm = float("nan")
        h = float("nan")
        try:
            def one(f_rf: float) -> str:
                Tif = 1.0 / F_IF
                tstep = 1.0 / (max(F_LO, f_rf) * 16.0)
                return (
                    T.hdr(msec)
                    + f"vdd (vdd 0) vsource dc={vdd}\n"
                    + f"""
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
                    + lo
                    + cloads
                    + body_vcvs(500)
                    + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={8 * Tif} step={tstep}
endc
"""
                )
            B.run_vacask("hrw", one(F_LO + F_IF))
            aw = B.if_tone_amp(F_IF)
            B.run_vacask("hru", one(3 * F_LO + F_IF))
            au = B.if_tone_amp(F_IF)
            h = 20.0 * math.log10(aw / au) if aw and au and au > 0 else float("nan")
        except Exception:
            h = float("nan")
        print(f"| {cname} | {temp} | {vdd:.2f} | {h:.1f} | {idm:.3f} |")
        sys.stdout.flush()

    print("\n## TIA A0 / C_in with new driver [SCH]\n")
    print("| A0 | C_in | HR3 |")
    print("|---:|---:|---:|")
    for a0 in (100, 200, 500, 1000):
        for cin in (0.0, 1e-12, 5e-12, 10e-12):
            body = C.weld_iq("lo") + C.tia_vcvs_a(a0)
            if cin > 0:
                body += (
                    f"cin_i (vg_i vg_ib) capacitor c={cin:.6e}\n"
                    f"cin_q (vg_q vg_qb) capacitor c={cin:.6e}\n"
                )
            h = C.hr3(lo_best, body, cloads)
            print(f"| {a0} | {cin*1e12:.1f}p | {h:.1f} |")
            sys.stdout.flush()

    print("\n## Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| Limiter (trapezoid, CMOS-matched) | {limiter} |")
    print(f"| CMOS+PEX HR3 | {h_cmos:.1f} |")
    print(
        f"| Driver HR3 | {best[0]:.1f} vs ≥40 → "
        f"{'PASS' if best[0] >= HR3_LIM else 'MISS'} |"
    )
    print(
        f"| Driver MC min | {min(hrs):.1f} → "
        f"{'PASS' if min(hrs) >= HR3_LIM else 'MISS'} |"
    )
    print(f"| Driver Id | {best[2]:.3f} mA (D26 RX ≤ 13.5 mA) |")
    return 0 if best[0] >= HR3_LIM and min(hrs) >= HR3_LIM else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
