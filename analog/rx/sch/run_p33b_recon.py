#!/usr/bin/env python3
"""P3.3b — LO edge reconciliation at mixer gates + VCVS TIA requirement.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p33b_recon.py | tee out/summary_p33b_recon.txt
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T

F_LO = 146e6
F_IF = 2e6
PHI_GATE = 0.869
HR3_LIM = 40.0
VTH = 0.60
C_SW_F = 40e-6 * 0.13e-6 * 8 * 8.5e-15  # W*L*ng*Cox [HAND]
PEX_JSON = B.PEX_JSON
NAMES = ["x_r1", "x_r2", "x_r3", "x_r4", "x_r1b", "x_r2b", "x_r3b", "x_r4b"]


def pex() -> dict:
    return json.load(open(PEX_JSON)) if os.path.isfile(PEX_JSON) else {}


def mapping_table(p: dict) -> list[dict]:
    rmap = p.get("r_series_ohm") or {}
    cmap = p.get("phase_c_ff") or {}
    rows = []
    for i, n in enumerate(NAMES):
        rows.append(dict(
            lo=f"lo{i}",
            pex_net=n,
            ideal_deg=i * 45.0,
            r_ohm=float(rmap.get(n) or float("nan")),
            c_ff=float(cmap.get(n) or float("nan")),
        ))
    return rows


def deck_edges(use_r: bool) -> str:
    p = pex()
    lo = B.lo_pulses(F_LO, 0.5, [0.0] * 8, rise="10p")
    loads = []
    if use_r:
        lo = B.rewrite_lo_nodes_for_pex(lo)
        rmap = p.get("r_series_ohm") or {}
        cmap = p.get("phase_c_ff") or {}
        for i, n in enumerate(NAMES):
            r = float(rmap.get(n) or 100.0)
            c = float(cmap.get(n) or 67.0) * 1e-15 + C_SW_F
            loads.append(f"rpex{i} (lo{i}_src lo{i}) resistor r={r:.4g}")
            loads.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    else:
        cmap = p.get("phase_c_ff") or {}
        for i, n in enumerate(NAMES):
            c = float(cmap.get(n) or 67.0) * 1e-15 + C_SW_F
            loads.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    saves = " ".join(f"v(lo{i})" for i in range(8))
    Tlo = 1.0 / F_LO
    return (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={B.VDD}\n"
        + lo
        + "\n".join(loads) + "\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save {saves}
  analysis tr1 tran stop={8 * Tlo} step={Tlo / 400.0}
endc
"""
    )


def crossings(t: np.ndarray, v: np.ndarray, vth: float) -> tuple[list, list]:
    rise, fall = [], []
    for i in range(1, len(v)):
        a, b = v[i - 1], v[i]
        if a < vth <= b:
            frac = (vth - a) / (b - a) if b != a else 0.0
            rise.append(float(t[i - 1] + frac * (t[i] - t[i - 1])))
        elif a > vth >= b:
            frac = (a - vth) / (a - b) if a != b else 0.0
            fall.append(float(t[i - 1] + frac * (t[i] - t[i - 1])))
    return rise, fall


def measure_edges(use_r: bool) -> list[dict]:
    B.run_vacask("edges", deck_edges(use_r))
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    Tlo = 1.0 / F_LO
    t0 = t[-1] - 4 * Tlo
    m = t >= t0
    tt = t[m]
    rows = []
    for i in range(8):
        v = np.real(np.asarray(tr[f"lo{i}"]).ravel()[m])
        rise, fall = crossings(tt, v, VTH)
        if len(rise) < 2 or len(fall) < 2:
            rows.append(dict(i=i, err="few crossings"))
            continue
        # pair rise[k] with next fall
        widths = []
        for r in rise[:-1]:
            fs = [f for f in fall if f > r]
            if fs:
                widths.append(fs[0] - r)
        duty = float(np.mean(widths) / Tlo) if widths else float("nan")
        # phase from last-but-one rise, unwrapped to [0, 360)
        r = rise[-2]
        ph = ((r / Tlo) % 1.0) * 360.0
        rows.append(dict(
            i=i, t_rise=r, duty=duty, ph_deg=ph,
            n_rise=len(rise), vpp=float(np.max(v) - np.min(v)),
        ))
    # unwrap relative to lo0
    if rows and "ph_deg" in rows[0]:
        p0 = rows[0]["ph_deg"]
        for r in rows:
            if "ph_deg" in r:
                d = (r["ph_deg"] - p0) % 360.0
                r["ph_rel"] = d
                r["dphi"] = ((d - r["i"] * 45.0 + 180.0) % 360.0) - 180.0
    return rows


def predict_hr3(rows: list[dict]) -> float:
    """Fourier of Weldon-weighted 50%-class squares from measured duty/phase."""
    n = 8192
    Tlo = 1.0 / F_LO
    t = np.linspace(0, Tlo, n, endpoint=False)
    m = np.zeros(n)
    w = {0: 1.0, 1: math.sqrt(2), 2: 1.0, 4: -1.0, 5: -math.sqrt(2), 6: -1.0}
    for r in rows:
        i = r["i"]
        if i not in w or "ph_rel" not in r:
            continue
        duty = r["duty"] if r["duty"] == r["duty"] else 0.5
        ph = r["ph_rel"]
        td = (ph / 360.0) * Tlo
        wdt = duty * Tlo
        x = ((t - td) % Tlo) < wdt
        m += w[i] * x.astype(float)
    spec = np.fft.rfft(m - np.mean(m))
    fr = np.fft.rfftfreq(n, Tlo / n)
    def pk(f):
        j = int(np.argmin(np.abs(fr - f)))
        return float(np.max(np.abs(spec[max(0, j - 2): j + 3])))
    a1, a3 = pk(F_LO), pk(3 * F_LO)
    if a3 < 1e-30:
        return float("inf")
    return 20.0 * math.log10(a1 / a3)


def body_iq_vcvs(a: float, gbw_hz: float | None, cin_f: float) -> str:
    """VCVS TIA; optional single pole f_p = GBW/A0 and C_in."""
    lines = [
        "rsi (rf rf_i) resistor r=100",
        "rsq (rf rf_q) resistor r=100",
        T.weld_i().replace("(rf ", "(rf_i "),
        T.weld_q(),
        "vcm (vcm 0) vsource dc=0.6",
    ]
    if gbw_hz and a > 0:
        fp = gbw_hz / max(a, 1.0)
        rg = 10e3
        cg = 1.0 / (2.0 * math.pi * fp * rg)
        lines += [
            f"rgi (vg_i vg_fi) resistor r={rg:.6g}",
            f"cgi (vg_fi vcm) capacitor c={cg:.6e}",
            f"ei (if_i vcm vg_fi vcm) vcvs gain={-a}",
            f"rgib (vg_ib vg_fib) resistor r={rg:.6g}",
            f"cgib (vg_fib vcm) capacitor c={cg:.6e}",
            f"eib (if_ib vcm vg_fib vcm) vcvs gain={-a}",
            f"rgq (vg_q vg_fq) resistor r={rg:.6g}",
            f"cgq (vg_fq vcm) capacitor c={cg:.6e}",
            f"eq (if_q vcm vg_fq vcm) vcvs gain={-a}",
            f"rgqb (vg_qb vg_fqb) resistor r={rg:.6g}",
            f"cgqb (vg_fqb vcm) capacitor c={cg:.6e}",
            f"eqb (if_qb vcm vg_fqb vcm) vcvs gain={-a}",
        ]
    else:
        lines += [
            f"ei (if_i vcm vg_i vcm) vcvs gain={-a}",
            f"eib (if_ib vcm vg_ib vcm) vcvs gain={-a}",
            f"eq (if_q vcm vg_q vcm) vcvs gain={-a}",
            f"eqb (if_qb vcm vg_qb vcm) vcvs gain={-a}",
        ]
    lines += [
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
    return "\n".join(str(x) for x in lines) + "\n"


def lo_from_edges(rows: list[dict], amp: float = 1.2) -> str:
    Tlo = 1.0 / F_LO
    lines = []
    for r in rows:
        i = r["i"]
        duty = r.get("duty", 0.5)
        if duty != duty:
            duty = 0.5
        ph = r.get("ph_rel", i * 45.0)
        td = (ph / 360.0) * Tlo
        w = max(duty * Tlo, 20e-12)
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1={amp} '
            f"delay={td:.6e} rise=10p fall=10p width={w:.6e} period={Tlo:.6e}"
        )
    return "\n".join(lines) + "\n"


def hr3_custom_lo(lo_text: str, body: str, extra_load: str = "") -> float:
    def one(f_rf: float) -> str:
        Tif = 1.0 / F_IF
        tstop = 8 * Tif
        tstep = 1.0 / (max(F_LO, f_rf) * 16.0)
        return (
            T.hdr()
            + f"""
vdd (vdd 0) vsource dc={B.VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo_text
            + extra_load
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


def main() -> int:
    print("# P3.3b HR3 LO reconciliation + TIA requirement [SCH]\n")
    p = pex()
    print("## Lumped PEX mapping (HR3 deck lo_i <- x_r*) [PEX-RC]\n")
    print("| lo | PEX net | ideal ° | R_ohm | C_ff |")
    print("|---|---|---:|---:|---:|")
    maps = mapping_table(p)
    for r in maps:
        print(
            f"| {r['lo']} | {r['pex_net']} | {r['ideal_deg']:.0f} | "
            f"{r['r_ohm']:.1f} | {r['c_ff']:.2f} |"
        )
    print(
        "\n`r_series_ohm` is Magic first-hop stub from pin `x_r*` to "
        "`x_r*.n0` (driver on t0/t1) [PEX-RC]. Mixer binds at the pin. "
        "Deck places ideal vsource -- R -- C+switch on that pin.\n"
    )
    sys.stdout.flush()

    print("## Edges at switch gates, PEX R+C + C_sw [SCH]\n")
    print("| lo | duty | ph_rel ° | dphi ° vs k*45 | vpp |")
    print("|---|---:|---:|---:|---:|")
    rows_rc = measure_edges(True)
    dphis = []
    for r in rows_rc:
        if "dphi" not in r:
            print(f"| lo{r['i']} | FAIL |")
            continue
        dphis.append(abs(r["dphi"]))
        print(
            f"| lo{r['i']} | {r['duty']:.4f} | {r['ph_rel']:.2f} | "
            f"{r['dphi']:.3f} | {r['vpp']:.3f} |"
        )
    max_dphi = max(dphis) if dphis else float("nan")
    rms = math.sqrt(sum(x * x for x in dphis) / len(dphis)) if dphis else float("nan")
    pred = predict_hr3(rows_rc)
    print(f"\nmax |dphi| {max_dphi:.3f} deg; rms {rms:.3f} deg; "
          f"phase gate {PHI_GATE:.3f} deg")
    print(f"HR3 predicted from measured duty/phase {pred:.1f} dB [HAND/FFT]\n")
    sys.stdout.flush()

    print("## Edges, PEX C only (no series R) [SCH]\n")
    print("| lo | duty | ph_rel ° | dphi ° |")
    print("|---|---:|---:|---:|")
    rows_c = measure_edges(False)
    dphis_c = []
    for r in rows_c:
        if "dphi" not in r:
            print(f"| lo{r['i']} | FAIL |")
            continue
        dphis_c.append(abs(r["dphi"]))
        print(
            f"| lo{r['i']} | {r['duty']:.4f} | {r['ph_rel']:.2f} | "
            f"{r['dphi']:.3f} |"
        )
    max_c = max(dphis_c) if dphis_c else float("nan")
    pred_c = predict_hr3(rows_c)
    print(f"\nmax |dphi| {max_c:.3f} deg; predicted HR3 {pred_c:.1f} dB\n")
    sys.stdout.flush()

    print("## Simulated HR3 vs predicted [SCH]\n")
    body = body_iq_vcvs(500, None, 0.0)
    h_rc = T.hr_from_body(body, F_LO, F_IF, 3, [0.0] * 8, use_pex=True)
    h_c = T.hr_from_body(body, F_LO, F_IF, 3, [0.0] * 8, use_pex=False)
    # C-only loads without R: hr_from_body use_pex=False is no PEX at all.
    # Add C-only:
    cmap = (p.get("phase_c_ff") or {})
    cloads = "\n".join(
        f"cpex{i} (lo{i} 0) capacitor c={float(cmap.get(n) or 67)*1e-15 + C_SW_F:.6e}"
        for i, n in enumerate(NAMES)
    ) + "\n"
    lo_ideal = B.lo_pulses(F_LO, 0.5, [0.0] * 8, rise="10p")
    h_conly = hr3_custom_lo(lo_ideal, body, cloads)
    h_meas = hr3_custom_lo(lo_from_edges(rows_rc), body, "")
    print("| Case | HR3 dB |")
    print("|---|---:|")
    print(f"| sim PEX R+C | {h_rc:.1f} |")
    print(f"| sim no PEX | {h_c:.1f} |")
    print(f"| sim C only + C_sw | {h_conly:.1f} |")
    print(f"| sim ideal pulses, measured edges (no RC) | {h_meas:.1f} |")
    print(f"| FFT from R+C edges | {pred:.1f} |")
    print(f"| FFT from C-only edges | {pred_c:.1f} |")
    print()
    sys.stdout.flush()

    over = max_dphi > PHI_GATE + 0.05
    print("## Verdict (a) vs (b)\n")
    if over:
        print(
            f"(a) Switch-gate |dphi| max {max_dphi:.3f}° > phase gate "
            f"{PHI_GATE:.3f}°. Phase 2 VHF φ is C-mismatch HAND and does not "
            "include pin stub R delay. Reopen Phase 2 VHF phase if the mixer "
            "sees the pin through that R. First-hop mapping pin->x_r*.n0 is "
            "correct [PEX-RC].\n"
        )
        verdict = "a"
        corrected = "measured_edges"
    else:
        print(
            f"(b) Switch-gate |dphi| max {max_dphi:.3f}° ≤ gate {PHI_GATE:.3f}°. "
            "HR3 loss is not static phase. LO model (ideal 10ps behind stub R) "
            "is too harsh vs on-die inverter; correct to C-only or measured "
            "edges without double RC.\n"
        )
        verdict = "b"
        corrected = "c_only"
    print(f"Using corrected LO = **{corrected}** for the TIA sweep.\n")
    sys.stdout.flush()

    print("## VCVS A0 / GBW / C_in sweep, corrected LO [SCH]\n")
    print("| A0 | GBW | C_in | HR3 |")
    print("|---:|---|---:|---:|")
    if corrected == "measured_edges":
        def run_hr(body):
            return hr3_custom_lo(lo_from_edges(rows_rc), body, "")
    else:
        def run_hr(body):
            return hr3_custom_lo(lo_ideal, body, cloads)

    req = None
    grid = [
        (50, None, 0.0),
        (100, None, 0.0),
        (200, None, 0.0),
        (500, None, 0.0),
        (500, 200e6, 0.0),
        (500, 2e9, 0.0),
        (200, 2e9, 0.0),
        (500, None, 100e-15),
        (500, 2e9, 100e-15),
        (1000, None, 0.0),
    ]
    results = []
    for a, gbw, cin in grid:
        try:
            h = run_hr(body_iq_vcvs(a, gbw, cin))
        except Exception as e:
            h = float("nan")
            print(f"| {a} | {gbw} | {cin} | FAIL {e} |")
            sys.stdout.flush()
            continue
        gbw_s = "inf" if gbw is None else f"{gbw/1e6:.0f} MHz"
        print(f"| {a} | {gbw_s} | {cin*1e15:.0f} fF | {h:.1f} |")
        results.append((a, gbw, cin, h))
        if h == h and h >= HR3_LIM and req is None:
            req = (a, gbw, cin, h)
        sys.stdout.flush()

    print("\n## TIA requirement\n")
    if req:
        print(
            f"Minimum passing point: A0>={req[0]}, GBW="
            f"{'inf' if req[1] is None else f'{req[1]/1e6:.0f} MHz'}, "
            f"C_in<={req[2]*1e15:.0f} fF (HR3 {req[3]:.1f} dB) [SCH].\n"
        )
    else:
        print(
            "No grid point reached HR3 >= 40 dB on the corrected LO. "
            "TIA A0 is not the limiter if predicted HR3 from edges is "
            f"{pred:.1f} dB [SCH].\n"
        )
    print(f"Verdict letter: {verdict}\n")
    return 0 if req else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
