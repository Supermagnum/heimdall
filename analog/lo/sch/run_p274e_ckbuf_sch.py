#!/usr/bin/env python3
"""P2.7.4e — local ckbuf sch checks with π-RC [SCH + PEX-RC].

Grouping [SCH]:
  UHF: 4 buffers — f1 | f2 | (r0,r1) | (r2,r3)
  VHF: 8 buffers — f1..f4 | (r1a,r1b)..(r4a,r4b)

Pass: divide all corners; ±30 % C on each local ck net monotonic;
UHF I/Q ≤ 0.46°; VHF 8-ph ≤ ≈ 1° (+ MC); D7 ≤ 10 mA worst corner.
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


def local_ck_nets(band: str) -> list[str]:
    if band == "uhf":
        return ["x_ck_f1", "x_ck_f2", "x_ck_r01", "x_ck_r23"]
    return [f"x_ck_f{k}" for k in range(1, 5)] + [f"x_ck_r{k}" for k in range(1, 5)]


def inject_pi_and_local(path, L, cy_scale=1.0, local_scale=1.0):
    """π-RC on x_clk + phases + ckp/ckn; optional ±% C on local ck nets."""
    text = open(path).read()
    if "c_cy_a" in text or "c_cf1_a" in text:
        return
    text = re.sub(r"^cpl\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^cr\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    text = re.sub(r"^crb\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    cy = L["cy_ff"] * cy_scale
    parts = [RC.pi_section("cy", "x_clk", cy, L["r_series_ohm"].get("x_clk"))]
    for i, (n, c) in enumerate(sorted(L["phase_c_ff"].items())):
        parts.append(RC.pi_section(
            f"lo{i}", n, c, L["r_series_ohm"].get(n)))
    parts.append(RC.pi_section("ckp", "ckp", RC.BUF_CK_FF, RC.BUF_CK_R))
    parts.append(RC.pi_section("ckn", "ckn", RC.BUF_CK_FF, RC.BUF_CK_R))
    # Local buffer output C: HAND 15 fF × scale (TSPC ck + stub) [HAND]
    C_LOC = 15.0
    band = "uhf" if "x_ck_r01" in text or "x_p0" in text else "vhf"
    # detect from path tag later — pass nets explicitly via env of text
    for net in ("x_ck_f1", "x_ck_f2", "x_ck_f3", "x_ck_f4",
                "x_ck_r01", "x_ck_r23",
                "x_ck_r1", "x_ck_r2", "x_ck_r3", "x_ck_r4"):
        if f"({net} " in text or f" {net} " in text or f" {net})" in text:
            tag = net.replace("x_ck_", "lc")
            parts.append(RC.pi_section(
                tag, net, C_LOC * local_scale, 5.0))  # short stub R [HAND]
    inj = "".join(parts)
    i = text.lower().find("\ncontrol\n")
    open(path, "w").write(text[: i + 1] + inj + text[i + 1 :])


def one(band, corner, f, L, tag="", cy_scale=1.0, local_scale=1.0, rng=None):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_e{tag}")
    inject_pi_and_local(path, L, cy_scale, local_scale)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    return r, d


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    # Ensure LOCAL_CKBUF on
    C.L2.LOCAL_CKBUF = True
    uhf, vhf = load_lumped("lo_uhf_top"), load_lumped("lo_vhf_top")
    loads = {"uhf": uhf, "vhf": vhf}

    lines = [
        "# P2.7.4e — local ckbuf sch + π-RC [SCH + PEX-RC]\n\n",
        "## Grouping\n\n",
        "- **UHF (4):** `cf1`→f1, `cf2`→f2, `cr01`→(r0,r1), `cr23`→(r2,r3)\n",
        "- **VHF (8):** `cf1..cf4`→f1..f4; `cr1..cr4`→(rka,rkb) each\n",
        "- Cell: inv 1/2 → inv 2/4 µm non-inverting on `vdg` [SCH]\n\n",
    ]

    # --- corners ---
    lines += [
        "## Corners [SCH + PEX-RC π-RC]\n\n",
        "| Band | Corner | f | divide | max\\|φ\\| | duty | gate |\n",
        "|---|---|---:|---|---:|---|---|\n",
    ]
    fails = 0
    for band in ("uhf", "vhf"):
        lim = IQ_MAX if band == "uhf" else PHASE8_MAX
        L = loads[band]
        for cname, mos, vdd, temp in CORNERS:
            for f in FREQ[band]:
                print(f"CORNER {band} {cname} {f/1e9:.2f}", flush=True)
                try:
                    r, _ = one(band, (cname, mos, vdd, temp), f, L,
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
                lines.append(
                    f"| {band} | {cname} | {f/1e9:.2f} | "
                    f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | {ds} | "
                    f"**{gate}** |\n"
                )

    # --- ±30 % local load monotonicity at ss ---
    lines += [
        "\n## ±30 % local-ck load at ss / 125 / V_min [SCH+PEX-RC]\n\n",
        "| Band | f | scale | divide | max\\|φ\\| | gate |\n",
        "|---|---:|---:|---|---:|---|\n",
    ]
    mono_ok = True
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L = loads[band]
        results = []
        for sc in (0.70, 1.00, 1.30):
            print(f"MONO {band} {sc}", flush=True)
            try:
                r, _ = one(band, ("ss", "mos_ss", V_MIN, 125), f, L,
                           tag=f"_m{sc:.2f}", local_scale=sc)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                mpe = float(r["max_phase_err"])
            except Exception as e:
                ok, mpe = False, float("nan")
                print(f"  EXC {e}", flush=True)
            gate = "PASS" if ok else "FAIL"
            if not ok:
                mono_ok = False
                fails += 1
            results.append(ok)
            lines.append(
                f"| {band} | {f/1e9:.2f} | {sc:.2f} | "
                f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | **{gate}** |\n"
            )
        # monotonic: all three pass (gate) — divide must not flip fail at mid
        if results[1] and not (results[0] and results[2]):
            lines.append(
                f"- {band}: mid PASS but edge FAIL — note non-monotonic "
                f"margin [SCH]\n"
            )

    # --- MC ---
    lines += [
        f"\n## Monte Carlo N={MC_N} ss / 125 / V_min [SCH+PEX-RC]\n\n",
        "| Band | pass | mean/σ/max ° | lim | gate |\n",
        "|---|---|---|---:|---|\n",
    ]
    rng = np.random.default_rng(11)
    mc_share = 0.51
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L = loads[band]
        phs, n_ok = [], 0
        for i in range(MC_N):
            print(f"MC {band} {i}", flush=True)
            try:
                r, _ = one(band, ("ss", "mos_ss", V_MIN, 125), f, L,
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
        lines.append(
            f"| {band} | {n_ok}/{MC_N} | {mean:.3f}/{std:.3f}/{mx:.3f} | "
            f"{lim:.2f} | **{gate}** |\n"
        )
        lines.append(
            f"  - linear mean+0.51° = **{lin:.3f}°**; RSS = **{rss:.3f}°** "
            f"[SCH+PEX-RC]\n"
        )

    # --- D7 worst (VHF ss) ---
    lines += ["\n## Current vs D7 [SCH+PEX-RC]\n\n"]
    for band, f, cname, mos, vdd, temp in (
        ("uhf", 3.84e9, "ss", "mos_ss", V_MIN, 125),
        ("vhf", 4.20e9, "ss", "mos_ss", V_MIN, 125),
    ):
        L = loads[band]
        print(f"I {band}", flush=True)
        r, d = one(band, (cname, mos, vdd, temp), f, L, tag="_icur")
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
    if fails:
        lines.append(
            "\n**STOP for owner** — D7 or phase/divide gate failed; "
            "do not continue to layout.\n"
        )
    path = os.path.join(OUT, "summary_p274e_ckbuf_sch.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
