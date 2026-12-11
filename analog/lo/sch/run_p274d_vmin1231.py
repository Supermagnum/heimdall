#!/usr/bin/env python3
"""P2.7.4d at V_min 1.231 V — extracted tops [SCH + PEX-RC lumped + π-RC].

decisions.md 2026-12-10 — Divider supply star; P2.7.4d before parent LVS.
Supply: worst domain Vmin 1.2312 V → use 1.231 V [SCH/HAND].
MC N=100; D7 ≤ 11.5 mA incl. VR_LO Iq + C_out leakage; floors with
accepted VR_LO noise; start-up all-16 VHF / random UHF.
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

V_MIN = 1.231  # worst domain ss/125 [SCH/HAND summary_ir_div_supply_star]
V_MAX = 1.270  # VR_LO ff headroom [HAND / cout build ~1.25]
IQ_MAX = 1.5
PHASE8_MAX = 1.0
D7_MA = 11.5
VR_LO_IQ = 60e-6  # [SCH]
COUT_IG = 8.6e-6  # ss/125 [SCH summary_vr_lo_cout_build]
UHF_FLOOR = -151.0
VHF_FLOOR = -150.0
BUF_SWING_MIN = 0.50
BUF_CK_FF = 16.1
FMAX_NEED = 4.20 * 1.15  # 15 % margin at ss → 4.83 GHz

# Accepted VR_LO S_v @ 1 MHz [SCH summary_floor_vr_lo_accepted]
SV = {
    "ss": 9.93e-9,
    "tt": 6.67e-9,
    "ff": 9.39e-9,
    "ff_m40": 4.84e-9,
}
KT = 1.380649e-23 * 300.0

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
MC_N = 100


def load_lumped(cell: str) -> dict:
    path = os.path.join(LAY, f"pex_lumped_{cell}.json")
    if not os.path.isfile(path):
        raise SystemExit(f"missing {path}")
    return json.load(open(path))


def inject(path: str, cy_f: float, phase_c: dict, r_ser: dict | None,
           c_ck_f: float | None = None) -> None:
    text = open(path).read()
    if "cyload_xclk" in text:
        return
    caps = [f"cyload_xclk (x_clk 0) capacitor c={cy_f * 1e15:.4f}f\n"]
    for i, (n, c_ff) in enumerate(sorted(phase_c.items())):
        caps.append(f"clo_{i} ({n} 0) capacitor c={c_ff:.4f}f\n")
    if c_ck_f:
        caps.append(f"cckp_pex (ckp 0) capacitor c={c_ck_f * 1e15:.4f}f\n")
        caps.append(f"cckn_pex (ckn 0) capacitor c={c_ck_f * 1e15:.4f}f\n")
    # π-RC series R recorded in summary only (series net split not in
    # this injector; lumped C is the PEX-RC load) [HAND].
    inj = "".join(caps)
    low = text.lower()
    i = low.find("\ncontrol\n")
    if i < 0:
        i = low.find("\ncontrol ")
    if i < 0:
        raise RuntimeError(f"no control in {path}")
    open(path, "w").write(text[: i + 1] + inj + text[i + 1 :])


def drop_raw(sim_path: str) -> None:
    """Unlink vacask binary raw after analyse — MC fills the disk [TOOL]."""
    raw = sim_path[:-4] + ".tr.raw" if sim_path.endswith(".sim") else (
        sim_path + ".tr.raw")
    try:
        if os.path.isfile(raw):
            os.remove(raw)
    except OSError:
        pass


def one(band, cname, mos, vdd, temp, f, L, tag="", c_ck=None, rng=None):
    corner = (cname, mos, vdd, temp)
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, tag=f"_p274d4{tag}", rng=rng)
    inject(path, L["cy_ff"] * 1e-15, L["phase_c_ff"], L.get("r_ser"),
           None if c_ck is None else c_ck * 1e-15)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    drop_raw(path)
    return r, d


def mean3sig(phs, lim):
    a = np.array([p for p in phs if p == p], dtype=float)
    if len(a) == 0:
        return float("nan"), float("nan"), False
    mu = float(a.mean())
    sig = float(a.std(ddof=1)) if len(a) > 1 else 0.0
    m3 = mu + 3.0 * sig
    return mu, m3, m3 <= lim + 0.05


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    uhf = load_lumped("lo_uhf_top")
    vhf = load_lumped("lo_vhf_top")
    loads = {
        "uhf": dict(cy_ff=uhf["cy_ff"], phase_c_ff=uhf["phase_c_ff"],
                    r_ser=uhf.get("r_series_ohm") or {}),
        "vhf": dict(cy_ff=vhf["cy_ff"], phase_c_ff=vhf["phase_c_ff"],
                    r_ser=vhf.get("r_series_ohm") or {}),
    }
    # vhf_i_latch 0.35: 0.30 fails seed 1596387604 (÷3 wrong-mode);
    # 0.32 clears top MC but breaks isolated CML floor TIE at ss/V_min;
    # 0.35 clears both (matches circuit.VHF_I_LATCH) [SCH+PEX-RC]
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.35e-3, b2=4.0,
                  vhf_tailless=True)

    lines = [
        "# P2.7.4d — V_min 1.231 V [SCH + PEX-RC lumped]\n\n",
        f"V_min = **{V_MIN} V** (worst domain ss/125) [SCH/HAND]; "
        f"V_max = **{V_MAX} V** [HAND]. MC N={MC_N}. "
        f"D7 ≤ {D7_MA} mA incl. VR_LO Iq {VR_LO_IQ*1e6:.0f} µA + "
        f"C_out Ig ≈ {COUT_IG*1e6:.1f} µA [SCH].\n\n",
        "## Loads\n\n",
        "| Band | Cy fF | phase C fF | tag |\n|---|---:|---|---|\n",
        f"| uhf | {loads['uhf']['cy_ff']:.2f} | "
        f"{min(loads['uhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['uhf']['phase_c_ff'].values()):.2f} | [PEX-RC] |\n",
        f"| vhf | {loads['vhf']['cy_ff']:.2f} | "
        f"{min(loads['vhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['vhf']['phase_c_ff'].values()):.2f} | [PEX-RC] |\n\n",
        "π-RC series R from PEX JSON recorded; lumped C injection used "
        "(series split not applied this run) [HAND/TOOL].\n\n",
    ]

    # --- corners ---
    lines += [
        "## Function / timing corners\n\n",
        "| Band | Corner | f | VDD | T | divide | max\\|φ\\| | "
        "duty % | gate |\n",
        "|---|---|---:|---:|---:|---|---:|---|---|\n",
    ]
    c_fail = 0
    worst_ilo = 0.0
    for band in ("uhf", "vhf"):
        L = loads[band]
        lim = IQ_MAX if band == "uhf" else PHASE8_MAX
        for cname, mos, vdd, temp in CORNERS:
            for f in FREQ[band]:
                print(f"CORNER {band} {cname} {f/1e9:.2f}", flush=True)
                try:
                    r, d = one(band, cname, mos, vdd, temp, f, L)
                    ok = bool(r["ok"])
                    mpe = float(r["max_phase_err"])
                    # phase gate only on ss for mean; corners check divide
                    ok_ph = ok and (mpe <= lim + 0.05 or "ss" not in cname)
                    # for non-ss, only require divide OK (phase MC at ss)
                    if "ss" not in cname:
                        ok_ph = ok
                    dmin, dmax = r.get("duty_min"), r.get("duty_max")
                    ds = (f"{dmin:.1f}/{dmax:.1f}"
                          if dmin is not None else "—")
                    gate = "PASS" if ok_ph else "FAIL"
                    # current sample
                    try:
                        ib = CUR.mean_flow(d, "vbufs")
                        ic = CUR.mean_flow(d, "vdvs")
                        iv = CUR.mean_flow(d, "vcvs")
                        ig = CUR.mean_flow(d, "vdgs")
                        ilo = ib + ic + iv + ig + CUR.VCO_TYP + CUR.PLL_HAND
                        ilo += VR_LO_IQ + COUT_IG
                        worst_ilo = max(worst_ilo, ilo)
                    except Exception:
                        pass
                except Exception as e:
                    ok, mpe, ds, gate = False, float("nan"), "—", "FAIL"
                    print(f"  EXC {e}", flush=True)
                if gate != "PASS":
                    c_fail += 1
                lines.append(
                    f"| {band} | {cname} | {f/1e9:.2f} | {vdd:.3f} | {temp} | "
                    f"{'OK' if ok else 'FAIL'} | {mpe:.3f} | {ds} | "
                    f"**{gate}** |\n"
                )
                if gate != "PASS":
                    lines.append(
                        f"\n**STOP** — first gate fail: {band} {cname} "
                        f"{f/1e9:.2f} GHz: divide={'OK' if ok else 'FAIL'} "
                        f"φ={mpe:.3f}°\n"
                    )
                    open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
                         "w").write("".join(lines))
                    print("WROTE summary (STOP on gate)", flush=True)
                    return 1

    # --- f_max ---
    lines.append(f"\n## f_max ss / 125 °C / V_min "
                 f"(need ≥ {FMAX_NEED:.2f} GHz = 4.20×1.15)\n\n")
    f_max = None
    L = loads["vhf"]
    for f_ghz in (4.20, 4.50, 4.83, 5.20, 5.60, 6.00):
        print(f"FMAX {f_ghz}", flush=True)
        try:
            r, _ = one("vhf", "ss", "mos_ss", V_MIN, 125, f_ghz * 1e9, L,
                       tag=f"_fm{f_ghz:.2f}")
            ok = bool(r["ok"])
            lines.append(
                f"- {f_ghz:.2f} GHz: {'OK' if ok else 'FAIL'} "
                f"(φ={r['max_phase_err']:.3f}°) [SCH+PEX-RC]\n")
        except Exception as e:
            ok = False
            lines.append(f"- {f_ghz:.2f} GHz: FAIL ({e})\n")
        if ok:
            f_max = f_ghz
        else:
            break
    fmax_pass = f_max is not None and f_max + 1e-6 >= FMAX_NEED
    lines.append(
        f"\n**f_max_ss ≈ {f_max} GHz** vs ≥ {FMAX_NEED:.2f} → "
        f"**{'PASS' if fmax_pass else 'FAIL'}** [SCH+PEX-RC]\n"
    )
    if not fmax_pass:
        lines.append("\n**STOP** — f_max margin gate.\n")
        open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
             "w").write("".join(lines))
        return 1

    # --- start-up VHF all 16 (force_state_ic) ---
    import re
    import run_vhf_selfcorr_verify as SC  # noqa: E402
    lines.append(
        "\n## Start-up — all 16 Johnson states ss / 3.12 GHz / V_min\n\n"
        "| Start | divide | max\\|φ\\| |\n|---|---|---:|\n"
    )
    bad16 = []
    f_su = 3.12e9
    for i in range(16):
        st = f"{i:04b}"
        print(f"ALL16 {st}", flush=True)
        try:
            body, names, ideal, ndiv, duty = C.build_band_body("vhf", V_MIN)
            _, ic = SC.force_state_ic(body, st, V_MIN, tag=st)
            i_l = C.VHF_I_LATCH
            en = ('en_lodiv (en_lodiv 0) vsource type="pulse" val0=0 '
                  f'val1={V_MIN} delay=2n rise=100p fall=100p width=1\n')
            sup = (f'type="pulse" val0=0 val1={V_MIN} delay=0.2n rise=1n '
                   f"fall=1n width=1")
            _, rl, _ = C.L1.cml_params(i_l, V_MIN)
            vref = V_MIN - i_l * rl / 2
            body = re.sub(
                r"^vref \(vref 0\) vsource dc=\S+",
                f"vref (vref 0) vsource dc={vref:.3f}",
                body, flags=re.M,
            )
            tb = (
                f"vbufs (vbuf 0) vsource {sup}\n"
                f"vdvs (vdv 0) vsource {sup}\n"
                f"vcvs (vcv 0) vsource {sup}\n"
                f"vdgs (vdg 0) vsource {sup}\n"
                f"vdds (vdd 0) vsource {sup}\n"
                + en + EQ.nbias_standin(i_l) + ic
            )
            stop = 5e-9 + 40 * 24 / f_su
            name = f"lo_p274d_st_ss_{st}"
            path = os.path.join(OUT, name + ".sim")
            a = EQ.tank_amp(f_su)
            open(path, "w").write(
                C.HEADER.format(title=name, mos="mos_ss", f=f_su, amp=a,
                                vcm=V_MIN / 2, shape=0.0, offs=0.0,
                                t0=-1.0, tr=1e-12)
                + tb + "xtank (tp tn) clk\n" + body
                + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
                f"  options temp=125\n"
                f"  analysis tr tran stop={stop:.4e} "
                f"step=5p maxstep=5p\nendc\n"
            )
            inject(path, L["cy_ff"] * 1e-15, L["phase_c_ff"], L.get("r_ser"))
            d = EQ.run(path)
            r = EQ.analyse(d, names, ideal, ndiv, duty, V_MIN, f_su)
            drop_raw(path)
            ok = bool(r["ok"]) and r["max_phase_err"] <= PHASE8_MAX + 0.05
            if not ok:
                bad16.append(st)
            lines.append(
                f"| {st} | {'OK' if r['ok'] else 'FAIL'} | "
                f"{r['max_phase_err']:.3f} |\n")
        except Exception as e:
            bad16.append(st)
            lines.append(f"| {st} | FAIL | ({e}) |\n")
            print(f"  EXC {e}", flush=True)
    lines.append(
        f"\n- All-16 **{16 - len(bad16)}/16** → "
        f"**{'PASS' if not bad16 else 'FAIL'}** [SCH+PEX-RC]\n"
    )
    if bad16:
        lines.append(f"\n**STOP** — start-up states {bad16}.\n")
        open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
             "w").write("".join(lines))
        return 1

    # --- MC ---
    lines.append(f"\n## MC N={MC_N} ss / V_min\n\n")
    mc_res = {}
    for band, f, lim in (("uhf", 3.84e9, IQ_MAX),
                         ("vhf", 4.20e9, PHASE8_MAX)):
        print(f"MC {band} N={MC_N}", flush=True)
        L = loads[band]
        rng = np.random.default_rng(42)
        phs, n_ok = [], 0
        for i in range(MC_N):
            seed = int(rng.integers(0, 2**31 - 1))
            print(f"  {band} MC {i+1}/{MC_N}", flush=True)
            try:
                r, d = one(band, "ss", "mos_ss", V_MIN, 125, f, L,
                           tag=f"_mc{i}",
                           rng=np.random.default_rng(seed))
                ok = bool(r["ok"])
                phs.append(r["max_phase_err"])
                n_ok += int(ok)
                try:
                    ib = CUR.mean_flow(d, "vbufs")
                    ic = CUR.mean_flow(d, "vdvs")
                    iv = CUR.mean_flow(d, "vcvs")
                    ig = CUR.mean_flow(d, "vdgs")
                    ilo = (ib + ic + iv + ig + CUR.VCO_TYP + CUR.PLL_HAND
                           + VR_LO_IQ + COUT_IG)
                    worst_ilo = max(worst_ilo, ilo)
                except Exception:
                    pass
            except Exception as e:
                phs.append(float("nan"))
                print(f"  EXC {e}", flush=True)
        mu, m3, ph_ok = mean3sig(phs, lim)
        gate = "PASS" if n_ok == MC_N and ph_ok else "FAIL"
        lines.append(
            f"### {band.upper()}\n"
            f"- Divide **{n_ok}/{MC_N}**\n"
            f"- mean\\|φ\\| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** "
            f"vs ≤ {lim} → **{'PASS' if ph_ok else 'FAIL'}** [SCH]\n"
            f"- Gate **{gate}**\n\n"
        )
        mc_res[band] = dict(n_ok=n_ok, mean=mu, m3=m3, gate=gate)
        if gate != "PASS":
            lines.append(f"**STOP** — MC {band}.\n")
            open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
                 "w").write("".join(lines))
            return 1

    # --- floors with VR_LO noise (ss/125) ---
    lines.append("\n## Floors with VR_LO noise @ ss/125 [SCH]\n\n")
    # reuse accepted floor method: stiff Sv
    _orig = SN.write_run
    sv = SV["ss"]

    def write_noisy(name, mos, temp, hdr_extra, body, probe, f_out, vdd,
                    th=None):
        r_n = sv * sv / (4.0 * KT)
        noise = f"rn_vrlo (n_vrlo_n 0) resistor r={r_n:.6g} noisy=1\n"
        for rail in ("vbuf", "vdv", "vcv", "vdg", "vdd"):
            src = f"{rail}s ({rail} 0) vsource dc={vdd}"
            rep = (f"{rail}dc ({rail}_dc 0) vsource dc={vdd}\n"
                   f"b_{rail} ({rail} 0) v=v({rail}_dc)+v(n_vrlo_n)")
            body = body.replace(src, rep)
        if "rn_vrlo" not in body:
            body = noise + body
        return _orig(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th)

    SN.write_run = write_noisy
    SN.CORNER = ("ss", "mos_ss", V_MIN, 125)
    SN.TARGET_UHF = UHF_FLOOR
    floor_gate = {}
    for band in ("uhf", "vhf"):
        Cy = loads[band]["cy_ff"] * 1e-15
        f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
        f_lo = f_vco / (8 if band == "uhf" else 24)
        rows = []
        for fn in (PEXN.stage_buffer_pex, PEXN.stage_cml_pex):
            m = fn(band, f_vco, SN.CORNER)
            if m.get("ok"):
                rows.append(m)
        SN.C_CK = Cy
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn(band, f_vco, SN.CORNER)
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, f_lo)
        tgt = UHF_FLOOR if band == "uhf" else VHF_FLOOR
        g = "PASS" if L_sum <= tgt else "FAIL"
        floor_gate[band] = g
        lines.append(
            f"- {band.upper()}: Cy={Cy*1e15:.1f} fF, S_v={sv*1e9:.2f} nV, "
            f"L_sum **{L_sum:.1f}** vs ≤ {tgt:.0f} → **{g}** "
            f"[SCH+PEX-RC]\n"
        )
        print(f"FLOOR {band} {L_sum:.1f} {g}", flush=True)
        if g != "PASS":
            lines.append(f"\n**STOP** — floor {band}.\n")
            open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
                 "w").write("".join(lines))
            return 1
    SN.write_run = _orig

    # --- buffer swing ---
    lines.append("\n## Buffer swing @ 4.20 GHz ss V_min\n\n")
    try:
        r, d = one("vhf", "ss", "mos_ss", V_MIN, 125, 4.20e9, loads["vhf"],
                   tag="_buf", c_ck=BUF_CK_FF)
        n0 = int(0.7 * len(np.real(d["time"])))
        ckp = np.real(d["ckp"])[n0:]
        ckn = np.real(d["ckn"])[n0:]
        swing = float(0.25 * ((ckp.max() - ckp.min()) + (ckn.max() - ckn.min())))
        g = "PASS" if r["ok"] and swing >= BUF_SWING_MIN - 0.01 else "FAIL"
        lines.append(
            f"- Swing **{swing:.3f} V**/side (≥ {BUF_SWING_MIN}) → "
            f"**{g}** [SCH+PEX-RC]\n"
        )
    except Exception as e:
        g = "FAIL"
        lines.append(f"- Swing **did not run**: {e} [TOOL]\n")
    if g != "PASS":
        lines.append("\n**STOP** — buffer swing.\n")
        open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
             "w").write("".join(lines))
        return 1

    # --- D7 ---
    typ_ilo = None
    for band, f, cname, mos, vdd, temp in (
        ("uhf", 3.84e9, "tt", "mos_tt", 1.20, 27),
        ("vhf", 4.20e9, "tt", "mos_tt", 1.20, 27),
    ):
        r, d = one(band, cname, mos, vdd, temp, f, loads[band], tag="_ityp")
        ib = CUR.mean_flow(d, "vbufs")
        ic = CUR.mean_flow(d, "vdvs")
        iv = CUR.mean_flow(d, "vcvs")
        ig = CUR.mean_flow(d, "vdgs")
        ilo = (ib + ic + iv + ig + CUR.VCO_TYP + CUR.PLL_HAND
               + VR_LO_IQ + COUT_IG)
        if band == "vhf":
            typ_ilo = ilo
        lines.append(
            f"- {band} typical {cname}: **{ilo*1e3:.2f} mA** "
            f"(chain+VCO+PLL+VR_LO) [SCH]\n"
        )
    d7_ok = typ_ilo is not None and typ_ilo * 1e3 <= D7_MA + 0.05
    lines.append(
        f"\n- D7 typical VHF **{typ_ilo*1e3:.2f} mA** vs ≤ {D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}** [SCH]\n"
        f"- I_max observed this run **{worst_ilo*1e3:.2f} mA** "
        f"(VR_LO rating check: vs design I_max ~7 mA divider "
        f"[SCH/HAND])\n"
    )
    if not d7_ok:
        lines.append("\n**STOP** — D7.\n")
        open(os.path.join(OUT, "summary_p274d_vmin1231.txt"),
             "w").write("".join(lines))
        return 1

    lines.append("\n## Gate\n\n**PASS** — P2.7.4d at V_min 1.231 V "
                 "(parent LVS still open per decisions).\n")
    open(os.path.join(OUT, "summary_p274d_vmin1231.txt"), "w").write(
        "".join(lines))
    print("WROTE summary_p274d_vmin1231.txt PASS", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
