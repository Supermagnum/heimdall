#!/usr/bin/env python3
"""Converter-driven Johnson tree, resized TSPC, no local ckbufs [SCH + π-RC].

Clock C = extracted Johnson x_clk × W-scale 1.5 [PEX-RC×HAND].
MC division failures count as gate failures. D7 on measured I_LO
(VCO/PLL HAND shares unchanged).
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(HERE, "..", "layout", "p274b", "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import ckbuf_split as SP  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274d_rc_budget as RC  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
IQ_MAX, PHASE8_MAX = 0.46, 1.0
MC_N = 20
D7_MA = 10.0
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
W_SCALE = 1.5
UHF_FLOOR = -151.0
VHF_FLOOR = -150.0  # requirement [PROP] §1

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQ = {"uhf": [3.20e9, 3.84e9], "vhf": [3.12e9, 4.20e9]}
FMAX_SWEEP = {
    "uhf": [3.20e9, 3.50e9, 3.84e9, 4.00e9, 4.20e9, 4.41e9],
    "vhf": [3.12e9, 3.50e9, 3.84e9, 4.20e9, 4.41e9, 4.83e9],
}


def setup(local_ckbuf=False):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = local_ckbuf
    C.L2.TSPC_SZ = 3.0
    C.L2.TSPC_SZ_VHF = 3.0
    C.L1.kick = lambda n: ""


def load_lumped(cell: str) -> dict:
    return json.load(open(os.path.join(LAY, f"pex_lumped_{cell}.json")))


def inject_john_pi(path, band, phase_c, phase_r, load_scale=1.0):
    """π-RC on x_clk (rescaled Johnson) + LO phases + ckp/ckn."""
    text = open(path).read()
    if "c_jcka" in text or "c_jck_a" in text:
        return SP.johnson_ck_rescaled(band, W_SCALE) * load_scale
    text = re_sub_cpl(text)
    cy = SP.johnson_ck_rescaled(band, W_SCALE) * load_scale
    parts = [RC.pi_section("jck", "x_clk", cy, SP.R_TRUNK)]
    for i, (n, c) in enumerate(sorted(phase_c.items())):
        parts.append(RC.pi_section(
            f"lo{i}", n, c, phase_r.get(n, SP.R_LOCAL)))
    parts.append(RC.pi_section("ckp", "ckp", RC.BUF_CK_FF, RC.BUF_CK_R))
    parts.append(RC.pi_section("ckn", "ckn", RC.BUF_CK_FF, RC.BUF_CK_R))
    i = text.lower().find("\ncontrol\n")
    open(path, "w").write(text[: i + 1] + "".join(parts) + text[i + 1 :])
    return cy


def re_sub_cpl(text: str) -> str:
    import re
    text = re.sub(r"^cpl\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^cr\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^crb\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    return text


def cleanup(path):
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass


def one(band, corner, f, L, tag="", rng=None, load_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_j3{tag}")
    cy = inject_john_pi(
        path, band, L["phase_c_ff"], L.get("r_series_ohm", {}), load_scale)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ichain"] = chain
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    r["cy"] = cy
    cleanup(path)
    return r


def run_band(band, L, lines) -> tuple[list[str], float]:
    lim = IQ_MAX if band == "uhf" else PHASE8_MAX
    fails = []
    cy0 = SP.johnson_ck_rescaled(band, W_SCALE)
    lines.append(
        f"\n## {band.upper()} — no local ckbuf, Cy≈{cy0:.1f} fF "
        f"[PEX-RC×HAND W×{W_SCALE}]\n\n"
    )
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | duty | I_LO mA | gate |\n"
        "|---|---:|---|---:|---|---:|---|\n"
    )
    worst_ilo = 0.0
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQ[band]:
            print(f"{band} {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one(band, (cname, mos, vdd, temp), f, L,
                        tag=f"_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                mpe = float(r["max_phase_err"])
                ilo = float(r["ilo"])
                worst_ilo = max(worst_ilo, ilo)
                ds = (f"{r['duty_min']:.1f}/{r['duty_max']:.1f}"
                      if r.get("duty_min") is not None else "—")
            except Exception as e:
                ok, mpe, ilo, ds = False, float("nan"), float("nan"), "—"
                print(f"  EXC {e}", flush=True)
            gate = "PASS" if ok else "FAIL"
            if not ok:
                fails.append(f"corner {cname} {f/1e9:.2f}")
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                f"{mpe:.3f} | {ds} | {ilo*1e3 if ilo==ilo else float('nan'):.2f} | "
                f"**{gate}** |\n"
            )

    lines.append(
        f"\n### ±30 % clock load ss / 125 / V_min\n\n"
        "| scale | divide | max\\|φ\\| | I_LO mA | gate |\n"
        "|---:|---|---:|---:|---|\n"
    )
    for sc in (0.70, 1.00, 1.30):
        print(f"{band} load×{sc}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), FREQ[band][-1], L,
                    tag=f"_ls{sc:.2f}", load_scale=sc)
            ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
            mpe = float(r["max_phase_err"])
            ilo = float(r["ilo"])
            worst_ilo = max(worst_ilo, ilo)
        except Exception as e:
            ok, mpe, ilo = False, float("nan"), float("nan")
            print(f"  EXC {e}", flush=True)
        if not ok:
            fails.append(f"load×{sc}")
        lines.append(
            f"| {sc:.2f} | {'OK' if ok else 'FAIL'} | {mpe:.3f} | "
            f"{ilo*1e3 if ilo==ilo else float('nan'):.2f} | "
            f"**{'PASS' if ok else 'FAIL'}** |\n"
        )

    lines.append("\n### f_max ss\n\n| f | divide+φ | note |\n|---:|---|---|\n")
    f_max = 0.0
    need = FREQ[band][-1] * 1.15
    for f in FMAX_SWEEP[band]:
        print(f"{band} fmax {f/1e9:.2f}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), f, L,
                    tag=f"_fm{f/1e9:.2f}")
            ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
            mpe = float(r["max_phase_err"])
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"  EXC {e}", flush=True)
        if ok:
            f_max = f
        lines.append(
            f"| {f/1e9:.2f} | {'OK' if ok else 'FAIL'} ({mpe:.3f}°) | "
            f"{'in run' if ok else 'break'} |\n"
        )
        if not ok and f > FREQ[band][-1]:
            break
    if f_max + 1e6 < need:
        fails.append(f"f_max {f_max/1e9:.2f}<{need/1e9:.2f}")
    lines.append(
        f"\nf_max **{f_max/1e9:.2f} GHz** (need ≥ {need/1e9:.2f}) → "
        f"**{'PASS' if f_max+1e6>=need else 'FAIL'}** [SCH]\n"
    )

    lines.append(f"\n### MC N={MC_N} ss high-f\n\n")
    rng = np.random.default_rng(11)
    mc_ok, mc_errs, mc_div_fail = 0, [], 0
    for i in range(MC_N):
        print(f"{band} MC {i+1}/{MC_N}", flush=True)
        try:
            r = one(band, ("ss", "mos_ss", V_MIN, 125), FREQ[band][-1], L,
                    tag=f"_mc{i}",
                    rng=np.random.default_rng(
                        int(rng.integers(0, 2**31 - 1))))
            if not r["ok"]:
                mc_div_fail += 1
            else:
                mc_ok += 1
                mc_errs.append(float(r["max_phase_err"]))
                worst_ilo = max(worst_ilo, float(r["ilo"]))
        except Exception as e:
            mc_div_fail += 1
            print(f"  EXC {e}", flush=True)
    mx = float(np.max(mc_errs)) if mc_errs else float("nan")
    p95 = float(np.percentile(mc_errs, 95)) if mc_errs else float("nan")
    # Division failures count as gate failures
    mc_pass = (mc_div_fail == 0 and (mx == mx) and mx <= lim + 0.05)
    if not mc_pass:
        fails.append(f"MC div_fail={mc_div_fail} maxφ={mx:.3f}")
    lines.append(
        f"- Divide OK **{mc_ok}/{MC_N}** (div fails **{mc_div_fail}**)\n"
        f"- max\\|φ\\| **{mx:.3f}°** p95 **{p95:.3f}°** vs ≤ {lim} → "
        f"**{'PASS' if mc_pass else 'FAIL'}** [SCH]\n"
    )

    d7 = worst_ilo * 1e3 <= D7_MA + 0.05
    if not d7:
        fails.append(f"D7 {worst_ilo*1e3:.2f}")
    lines.append(
        f"\n### D7\n\nI_LO worst **{worst_ilo*1e3:.2f} mA** "
        f"(VCO {VCO_TYP*1e3:.2f} + PLL {PLL_HAND*1e3:.1f} [SCH+HAND]) → "
        f"**{'PASS' if d7 else 'FAIL'}**\n"
    )
    return fails, worst_ilo


def run_floors(lines):
    lines.append("\n## Floors [SCH + PEX-RC×HAND]\n\n")
    setup(False)
    results = {}
    for band in ("uhf", "vhf"):
        cy = SP.johnson_ck_rescaled(band, W_SCALE) * 1e-15
        f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
        f_lo = f_vco / (8 if band == "uhf" else 24)
        print(f"FLOOR {band} Cy={cy*1e15:.1f}", flush=True)
        rows = []
        try:
            for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
                m = fn(band, f_vco, SN.CORNER)
                m["stage"] = fn.__name__
                if m.get("ok"):
                    rows.append(m)
            SN.C_CK = cy
            for fn in (SN.stage_converter, SN.stage_logic):
                m = fn(band, f_vco, SN.CORNER)
                m["stage"] = fn.__name__
                if m.get("ok"):
                    rows.append(m)
            L_sum, parts = SN.sum_to_lo(rows, f_lo)
        except Exception as e:
            L_sum, parts = float("nan"), []
            print(f"  FLOOR EXC {e}", flush=True)
        tgt = UHF_FLOOR if band == "uhf" else VHF_FLOOR
        gate = "PASS" if (L_sum == L_sum and L_sum <= tgt) else "FAIL"
        lines.append(f"### {band.upper()} Cy={cy*1e15:.1f} fF\n\n")
        lines.append("| Stage | L@f_out | L→LO |\n|---|---:|---:|\n")
        for name, Lm, Llo, jit in parts:
            lines.append(f"| {name} | {Lm:.1f} | {Llo:.1f} |\n")
        lines.append(
            f"\nSummed **{L_sum:.1f}** vs ≤ {tgt:.0f} → **{gate}** [SCH]\n\n"
        )
        results[band] = (L_sum, gate)
    return results


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    setup(False)
    loads = {
        "uhf": load_lumped("lo_uhf_top"),
        "vhf": load_lumped("lo_vhf_top"),
    }
    lines = [
        "# Johnson sz3 converter-driven tree (no local ckbuf) [SCH + π-RC]\n\n",
        f"- TSPC **sz=3** (W×1.5); LOCAL_CKBUF=False.\n",
        f"- x_clk C = extracted Johnson × {W_SCALE} [PEX-RC×HAND].\n",
        f"- UHF Cy≈{SP.johnson_ck_rescaled('uhf', W_SCALE):.1f} fF, "
        f"VHF≈{SP.johnson_ck_rescaled('vhf', W_SCALE):.1f} fF.\n",
        "- Phase C / R from band-top lumped PEX [PEX-RC].\n",
        "- MC division failures = gate failures.\n",
        f"- D7 ≤ {D7_MA:.0f} mA on measured I_LO "
        f"(VCO {VCO_TYP*1e3:.2f} + PLL {PLL_HAND*1e3:.1f} [HAND] unchanged).\n\n",
    ]
    all_fails = {}
    for band in ("uhf", "vhf"):
        fails, _ = run_band(band, loads[band], lines)
        all_fails[band] = fails

    floors = run_floors(lines)
    for band, (L, g) in floors.items():
        if g != "PASS":
            all_fails.setdefault(band, []).append(f"floor {L:.1f}")

    lines.append("\n## Gate\n\n")
    any_fail = False
    for band, fails in all_fails.items():
        if fails:
            any_fail = True
            lines.append(f"- **{band.upper()} FAIL**: {', '.join(fails)}\n")
        else:
            lines.append(f"- **{band.upper()} PASS**\n")
    if any_fail:
        lines.append(
            "\nNext: smallest shared local-buffer option for failing band(s).\n"
        )

    path = os.path.join(OUT, "summary_johnson_sz3_nobuf.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("JOHNSON_SZ3_" + ("FAIL" if any_fail else "PASS"), flush=True)
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
