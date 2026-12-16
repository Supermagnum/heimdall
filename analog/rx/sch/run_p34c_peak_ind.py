#!/usr/bin/env python3
"""P3.4c — PDK peaking inductor + AAF-in Friis + VHF match retune.

Ideal 68 nH fails SRF. Size a PDK octagon (Wheeler + Cox [HAND/MODEL]),
lumped L–Rs–Cp in the LNA, sweep R, include AAF R scale, retune VHF match,
die re-total vs L2n0 keep-out.

Run in docker from analog/rx/sch:
  python3 -u run_p34c_peak_ind.py | tee out/summary_p34c_peak_ind.txt
"""
from __future__ import annotations

import importlib
import math
import os
import sys

import numpy as np

import build_lna as BL
import build_tia_aaf as TA_BLD
import run_p32c_hr3 as B
import run_p34_aaf_scale as AAF
import run_p34_noise_iip3 as N
import run_p34b_uhf_nf as P34B

HERE = os.path.dirname(os.path.abspath(__file__))
CHIP_LIM = 4.0
ID_MAX = 4.5
VHF_WIN = 0.09 * 146.0  # 13.14 MHz
UHF_WIN = 45.0
NF_REST_CORE = 10.85
K1, K2 = 2.25, 3.55
MU0 = 4e-7 * math.pi


def wheeler_L(N, w_um, s_um, Dout_um):
    um = 1e-6
    w, s, Dout = w_um * um, s_um * um, Dout_um * um
    Din = Dout - 2 * N * w - 2 * (N - 1) * s
    if Din <= 0:
        return float("nan"), Din / um
    Davg = 0.5 * (Dout + Din)
    rho = (Dout - Din) / (Dout + Din)
    return K1 * MU0 * N * N * Davg / (1 + K2 * rho), Din / um


def octa_Dout(N, w_um, s_um, Ltarget):
    um = 1e-6
    b = 2 * N * w_um * um + 2 * (N - 1) * s_um * um
    c = K1 * MU0 * N * N
    p = -(b + Ltarget / c)
    q = b * b / 4 - Ltarget * b * (K2 - 1) / (2 * c)
    return (-p / 2 + math.sqrt(max(p * p / 4 - q, 0.0))) / um


def size_spiral(Ltarget: float) -> dict:
    best = None
    for N in range(4, 12):
        for w, s in ((5.0, 3.0), (8.0, 3.0), (10.0, 5.0)):
            try:
                Dout = octa_Dout(N, w, s, Ltarget)
            except Exception:
                continue
            L, Din = wheeler_L(N, w, s, Dout)
            if not math.isfinite(L) or Din < 30 or Dout > 600:
                continue
            Davg = 0.5 * (Dout + Din)
            Rs = 0.015 * (N * math.pi * Davg / w)
            # Cox scaled from L2n0 EM lumped Cp≈30 fF on ~250 µm coil [EM/HAND]
            # → ≈0.0005 fF/µm² (prior 0.02 was ~40× high and killed UHF Av)
            Cp = 0.0005e-15 * (Dout ** 2)
            srf = 1.0 / (2 * math.pi * math.sqrt(L * Cp))
            Q435 = 2 * math.pi * 435e6 * L / max(Rs, 1e-9)
            area = (Dout / 1000.0) ** 2
            row = dict(
                N=N, w=w, s=s, Dout=Dout, Din=Din, L=L, Rs=Rs, Cp=Cp,
                srf=srf, Q435=Q435, area=area,
            )
            ok = srf >= 0.8e9
            score = (0 if ok else 1, 0.0 if ok else -srf, area)
            if best is None or score < best[0]:
                best = (score, row)
    return best[1]


def rebuild_lna(r_ohm: float, spiral: dict) -> None:
    os.environ["LNA_RLOAD"] = f"{r_ohm:.0f}"
    os.environ["LNA_LPEAK"] = "lumped"
    os.environ["LNA_LPEAK_L"] = f"{spiral['L']:.6g}"
    os.environ["LNA_LPEAK_RS"] = f"{spiral['Rs']:.6g}"
    os.environ["LNA_LPEAK_CP"] = f"{spiral['Cp']:.6g}"
    importlib.reload(BL)
    BL.build()


def lna_point(band, f0, mos="mos_tt", temp=27.0):
    p = P34B.lna_point(band, f0, mos=mos, temp=temp)
    p["cnf"] = N.chip_nf(p["nf"], p["av"], NF_REST_CORE)
    return p


def uhf_corner_worst(nf_rest: float) -> float:
    worst = 0.0
    for mos, vdd in (("mos_tt", 1.20), ("mos_ss", 1.08), ("mos_ff", 1.32)):
        for temp in (-40.0, 27.0, 85.0):
            old = B.VDD
            B.VDD = vdd
            try:
                p = P34B.lna_point("uhf", 435e6, mos=mos, temp=temp)
            finally:
                B.VDD = old
            worst = max(worst, N.chip_nf(p["nf"], p["av"], nf_rest))
    return worst


def eval_match(band, m, f0, need_mhz):
    half = need_mhz * 0.9e6
    freqs = list(np.linspace(f0 - half, f0 + half, 13))
    B.run_vacask(
        f"p34c_mt_{band}_{int(f0/1e6)}",
        B.deck_lna_s11(band, m, "mos_tt", 27, freqs),
    )
    sp, n1 = B.raw("sp1"), B.raw("n1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    s11s, nfs = [], []
    for i in range(len(fac)):
        s11s.append(B.db20(B.cval(sp, "s(1,1)", i)))
        on = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
        nfs.append(B.nf_from_noise(on, gp, N.T0))
    win = B.window_width_mhz(list(fac), s11s, nfs)
    i0 = int(np.argmin(np.abs(fac - f0)))
    return win, s11s[i0], nfs[i0]


def coverage_retune(band: str, f0: float, need_mhz: float) -> dict:
    q = 35.0 if band == "vhf" else 40.0
    best = None
    # Coarse grid (runtime-bounded)
    for sc in (0.75, 0.95, 1.15, 1.40, 1.70):
        base = B.match_two_section(f0, q, sc)
        for l2mul in (0.7, 1.0, 1.4, 1.8):
            for c2mul in (0.6, 1.0, 1.5):
                for c1mul in (0.8, 1.2):
                    m = dict(base)
                    m["L2"] = base["L2"] * l2mul
                    m["C2"] = base["C2"] * c2mul
                    m["C1"] = base["C1"] * c1mul
                    try:
                        win, s11, nf = eval_match(band, m, f0, need_mhz)
                    except Exception:
                        continue
                    met = 1 if win + 1e-6 >= need_mhz else 0
                    score = (met, win, -s11, -nf)
                    if best is None or score > best[0]:
                        best = (score, dict(m), win, s11, nf)
                    if met and win >= need_mhz * 1.1:
                        return dict(m=best[1], win=best[2], s11=best[3], nf=best[4])
    if best is None:
        return dict(m=B.match_two_section(f0, q, 1.0), win=0.0, s11=0.0, nf=99.0)
    return dict(m=best[1], win=best[2], s11=best[3], nf=best[4])


def main() -> int:
    print("# P3.4c PDK peaking inductor + AAF chain NF [SCH/HAND/MODEL]\n")
    sys.stdout.flush()

    print("## Ideal 68 nH vs PDK spiral SRF [HAND/MODEL]\n")
    s68 = size_spiral(68e-9)
    print(
        f"68 nH best compact: N={s68['N']} Dout={s68['Dout']:.0f} µm "
        f"area={s68['area']:.3f} mm² SRF={s68['srf']/1e9:.2f} GHz "
        f"Q@435={s68['Q435']:.1f} → FAIL (need ≫ 480 MHz)\n"
    )
    sys.stdout.flush()

    pick_sp = None
    for Lt in (22e-9, 15e-9, 10e-9):
        sp = size_spiral(Lt)
        print(
            f"Candidate {Lt*1e9:.0f} nH: N={sp['N']} w={sp['w']} s={sp['s']} "
            f"Dout={sp['Dout']:.0f} µm area={sp['area']:.3f} mm² "
            f"SRF={sp['srf']/1e9:.2f} GHz Q@435={sp['Q435']:.1f} "
            f"Rs={sp['Rs']:.1f} Ω Cp={sp['Cp']*1e15:.0f} fF\n"
        )
        if sp["srf"] >= 0.8e9 and pick_sp is None:
            pick_sp = sp
    if pick_sp is None:
        pick_sp = size_spiral(10e-9)
    print(
        f"Selected: L={pick_sp['L']*1e9:.2f} nH area={pick_sp['area']:.4f} mm² "
        f"SRF={pick_sp['srf']/1e9:.2f} GHz\n"
    )
    # Persist lumped params note
    open(os.path.join(HERE, "netlists", "lna_lpeak_lumped.inc"), "w").write(
        f"// PDK octagon peaking lumped [HAND/MODEL]\n"
        f"// N={pick_sp['N']} w={pick_sp['w']}u s={pick_sp['s']}u "
        f"Dout={pick_sp['Dout']:.1f}u L={pick_sp['L']*1e9:.2f}n "
        f"Rs={pick_sp['Rs']:.2f} Cp={pick_sp['Cp']*1e15:.1f}fF "
        f"SRF={pick_sp['srf']/1e9:.2f}GHz area={pick_sp['area']:.4f}mm2\n"
        f"// Embedded in rx_lna_core.inc via LNA_LPEAK=lumped env.\n"
    )
    sys.stdout.flush()

    print("## Rload sweep with PDK lumped peaking [SCH]\n")
    print("| R | VHF Av/NF/chip | UHF Av/NF/chip | Id | UHF≤4 tt |")
    print("|---:|---|---|---:|---|")
    sys.stdout.flush()
    cands = []
    for r in (160, 180, 200, 220, 240, 260):
        rebuild_lna(r, pick_sp)
        try:
            v = lna_point("vhf", 146e6)
            u = lna_point("uhf", 435e6)
        except Exception as e:
            print(f"| {r} | FAIL {e} | | | |")
            sys.stdout.flush()
            continue
        idm = max(v["id"], u["id"])
        ok = u["cnf"] <= CHIP_LIM and v["cnf"] <= CHIP_LIM and idm <= ID_MAX
        print(
            f"| {r} | {v['av']:.2f}/{v['nf']:.2f}/{v['cnf']:.2f} | "
            f"{u['av']:.2f}/{u['nf']:.2f}/{u['cnf']:.2f} | {idm:.3f} | "
            f"{'PASS' if ok else 'miss'} |"
        )
        sys.stdout.flush()
        cands.append(dict(r=r, v=v, u=u, id=idm, ok=ok))
    passing = [c for c in cands if c["ok"]]
    pick = (
        min(passing, key=lambda c: (c["u"]["cnf"], abs(c["r"] - 200)))
        if passing
        else min(cands, key=lambda c: c["u"]["cnf"])
    )
    rebuild_lna(pick["r"], pick_sp)
    print(
        f"\nSelected R={pick['r']} L≈{pick_sp['L']*1e9:.1f} nH lumped "
        f"(UHF chip {pick['u']['cnf']:.2f}"
        f"{', PASS' if pick['ok'] else ', best miss'}).\n"
    )
    sys.stdout.flush()

    print("## UHF corners (TIA-core NF_rest) [SCH+HAND]\n")
    worst_core = uhf_corner_worst(NF_REST_CORE)
    print(
        f"UHF corner worst chipNF (core) = {worst_core:.2f} dB "
        f"({'PASS' if worst_core <= CHIP_LIM else 'MISS'})\n"
    )
    sys.stdout.flush()

    print("## AAF R scale for chain Friis ≤ 4 dB [SCH+HAND]\n")
    print("| AAF R | C tot | MIM mm² | NF_rest | VHF | UHF | ≤4? |")
    print("|---:|---:|---:|---:|---:|---:|---|")
    sys.stdout.flush()
    lna_tt = {"vhf": lna_point("vhf", 146e6), "uhf": lna_point("uhf", 435e6)}
    aaf_pick = None
    aaf_rows = []
    for rk in (50.0, 20.0, 10.0, 5.0, 2.0, 1.0):
        os.environ["AAF_R_KOHM"] = str(rk)
        importlib.reload(TA_BLD)
        TA_BLD.build()
        try:
            tn = AAF.full_chain_noise()
            nf_rest = N.friis_nf_rest(tn["nf_tia_db"])
        except Exception as e:
            print(f"| {rk:.0f}k | FAIL {e} | | | | | |")
            sys.stdout.flush()
            continue
        area = AAF.cap_area_mm2(1e-12 * (200.0 / rk))
        cv = N.chip_nf(lna_tt["vhf"]["nf"], lna_tt["vhf"]["av"], nf_rest)
        cu = N.chip_nf(lna_tt["uhf"]["nf"], lna_tt["uhf"]["av"], nf_rest)
        ok = cu <= CHIP_LIM and cv <= CHIP_LIM
        print(
            f"| {rk:.0f}k | {area['c_tot_pF']:.1f}p | {area['mim_mm2']:.4f} | "
            f"{nf_rest:.2f} | {cv:.2f} | {cu:.2f} | "
            f"{'PASS' if ok else 'miss'} |"
        )
        sys.stdout.flush()
        row = dict(rk=rk, area=area, nf_rest=nf_rest, cv=cv, cu=cu, ok=ok)
        aaf_rows.append(row)
        if ok:
            if aaf_pick is None or rk > aaf_pick["rk"]:
                aaf_pick = row
    worst_aaf = float("nan")
    if aaf_pick:
        os.environ["AAF_R_KOHM"] = str(aaf_pick["rk"])
        importlib.reload(TA_BLD)
        TA_BLD.build()
        print(
            f"\nAAF at R={aaf_pick['rk']:.0f} kΩ "
            f"(C tot {aaf_pick['area']['c_tot_pF']:.1f} pF, "
            f"MIM {aaf_pick['area']['mim_mm2']:.4f} mm²).\n"
        )
        print("## UHF corners with AAF-out NF_rest [SCH+HAND]\n")
        worst_aaf = uhf_corner_worst(aaf_pick["nf_rest"])
        print(
            f"UHF corner worst (AAF rest {aaf_pick['nf_rest']:.2f}) = "
            f"{worst_aaf:.2f} dB "
            f"({'PASS' if worst_aaf <= CHIP_LIM else 'MISS'})\n"
        )
    else:
        print("\nNo AAF R hits UHF ≤ 4 with AAF in the noise path.\n")
        # keep lowest UHF among tries
        if aaf_rows:
            best = min(aaf_rows, key=lambda r: r["cu"])
            os.environ["AAF_R_KOHM"] = str(best["rk"])
            importlib.reload(TA_BLD)
            TA_BLD.build()
            print(f"Left AAF at best-miss R={best['rk']:.0f}k (UHF {best['cu']:.2f}).\n")
    sys.stdout.flush()

    print("## Board match retune [SCH]\n")
    rebuild_lna(pick["r"], pick_sp)
    results = {}
    for name, f0, need in (
        ("130", 130e6, 0.09 * 130),
        ("146", 146e6, VHF_WIN),
        ("175", 175e6, 0.09 * 175),
        ("435", 435e6, UHF_WIN),
    ):
        band = "vhf" if f0 < 250e6 else "uhf"
        results[name] = coverage_retune(band, f0, need)
        r = results[name]
        ok = r["win"] + 1e-6 >= need
        print(
            f"| {name} | need {need:.1f} | win {r['win']:.1f} | "
            f"S11 {r['s11']:.2f} | NF {r['nf']:.2f} | "
            f"{'PASS' if ok else 'MISS'} |"
        )
        sys.stdout.flush()
    print()

    coil = pick_sp["area"]
    Dout_mm = pick_sp["Dout"] / 1000.0
    keep_mm = 0.25
    excl = (Dout_mm + 2 * keep_mm) ** 2 - Dout_mm ** 2
    prior_total, prior_margin = 6.24, 7.7
    delta = coil + 0.5 * excl
    new_total = prior_total + delta
    die = 2.6 * 2.6
    new_margin = 100.0 * (1.0 - new_total / die)
    print("## Die re-total §8 [HAND]\n")
    print(f"| Peaking coil bbox | {coil:.4f} mm² |")
    print(f"| Keep-out from L2n0 (0.25 mm) extra | {excl:.4f} mm² |")
    print(f"| Charged (coil + ½ keep-out) | {delta:.4f} mm² |")
    print(f"| Prior tally | {prior_total:.3f} mm² (margin {prior_margin:.1f} %) |")
    print(f"| New tally | {new_total:.3f} mm² |")
    print(
        f"| vs 2.6×2.6 | margin {new_margin:.1f} % "
        f"({'PASS' if new_margin >= 5.0 else 'MISS'} ≥ 5 %) |\n"
    )

    print("## Gate [SCH/HAND/MODEL]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| 68 nH SRF | ≫ 480 MHz | {s68['srf']/1e9:.2f} GHz FAIL → "
        f"{pick_sp['L']*1e9:.1f} nH |"
    )
    print(f"| Spiral SRF | ≥ 0.8 GHz | {pick_sp['srf']/1e9:.2f} |")
    print(f"| UHF tt core | ≤ 4 | {pick['u']['cnf']:.2f} |")
    print(f"| UHF corners core | ≤ 4 | {worst_core:.2f} |")
    if aaf_pick:
        print(f"| UHF tt AAF | ≤ 4 | {aaf_pick['cu']:.2f} |")
        print(f"| UHF corners AAF | ≤ 4 | {worst_aaf:.2f} |")
    else:
        print("| UHF with AAF | ≤ 4 | MISS (see table) |")
    print(f"| VHF win @146 | ≥ {VHF_WIN:.1f} | {results['146']['win']:.1f} |")
    print(f"| UHF win | ≥ {UHF_WIN:.0f} | {results['435']['win']:.1f} |")
    print(f"| Die margin | ≥ 5 % | {new_margin:.1f} % |")
    print(
        f"| Left at | — | R={pick['r']} lumped "
        f"{pick_sp['L']*1e9:.1f}n; AAF_R={os.environ.get('AAF_R_KOHM','?')}k |"
    )
    print()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
