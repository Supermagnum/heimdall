#!/usr/bin/env python3
"""P2.7.4d follow-up — MC TB check, series-R π inject, slow-corner Cy budget.

Method [PEX-RC lumped]:
  Per net with wiring C and first-hop R: a π section
    driver-side C/2 — R_series — load-side C/2
  where R_series is Magic first-hop stub R and C is substrate+coupling wiring C.
  Applied on x_clk (converter / Johnson clock), LO phase outs, and buffer
  ckp/ckn (leaf C; R from leaf PEX if present else R=0 with C-only noted).

MC 0/20 was at ss / 125 °C / V_min=1.181 V (same as the failing corner).
This run: 5 MC at tt / 27 °C / 1.20 V; then tt + ss divide with π-RC;
then Cy sweep at ss/125/Vmin and ff/−40 with R.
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

V_MIN = 1.181
V_MAX = 1.208
BUF_CK_FF = 16.1  # lo_buffer max(ckp,ckn) wiring [PEX-RC] — prior leaf gate
# Buffer leaf had no extresist; use HAND stub from comparable M1 escape [HAND]
BUF_CK_R = 40.0
IQ_MAX = 0.46
PHASE8_MAX = 1.0
MC_N_TT = 5
D7_MA = 10.0


def load_lumped(cell: str) -> dict:
    path = os.path.join(LAY, f"pex_lumped_{cell}.json")
    return json.load(open(path))


def pi_section(tag: str, node: str, c_ff: float, r_ohm: float | None) -> str:
    """π RC: C/2 to gnd on both sides of series R [PEX-RC lumped].

    If R is missing/0: single C to gnd (C-only fallback, tagged).
    Intermediate node: {node}_pi_{tag}
    """
    if c_ff is None or c_ff <= 0:
        return ""
    c2 = c_ff / 2.0
    if r_ohm is None or not (r_ohm == r_ohm) or r_ohm <= 0:
        return f"c_{tag} ({node} 0) capacitor c={c_ff:.4f}f\n"
    mid = f"{node}_pi_{tag}"
    return (
        f"c_{tag}_a ({node} 0) capacitor c={c2:.4f}f\n"
        f"r_{tag} ({node} {mid}) resistor r={r_ohm:.4f}\n"
        f"c_{tag}_b ({mid} 0) capacitor c={c2:.4f}f\n"
    )


def inject_pi_rc(path: str, cy_ff: float, cy_r: float | None,
                 phase_c: dict[str, float], phase_r: dict[str, float | None],
                 c_ck_ff: float | None = None, r_ck: float | None = None,
                 replace_cpl: bool = True) -> str:
    """Insert π-RC loads before control. Optionally strip sch cpl stubs."""
    text = open(path).read()
    if "cy_pi_xclk" in text or "c_xclk_a" in text or "c_cy_a" in text:
        return "already"
    if replace_cpl:
        text = re.sub(r"^cpl\d+ .*capacitor c=\S+\n", "", text, flags=re.M)
    parts = [pi_section("cy", "x_clk", cy_ff, cy_r)]
    for i, (n, c) in enumerate(sorted(phase_c.items())):
        r = phase_r.get(n)
        parts.append(pi_section(f"lo{i}", n, c, r))
    if c_ck_ff is not None and c_ck_ff > 0:
        parts.append(pi_section("ckp", "ckp", c_ck_ff, r_ck))
        parts.append(pi_section("ckn", "ckn", c_ck_ff, r_ck))
    inj = "".join(parts)
    low = text.lower()
    i = low.find("\ncontrol\n")
    if i < 0:
        i = low.find("\ncontrol ")
    if i < 0:
        raise RuntimeError(f"no control block in {path}")
    open(path, "w").write(text[: i + 1] + inj + text[i + 1 :])
    return inj


def one(band, corner, f, L, cy_ff=None, tag="", with_ck=True, rng=None):
    cname, mos, vdd, temp = corner
    cy = L["cy_ff"] if cy_ff is None else cy_ff
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_rc{tag}")
    phase_r = {p: L["r_series_ohm"].get(p) for p in L["phase_c_ff"]}
    inject_pi_rc(
        path, cy, L["r_series_ohm"].get("x_clk"),
        L["phase_c_ff"], phase_r,
        BUF_CK_FF if with_ck else None,
        BUF_CK_R if with_ck else None)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    return r, d, path


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0)
    uhf = load_lumped("lo_uhf_top")
    vhf = load_lumped("lo_vhf_top")
    loads = {"uhf": uhf, "vhf": vhf}

    lines = [
        "# P2.7.4d follow-up — MC TB, π-RC inject, slow-corner budget "
        "[SCH + PEX-RC]\n\n",
        "## Method\n\n",
        "- Prior MC 0/20: corner **ss**, mos_ss, **V_min = 1.181 V**, "
        "**T = 125 °C**, f = UHF 3.84 / VHF 4.20 GHz; failure mode = "
        "**no valid LO edges / divide FAIL** (max|φ| = 999° sentinel) "
        "same as the deterministic ss case [SCH+PEX-RC prior].\n",
        "- π-RC per net: C/2 — R_firsthop — C/2 on `x_clk`, LO phases; "
        "ckp/ckn use leaf C **16.1 fF** and R **40 Ω** [PEX-RC/HAND] "
        "(top-level ckp/ckn unbound; buffer leaf extresist not run).\n",
        "- Sch `cpl*` mixer stubs stripped when injecting phase C "
        "(replace, not double-count) [SCH].\n\n",
    ]

    # --- 1. MC at tt ---
    lines += [
        "## 1. Monte Carlo TB check N=5 at tt / 27 °C / 1.20 V "
        "[SCH + PEX-RC π-RC]\n\n",
        "| Band | f | pass | mean/σ/max ° | lim | gate |\n",
        "|---|---:|---|---|---:|---|\n",
    ]
    mc_out = {}
    rng = np.random.default_rng(7)
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX)):
        L = loads[band]
        corner = ("tt", "mos_tt", 1.20, 27)
        phs, n_ok = [], 0
        for i in range(MC_N_TT):
            print(f"MC_TT {band} {i}", flush=True)
            try:
                r, _, _ = one(band, corner, f, L, tag=f"_mctt{i}", rng=rng)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                phs.append(float(r["max_phase_err"]))
                n_ok += int(ok)
            except Exception as e:
                phs.append(float("nan"))
                print(f"  EXC {e}", flush=True)
        arr = np.array(phs, dtype=float)
        ok_ph = arr[np.isfinite(arr)]
        mean = float(ok_ph.mean()) if len(ok_ph) else float("nan")
        std = float(ok_ph.std()) if len(ok_ph) else float("nan")
        mx = float(ok_ph.max()) if len(ok_ph) else float("nan")
        gate = "PASS" if n_ok == MC_N_TT else "FAIL"
        lines.append(
            f"| {band} | {f/1e9:.2f} | {n_ok}/{MC_N_TT} | "
            f"{mean:.3f}/{std:.3f}/{mx:.3f} | {lim:.2f} | **{gate}** |\n"
        )
        mc_out[band] = dict(n_ok=n_ok, mean=mean, std=std, max=mx, gate=gate)
        print(f"MC_TT {band} {n_ok}/{MC_N_TT} {gate}", flush=True)
    lines.append(
        "\nIf tt MC PASS while ss MC was 0/20, the prior MC fail is the "
        "**ss corner / Cy load**, not a TB race [SCH].\n\n"
    )

    # --- 2. tt + ss divide with π-RC at measured Cy ---
    lines += [
        "## 2. Division with π-RC at measured Cy [SCH + PEX-RC]\n\n",
        "| Band | Corner | f | Cy fF | divide | max\\|φ\\| ° | duty | gate |\n",
        "|---|---|---:|---:|---|---:|---|---|\n",
    ]
    div_rows = []
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX), ("vhf", 4.20e9, PHASE8_MAX),
                         ("uhf", 3.20e9, IQ_MAX), ("vhf", 3.12e9, PHASE8_MAX)):
        L = loads[band]
        for cname, mos, vdd, temp in (
            ("tt", "mos_tt", 1.20, 27),
            ("ss", "mos_ss", V_MIN, 125),
        ):
            print(f"DIV {band} {cname} {f/1e9:.2f}", flush=True)
            try:
                r, _, _ = one(band, (cname, mos, vdd, temp), f, L,
                              tag=f"_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"])
                mpe = float(r["max_phase_err"])
                dmin, dmax = r.get("duty_min"), r.get("duty_max")
                ds = (f"{dmin:.1f}/{dmax:.1f}"
                      if dmin is not None else "—")
                gate = ("PASS" if ok and mpe <= lim + 0.05 else "FAIL")
            except Exception as e:
                ok, mpe, ds, gate = False, float("nan"), "—", "FAIL"
                print(f"  EXC {e}", flush=True)
            lines.append(
                f"| {band} | {cname}/"
                f"{'1.20' if cname=='tt' else f'{V_MIN:.3f}'}/"
                f"{temp} | {f/1e9:.2f} | {L['cy_ff']:.2f} | "
                f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | {ds} | "
                f"**{gate}** |\n"
            )
            div_rows.append(dict(
                band=band, corner=cname, f=f, cy=L["cy_ff"],
                ok=ok, mpe=mpe, gate=gate))

    # --- 3. Slow-corner Cy sweep with R (ascending; stop on FAIL) ---
    lines += [
        "\n## 3. Slow-corner clock-load budget with π-RC "
        "[SCH + PEX-RC]\n\n",
        "Sweep Cy on x_clk (phase C/R kept at measured). "
        "ss / 125 °C / V_min and ff / −40 °C / V_max; high band-edge f. "
        "Ascending; stop at first FAIL.\n\n",
        "| Band | Corner | f | Cy fF | divide | max\\|φ\\| | gate |\n",
        "|---|---|---:|---:|---|---:|---|\n",
    ]
    sweep_cy = {
        "uhf": [50, 75, 100, 125, 150, 175, 200, 219.24, 240],
        "vhf": [50, 100, 150, 200, 250, 300, 330.60, 400],
    }
    budget_clean = {}
    for band in ("uhf", "vhf"):
        L = loads[band]
        lim = IQ_MAX if band == "uhf" else PHASE8_MAX
        f_hi = 3.84e9 if band == "uhf" else 4.20e9
        for cname, mos, vdd, temp in (
            ("ss", "mos_ss", V_MIN, 125),
            ("ff_m40", "mos_ff", V_MAX, -40),
        ):
            max_pass = 0.0
            for cy in sweep_cy[band]:
                print(f"BUD {band} {cname} {cy}", flush=True)
                try:
                    r, _, _ = one(
                        band, (cname, mos, vdd, temp), f_hi, L,
                        cy_ff=cy, tag=f"_bud{cname}_{cy:.0f}")
                    ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                    mpe = float(r["max_phase_err"])
                    gate = "PASS" if ok else "FAIL"
                except Exception as e:
                    ok, mpe, gate = False, float("nan"), "FAIL"
                    print(f"  EXC {e}", flush=True)
                lines.append(
                    f"| {band} | {cname} | {f_hi/1e9:.2f} | {cy:.2f} | "
                    f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | "
                    f"**{gate}** |\n"
                )
                if ok:
                    max_pass = cy
                else:
                    break
            measured = L["cy_ff"]
            margin = max_pass - measured
            g = "PASS" if measured <= max_pass + 0.05 else "FAIL"
            lines.append(
                f"\n- **{band} {cname}**: max PASS Cy = **{max_pass:.2f} fF**; "
                f"measured **{measured:.2f} fF**; Δ = **{margin:+.2f} fF** "
                f"→ **{g}** [SCH+PEX-RC]\n\n"
            )
            budget_clean.setdefault(band, {})[cname] = dict(
                max_pass=max_pass, measured=measured, margin=margin, gate=g)

    # --- 4. Fix options (no implement) ---
    lines += [
        "\n## 4. Fix options (not implemented) [HAND/SCH]\n\n",
        "CKDRV=2 lowered the UHF tt Cy limit (250→208 fF budget with /1.20) "
        "because the stronger converter increases self-loading / duty "
        "distortion on the UHF Johnson path: at Cy=327 fF CKDRV=2, "
        "max|φ| blew to 175° while floor still PASS "
        "(`summary_yload_sweep_ckdrv2.txt` [SCH]). VHF Cy limit was not "
        "helped. Keep CKDRV=1 unless a new ss sweep shows otherwise.\n\n",
        "| Band | option | plan / estimate | extra I vs D7 | phase risk | "
        "note |\n",
        "|---|---|---|---:|---|---|\n",
    ]
    # Rough HAND estimates for options
    for band in ("uhf", "vhf"):
        meas = loads[band]["cy_ff"]
        ss_max = budget_clean[band]["ss"]["max_pass"]
        need = max(0.0, meas - ss_max)
        # (a) shorter tree: cut need fF
        lines.append(
            f"| {band} | (a) shorter clock tree | cut ≥ **{need:.0f} fF** "
            f"wiring (and R) on x_clk; plan: fold converter→Johnson, "
            f"widen M2, shorten spine ≈ "
            f"{need/0.2:.0f} µm×1 µm M2 @ ~0.2 fF/µm [HAND] | ~0 | "
            f"low if match kept | layout rework |\n"
        )
        # (b) local buffers
        i_buf = 0.15e-3 if band == "uhf" else 0.10e-3  # per group HAND
        n_grp = 4 if band == "uhf" else 8
        i_extra = i_buf * n_grp
        lines.append(
            f"| {band} | (b) local ck buffers / FF group | "
            f"{n_grp}× ~{i_buf*1e3:.2f} mA buffers near latches; "
            f"skew [HAND] ~1–3 ps; φ impact small if matched | "
            f"**+{i_extra*1e3:.2f}** mA | skew→φ | area + current |\n"
        )
        # (c) stronger converter
        di = 0.256e-3 if band == "uhf" else 0.187e-3  # from ckdrv2 table
        lines.append(
            f"| {band} | (c) stronger converter (CKDRV=2) | "
            f"known: UHF tt budget **drops** 250→208 fF [SCH]; "
            f"ss benefit unproven until re-swept with R | "
            f"**+{di*1e3:.2f}** mA | UHF φ risk | not preferred |\n"
        )

    # Recommend
    uhf_need = budget_clean["uhf"]["ss"]["margin"]
    vhf_need = budget_clean["vhf"]["ss"]["margin"]
    lines += [
        "\n### Recommendation [HAND]\n\n",
        "**Primary: (a) shorter clock tree** on any band whose measured Cy "
        f"exceeds ss max (UHF Δ={uhf_need:+.1f} fF, VHF Δ={vhf_need:+.1f} fF), "
        "plus **VHF leaf Johnson true-phase matching** (deferred condition "
        "met; φ 1.071° at tt). Local buffers (b) only if tree cut cannot "
        "reach ss max without floorplan break. Do **not** lead with CKDRV=2 "
        "(c) given the UHF tt regression [SCH].\n",
        "D7 headroom today ≈ 10 − 9.15 = **0.85 mA** (VHF prior) — (b) at "
        "8×0.10 mA would consume most of it [HAND].\n\n",
        "**Stop for owner** — do not implement until chosen.\n",
    ]

    path = os.path.join(OUT, "summary_p274d_rc_budget.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "p274d_rc_budget.json"), "w").write(json.dumps(dict(
        mc_tt=mc_out, div=div_rows, budget=budget_clean,
        loads={k: {"cy": v["cy_ff"], "r_xclk": v["r_series_ohm"].get("x_clk")}
               for k, v in loads.items()},
    ), indent=2))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
