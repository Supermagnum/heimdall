#!/usr/bin/env python3
"""P3.9k — one board match and post-layout LNA gates [PEX-RC].

The match is one fixed set. It is chosen for the best worst-case S11
over the nine corners and the six window frequencies. Windows then use
vcas 1.00 V. Chip NF uses NF_rest 8 dB [HAND]. IIP3 uses the two-tone
transient.

Run inside the container from analog/rx/sch:
  python3 -u run_p39k_lna_pex.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402
import run_p39d_lna_pex as M  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39k_lna_pex.txt")
VCAS = 1.00
# Wider than the P3.9d grid. The P3.9j PEX match sits inside this set.
VHF_GRID = [
    (l1, c1, l2, c2)
    for l1 in (47e-9, 56e-9, 68e-9, 75e-9, 82e-9, 100e-9)
    for c1 in (6.8e-12, 8.2e-12, 10e-12, 12e-12, 15e-12, 18e-12)
    for l2 in (220e-9, 270e-9, 330e-9, 360e-9, 390e-9, 470e-9)
    for c2 in (0.0, 0.1e-12, 0.2e-12, 0.3e-12, 0.5e-12)
]
UHF_GRID = [
    (l1, c1, l2, c2)
    for l1 in (6.8e-9, 8.2e-9, 10e-9, 12e-9, 15e-9, 18e-9)
    for c1 in (1.0e-12, 1.5e-12, 2.2e-12, 3.3e-12, 4.7e-12, 6.8e-12)
    for l2 in (18e-9, 22e-9, 27e-9, 33e-9, 39e-9, 47e-9)
    for c2 in (0.0, 0.1e-12, 0.2e-12, 0.3e-12, 0.5e-12)
]
GATES = (
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", 1.08, 85),
)


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def deck_zin(vdd: float, mos: str, temp: float, freqs: list[float]) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    return (
        P.header(mos)
        + L.bias_sources(vdd, VCAS, 0.0, 0.0)
        + """
vin (n_src 0) vsource dc=0 mag=1
rser (n_src rf_in) resistor r=50
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(rf_in) v(n_src)
  analysis ac1 ac values=[{fvals}]
endc
"""
    )


def measure_zin(mos: str, vdd: float, temp: float, freqs: list[float]) -> dict:
    tag = f"p39k_zin_{mos}_{temp}"
    L.run_vacask(tag, deck_zin(vdd, mos, temp, freqs))
    raw = L.raw("ac1")
    fac = np.real(np.asarray(raw["frequency"]).ravel())
    zin = {}
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        vin = complex(np.asarray(raw["rf_in"]).ravel()[i])
        vsrc = complex(np.asarray(raw["n_src"]).ravel()[i])
        iin = (vsrc - vin) / 50.0
        zin[f] = vin / iin
    return zin


def worst_s11(band: str, zin_by_corner: dict, l1, c1, l2, c2, q: float) -> float:
    worst = -1e9
    for _name, s11_zin in zin_by_corner.items():
        for f in L.BANDS[band]["edges"]:
            worst = max(worst, M.matched_s11(s11_zin[f], f, l1, c1, l2, c2, q))
    return worst


def optimize(band: str, zin_by_corner: dict) -> dict:
    q = L.LG_PARTS[band]["Q"]
    grid = VHF_GRID if band == "vhf" else UHF_GRID
    best = None
    for l1, c1, l2, c2 in grid:
        worst = worst_s11(band, zin_by_corner, l1, c1, l2, c2, q)
        if best is None or worst < best[0]:
            best = (worst, l1, c1, l2, c2)
    worst, l1, c1, l2, c2 = best
    return {"L1": l1, "C1": c1, "L2": l2, "C2": c2, "Q": q, "s11_hand": worst}


def run_windows(band: str, vdd: float, mos: str, temp: float) -> dict:
    freqs = list(L.BANDS[band]["edges"])
    tag = f"p39k_win_{band}_{mos}_{temp}"
    deck = P.deck_rf(band, vdd, VCAS, mos, temp, freqs)
    L.run_vacask(tag, deck)
    sp = L.raw("sp1")
    n1 = L.raw("n1")
    ac = L.raw("ac1")
    op = L.raw("op1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    idm = abs(L.rval(op, "vdd:flow(br)")) * 1e3
    s11s, avs, nfs = [], [], []
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        s11s.append(L.db20(L.cval(sp, "s(1,1)", i)))
        avs.append(L.db20(L.cval(ac, "rf_out", i)))
        onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gain_pwr = abs(L.cval(ac, "rf_out", i)) ** 2
        nfs.append(L.nf_from_noise(onoise, gain_pwr, temp + 273.15))
    return {
        "id": idm,
        "av_ctr": avs[1],
        "s11_worst": max(s11s),
        "nf_worst": max(nfs),
        "chip_nf": L.chip_nf(nfs[1], avs[1]),
    }


def run_iip3(band: str, vdd: float, mos: str, temp: float) -> float | None:
    meta = L.BANDS[band]
    f1, f2 = meta["f0"], meta["f0"] + 1e6
    for amp in (0.0316, 0.02, 0.01):
        deck = P.deck_iip3(band, vdd, VCAS, mos, temp, f1, f2, amp)
        L.run_vacask(f"p39k_iip3_{band}_{mos}_{temp}", deck)
        iip3 = L.iip3_from_tran(f1, f2, amp)
        if iip3 is not None:
            return iip3
    return None


def main() -> int:
    open(OUT, "w").write(
        "# P3.9k post-layout LNA match and gates\n\n"
        "vcas 1.00 V. One fixed board match, chosen for the best "
        "worst-case S11 over nine corners and both window edges plus "
        "the centre. Chip NF uses NF_rest 8 dB [HAND].\n\n"
    )
    if not os.path.isfile(P.PEX):
        say(f"missing PEX {P.PEX}")
        return 1
    P.convert(P.PEX)
    freqs = list(L.BANDS["vhf"]["edges"]) + list(L.BANDS["uhf"]["edges"])
    zin = {}
    say("## Input impedance, no board match [PEX-RC]")
    say("")
    say("| Corner | VDD | T | f MHz | Re Zin | Im Zin |")
    say("|---|---:|---:|---:|---:|---:|")
    for cname, mos, vdd, temp in L.CORNERS:
        try:
            zin[(cname, temp)] = measure_zin(mos, vdd, float(temp), freqs)
        except Exception as exc:
            say(f"| {cname} | {vdd} | {temp} | FAIL | — | — |")
            say(f"  {exc}")
            return 1
        for f in freqs:
            z = zin[(cname, temp)][f]
            say(
                f"| {cname} | {vdd:.2f} | {temp} | {f/1e6:.1f} | "
                f"{z.real:.2f} | {z.imag:.2f} |"
            )
    say("")
    say("## Match for the best worst-case S11 [HAND]")
    say("")
    say("| Band | L1 nH | C1 pF | L2 nH | C2 pF | Q | worst S11 dB |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    for band in ("vhf", "uhf"):
        by = {f"{c}_{t}": zin[(c, t)] for c, _m, _v, t in L.CORNERS}
        m = optimize(band, by)
        L.MATCH[band] = {k: m[k] for k in ("L1", "C1", "L2", "C2", "Q")}
        say(
            f"| {band} | {m['L1']*1e9:.1f} | {m['C1']*1e12:.2f} | "
            f"{m['L2']*1e9:.1f} | {m['C2']*1e12:.2f} | {m['Q']:.0f} | "
            f"{m['s11_hand']:.2f} |"
        )
    say("")
    say("## Post-layout gates, vcas 1.00 [PEX-RC]")
    say("")
    say(
        "| Corner | Band | Id mA | Av ctr dB | worst S11 dB | "
        "chip NF dB | IIP3 dBm |"
    )
    say("|---|---|---:|---:|---:|---:|---:|")
    ok = True
    for cname, mos, vdd, temp in GATES:
        for band in ("vhf", "uhf"):
            try:
                met = run_windows(band, vdd, mos, float(temp))
                iip3 = run_iip3(band, vdd, mos, float(temp))
            except Exception as exc:
                say(f"| {cname}/{temp} | {band} | FAIL | — | — | — | — |")
                say(f"  {exc}")
                ok = False
                continue
            iip3_s = "FAIL" if iip3 is None else f"{iip3:.2f}"
            if iip3 is None:
                ok = False
            say(
                f"| {cname}/{temp} | {band} | {met['id']:.3f} | "
                f"{met['av_ctr']:.2f} | {met['s11_worst']:.2f} | "
                f"{met['chip_nf']:.2f} | {iip3_s} |"
            )
    say("")
    say(
        "Gates: VHF chip NF <= 4 dB, UHF chip NF about 8.5 dB typical, "
        "IIP3 >= -20 dBm, S11 < -10 dB in the windows."
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
