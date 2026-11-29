#!/usr/bin/env python3
"""P2.7.4e — local ckbuf sch with split trunk / branch π-RC [SCH + PEX-RC + HAND].

Does not inject measured band-top Cy on x_clk (that was 9aa3c8e, not accepted).
"""
from __future__ import annotations

import json
import math
import os
import re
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

V_MIN, V_MAX = 1.181, 1.208
IQ_MAX, PHASE8_MAX = 0.46, 1.0
MC_N = 20
D7_MA = 10.0

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQ = {"uhf": [3.20e9, 3.84e9], "vhf": [3.12e9, 4.20e9]}


def load_lumped(cell):
    return json.load(open(os.path.join(LAY, f"pex_lumped_{cell}.json")))


def inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0):
    text = open(path).read()
    if "c_cy_a" in text or "c_trk_a" in text:
        return
    text = re.sub(r"^cpl\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^cr\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^crb\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    parts = [RC.pi_section(
        "trk", "x_clk", split["trunk"]["c_trunk"] * trunk_scale,
        split["trunk"]["r_ohm"])]
    for i, (n, c) in enumerate(sorted(L["phase_c_ff"].items())):
        parts.append(RC.pi_section(
            f"lo{i}", n, c, L["r_series_ohm"].get(n)))
    parts.append(RC.pi_section("ckp", "ckp", RC.BUF_CK_FF, RC.BUF_CK_R))
    parts.append(RC.pi_section("ckn", "ckn", RC.BUF_CK_FF, RC.BUF_CK_R))
    present = text
    for loc in split["local"]:
        net = loc["net"]
        if f"({net} " in present or f" {net} " in present or f" {net})" in present:
            tag = net.replace("x_ck_", "lc")
            parts.append(RC.pi_section(
                tag, net, loc["c_ff"] * local_scale, loc["r_ohm"]))
    inj = "".join(parts)
    i = text.lower().find("\ncontrol\n")
    open(path, "w").write(text[: i + 1] + inj + text[i + 1 :])


def one(band, corner, f, L, split, tag="", trunk_scale=1.0, local_scale=1.0,
        rng=None):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_s{tag}")
    inject_split(path, L, split, trunk_scale, local_scale)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    return r, d


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.LOCAL_CKBUF = True
    splits = {"uhf": SP.split_band("uhf"), "vhf": SP.split_band("vhf")}
    loads = {"uhf": load_lumped("lo_uhf_top"), "vhf": load_lumped("lo_vhf_top")}

    tab = SP.table_md()
    open(os.path.join(OUT, "summary_p274e_load_split.txt"), "w").write(tab)

    lines = [
        "# P2.7.4e — split-load local ckbuf sch [SCH + PEX-RC + HAND]\n\n",
        "- Cell: inv **1/2 → 2/4 µm** non-inverting on `vdg` [SCH].\n",
        "- UHF groups: f1 | f2 | (r0,r1) | (r2,r3).\n",
        "- VHF groups: f1..f4 | (rka,rkb) ×4.\n",
        f"- Trunk: UHF **{splits['uhf']['trunk']['c_trunk']:.2f} fF**, "
        f"VHF **{splits['vhf']['trunk']['c_trunk']:.2f} fF** "
        f"(not 219 / 331 fF).\n\n",
        tab,
    ]

    lines += [
        "## Corners [SCH + PEX-RC π-RC + HAND trunk]\n\n",
        "| Band | Corner | f | divide | max\\|φ\\| | duty | gate |\n",
        "|---|---|---:|---|---:|---|---|\n",
    ]
    fails = 0
    fail_notes = []
    for band in ("uhf", "vhf"):
        lim = IQ_MAX if band == "uhf" else PHASE8_MAX
        L, S = loads[band], splits[band]
        for cname, mos, vdd, temp in CORNERS:
            for f in FREQ[band]:
                print(f"CORNER {band} {cname} {f/1e9:.2f}", flush=True)
                try:
                    r, _ = one(band, (cname, mos, vdd, temp), f, L, S,
                               tag=f"_{cname}_{f/1e9:.2f}")
                    ok = bool(r["ok"])
                    mpe = float(r["max_phase_err"])
                    ds = (f"{r['duty_min']:.1f}/{r['duty_max']:.1f}"
                          if r.get("duty_min") is not None else "—")
                    gate = ("PASS" if ok and mpe <= lim + 0.05 else "FAIL")
                except Exception as e:
                    ok, mpe, ds, gate = False, float("nan"), "—", "FAIL"
                    print(f"  EXC {e}", flush=True)
                if gate != "PASS":
                    fails += 1
                    fail_notes.append(f"{band} {cname} {f/1e9:.2f} GHz")
                lines.append(
                    f"| {band} | {cname} | {f/1e9:.2f} | "
                    f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | {ds} | "
                    f"**{gate}** |\n"
                )

    lines += [
        "\n## ±30 % local buffer load (all branches) ss / 125 / V_min\n\n",
        "| Band | f | scale | divide | max\\|φ\\| | gate |\n",
        "|---|---:|---:|---|---:|---|\n",
    ]
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L, S = loads[band], splits[band]
        results = []
        for sc in (0.70, 1.00, 1.30):
            print(f"MONO-LOC {band} {sc}", flush=True)
            try:
                r, _ = one(band, ("ss", "mos_ss", V_MIN, 125), f, L, S,
                           tag=f"_ml{sc:.2f}", local_scale=sc)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                mpe = float(r["max_phase_err"])
            except Exception as e:
                ok, mpe = False, float("nan")
                print(f"  EXC {e}", flush=True)
            gate = "PASS" if ok else "FAIL"
            if not ok:
                fails += 1
                fail_notes.append(f"{band} local×{sc}")
            results.append(ok)
            lines.append(
                f"| {band} | {f/1e9:.2f} | {sc:.2f} | "
                f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | **{gate}** |\n"
            )
        if results[1] and not (results[0] and results[2]):
            lines.append(f"- {band}: mid PASS, edge FAIL [SCH]\n")

    lines += [
        "\n## ±30 % trunk load ss / 125 / V_min\n\n",
        "| Band | f | scale | divide | max\\|φ\\| | gate |\n",
        "|---|---:|---:|---|---:|---|\n",
    ]
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L, S = loads[band], splits[band]
        results = []
        for sc in (0.70, 1.00, 1.30):
            print(f"MONO-TRK {band} {sc}", flush=True)
            try:
                r, _ = one(band, ("ss", "mos_ss", V_MIN, 125), f, L, S,
                           tag=f"_mt{sc:.2f}", trunk_scale=sc)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                mpe = float(r["max_phase_err"])
            except Exception as e:
                ok, mpe = False, float("nan")
                print(f"  EXC {e}", flush=True)
            gate = "PASS" if ok else "FAIL"
            if not ok:
                fails += 1
                fail_notes.append(f"{band} trunk×{sc}")
            results.append(ok)
            lines.append(
                f"| {band} | {f/1e9:.2f} | {sc:.2f} | "
                f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | **{gate}** |\n"
            )
        if results[1] and not (results[0] and results[2]):
            lines.append(f"- {band}: trunk mid PASS, edge FAIL [SCH]\n")

    lines += [
        f"\n## Monte Carlo N={MC_N} ss / 125 / V_min [SCH+PEX-RC+HAND]\n\n",
        "| Band | pass | mean/σ/max ° | lim | gate |\n",
        "|---|---|---|---:|---|\n",
    ]
    rng = np.random.default_rng(11)
    mc_share = 0.51
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L, S = loads[band], splits[band]
        phs, n_ok = [], 0
        for i in range(MC_N):
            print(f"MC {band} {i}", flush=True)
            try:
                r, _ = one(band, ("ss", "mos_ss", V_MIN, 125), f, L, S,
                           tag=f"_mc{i}", rng=rng)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                phs.append(float(r["max_phase_err"]))
                n_ok += int(ok)
            except Exception as e:
                phs.append(float("nan"))
                print(f"  EXC {e}", flush=True)
        arr = np.array(phs, dtype=float)
        okp = arr[np.isfinite(arr)]
        mean = float(okp.mean()) if len(okp) else float("nan")
        std = float(okp.std()) if len(okp) else float("nan")
        mx = float(okp.max()) if len(okp) else float("nan")
        lin = mean + mc_share
        rss = math.sqrt(mean * mean + mc_share * mc_share)
        gate = ("PASS" if n_ok == MC_N and mx <= lim + 0.05 else "FAIL")
        if gate != "PASS":
            fails += 1
            fail_notes.append(f"{band} MC")
        lines.append(
            f"| {band} | {n_ok}/{MC_N} | {mean:.3f}/{std:.3f}/{mx:.3f} | "
            f"{lim:.2f} | **{gate}** |\n"
        )
        lines.append(
            f"  - linear mean+0.51° = **{lin:.3f}°**; RSS = **{rss:.3f}°** "
            f"[SCH+PEX-RC]\n"
        )

    lines += ["\n## Current vs D7 [SCH+PEX-RC+HAND]\n\n"]
    for band, f in (("uhf", 3.84e9), ("vhf", 4.20e9)):
        L, S = loads[band], splits[band]
        print(f"I {band}", flush=True)
        r, d = one(band, ("ss", "mos_ss", V_MIN, 125), f, L, S, tag="_icur")
        ib = CUR.mean_flow(d, "vbufs")
        ic = CUR.mean_flow(d, "vdvs")
        iv = CUR.mean_flow(d, "vcvs")
        ig = CUR.mean_flow(d, "vdgs")
        i_lo = ib + ic + iv + ig
        total = i_lo + CUR.VCO_TYP + CUR.PLL_HAND
        gate = "PASS" if total * 1e3 <= D7_MA + 0.05 else "FAIL"
        if gate != "PASS":
            fails += 1
        lines.append(
            f"- {band} ss: buf/cml/conv/logic "
            f"{ib*1e3:.3f}/{ic*1e3:.3f}/{iv*1e3:.3f}/{ig*1e3:.3f} mA "
            f"+ VCO/PLL → **{total*1e3:.2f} mA** vs ≤ {D7_MA:.0f} "
            f"(div {'OK' if r['ok'] else 'FAIL'}) → **{gate}** [SCH/HAND]\n"
        )

    lines += [f"\n## Gate tally: **{fails}** fails\n"]
    if fail_notes:
        lines.append("- Failed cases: " + ", ".join(fail_notes) + ".\n")
        lines.append(
            "\nIf divide fails at ss high-f: larger ckbuf (2/4→4/8), "
            "fewer FF per group, or a shorter spine than "
            f"{SP.SPINE_UHF_UM:.0f}/{SP.SPINE_VHF_UM:.0f} µm.\n"
        )
        lines.append(
            "\n**STOP for owner** — do not continue to layout.\n"
        )
    path = os.path.join(OUT, "summary_p274e_split_sch.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
