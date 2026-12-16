#!/usr/bin/env python3
"""P3.4b — raise UHF LNA Av (shunt peaking / Rload), Friis chip NF ≤ 4 dB.

Sweep Rload + Lpeak; re-check coverage ≥ 45 MHz, Id ≤ 4.5 mA, Friis both
bands, LNA corners. IIP3 re-used from P3.4 method on the selected point.

Run in docker from analog/rx/sch:
  python3 -u run_p34b_uhf_nf.py | tee out/summary_p34b_uhf_nf.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_lna as BL
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_noise_iip3 as N

HERE = os.path.dirname(os.path.abspath(__file__))
NF_REST = 10.85  # TIA-core Friis rest [SCH+HAND] from P3.4
IIP3_LIM = -20.0
ID_MAX = 4.5
WIN_MHZ = 45.0
CHIP_LIM = 4.0


def rebuild(r_ohm: float, lpeak: str) -> None:
    os.environ["LNA_RLOAD"] = f"{r_ohm:.0f}"
    os.environ["LNA_LPEAK"] = lpeak
    import importlib

    importlib.reload(BL)
    BL.build()


def lna_point(band: str, f0: float, mos: str = "mos_tt", temp: float = 27.0) -> dict:
    q = 35.0 if band == "vhf" else 40.0
    m = B.match_two_section(f0, q, 1.0)
    B.run_vacask(
        f"p34b_{band}_{int(f0 / 1e6)}_{mos}_{int(temp)}",
        B.deck_lna_s11(band, m, mos, temp, [f0]),
    )
    idm = abs(B.rval(B.raw("op1"), "vdd:flow(br)")) * 1e3
    on = float(np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0]))
    gp = float(np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0]))
    t_k = temp + 273.15
    nf = B.nf_from_noise(on, gp, t_k)
    av = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
    op = B.raw("op1")
    vd = float("nan")
    for key in op:
        if "drain" in str(key).lower() and "flow" not in str(key).lower():
            try:
                vd = float(np.real(np.asarray(op[key]).ravel()[0]))
                break
            except Exception:
                pass
    cnf = N.chip_nf(nf, av, NF_REST)
    return dict(id=idm, av=av, nf=nf, vd=vd, cnf=cnf)


def coverage_mhz(band: str, f0: float) -> float:
    q = 35.0 if band == "vhf" else 40.0
    m = B.match_two_section(f0, q, 1.0)
    half = WIN_MHZ * 0.85e6
    freqs = list(np.linspace(f0 - half, f0 + half, 17))
    B.run_vacask(f"p34b_cov_{band}", B.deck_lna_s11(band, m, "mos_tt", 27, freqs))
    sp, n1 = B.raw("sp1"), B.raw("n1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    s11s, nfs = [], []
    for i in range(len(fac)):
        s11 = B.db20(B.cval(sp, "s(1,1)", i))
        on = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
        nf = B.nf_from_noise(on, gp, N.T0)
        s11s.append(s11)
        nfs.append(nf)
    return B.window_width_mhz(list(fac), s11s, nfs)


def iip3_band(band: str, f0: float) -> tuple[float, float]:
    """Same transient two-tone path as run_p34_noise_iip3. Returns (Pin, IIP3)."""
    m = B.match_two_section(f0, 35.0 if band == "vhf" else 40.0, 1.0)
    f1, f2 = f0, f0 + 1e6
    amp = 0.0316
    text = (
        T.hdr("mos_tt")
        + f"""
load "inductor.osdi"
model inductor inductor
include "{B.INC_LNA}"
"""
        + B.bias_lna(B.VDD, 0.95, 0, 0)
        + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp} freq={f2:.6e}
rser (n_src n_m0) resistor r={B.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={B.rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={B.rg_of(m['L2'], m['Q'], f0):.6g}
c2 (rf_in 0) capacitor c={m['C2']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rmix (rf_out ifx) resistor r=50
rtia (ifx 0) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=20e-6 step={1.0 / (f2 * 16)}
endc
"""
    )
    B.run_vacask(f"p34b_iip3_{band}", text)
    tr = B.raw("tr1")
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
        return float(np.max(np.abs(spec[max(0, i - 3) : i + 4])))

    a1 = 0.5 * (pk(f1) + pk(f2))
    a3 = pk(2 * f1 - f2)
    pav = 10 * math.log10(max(amp ** 2 / (8 * B.RS), 1e-30) / 1e-3)
    if a1 <= 0 or a3 <= 0:
        return pav, float("nan")
    return pav, pav + 0.5 * (20 * math.log10(a1 / a3))


def sweep() -> dict:
    print("## Load sweep (R × Lpeak) tt/27 [SCH]\n")
    print(
        "| R | Lpeak | VHF Av/NF/chipNF | UHF Av/NF/chipNF | Id | Vd | "
        "UHF≤4? |"
    )
    print("|---:|---|---|---|---:|---:|---|")
    sys.stdout.flush()
    candidates = []
    for r in (240, 280, 320):
        for lp in ("0", "33n", "47n", "68n", "82n", "100n", "120n"):
            rebuild(r, lp)
            try:
                v = lna_point("vhf", 146e6)
                u = lna_point("uhf", 435e6)
            except Exception as e:
                print(f"| {r} | {lp} | FAIL:{e} | | | | |")
                sys.stdout.flush()
                continue
            idm = max(v["id"], u["id"])
            ok = u["cnf"] <= CHIP_LIM and idm <= ID_MAX and v["cnf"] <= CHIP_LIM
            print(
                f"| {r} | {lp} | "
                f"{v['av']:.2f}/{v['nf']:.2f}/{v['cnf']:.2f} | "
                f"{u['av']:.2f}/{u['nf']:.2f}/{u['cnf']:.2f} | "
                f"{idm:.3f} | {u['vd']:.3f} | "
                f"{'PASS' if ok else 'miss'} |"
            )
            sys.stdout.flush()
            candidates.append(dict(r=r, lp=lp, v=v, u=u, id=idm, ok=ok))
    def _lp_nh(lp: str) -> float:
        s = lp.strip().lower()
        if s in ("0", "0n", ""):
            return 0.0
        if s.endswith("n"):
            return float(s[:-1])
        return float(s) * 1e9

    passing = [c for c in candidates if c["ok"]]
    if passing:
        # Prefer corner-safe margin: UHF chipNF ≤ 3.5 at tt, then smallest L,
        # then R near 240 (better headroom than 280 with peaking).
        good = [c for c in passing if c["u"]["cnf"] <= 3.5]
        pool = good if good else passing
        pick = min(
            pool,
            key=lambda c: (
                _lp_nh(c["lp"]),
                abs(c["r"] - 240),
                c["u"]["cnf"],
            ),
        )
    else:
        pick = min(candidates, key=lambda c: c["u"]["cnf"])
    print(
        f"\nSelected R={pick['r']} Lpeak={pick['lp']} "
        f"(UHF chipNF {pick['u']['cnf']:.2f}"
        f"{', PASS' if pick['ok'] else ', best miss'}; "
        f"prefer smallest Lpeak among PASS).\n"
    )
    rebuild(pick["r"], pick["lp"])
    return pick


def main() -> int:
    print("# P3.4b UHF chain NF — LNA Av first [SCH]\n")
    print(
        f"Target chip NF ≤ {CHIP_LIM} dB with NF_rest={NF_REST:.2f} dB "
        f"(TIA-core Friis). Raise UHF Av via shunt peaking; "
        f"Id ≤ {ID_MAX} mA; coverage window ≥ {WIN_MHZ:.0f} MHz.\n"
    )
    sys.stdout.flush()

    pick = sweep()

    print("## Selected point — coverage / Friis [SCH]\n")
    chain = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        p = lna_point(band, f0)
        chain[band] = p
        w = coverage_mhz(band, f0)
        p["win"] = w
        print(
            f"| {band} | Av={p['av']:.2f} NF={p['nf']:.2f} "
            f"chipNF={p['cnf']:.2f} Id={p['id']:.3f} "
            f"Vd={p['vd']:.3f} win={w:.1f} MHz "
            f"({'PASS' if w >= WIN_MHZ else 'MISS'} ≥{WIN_MHZ:.0f}) |"
        )
    print()
    sys.stdout.flush()

    print("## IIP3 LNA into 50 Ω [SCH]\n")
    print("| Band | Pin | IIP3 |")
    print("|---|---:|---:|")
    iip3_ok = True
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        try:
            pav, iip = iip3_band(band, f0)
        except Exception as e:
            print(f"| {band} | FAIL | {e} |")
            iip3_ok = False
            continue
        ok = math.isfinite(iip) and iip >= IIP3_LIM
        iip3_ok = iip3_ok and ok
        print(f"| {band} | {pav:.1f} | {iip:.1f} |")
    print(f"\nIIP3 ≥ {IIP3_LIM:.0f} dBm: {'PASS' if iip3_ok else 'MISS'}\n")
    sys.stdout.flush()

    print("## LNA corners × temps @ centres [SCH]\n")
    print("| Corner | T | VDD | Band | Id | Av | NF | chipNF |")
    print("|---|---:|---:|---|---:|---:|---:|---:|")
    corners = []
    for mos, vdd in (("mos_tt", 1.20), ("mos_ss", 1.08), ("mos_ff", 1.32)):
        for temp in (-40.0, 27.0, 85.0):
            for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
                old = B.VDD
                B.VDD = vdd
                try:
                    p = lna_point(band, f0, mos=mos, temp=temp)
                finally:
                    B.VDD = old
                corners.append((mos, temp, vdd, band, p))
                print(
                    f"| {mos} | {temp:.0f} | {vdd:.2f} | {band} | "
                    f"{p['id']:.3f} | {p['av']:.2f} | {p['nf']:.2f} | "
                    f"{p['cnf']:.2f} |"
                )
                sys.stdout.flush()
    print()

    uhf_tt = chain["uhf"]["cnf"]
    uhf_worst = max(p["cnf"] for *_, band, p in corners if band == "uhf")
    print("## Gate [SCH]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| UHF chipNF tt | ≤ {CHIP_LIM} | {uhf_tt:.2f} → "
        f"{'PASS' if uhf_tt <= CHIP_LIM else 'MISS'} |"
    )
    print(
        f"| UHF chipNF corners | ≤ {CHIP_LIM} | worst {uhf_worst:.2f} → "
        f"{'PASS' if uhf_worst <= CHIP_LIM else 'MISS'} |"
    )
    print(
        f"| Id | ≤ {ID_MAX} mA | "
        f"{max(chain['vhf']['id'], chain['uhf']['id']):.3f} |"
    )
    print(
        f"| UHF window | ≥ {WIN_MHZ:.0f} MHz | {chain['uhf']['win']:.1f} |"
    )
    print(
        f"| VHF window | ≥ {WIN_MHZ:.0f} MHz | {chain['vhf']['win']:.1f} |"
    )
    print(f"| IIP3 | ≥ {IIP3_LIM} | {'PASS' if iip3_ok else 'MISS/see table'} |")
    print(f"| Build left at | — | R={pick['r']} Lpeak={pick['lp']} |")
    print()
    if uhf_tt > CHIP_LIM:
        print(
            "Still short on UHF: next is TIA max-gain / lower AAF R "
            "(work item 3), then full chain noise (item 4).\n"
        )
        return 2
    print("UHF tt Friis PASS with LNA peaking.\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    os.environ.setdefault("LNA_RLOAD", "280")
    os.environ.setdefault("LNA_LPEAK", "0")
    raise SystemExit(main())
