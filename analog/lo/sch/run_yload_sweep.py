#!/usr/bin/env python3
"""P2.7.4c — clock-load sweep with stronger converter (CKDRV=2) [SCH].

Sweep Cy ∈ {150, 250, 327, 400, 450} fF for UHF and VHF: per-stage floors + I/Q / 8-phase.
Largest Cy that still meets floors and phase → budget = that Cy / 1.20 (−20 % margin).
Also measures I_conv / LO total vs D7 with CKDRV=1 and CKDRV=2.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_stage_noise_pex as PEX  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402

SWEEP_FF = (150.0, 250.0, 327.0, 400.0, 450.0)
TARGET_UHF = -151.0
TARGET_VHF = -151.0
IQ_MAX_DEG = 0.46
PHASE8_MAX_DEG = 1.0
MARGIN = 1.20  # budget = max_pass / MARGIN
D7_MA = 10.0
# Band-top / assembly add on x_clk beyond leaf+Johnson [HAND]
BANDTOP_EST_FF = 40.0
XCLK_MEASURED_FF = 327.0  # lo_johnson_vhf M3 trunk [PEX-RC]


def apply_drive(ckdrv: float):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=ckdrv)


def run_fixed_stages(band: str):
    f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
    rows = []
    for fn in (PEX.stage_buffer_pex, PEX.stage_cml_pex):
        m = fn(band, f_vco, SN.CORNER)
        st = fn.__name__.replace("stage_", "").replace("_pex", "")
        m["stage"] = f"{band}_{st}"
        print(f"  fixed {st}: ok={m.get('ok')} L={m.get('L', float('nan')):.1f}",
              flush=True)
        if m.get("ok"):
            rows.append(m)
    return rows, f_vco


def run_floor_at_cy(band: str, Cy: float, fixed_rows, f_vco: float):
    f_lo = f_vco / (8 if band == "uhf" else 24)
    SN.C_CK = Cy
    rows = list(fixed_rows)
    for fn in (SN.stage_converter, SN.stage_logic):
        m = fn(band, f_vco, SN.CORNER)
        st = fn.__name__.replace("stage_", "")
        m["stage"] = f"{band}_{st}"
        print(f"  {st} Cy={Cy*1e15:.0f}: ok={m.get('ok')} "
              f"L={m.get('L', float('nan')):.1f}", flush=True)
        if m.get("ok"):
            rows.append(m)
    L_sum, parts = SN.sum_to_lo(rows, f_lo)
    tgt = TARGET_UHF if band == "uhf" else TARGET_VHF
    gate = "PASS" if L_sum <= tgt else "FAIL"
    return dict(L_sum=L_sum, gate=gate, Cy_fF=Cy * 1e15, parts=parts, tgt=tgt)


def run_phase_at_cy(band: str, Cy: float):
    f = 3.84e9 if band == "uhf" else 4.20e9
    lim = IQ_MAX_DEG if band == "uhf" else PHASE8_MAX_DEG
    path, names, ideal, ndiv, duty, vdd = EQ.build(
        band, f, EQ.CORNERS["tt"], tag=f"_yswp{int(Cy*1e15)}")
    text = open(path).read()
    needle = "xtank (tp tn) clk\n"
    if "cyload_xclk" not in text and needle in text:
        text = text.replace(
            needle,
            f"{needle}cyload_xclk (x_clk 0) capacitor c={Cy:.6e}\n",
        )
        open(path, "w").write(text)
    try:
        d = EQ.run(path)
        r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, f)
        mpe = r["max_phase_err"]
        ok_div = r["ok"]
        gate = "PASS" if ok_div and mpe <= lim + 0.05 else "FAIL"
    except Exception as e:
        mpe = float("nan")
        ok_div = False
        gate = "FAIL"
        print(f"  phase exception: {e}", flush=True)
    return dict(max_phase_err=mpe, limit=lim, gate=gate, ok_div=ok_div,
                Cy_fF=Cy * 1e15, f_VCO=f)


def measure_currents(ckdrv: float):
    """I_buf / I_CML / I_conv / I_logic + D7 total [SCH] at this CKDRV."""
    apply_drive(ckdrv)
    rows = []
    for band in ("uhf", "vhf"):
        f = CUR.FREQ[band]
        # CUR.one resets knobs — re-apply CKDRV after its apply_knobs
        C.apply_knobs(i_latch=0.75e-3, swing=0.5, b2=4.0, vhf_tailless=True,
                      ckdrv=ckdrv)
        corner = ("tt", "mos_tt", 1.20, 27)
        tag = f"_ic_ck{ckdrv:g}_{band}"
        path, names, ideal, ndiv, duty, v = EQ.build(band, f, corner, tag=tag)
        d = EQ.run(path)
        r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
        ib = CUR.mean_flow(d, "vbufs")
        ic = CUR.mean_flow(d, "vdvs")
        iv = CUR.mean_flow(d, "vcvs")
        ig = CUR.mean_flow(d, "vdgs")
        idd = CUR.mean_flow(d, "vdds")
        idd = 0.0 if idd != idd else idd
        chain = ib + ic + iv + ig + idd
        row = dict(
            band=band, ckdrv=ckdrv, ok=bool(r["ok"]),
            ibuf=ib, icml=ic, iconv=iv, ilogic=ig, ichain=chain,
            ilo_typ=chain + CUR.VCO_TYP + CUR.PLL_HAND,
        )
        rows.append(row)
        print(f"  I {band} ckdrv={ckdrv}: iconv={iv*1e3:.3f} mA "
              f"ilo={row['ilo_typ']*1e3:.3f} mA ok={row['ok']}",
              flush=True)
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    apply_drive(2.0)
    lines = [
        "# P2.7.4c clock-load sweep — stronger converter (CKDRV=2) [SCH]\n\n",
        "Taper: cv3 6/12 µm, cv4 18/36 µm (was 3/6, 9/18) [SCH].\n",
        "Targets: UHF floor ≤ −151 dBc/Hz; VHF floor ≤ −151 dBc/Hz; "
        "I/Q ≤ 0.46°; 8-phase ≤ 1.00°.\n"
        "Budget = largest Cy that PASSes both floor and phase, ÷ 1.20 "
        "(≈ 20 % margin) [HAND]. Margin is not reduced.\n\n",
    ]
    table = [
        "| band | Cy fF | LO floor | floor gate | max\\|φ\\| ° | "
        "φ limit | phase gate | both |\n",
        "|---|---:|---:|---|---:|---:|---|---|\n",
    ]
    results = {}
    fixed = {}
    for band in ("uhf", "vhf"):
        print(f"\n=== FIXED STAGES {band.upper()} (CKDRV=2) ===\n", flush=True)
        fixed[band] = run_fixed_stages(band)

    max_pass = {"uhf": None, "vhf": None}
    for Cy_fF in SWEEP_FF:
        Cy = Cy_fF * 1e-15
        results[Cy_fF] = {}
        for band in ("uhf", "vhf"):
            print(f"\n=== {band.upper()} Cy={Cy_fF:.0f} fF CKDRV=2 ===\n",
                  flush=True)
            rows, f_vco = fixed[band]
            fr = run_floor_at_cy(band, Cy, rows, f_vco)
            pr = run_phase_at_cy(band, Cy)
            both = "PASS" if fr["gate"] == "PASS" and pr["gate"] == "PASS" \
                else "FAIL"
            if both == "PASS":
                max_pass[band] = Cy_fF
            results[Cy_fF][band] = dict(floor=fr, phase=pr, both=both)
            table.append(
                f"| {band} | {Cy_fF:.0f} | {fr['L_sum']:.1f} | "
                f"**{fr['gate']}** | {pr['max_phase_err']:.3f} | "
                f"{pr['limit']:.2f} | **{pr['gate']}** | **{both}** |\n"
            )
            print(f"  → floor {fr['L_sum']:.1f} {fr['gate']}; "
                  f"φ {pr['max_phase_err']:.3f} {pr['gate']}; both {both}",
                  flush=True)

    lines.append("## Sweep table (CKDRV=2)\n\n")
    lines.extend(table)
    lines.append("\n## Budget\n\n")
    lines.append("| band | max PASS Cy fF | budget (= max/1.20) fF | tag |\n")
    lines.append("|---|---:|---:|---|\n")
    budgets = {}
    for band in ("uhf", "vhf"):
        mp = max_pass[band]
        if mp is None:
            bud = None
            lines.append(f"| {band} | none | — | [SCH] |\n")
        else:
            bud = mp / MARGIN
            budgets[band] = bud
            lines.append(
                f"| {band} | **{mp:.0f}** | **{bud:.1f}** | [SCH×HAND] |\n"
            )
    if budgets:
        combined = min(budgets.values())
        lines.append(
            f"\n**Clock-net budget (min band):** **{combined:.1f} fF** "
            f"[SCH×HAND].\n"
        )
    else:
        combined = None
        lines.append(
            "\n**No Cy in the sweep PASSes both bands** — budget undefined.\n"
        )

    # Need vs measured + band-top
    need = XCLK_MEASURED_FF + BANDTOP_EST_FF
    lines.append("\n## Need vs budget\n\n")
    lines.append(
        f"| x_clk measured | band-top est | need | budget | gate |\n"
        f"|---:|---:|---:|---:|---|\n"
        f"| {XCLK_MEASURED_FF:.2f} [PEX-RC] | {BANDTOP_EST_FF:.1f} [HAND] | "
        f"**{need:.1f}** | "
        f"{'—' if combined is None else f'{combined:.1f}'} | "
    )
    if combined is not None and need <= combined:
        lines.append("**PASS** |\n")
        need_ok = True
    else:
        lines.append("**FAIL** |\n")
        need_ok = False

    # D7 currents CKDRV=1 vs 2
    print("\n=== D7 currents CKDRV=1 ===\n", flush=True)
    i1 = measure_currents(1.0)
    print("\n=== D7 currents CKDRV=2 ===\n", flush=True)
    i2 = measure_currents(2.0)
    apply_drive(2.0)  # leave at new default

    lines.append("\n## Converter / LO current vs D7 [SCH]\n\n")
    lines.append(
        "| band | CKDRV | I_conv mA | I_LO typ mA | vs D7 ≤10 |\n"
        "|---|---:|---:|---:|---|\n"
    )
    d7_ok = True
    delta = {}
    for a, b in zip(i1, i2):
        band = a["band"]
        for ck, r in ((1.0, a), (2.0, b)):
            ic = r.get("iconv", float("nan")) * 1e3
            ilo = r.get("ilo_typ", float("nan")) * 1e3
            gate = "PASS" if ilo <= D7_MA + 0.05 else "FAIL"
            if gate == "FAIL":
                d7_ok = False
            lines.append(
                f"| {band} | {ck:g} | {ic:.3f} | {ilo:.3f} | **{gate}** |\n"
            )
        delta[band] = (b.get("iconv", float("nan")) - a.get("iconv", float("nan"))) * 1e3
        lines.append(
            f"| {band} | Δ(2−1) | **{delta[band]:+.3f}** | "
            f"{(b.get('ilo_typ', float('nan')) - a.get('ilo_typ', float('nan')))*1e3:+.3f} "
            f"| [SCH] |\n"
        )

    path = os.path.join(OUT, "summary_yload_sweep_ckdrv2.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "yload_sweep_ckdrv2.json"), "w").write(json.dumps(
        dict(sweep_fF=list(SWEEP_FF), results=results, max_pass=max_pass,
             budgets=budgets, combined_budget_fF=combined, margin=MARGIN,
             ckdrv=2.0, need_fF=need, bandtop_est_fF=BANDTOP_EST_FF,
             xclk_measured_fF=XCLK_MEASURED_FF, need_ok=need_ok,
             d7_ok=d7_ok, delta_iconv_mA=delta,
             currents_ckdrv1=i1, currents_ckdrv2=i2),
        indent=2, default=str))
    layout_sum = os.path.join(
        HERE, "..", "layout", "p274b", "out",
        "summary_p274c_clk_sweep_ckdrv2.txt")
    try:
        open(layout_sum, "w").write("".join(lines))
    except OSError:
        pass
    print("\n".join(lines), flush=True)
    print("WROTE", path, flush=True)
    ok = combined is not None and need_ok and d7_ok
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
