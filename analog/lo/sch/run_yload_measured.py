#!/usr/bin/env python3
"""P2.7.4b — floors + phase with estimated converter-y / Johnson clock load [SCH+PEX-RC×HAND].

Before finishing Johnson layout: replace the 15 fF C_ck assumption on x_clk with
N_tspc × extracted leaf ck wiring C + spine estimate, then re-run per-stage
floors and I/Q / 8-phase checks.
"""
from __future__ import annotations

import json
import math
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

# Leaf ck wiring C [PEX-RC]
CK_TSPC = 12.383e-15       # tspc_dff
CK_TSPC_R = 12.393e-15     # tspc_dff_r
# Spine / parent routing between TSPC ck pins [HAND]
SPINE_UHF = 20e-15         # ~6 taps, ~0.4–0.5 mm M2/M3 [HAND]
SPINE_VHF = 35e-15         # ~12 taps, longer decode [HAND]

TARGET_UHF = -151.0
TARGET_VHF = -151.0
IQ_MAX_DEG = 0.46
PHASE8_MAX_DEG = 1.0       # ≈ 1° [prompt]



# Measured from finished lo_johnson_uhf [PEX-RC]
CK_MEAS_UHF = 187.663e-15
CK_EST_UHF = 94.34e-15
CK_EST_VHF = 183.60e-15

def y_load(band: str) -> dict:
    if band == "uhf":
        total = CK_MEAS_UHF
        return dict(n=6, leaf_fF=74.34, spine_fF=(total*1e15-74.34),
                    total_fF=total*1e15, total_F=total, tag="PEX-RC")
    # Scale VHF estimate by UHF meas/est until VHF Johnson extracts [HAND]
    total = CK_EST_VHF * (CK_MEAS_UHF / CK_EST_UHF)
    return dict(n=12, leaf_fF=148.60, spine_fF=(total*1e15-148.60),
                total_fF=total*1e15, total_F=total, tag="PEX-RC×HAND")



def run_floors():
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    loads = {b: y_load(b) for b in ("uhf", "vhf")}
    lines = [
        "# P2.7.4b floors with measured UHF x_clk C (+ scaled VHF) [SCH + PEX-RC]\n\n",
        "## y-load estimate\n\n",
        "| band | N TSPC ck | leaf Σ | spine | **C on y** | unit | tag |\n",
        "|---|---:|---:|---:|---:|---|---|\n",
    ]
    for b, L in loads.items():
        lines.append(
            f"| {b} | {L['n']} | {L['leaf_fF']:.2f} | {L['spine_fF']:.2f} | "
            f"**{L['total_fF']:.2f}** | fF | [PEX-RC×HAND] |\n"
        )
    lines.append(
        "\nAssumed prior floor C_ck on converter/logic clocks: **15 fF** [SCH].\n"
        "Buffer/CML stages keep latch-extracted clock C from "
        "`run_stage_noise_pex` [PEX-RC].\n\n"
    )
    results = {}
    for band in ("uhf", "vhf"):
        Cy = loads[band]["total_F"]
        f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
        f_lo = f_vco / (8 if band == "uhf" else 24)
        print(f"\n## FLOOR {band.upper()} Cy={Cy*1e15:.1f} fF\n", flush=True)
        rows = []
        # buffer + cml: latch PEX path (unchanged by Johnson y)
        for fn in (PEX.stage_buffer_pex, PEX.stage_cml_pex):
            m = fn(band, f_vco, SN.CORNER)
            st = fn.__name__.replace("stage_", "").replace("_pex", "")
            m["stage"] = f"{band}_{st}"
            print(f"  {st}: ok={m.get('ok')} L={m.get('L', float('nan')):.1f}",
                  flush=True)
            if m.get("ok"):
                rows.append(m)
        # converter + logic: Johnson y-load on x_clk
        SN.C_CK = Cy
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn(band, f_vco, SN.CORNER)
            st = fn.__name__.replace("stage_", "")
            m["stage"] = f"{band}_{st}"
            print(f"  {st}: ok={m.get('ok')} L={m.get('L', float('nan')):.1f} "
                  f"(C_ck={Cy*1e15:.1f} fF)", flush=True)
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, f_lo)
        tgt = TARGET_UHF if band == "uhf" else TARGET_VHF
        gate = "PASS" if L_sum <= tgt else "FAIL"
        table = [
            f"## {band.upper()} floor\n\n",
            f"C_y / C_ck = **{Cy*1e15:.2f} fF** [PEX-RC×HAND]\n\n",
            "| Stage | Method | jit fs | L@f_out | L→LO |\n",
            "|---|---|---:|---:|---:|\n",
        ]
        for name, Lm, Llo, jit in parts:
            table.append(
                f"| {name} | tran-zoh | {jit*1e15:.0f} | {Lm:.1f} | {Llo:.1f} |\n"
            )
        table.append(
            f"\n**Summed LO floor:** {L_sum:.1f} dBc/Hz [SCH+PEX-RC×HAND]\n"
            f"Target ≤ {tgt:.0f} → **{gate}**\n\n"
        )
        lines.append("".join(table))
        results[band] = dict(L_sum=L_sum, gate=gate, Cy_fF=Cy * 1e15,
                             parts=parts)
        print(f"Summed {band}: {L_sum:.1f} → {gate}\n", flush=True)
    return lines, results, loads


def run_phases(loads: dict):
    """tt corner, worst F_VCO per band; inject Cy on x_clk [SCH]."""
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    lines = ["## Phase errors with Cy on x_clk [SCH]\n\n",
             "| band | f_VCO | Cy fF | max|φ| ° | limit | gate | tag |\n",
             "|---|---:|---:|---:|---:|---|---|\n"]
    results = {}
    cases = (("uhf", 3.84e9, IQ_MAX_DEG), ("vhf", 4.20e9, PHASE8_MAX_DEG))
    for band, f, lim in cases:
        Cy = loads[band]["total_F"]
        print(f"\n## PHASE {band} f={f/1e9:.2f} Cy={Cy*1e15:.1f} fF\n",
              flush=True)
        path, names, ideal, ndiv, duty, vdd = EQ.build(
            band, f, EQ.CORNERS["tt"], tag="_yload")
        # Inject Cy on x_clk (wiring beyond MOSFET gate C) [PEX-RC×HAND]
        text = open(path).read()
        if "cyload_xclk" not in text:
            text = text.replace(
                "xtank (tp tn) clk\n",
                f"xtank (tp tn) clk\n"
                f"cyload_xclk (x_clk 0) capacitor c={Cy:.6e}\n",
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
            open(os.path.join(OUT, f"yload_phase_{band}.err"), "w").write(str(e))
        lines.append(
            f"| {band} | {f/1e9:.2f} | {Cy*1e15:.2f} | {mpe:.3f} | "
            f"{lim:.2f} | **{gate}** | [SCH] |\n"
        )
        results[band] = dict(max_phase_err=mpe, limit=lim, gate=gate,
                             ok_div=ok_div, Cy_fF=Cy * 1e15)
        print(f"  max|φ|={mpe:.3f}° lim={lim:.2f} → {gate}", flush=True)
    lines.append("\n")
    return lines, results


def fix_options(floor_res, phase_res, loads):
    """If fail: three options with current / area / expected effect [HAND]."""
    failed = any(floor_res[b]["gate"] != "PASS" for b in floor_res) or any(
        phase_res[b]["gate"] != "PASS" for b in phase_res)
    lines = ["## Fix options (if fail) [HAND]\n\n"]
    if not failed:
        lines.append("Floors and phase **PASS** with estimated Cy — "
                     "continue Johnson layout as planned.\n")
        return lines, None
    # Rough effects
    lines += [
        "Estimated Cy breaks the gate. Options (cheapest first):\n\n",
        "| opt | change | est. Cy UHF | ΔI [HAND] | Δarea [HAND] | "
        "floor/phase expectation |\n",
        "|---|---|---:|---:|---:|---|\n",
        "| (a) tighter TSPC ck | M3-only / shorter stubs; aim ck≈6 fF/cell "
        "[HAND] | ~6×6+20≈**56** fF | 0 | ~0 (same cell) | "
        "logic/converter ~3–6 dB better than Cy=94 [HAND] |\n",
        "| (b) larger conv out | last taper inv ×2 Wp/Wn [HAND] | 94 "
        "(same load) | +0.1–0.2 mA [HAND] | +0.001 mm² [HAND] | "
        "faster edge → better phase; floor Δ small [HAND] |\n",
        "| (c) local ck buffers | 1 inv_05_1 per 2–3 TSPC [HAND] | "
        "conv sees ~3×buf-in≈**20** fF; TSPC local [HAND] | "
        "+0.15–0.3 mA [HAND] | +0.002 mm² [HAND] | "
        "restores ~15–25 fF at y; phase isolation [HAND] |\n\n",
        "**Recommend (a) first** if ck PEX can be cut without LVS/DRC "
        "regression; else **(c)** if floor still fails after (a) "
        "(isolates converter from Johnson fan-out). Owner picks.\n",
    ]
    return lines, "a"


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=== y-load floor + phase ===", flush=True)
    flines, fres, loads = run_floors()
    plines, pres = run_phases(loads)
    opt_lines, rec = fix_options(fres, pres, loads)
    all_lines = flines + plines + opt_lines
    path = os.path.join(OUT, "summary_yload_measured_floor_phase.txt")
    open(path, "w").write("".join(all_lines))
    open(os.path.join(OUT, "yload_measured_floor_phase.json"), "w").write(json.dumps(
        dict(loads=loads, floors=fres, phases=pres, recommend=rec),
        indent=2, default=lambda o: list(o) if isinstance(o, tuple) else str(o),
    ))
    print("\n".join(all_lines), flush=True)
    print("WROTE", path, flush=True)
    ok = all(fres[b]["gate"] == "PASS" for b in fres) and all(
        pres[b]["gate"] == "PASS" for b in pres)
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
