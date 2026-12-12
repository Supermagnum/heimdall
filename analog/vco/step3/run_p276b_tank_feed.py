#!/usr/bin/env python3
"""P2.7.6b — re-trim cfix for the short tank feed and re-run VCO PSS.

Band deck matches run_p272c_trim_fixed_c.py (ss, pad VDD, island parasitics).
The feed is the Magic PEX of the drawn 677 µm pair: Cg to substrate and Cm
between tp and tn, plus series R (RSTM1) and L (prior Palace L' times the
drawn length). Prior recorded top margin is 102 MHz at cfix 157.7 fF [SCH].

    python3 -u run_p276b_tank_feed.py
"""
from __future__ import annotations

import math
import os
import re
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out", "p276b_feed")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "step2"))

import run_step2 as S2  # noqa: E402
import run_step3 as S3  # noqa: E402
from compare import fundamental_amplitude  # noqa: E402
from run_p272c_gate import V_SS, _patch_vdd  # noqa: E402

S2.OUT = S3.OUT = OUT

# Placed island, not the 37 fF budget the 102 MHz trim was checked against.
C_CORE_FF = 23.66
C_BANK_FF = 36.87
C_ISLAND_FF = 35.6
C_SIDE_FF = C_CORE_FF + C_BANK_FF + C_ISLAND_FF  # 96.13
R_ISLAND = 2.0
# Drawn feed, Magic PEX-RC [PEX-RC] and RSTM1 / prior L' [DS/EM].
CG_TP = 44.7616
CG_TN = 45.3853
CM = 13.7869
L_FEED_UM = 676.61
R_PER_UM = 0.018 / 2.0  # RSTM1 typ 18 mΩ/sq, w = 2 µm [DS]
R_FEED = R_PER_UM * L_FEED_UM  # 6.09 Ω at 25 °C
L_PER_MM = 0.622  # nH/mm, de-embedded TM1 at 3.12–4.20 GHz [EM]
L_FEED_NH = L_PER_MM * L_FEED_UM * 1e-3
CFIX_PRIOR = 157.6875
SIDE_PRIOR = 14.5
MARGIN_MIN = 40e6
F_TOP = 4.20e9
F_BOT = 3.12e9
CAP_AREA = 1.5
C_CK_FF = 16.1
LIM_VHF = -116.0
BANK_SW_DB = 0.59

CASES = [
    ("top", "mos_ss", "cap_wcs", -40, 0, 1.0),
    ("bot", "mos_ss", "cap_bcs", -40, None, 0.3),
]
SIDES = [14.5, 14.0, 13.5, 13.0, 12.5, 12.0, 11.5, 11.0]


def island_extra():
    return (
        f"Rr_p (tp nr_p) resistor r={R_ISLAND}\n"
        f"Cr_p (nr_p 0) capacitor c={C_SIDE_FF}f\n"
        f"Rr_n (tn nr_n) resistor r={R_ISLAND}\n"
        f"Cr_n (nr_n 0) capacitor c={C_SIDE_FF}f\n"
    )


def feed_extra():
    return (
        f"Lftp (tp nlp) inductor l={L_FEED_NH:.4f}n\n"
        f"Rftp (nlp nrfp) resistor r={R_FEED:.3f}\n"
        f"Cftp (nrfp 0) capacitor c={CG_TP:.4f}f\n"
        f"Lftn (tn nln) inductor l={L_FEED_NH:.4f}n\n"
        f"Rftn (nln nrfn) resistor r={R_FEED:.3f}\n"
        f"Cftn (nrfn 0) capacitor c={CG_TN:.4f}f\n"
        f"Cftm (tp tn) capacitor c={CM:.4f}f\n"
    )


def cfix_from_side(side_um):
    return 0.5 * side_um * side_um * CAP_AREA


def run_case(tag, mos, cap, temp, code, vt, cfix, itail_tab, extra):
    S2.C_FIX_FF = cfix
    if code is None:
        code = S2.CMAX
    itail = S3.itail_for(4.4e9 if tag == "top" else 2.95e9, itail_tab)
    S3.set_corner(mos, cap)
    S2.C_FIX_FF = cfix
    sim = S2.netlist(
        f"p276b_{tag}_{cfix:.0f}", code, vt, itail=itail,
        analysis=(f"  options temp={temp}\n  save v(tp) v(tn) v(tail)\n"
                  "  analysis tr tran stop=60n step=5p maxstep=5p"),
        vct=V_SS, extra=extra)
    _patch_vdd(sim, V_SS)
    S2.run(sim)
    return S2.measure(os.path.join(OUT, "tr.raw"))


def margins_at(cfix, itail_tab, extra):
    out = {}
    for tag, mos, cap, temp, code, vt in CASES:
        m = run_case(tag, mos, cap, temp, code, vt, cfix, itail_tab, extra)
        if m is None:
            out[tag] = dict(f=float("nan"), amp=float("nan"), margin=float("nan"))
            continue
        margin = (m["f"] - F_TOP) if tag == "top" else (F_BOT - m["f"])
        out[tag] = dict(f=m["f"], amp=m["amp"], margin=margin)
    return out


def fmt_row(side, cfix, m):
    top, bot = m["top"], m["bot"]
    ok = (top["margin"] >= MARGIN_MIN) and (bot["margin"] >= MARGIN_MIN)
    bal = abs(top["margin"] - bot["margin"])
    return (
        f"| {side:.1f} | {cfix:.1f} | {top['f']/1e9:.4f} | {bot['f']/1e9:.4f} | "
        f"{top['margin']/1e6:.1f} | {bot['margin']/1e6:.1f} | {bal/1e6:.1f} | "
        f"{'yes' if ok else 'no'} |\n",
        ok, bal, top["margin"], bot["margin"],
    )


def pnoise(code, vt, f0, itail, temp, cfix, extra):
    S2.C_FIX_FF = cfix
    saved_out = S2.OUT
    vals = ", ".join(f"{x:.0f}" for x in S3.OFFS)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "lo_step3_c16", os.path.join(REPO, "analog/lo/step3/run_step3.py"))
    L3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L3)
    # That import pulls LO step2 and can retarget the shared run_step2 OUT.
    S2.OUT = saved_out
    buf = (
        "vbufs (vbuf 0) vsource dc=1.2\n"
        + L3.L2.buffer()
        + f"clckp (ckp 0) capacitor c={C_CK_FF:.1f}f\n"
        + f"clckn (ckn 0) capacitor c={C_CK_FF:.1f}f\n"
    )
    last = None
    for opts, npts in (
        ("reltol=1e-6 pss_tolscale=1e-3", 8000),
        ("reltol=1e-6 pss_tolscale=1e-3", 16000),
        ("reltol=1e-5 pss_tolscale=1e-2", 4000),
    ):
        S2.C_FIX_FF = cfix
        sim = S2.netlist(
            f"p276b_pn_{cfix:.0f}", code, vt, itail=itail, bypass=True,
            bypass_groups=("tail", "var"), standin_buffer=False,
            analysis=(
                f"  options temp={temp} {opts} pss_minpts={npts}\n"
                '  analysis warm tran stop=60n step=5p maxstep=5p store="ss"\n'
                f'  analysis pn pnoise oscillator=1 tper={1/f0:.6e} tstab=0 '
                f'ic="ss" icmode="uic" maxharm=32 truncharm=16 in="iin" '
                f'out=["tp", "tn"] outharm=1 values=[{vals}] writepss=1'
            ),
            extra="iin (0 tp) isource dc=0\n" + buf + extra,
            vct=V_SS,
        )
        _patch_vdd(sim, V_SS)
        try:
            S2.run(sim)
            last = None
            break
        except RuntimeError as exc:
            last = exc
            print(f"  pss fail ({opts},{npts})", flush=True)
    else:
        return None, last
    pss = rawread(os.path.join(OUT, "pn.pss.raw")).get()
    a, fp = fundamental_amplitude(
        pss["time"], np.real(pss["tp"]) - np.real(pss["tn"]))
    pn = rawread(os.path.join(OUT, "pn.raw")).get()
    off = np.real(pn["frequency"])
    ell = 10 * np.log10(np.real(pn["onoise"]) / (a * a / 2))
    return dict(f=fp, amp=a, L={float(o): float(x) for o, x in zip(off, ell)}), None


def main():
    _, itail_tab = S3.load_sizing()
    base_extra = island_extra()
    feed_on = island_extra() + feed_extra()
    lines = [
        "# P2.7.6b cfix re-trim for the short tank feed [SCH/PEX-RC]\n\n",
        f"Island per side: core {C_CORE_FF:.2f} + bank {C_BANK_FF:.2f} + "
        f"island {C_ISLAND_FF:.2f} = **{C_SIDE_FF:.2f} fF**, R {R_ISLAND:.1f} Ω. "
        f"The recorded 102 MHz trim used island 37 fF and cfix "
        f"{CFIX_PRIOR:.1f} fF [SCH]. This deck uses the placed 35.6 fF.\n\n",
        f"Feed (drawn {L_FEED_UM:.1f} µm/side): Cg tp/tn "
        f"**{CG_TP:.2f} / {CG_TN:.2f} fF**, Cm **{CM:.2f} fF** [PEX-RC]. "
        f"Odd-mode C = Cg+2 Cm = **{CG_TP+2*CM:.2f} / {CG_TN+2*CM:.2f} fF**. "
        f"Series R **{R_FEED:.2f} Ω** (RSTM1 18 mΩ/sq, w=2) [DS]. "
        f"Series L **{L_FEED_NH:.3f} nH** (0.622 nH/mm × length) [EM].\n\n",
        "Corners match the P2.7.2c trim: top ss/wcs/−40 °C/code 0/Vt=1.0; "
        "bot ss/bcs/−40 °C/code max/Vt=0.3; VDD = VR_ANA1 ss pad [SCH].\n\n",
    ]
    print("baseline cfix 157.7, no feed", flush=True)
    base = margins_at(CFIX_PRIOR, itail_tab, base_extra)
    print(
        f"  base top {base['top']['margin']/1e6:.1f}  "
        f"bot {base['bot']['margin']/1e6:.1f}", flush=True)
    lines.append("## No feed, cfix 157.7 fF (this deck) [SCH]\n\n")
    lines.append(
        f"- top {base['top']['f']/1e9:.4f} GHz, margin "
        f"**{base['top']['margin']/1e6:.1f} MHz**, Amp {base['top']['amp']:.3f}\n"
        f"- bot {base['bot']['f']/1e9:.4f} GHz, margin "
        f"**{base['bot']['margin']/1e6:.1f} MHz**, Amp {base['bot']['amp']:.3f}\n\n")

    lines.append("## With feed [SCH]\n\n")
    lines.append(
        "| side µm | cfix fF | f top | f bot | top mar | bot mar | |Δ| | both≥40 |\n"
        "|---:|---:|---:|---:|---:|---:|---:|---|\n")
    best = None
    for side in SIDES:
        cfix = cfix_from_side(side)
        print(f"side {side} cfix {cfix:.1f}", flush=True)
        m = margins_at(cfix, itail_tab, feed_on)
        row, ok, bal, top_m, bot_m = fmt_row(side, cfix, m)
        print(
            f"  top {top_m/1e6:.1f} bot {bot_m/1e6:.1f} ok={ok}", flush=True)
        lines.append(row)
        if ok and (best is None or bal < best[0]):
            best = (bal, side, cfix, m)

    lines.append("\n## Selection\n\n")
    if best is None:
        lines.append("No side kept both margins ≥ 40 MHz [SCH].\n")
        pick = (cfix_from_side(11.0), 11.0, None)
    else:
        bal, side, cfix, m = best
        pick = (cfix, side, m)
        d_top = base["top"]["margin"] - m["top"]["margin"]
        lines.append(
            f"**Pick side {side:.1f} µm, cfix {cfix:.1f} fF** "
            f"(was {SIDE_PRIOR:.1f} µm / {CFIX_PRIOR:.1f} fF). "
            f"Top margin {m['top']['margin']/1e6:.1f} MHz, "
            f"bot {m['bot']['margin']/1e6:.1f} MHz [SCH].\n\n"
            f"Recorded prior top margin **102 MHz** at cfix 157.7 fF "
            f"(island 37 fF) [SCH]. This deck without the feed, island "
            f"35.6 fF, re-sim top margin "
            f"**{base['top']['margin']/1e6:.1f} MHz**. "
            f"At the same cfix the feed is the 14.5 µm row above. "
            f"After the re-trim the top margin is "
            f"**{m['top']['margin']/1e6:.1f} MHz** "
            f"({d_top/1e6:.1f} MHz below the no-feed re-sim) [SCH].\n\n"
            f"Odd-mode feed C ≈ {(CG_TP+2*CM+CG_TN+2*CM)/2:.1f} fF/side. "
            f"Differential equivalent ≈ Cm + Cg/2 = "
            f"**{CM + 0.25*(CG_TP+CG_TN):.1f} fF**. "
            f"The 2.78 MHz/fF cfix slope [SCH] would move the top by about "
            f"**{2.78 * (CM + 0.25*(CG_TP+CG_TN)):.0f} MHz** if that slope "
            f"still holds. The table is the simulated consumption.\n")

    # PN at the pick, same parasitics, plus the 16.1 fF clock load.
    cfix, side, _m = pick
    lines.append("\n## PN worst corner [SCH]\n\n")
    lines.append(
        "ss / 85 °C / code 21 / Vt mid, tail+var bypass on, bank omitted "
        "(same PSS setup as P2.7.4d). Island parasitics and the feed are "
        "in the deck. Clock load 16.1 fF/side [PEX-RC]. "
        "Prior recorded PN **−117.5** dBc/Hz did not include this feed.\n\n")
    S3.set_corner("mos_ss", "cap_typ")
    it = S3.itail_for(4.20e9, itail_tab)
    print(f"PN cfix {cfix:.1f} Itail {it*1e3:.2f} mA", flush=True)
    r, err = pnoise(21, S2.VTUNE_MID, 4.20e9, it, 85, cfix, feed_on)
    if r is None:
        lines.append(f"PSS did not converge [TOOL]: {err}\n")
        gate = "FAIL_TOOL"
    else:
        l1 = r["L"][1e6]
        l1_b = l1 + BANK_SW_DB
        mar = LIM_VHF - l1_b
        gate = "PASS" if mar >= 0 else "FAIL"
        lines.append(
            f"| quantity | value |\n|---|---:|\n"
            f"| f_osc | {r['f']/1e9:.4f} GHz |\n"
            f"| Amp | {r['amp']:.3f} V |\n"
            f"| L@1 MHz raw | **{l1:.1f}** dBc/Hz |\n"
            f"| + bank-switch {BANK_SW_DB:.2f} dB | **{l1_b:.1f}** |\n"
            f"| vs ≤ {LIM_VHF:.0f} | margin **{mar:+.1f}** dB |\n"
            f"| prior recorded (no feed) | −117.5 |\n\n"
            f"**PN gate:** **{gate}**.\n")
    path = os.path.join(OUT, "summary_p276b_tank_feed.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0 if gate == "PASS" and best is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
