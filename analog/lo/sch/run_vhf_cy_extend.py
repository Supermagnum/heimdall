#!/usr/bin/env python3
"""P2.7.4c — VHF y-load extend 450/500/550/600 fF, CKDRV=1 and 2 [SCH].

Per-band budget: VHF budget = max PASS Cy / 1.20 (not min with UHF).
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

SWEEP_FF = (450.0, 500.0, 550.0, 600.0)
TARGET_VHF = -151.0
PHASE8_MAX_DEG = 1.0
MARGIN = 1.20
BANDTOP_EST_FF = 40.0


def apply_drive(ckdrv: float):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=ckdrv)


def run_fixed(ckdrv: float):
    apply_drive(ckdrv)
    f_vco = SN.F_VCO_VHF
    rows = []
    for fn in (PEX.stage_buffer_pex, PEX.stage_cml_pex):
        m = fn("vhf", f_vco, SN.CORNER)
        st = fn.__name__.replace("stage_", "").replace("_pex", "")
        m["stage"] = f"vhf_{st}"
        print(f"  fixed {st} ckdrv={ckdrv}: ok={m.get('ok')} "
              f"L={m.get('L', float('nan')):.1f}", flush=True)
        if m.get("ok"):
            rows.append(m)
    return rows, f_vco


def run_floor(Cy: float, fixed_rows, f_vco: float):
    f_lo = f_vco / 24
    SN.C_CK = Cy
    rows = list(fixed_rows)
    for fn in (SN.stage_converter, SN.stage_logic):
        m = fn("vhf", f_vco, SN.CORNER)
        st = fn.__name__.replace("stage_", "")
        m["stage"] = f"vhf_{st}"
        print(f"  {st} Cy={Cy*1e15:.0f}: ok={m.get('ok')} "
              f"L={m.get('L', float('nan')):.1f}", flush=True)
        if m.get("ok"):
            rows.append(m)
    L_sum, parts = SN.sum_to_lo(rows, f_lo)
    gate = "PASS" if L_sum <= TARGET_VHF else "FAIL"
    return dict(L_sum=L_sum, gate=gate, parts=parts)


def run_phase(Cy: float, ckdrv: float):
    f = 4.20e9
    path, names, ideal, ndiv, duty, vdd = EQ.build(
        "vhf", f, EQ.CORNERS["tt"],
        tag=f"_vhfcy{int(Cy*1e15)}_ck{ckdrv:g}")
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
        gate = "PASS" if ok_div and mpe <= PHASE8_MAX_DEG + 0.05 else "FAIL"
    except Exception as e:
        mpe = float("nan")
        ok_div = False
        gate = "FAIL"
        print(f"  phase exception: {e}", flush=True)
    return dict(max_phase_err=mpe, gate=gate, ok_div=ok_div)


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# P2.7.4c VHF Cy extend — per-band budget [SCH]\n\n",
        "Sweep 450/500/550/600 fF × CKDRV=1 and 2. "
        "VHF budget = max PASS / 1.20 [HAND]. "
        "UHF budget stays separate (250→208 with CKDRV=2; 300→250 with CKDRV=1).\n\n",
    ]
    table = [
        "| CKDRV | Cy fF | LO floor | floor | max\\|φ\\| ° | phase | both |\n",
        "|---:|---:|---:|---|---:|---|---|\n",
    ]
    results = {}
    max_pass = {1.0: None, 2.0: None}
    for ckdrv in (1.0, 2.0):
        print(f"\n=== FIXED VHF CKDRV={ckdrv:g} ===\n", flush=True)
        fixed, f_vco = run_fixed(ckdrv)
        results[ckdrv] = {}
        for Cy_fF in SWEEP_FF:
            Cy = Cy_fF * 1e-15
            print(f"\n=== VHF Cy={Cy_fF:.0f} CKDRV={ckdrv:g} ===\n", flush=True)
            apply_drive(ckdrv)
            fr = run_floor(Cy, fixed, f_vco)
            pr = run_phase(Cy, ckdrv)
            both = "PASS" if fr["gate"] == "PASS" and pr["gate"] == "PASS" \
                else "FAIL"
            if both == "PASS":
                max_pass[ckdrv] = Cy_fF
            results[ckdrv][Cy_fF] = dict(floor=fr, phase=pr, both=both)
            table.append(
                f"| {ckdrv:g} | {Cy_fF:.0f} | {fr['L_sum']:.1f} | "
                f"**{fr['gate']}** | {pr['max_phase_err']:.3f} | "
                f"**{pr['gate']}** | **{both}** |\n"
            )
            print(f"  → floor {fr['L_sum']:.1f} {fr['gate']}; "
                  f"φ {pr['max_phase_err']:.3f} {pr['gate']}; both {both}",
                  flush=True)

    lines.append("## Sweep table\n\n")
    lines.extend(table)
    lines.append("\n## VHF budgets\n\n")
    lines.append("| CKDRV | max PASS Cy fF | budget (=max/1.20) | tag |\n")
    lines.append("|---:|---:|---:|---|\n")
    budgets = {}
    for ck, mp in max_pass.items():
        if mp is None:
            lines.append(f"| {ck:g} | none | — | [SCH] |\n")
        else:
            bud = mp / MARGIN
            budgets[ck] = bud
            lines.append(
                f"| {ck:g} | **{mp:.0f}** | **{bud:.1f}** | [SCH×HAND] |\n"
            )
    # Prefer CKDRV that raises budget
    if budgets:
        best_ck = max(budgets, key=budgets.get)
        best_bud = budgets[best_ck]
        lines.append(
            f"\n**Chosen for VHF:** CKDRV={best_ck:g} → budget "
            f"**{best_bud:.1f} fF** [SCH×HAND] "
            f"(higher of the two that have a PASS).\n"
        )
    else:
        best_ck, best_bud = None, None
        lines.append("\n**No VHF Cy PASSes** in this extend.\n")

    # UHF recall
    lines.append(
        "\n## UHF budgets (prior sweeps) [SCH×HAND]\n\n"
        "| CKDRV | max PASS Cy | budget |\n"
        "|---:|---:|---:|\n"
        "| 1 | 300 | **250.0** |\n"
        "| 2 | 250 | **208.3** |\n"
        "\n**Chosen for UHF:** CKDRV=1 → **250.0 fF** (CKDRV=2 lowers the UHF limit).\n"
    )

    path = os.path.join(OUT, "summary_vhf_cy_extend.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "vhf_cy_extend.json"), "w").write(json.dumps(
        dict(sweep_fF=list(SWEEP_FF), results=results, max_pass=max_pass,
             budgets=budgets, best_ckdrv=best_ck, best_budget_fF=best_bud,
             margin=MARGIN, bandtop_est_fF=BANDTOP_EST_FF),
        indent=2, default=str))
    layout = os.path.join(
        HERE, "..", "layout", "p274b", "out",
        "summary_p274c_vhf_cy_extend.txt")
    try:
        open(layout, "w").write("".join(lines))
    except OSError:
        pass
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0 if best_bud is not None else 2


if __name__ == "__main__":
    raise SystemExit(main())
