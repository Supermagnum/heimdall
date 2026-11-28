#!/usr/bin/env python3
"""P2.7.4d — divider post-layout checks on lumped PEX [SCH + PEX-RC lumped].

Injects measured band-top Cy and LO-phase wiring C into the sch inventory
netlist (circuit.py / run_equiv). Corners: tt/ss/ff × −40/27/125 °C with
V_min 1.181 V / V_max 1.208 V. Phase errors are from simulated edges (not
the 50 ps HAND gate).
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
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_stage_noise_pex as PEXN  # noqa: E402

V_MIN = 1.181
V_MAX = 1.208
IQ_MAX = 0.46
PHASE8_MAX = 1.0
MC_SHARE = 0.51  # ° prior MC share [SCH] — used for linear/RSS reporting
D7_MA = 10.0
UHF_FLOOR = -151.0
VHF_FLOOR = -151.0  # ≤ −150 with ≈ 1 dB margin [PROP]
BUF_SWING_MIN = 0.50  # V/side
BUF_CK_FF = 16.1  # lo_buffer max(ckp,ckn) [PEX-RC]
VCO_CML_HAND_FF = 15.0  # assumed in VCO PN +0.5 dB [HAND]

CORNERS = [
    ("tt_m40", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 27),
    ("tt_125", "mos_tt", 1.20, 125),
    ("ss_m40", "mos_ss", V_MIN, -40),
    ("ss_27", "mos_ss", V_MIN, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
    ("ff_27", "mos_ff", V_MAX, 27),
    ("ff_125", "mos_ff", V_MAX, 125),
]
FREQ = {"uhf": [3.20e9, 3.84e9], "vhf": [3.12e9, 4.20e9]}
MC_N = 20


def load_lumped(cell: str) -> dict:
    for path in (
        os.path.join(LAY, f"pex_lumped_{cell}.json"),
        os.path.join(LAY, f"pex_lumped_{cell}", "pex_lumped.json"),
    ):
        if os.path.isfile(path):
            return json.load(open(path))
    raise SystemExit(
        f"missing lumped JSON for {cell}; run run_pex_lumped_bandtops.py first")


def inject_loads(path: str, cy_f: float, phase_c: dict[str, float],
                 c_ck_f: float | None = None) -> None:
    """Insert Cy / LO-phase / optional buffer C before control [SCH+PEX-RC]."""
    text = open(path).read()
    if "cyload_xclk" in text:
        return
    caps = [f"cyload_xclk (x_clk 0) capacitor c={cy_f * 1e15:.4f}f\n"]
    for i, (n, c_ff) in enumerate(sorted(phase_c.items())):
        caps.append(f"clo_{i} ({n} 0) capacitor c={c_ff:.4f}f\n")
    if c_ck_f is not None and c_ck_f > 0:
        caps.append(f"cckp_pex (ckp 0) capacitor c={c_ck_f * 1e15:.4f}f\n")
        caps.append(f"cckn_pex (ckn 0) capacitor c={c_ck_f * 1e15:.4f}f\n")
    inj = "".join(caps)
    low = text.lower()
    i = low.find("\ncontrol\n")
    if i < 0:
        i = low.find("\ncontrol ")
    if i < 0:
        raise RuntimeError(f"no control block in {path}")
    open(path, "w").write(text[: i + 1] + inj + text[i + 1 :])


def one_case(band, cname, mos, vdd, temp, f, cy_ff, phase_c, tag="",
             c_ck_ff=None):
    corner = (cname, mos, vdd, temp)
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, tag=f"_p274d{tag}")
    inject_loads(
        path, cy_ff * 1e-15, phase_c,
        None if c_ck_ff is None else c_ck_ff * 1e-15)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    return r, d


def run_corners(loads: dict) -> tuple[list[str], list[dict], int]:
    lines = [
        "## Function / timing corners [SCH + PEX-RC lumped]\n\n",
        "| Band | Corner | f (GHz) | VDD | T | divide | max\\|φ\\| ° | "
        "duty min/max % | gate |\n",
        "|---|---|---:|---:|---:|---|---:|---|---|\n",
    ]
    rows = []
    fails = 0
    for band in ("uhf", "vhf"):
        L = loads[band]
        lim = IQ_MAX if band == "uhf" else PHASE8_MAX
        for cname, mos, vdd, temp in CORNERS:
            for f in FREQ[band]:
                print(f"CORNER {band} {cname} {f/1e9:.2f}", flush=True)
                try:
                    r, _ = one_case(
                        band, cname, mos, vdd, temp, f,
                        L["cy_ff"], L["phase_c_ff"])
                    ok_div = bool(r["ok"])
                    mpe = float(r["max_phase_err"])
                    dmin, dmax = r.get("duty_min"), r.get("duty_max")
                    ds = (f"{dmin:.1f}/{dmax:.1f}"
                          if dmin is not None and dmax is not None else "—")
                    ok_ph = ok_div and mpe <= lim + 0.05
                    gate = "PASS" if ok_ph else "FAIL"
                except Exception as e:
                    ok_div, mpe, ds, gate = False, float("nan"), "—", "FAIL"
                    print(f"  EXC {e}", flush=True)
                    open(os.path.join(OUT, f"p274d_{band}_{cname}.err"),
                         "w").write(str(e))
                if gate != "PASS":
                    fails += 1
                lines.append(
                    f"| {band} | {cname} | {f/1e9:.2f} | {vdd:.3f} | {temp} | "
                    f"{'OK' if ok_div else 'FAIL'} | {mpe:.3f} | {ds} | "
                    f"**{gate}** |\n"
                )
                rows.append(dict(
                    band=band, corner=cname, f=f, vdd=vdd, temp=temp,
                    ok_div=ok_div, max_phase_err=mpe, gate=gate))
    return lines, rows, fails


def run_fmax(loads: dict) -> tuple[list[str], float | None]:
    lines = ["\n## f_max at ss / 125 °C / V_min [SCH + PEX-RC lumped]\n\n"]
    f_max = None
    L = loads["vhf"]
    for f_ghz in (4.20, 4.50, 4.80, 5.20, 5.60, 6.00):
        f = f_ghz * 1e9
        print(f"FMAX {f_ghz}", flush=True)
        try:
            r, _ = one_case(
                "vhf", "ss", "mos_ss", V_MIN, 125, f,
                L["cy_ff"], L["phase_c_ff"], tag=f"_fm{f_ghz:.2f}")
            ok = bool(r["ok"])
            lines.append(
                f"- {f_ghz:.2f} GHz: {'OK' if ok else 'FAIL'} "
                f"(φ={r['max_phase_err']:.3f}°) [SCH+PEX-RC]\n"
            )
        except Exception as e:
            ok = False
            lines.append(f"- {f_ghz:.2f} GHz: FAIL ({e}) [SCH+PEX-RC]\n")
        if ok:
            f_max = f_ghz
        else:
            break
    lines.append(f"\n**f_max_ss ≈ {f_max} GHz** [SCH+PEX-RC lumped]\n")
    return lines, f_max


def run_mc_phase(loads: dict) -> tuple[list[str], dict]:
    lines = [
        f"\n## Monte Carlo phase N={MC_N} [SCH + PEX-RC lumped]\n\n",
        "| Band | Corner | f | pass | mean/σ/max ° | lim | gate |\n",
        "|---|---|---:|---|---|---:|---|\n",
    ]
    out = {}
    rng = np.random.default_rng(42)
    cases = (
        ("uhf", 3.84e9, IQ_MAX, "ss"),
        ("vhf", 4.20e9, PHASE8_MAX, "ss"),
    )
    for band, f, lim, cname in cases:
        L = loads[band]
        mos, vdd, temp = "mos_ss", V_MIN, 125
        n_ok = 0
        phs = []
        for i in range(MC_N):
            print(f"MC {band} {i}", flush=True)
            corner = (cname, mos, vdd, temp)
            path, names, ideal, ndiv, duty, v = EQ.build(
                band, f, corner, rng=rng, tag=f"_pmc{i}")
            inject_loads(path, L["cy_ff"] * 1e-15, L["phase_c_ff"])
            try:
                d = EQ.run(path)
                r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
                ok = bool(r["ok"]) and r["max_phase_err"] <= lim + 0.05
                phs.append(r["max_phase_err"])
                n_ok += int(ok)
            except Exception as e:
                phs.append(float("nan"))
                print(f"  MC EXC {e}", flush=True)
        phs = np.array(phs, dtype=float)
        ok_ph = phs[np.isfinite(phs)]
        mean = float(ok_ph.mean()) if len(ok_ph) else float("nan")
        std = float(ok_ph.std()) if len(ok_ph) else float("nan")
        mx = float(ok_ph.max()) if len(ok_ph) else float("nan")
        # Systematic = MC mean (PEX C on netlist); random = prior MC share
        # and/or this-run σ. Report both combinations [SCH+PEX-RC].
        lin_prior = mean + MC_SHARE
        rss_prior = math.sqrt(mean * mean + MC_SHARE * MC_SHARE)
        lin_std = mean + std
        rss_std = math.sqrt(mean * mean + std * std)
        gate = ("PASS" if n_ok == MC_N and mx <= lim + 0.05
                and lin_prior <= lim + 0.05 else "FAIL")
        lines.append(
            f"| {band} | ss/125/Vmin | {f/1e9:.2f} | {n_ok}/{MC_N} | "
            f"{mean:.3f}/{std:.3f}/{mx:.3f} | {lim:.2f} | **{gate}** |\n"
        )
        lines.append(
            f"  - φ_sys(mean)+MC_share {MC_SHARE:.2f}°: linear "
            f"**{lin_prior:.3f}°** / RSS **{rss_prior:.3f}°**; "
            f"mean+σ: linear **{lin_std:.3f}°** / RSS **{rss_std:.3f}°** "
            f"vs ≈ {lim:.2f}° [SCH+PEX-RC]\n"
        )
        out[band] = dict(
            n_ok=n_ok, mean=mean, std=std, max=mx,
            linear=lin_prior, rss=rss_prior,
            linear_std=lin_std, rss_std=rss_std,
            gate=gate, lim=lim)
    return lines, out


def run_floors(loads: dict) -> tuple[list[str], dict]:
    lines = ["\n## Noise floors with extracted Cy [SCH + PEX-RC lumped]\n\n"]
    results = {}
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    for band in ("uhf", "vhf"):
        Cy = loads[band]["cy_ff"] * 1e-15
        f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
        f_lo = f_vco / (8 if band == "uhf" else 24)
        rows = []
        for fn in (PEXN.stage_buffer_pex, PEXN.stage_cml_pex):
            m = fn(band, f_vco, SN.CORNER)
            st = fn.__name__.replace("stage_", "").replace("_pex", "")
            m["stage"] = f"{band}_{st}"
            if m.get("ok"):
                rows.append(m)
        SN.C_CK = Cy
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn(band, f_vco, SN.CORNER)
            st = fn.__name__.replace("stage_", "")
            m["stage"] = f"{band}_{st}"
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, f_lo)
        tgt = UHF_FLOOR if band == "uhf" else VHF_FLOOR
        gate = "PASS" if L_sum <= tgt else "FAIL"
        lines.append(
            f"### {band.upper()}\n\n"
            f"Cy = **{Cy*1e15:.2f} fF** [PEX-RC]. "
            f"Summed LO floor **{L_sum:.1f}** dBc/Hz vs ≤ {tgt:.0f} → "
            f"**{gate}** [SCH+PEX-RC]\n\n"
            "| Stage | L→LO |\n|---|---:|\n"
        )
        for name, Lm, Llo, jit in parts:
            lines.append(f"| {name} | {Llo:.1f} |\n")
        lines.append("\n")
        results[band] = dict(L_sum=L_sum, gate=gate, Cy_fF=Cy * 1e15)
        print(f"FLOOR {band} {L_sum:.1f} {gate}", flush=True)
    return lines, results


def buf_sw(d) -> float:
    n0 = int(0.7 * len(np.real(d["time"])))
    if "ckp" not in d or "ckn" not in d:
        return float("nan")
    ckp = np.real(d["ckp"])[n0:]
    ckn = np.real(d["ckn"])[n0:]
    return float(0.25 * ((ckp.max() - ckp.min()) + (ckn.max() - ckn.min())))


def run_buffer_iface(loads: dict) -> tuple[list[str], dict]:
    lines = [
        "\n## VCO interface / buffer swing [SCH + PEX-RC]\n\n",
        f"- Buffer leaf max(ckp,ckn) wiring C = **{BUF_CK_FF:.1f} fF** "
        f"[PEX-RC] (lo_buffer; top-level ckp/ckn unbound in Magic).\n",
        f"- VCO PN bound assumed CML load ≈ **{VCO_CML_HAND_FF:.1f} fF** "
        f"(+0.5 dB [HAND] in vco-topology §9 / open point 6).\n",
    ]
    delta = BUF_CK_FF - VCO_CML_HAND_FF
    if delta > 0.5:
        lines.append(
            f"- Extracted buffer input C is **{delta:+.1f} fF** above the "
            f"VCO assumption → VCO swing/PN **should be re-run** with "
            f"{BUF_CK_FF:.1f} fF [PEX-RC/HAND].\n"
        )
        need_rerun = True
    else:
        lines.append(
            "- Buffer input C ≤ assumed CML load (+0.5 fF) → no VCO PN "
            "re-run required [PEX-RC/HAND].\n"
        )
        need_rerun = False
    print("BUFFER SWING", flush=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    L = loads["vhf"]
    swing = float("nan")
    gate = "FAIL"
    try:
        r, d = one_case(
            "vhf", "ss", "mos_ss", V_MIN, 125, 4.20e9,
            L["cy_ff"], L["phase_c_ff"], tag="_bufsw", c_ck_ff=BUF_CK_FF)
        swing = buf_sw(d)
        gate = ("PASS" if bool(r["ok"]) and swing >= BUF_SWING_MIN - 0.01
                else "FAIL")
        lines.append(
            f"- Divide OK @ 4.20 GHz ss V_min with Cy+ck C: "
            f"{'yes' if r['ok'] else 'no'}; max|φ|={r['max_phase_err']:.3f}° "
            f"[SCH+PEX-RC]\n"
        )
    except Exception as e:
        lines.append(f"- Swing sim **did not run**: {e} [TOOL]\n")
        gate = "FAIL"
    lines.append(
        f"- Buffer swing @ 4.20 GHz ss V_min with "
        f"C_ck={BUF_CK_FF:.1f} fF: **{swing:.3f} V**/side "
        f"(gate ≥ {BUF_SWING_MIN:.2f}) → **{gate}** [SCH+PEX-RC]\n"
    )
    return lines, dict(need_vco_rerun=need_rerun, swing=swing, gate=gate,
                       buf_ck_ff=BUF_CK_FF)


def run_current(loads: dict) -> tuple[list[str], dict]:
    lines = ["\n## Current vs D7 [SCH + PEX-RC lumped]\n\n"]
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)
    results = {}
    vco = CUR.VCO_TYP
    pll = CUR.PLL_HAND
    for band, f, cname, mos, vdd, temp in (
        ("uhf", 3.84e9, "tt", "mos_tt", 1.20, 27),
        ("vhf", 4.20e9, "ss", "mos_ss", V_MIN, 125),
    ):
        L = loads[band]
        print(f"I {band}", flush=True)
        path, names, ideal, ndiv, duty, v = EQ.build(
            band, f, (cname, mos, vdd, temp), tag="_icur")
        inject_loads(path, L["cy_ff"] * 1e-15, L["phase_c_ff"])
        d = EQ.run(path)
        r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
        ib = CUR.mean_flow(d, "vbufs")
        ic = CUR.mean_flow(d, "vdvs")
        iv = CUR.mean_flow(d, "vcvs")
        ig = CUR.mean_flow(d, "vdgs")
        # Exclude TB iref_nb on vdds from D7 (PLL HAND) — same as a3
        i_lo = ib + ic + iv + ig
        total = i_lo + vco + pll
        gate = "PASS" if total * 1e3 <= D7_MA + 0.05 else "FAIL"
        lines.append(
            f"- {band} @ {f/1e9:.2f} GHz {cname}: "
            f"buf/cml/conv/logic "
            f"**{ib*1e3:.3f}/{ic*1e3:.3f}/{iv*1e3:.3f}/{ig*1e3:.3f} mA** "
            f"+ VCO {vco*1e3:.2f} + PLL {pll*1e3:.2f} [SCH/HAND] → "
            f"**{total*1e3:.2f} mA** vs D7 ≤ {D7_MA:.0f} "
            f"(divide {'OK' if r['ok'] else 'FAIL'}) → **{gate}**\n"
        )
        results[band] = dict(
            i_lo=i_lo, total=total, gate=gate,
            ibuf=ib, icml=ic, iconv=iv, ilogic=ig)
        print(f"  {total*1e3:.2f} mA {gate}", flush=True)
    return lines, results


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    uhf = load_lumped("lo_uhf_top")
    vhf = load_lumped("lo_vhf_top")
    if uhf.get("cy_ff") is None or vhf.get("cy_ff") is None:
        raise SystemExit("cy_ff missing in lumped JSON — re-run PEX with stamp")
    loads = {
        "uhf": dict(cy_ff=uhf["cy_ff"], phase_c_ff=uhf["phase_c_ff"]),
        "vhf": dict(cy_ff=vhf["cy_ff"], phase_c_ff=vhf["phase_c_ff"]),
    }
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                  vhf_tailless=True)

    lines = [
        "# P2.7.4d — divider post-layout checks [SCH + PEX-RC lumped]\n\n",
        "## Loads from band-top PEX\n\n",
        "| Band | Cy fF | phase C range fF | tag |\n|---|---:|---|---|\n",
        f"| uhf | {loads['uhf']['cy_ff']:.2f} | "
        f"{min(loads['uhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['uhf']['phase_c_ff'].values()):.2f} | [PEX-RC] |\n",
        f"| vhf | {loads['vhf']['cy_ff']:.2f} | "
        f"{min(loads['vhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['vhf']['phase_c_ff'].values()):.2f} | [PEX-RC] |\n\n",
    ]

    c_lines, c_rows, c_fail = run_corners(loads)
    lines += c_lines
    f_lines, f_max = run_fmax(loads)
    lines += f_lines
    m_lines, m_res = run_mc_phase(loads)
    lines += m_lines
    n_lines, n_res = run_floors(loads)
    lines += n_lines
    b_lines, b_res = run_buffer_iface(loads)
    lines += b_lines
    i_lines, i_res = run_current(loads)
    lines += i_lines

    lines += ["\n## Gate summary\n\n"]
    fails = c_fail
    for m in m_res.values():
        if m["gate"] != "PASS":
            fails += 1
    for n in n_res.values():
        if n["gate"] != "PASS":
            fails += 1
    if b_res["gate"] != "PASS":
        fails += 1
    for i in i_res.values():
        if i["gate"] != "PASS":
            fails += 1
    lines.append(f"- Corner/phase failures counted: **{c_fail}**\n")
    lines.append(f"- Overall fail tally (phases/floors/swing/I): **{fails}**\n")
    lines.append(f"- f_max_ss ≈ **{f_max}** GHz\n")
    if b_res.get("need_vco_rerun"):
        lines.append(
            "- **Decision:** re-run VCO swing/PN with buffer C "
            f"{BUF_CK_FF:.1f} fF, or accept +0.5 dB HAND bound as-is.\n"
        )

    path = os.path.join(OUT, "summary_p274d_postlayout.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    open(os.path.join(OUT, "p274d_results.json"), "w").write(json.dumps(dict(
        corners=c_rows, f_max_ss=f_max, mc=m_res, floors=n_res,
        buffer=b_res, current=i_res, fails=fails,
        loads={k: {"cy_ff": v["cy_ff"], "phase_c_ff": v["phase_c_ff"]}
               for k, v in loads.items()},
    ), indent=2))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
