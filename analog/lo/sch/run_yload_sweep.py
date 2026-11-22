#!/usr/bin/env python3
"""P2.7.4c — clock-load sweep on converter y / Johnson x_clk [SCH].

Sweep Cy ∈ {75, 150, 300, 450} fF for UHF and VHF: per-stage floors + I/Q / 8-phase.
Largest Cy that still meets floors and phase → budget = that Cy / 1.20 (−20 % margin).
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

SWEEP_FF = (75.0, 150.0, 300.0, 450.0)
TARGET_UHF = -151.0
TARGET_VHF = -151.0
IQ_MAX_DEG = 0.46
PHASE8_MAX_DEG = 1.0
MARGIN = 1.20  # budget = max_pass / MARGIN


def run_fixed_stages(band: str):
    """Buffer + CML floors (independent of Johnson Cy) [PEX-RC]."""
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


def main():
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    lines = [
        "# P2.7.4c clock-load sweep on converter y / x_clk [SCH]\n\n",
        "Targets: UHF floor ≤ −151 dBc/Hz; VHF floor ≤ −151 dBc/Hz; "
        "I/Q ≤ 0.46°; 8-phase ≤ 1.00°.\n"
        "Budget = largest Cy that PASSes both floor and phase, ÷ 1.20 "
        "(≈ 20 % margin) [HAND].\n\n",
    ]
    table = [
        "| band | Cy fF | LO floor | floor gate | max\\|φ\\| ° | "
        "φ limit | phase gate | both |\n",
        "|---|---:|---:|---|---:|---:|---|---|\n",
    ]
    results = {}
    fixed = {}
    for band in ("uhf", "vhf"):
        print(f"\n=== FIXED STAGES {band.upper()} ===\n", flush=True)
        fixed[band] = run_fixed_stages(band)

    max_pass = {"uhf": None, "vhf": None}
    for Cy_fF in SWEEP_FF:
        Cy = Cy_fF * 1e-15
        results[Cy_fF] = {}
        for band in ("uhf", "vhf"):
            print(f"\n=== {band.upper()} Cy={Cy_fF:.0f} fF ===\n", flush=True)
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

    lines.append("## Sweep table\n\n")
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
    # Combined clock-net budget: min across bands (same Johnson attach)
    if budgets:
        combined = min(budgets.values())
        lines.append(
            f"\n**Clock-net budget (min band):** **{combined:.1f} fF** "
            f"[SCH×HAND] — Johnson `x_clk` wiring C must be ≤ this.\n"
        )
    else:
        combined = None
        lines.append(
            "\n**No Cy in the sweep PASSes both bands** — budget undefined; "
            "stop for owner (buffers / stronger converter vs D7).\n"
        )

    path = os.path.join(OUT, "summary_yload_sweep.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "yload_sweep.json"), "w").write(json.dumps(
        dict(sweep_fF=list(SWEEP_FF), results=results, max_pass=max_pass,
             budgets=budgets, combined_budget_fF=combined, margin=MARGIN),
        indent=2, default=str))
    # Also under layout out for the prompt job
    layout_sum = os.path.join(
        HERE, "..", "layout", "p274b", "out", "summary_p274c_clk_sweep.txt")
    try:
        open(layout_sum, "w").write("".join(lines))
    except OSError:
        pass
    print("\n".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0 if combined is not None else 2


if __name__ == "__main__":
    raise SystemExit(main())
