#!/usr/bin/env python3
"""VHF re-check with measured Johnson local-buffer PEX-RC loads [SCH + π-RC].

decisions.md 2026-12-02 — UHF loads accepted; VHF trunk check:
  trunk 178.2 fF, 12 branches ≈ 17.1 fF [PEX-RC].
Pass: divide + f_max ss/tt/ff at 3.12/4.20; MC N=100 ss 100/100 and
8-phase mean+3σ ≤ ≈1°; start-up all 16 states; floor; I_LO ≤ 11.5 mA.
On fail: re-floorplan trunk (no converter upsize).
"""
from __future__ import annotations

import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import ckbuf_split as SP  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274e_split_sch as SPL  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_vhf_d7_115 as V  # noqa: E402
import run_vhf_selfcorr_verify as SC  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
SS = ("ss", "mos_ss", V_MIN, 125)
TT = ("tt", "mos_tt", 1.20, 27)
FF = ("ff_m40", "mos_ff", V_MAX, -40)
PHASE8_MAX = 1.0
MC_N = 100
SEED0 = 11
D7_MA = 11.5
VHF_FLOOR = -150.0
FREQS = [3.12e9, 4.20e9]
FMAX_PROBE = [4.20e9, 4.41e9, 4.50e9, 4.83e9]
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3

# Measured lo_johnson_vhf local-ckbuf PEX-RC [summary_pex_wiring]
MEAS_TRUNK = 178.2
MEAS_BRANCH = 17.1
BRANCH_NETS = (
    [f"x_ck_f{k}" for k in range(1, 5)]
    + [f"x_ck_ra{k}" for k in range(1, 5)]
    + [f"x_ck_rb{k}" for k in range(1, 5)]
)


def measured_split() -> dict:
    S = SP.split_band("vhf", vhf_resized=True, shared=False)
    S["trunk"] = dict(S["trunk"])
    S["trunk"]["c_trunk"] = MEAS_TRUNK
    locs = []
    for loc in S["local"]:
        L = dict(loc)
        if L["net"] in BRANCH_NETS:
            L["c_ff"] = MEAS_BRANCH
            L["note"] = (L.get("note") or "") + " [PEX-RC measured local-ckbuf]"
        locs.append(L)
    S["local"] = locs
    S["sum_local"] = sum(x["c_ff"] for x in locs)
    return S


def setup():
    C.USE_KEEPERS = False
    V.setup()
    C.L2.VHF_SELF_CORR = True
    C.USE_KEEPERS = False


def one(corner, f, split, tag="", rng=None):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "vhf", f, corner, rng=rng, tag=f"_mlv{tag}")
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    r["max_phase"] = r["max_phase_err"]
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r


def mean3sig(vals, lim):
    if not vals:
        return float("nan"), float("nan"), False
    a = np.asarray(vals, dtype=float)
    mu = float(np.mean(a))
    sg = float(np.std(a, ddof=1)) if len(a) > 1 else 0.0
    m3 = mu + 3.0 * sg
    return mu, m3, m3 <= lim + 1e-9


def floor_db():
    cy = SP.CK_TSPC_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
        m = fn("vhf", SN.F_VCO_VHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    for fn in (SN.stage_converter, SN.stage_logic):
        m = fn("vhf", SN.F_VCO_VHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    return SN.sum_to_lo(rows, SN.F_VCO_VHF / 24)


def run_state(state, corner, f, split):
    """Force Johnson Q state with measured π-RC loads [SCH]."""
    setup()
    ctag, mos, vdd, temp = corner
    body, names, ideal, ndiv, duty = C.build_band_body("vhf", vdd)
    _, ic = SC.force_state_ic(body, state, vdd, tag=state)
    i_l = C.VHF_I_LATCH
    en = ('en_lodiv (en_lodiv 0) vsource type="pulse" val0=0 '
          f'val1={vdd} delay=2n rise=100p fall=100p width=1\n')
    sup = (f'type="pulse" val0=0 val1={vdd} delay=0.2n rise=1n '
           f"fall=1n width=1")
    _, rl, _ = C.L1.cml_params(i_l, vdd)
    vref = vdd - i_l * rl / 2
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
    stop = 5e-9 + 40 * 24 / f
    name = f"lo_mlv_st_{ctag}_{state}"
    path = os.path.join(OUT, name + ".sim")
    a = EQ.tank_amp(f)
    open(path, "w").write(
        C.HEADER.format(title=name, mos=mos, f=f, amp=a, vcm=vdd / 2,
                        shape=0.0, offs=0.0, t0=-1.0, tr=1e-12)
        + tb + "xtank (tp tn) clk\n" + body
        + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
        f"  options temp={temp}\n"
        f"  analysis tr tran stop={stop:.4e} step=5p maxstep=5p\nendc\n"
    )
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0)
    d = EQ.run(path)
    thr = vdd / 2
    t = np.real(d["time"])
    qs = [np.real(d[f"x_q{k}"]) for k in range(1, 5)]
    samples = []
    for idx in np.linspace(len(t) // 2, len(t) - 1, 40, dtype=int):
        samples.append(SC.bits4(
            qs[0][idx], qs[1][idx], qs[2][idx], qs[3][idx], thr))
    from collections import Counter
    mode = Counter(samples).most_common(1)[0][0]
    r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, f)
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return dict(mode=mode, cycle=SC.cycle_of(mode), ok=r["ok"],
                max_phase=r["max_phase_err"])


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    setup()
    split = measured_split()
    lines = [
        "# VHF measured local-buffer loads re-check [SCH + π-RC + PEX-RC]\n\n",
        "- decisions.md **2026-12-02 — UHF loads accepted; VHF trunk check**.\n",
        f"- Measured [PEX-RC]: trunk **{MEAS_TRUNK:.1f}** fF; "
        f"12× branches **{MEAS_BRANCH:.1f}** fF "
        f"(sum local **{split['sum_local']:.1f}**).\n",
        "- Buffer input device C stays in MOSFET models [SCH]; "
        "π-RC injects wiring C only.\n",
        f"- Need divide at 3.12/4.20; MC N={MC_N} ss 100/100 and "
        f"mean+3σ ≤ ≈{PHASE8_MAX}°; all 16 start states; "
        f"floor ≤ {VHF_FLOOR:.0f}; I_LO ≤ **{D7_MA:.1f} mA**.\n"
        "- No converter upsizing on fail [decisions].\n",
    ]

    lines.append(
        "\n## Corners\n\n"
        "| Corner | f | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---|---:|---|---:|---:|---|\n"
    )
    worst_ilo = 0.0
    cfail = []
    for corner, cname in ((TT, "tt"), (SS, "ss"), (FF, "ff_m40")):
        for f in FREQS:
            print(f"vhf meas {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one(corner, f, split, tag=f"_{cname}_{f/1e9:.2f}")
                worst_ilo = max(worst_ilo, r["ilo"])
                ok = bool(r["ok"]) and r["max_phase"] <= PHASE8_MAX + 0.05
                if not ok:
                    cfail.append(f"{cname}@{f/1e9:.2f}")
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | "
                    f"{'OK' if r['ok'] else 'FAIL'} | {r['max_phase']:.3f} | "
                    f"{r['ilo']*1e3:.2f} | {'PASS' if ok else 'FAIL'} |\n"
                )
            except Exception as e:
                cfail.append(f"{cname}@{f/1e9:.2f}")
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | FAIL | — | — | FAIL |\n"
                )
                print(f"  EXC {e}", flush=True)

    fmax_ok_f = None
    for f in FMAX_PROBE:
        print(f"vhf meas fmax {f/1e9:.2f}", flush=True)
        try:
            r = one(SS, f, split, tag=f"_fm{f/1e9:.2f}")
            if bool(r["ok"]):
                fmax_ok_f = f
                worst_ilo = max(worst_ilo, r["ilo"])
            else:
                break
        except Exception as e:
            print(f"  EXC {e}", flush=True)
            break
    # Gate: must clear the top verified band edge 4.20 GHz at ss
    fmax_pass = fmax_ok_f is not None and fmax_ok_f >= 4.20e9 - 1e6
    lines.append(
        f"\n- f_max ss last OK **{(fmax_ok_f or 0)/1e9:.2f}** GHz "
        f"(need ≥ 4.20) → **{'PASS' if fmax_pass else 'FAIL'}** [SCH]\n"
    )

    try:
        L_sum, _ = floor_db()
    except Exception as e:
        L_sum = float("nan")
        print(f"  FLOOR EXC {e}", flush=True)
    fl_ok = L_sum == L_sum and L_sum <= VHF_FLOOR
    lines.append(
        f"- Floor **{L_sum:.1f}** vs ≤ {VHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL'}** [SCH]\n"
    )

    lines.append(
        "\n## Start-up — all 16 Johnson states ss / 3.12 GHz [SCH]\n\n"
        "| Start | mode | cycle | divide | max\\|φ\\| |\n"
        "|---|---|---|---|---:|\n"
    )
    bad16 = []
    for i in range(16):
        st = f"{i:04b}"
        print(f"vhf meas all16 {st}", flush=True)
        try:
            r = run_state(st, SS, 3.12e9, split)
            ok = (r["ok"] and r["cycle"] == "legal"
                  and r["max_phase"] <= PHASE8_MAX + 0.05)
            if not ok:
                bad16.append(st)
            lines.append(
                f"| {st} | {r['mode']} | {r['cycle']} | "
                f"{'OK' if r['ok'] else 'FAIL'} | {r['max_phase']:.3f} |\n"
            )
        except Exception as e:
            bad16.append(st)
            lines.append(f"| {st} | EXC | | FAIL | ({e}) |\n")
            print(f"  EXC {e}", flush=True)
    su_ok = not bad16
    lines.append(
        f"\n- All-16 **{16 - len(bad16)}/16** → "
        f"**{'PASS' if su_ok else 'FAIL'}** [SCH]\n"
    )

    print(f"vhf meas MC N={MC_N}", flush=True)
    rng = np.random.default_rng(SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{MC_N} seed={seed}", flush=True)
        try:
            r = one(SS, 4.20e9, split, tag=f"_mc{i}",
                    rng=np.random.default_rng(seed))
            ilo_mc = max(ilo_mc, r["ilo"])
            if not r["ok"]:
                mc_fail.append((i, seed))
            else:
                mc_ph.append(r["max_phase"])
        except Exception as e:
            mc_fail.append((i, seed))
            print(f"  EXC {e}", flush=True)
    mu, m3, ph_ok = mean3sig(mc_ph, PHASE8_MAX)
    ilo = max(worst_ilo, ilo_mc)
    d7_ok = ilo * 1e3 <= D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    lines.append(
        f"\n## MC N={MC_N} ss / 4.20 GHz\n\n"
        f"- Divide **{MC_N - len(mc_fail)}/{MC_N}**\n"
        f"- mean\\|φ\\| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** "
        f"vs ≤ ≈{PHASE8_MAX} → **{'PASS' if ph_ok else 'FAIL'}** [SCH]\n"
        f"- I_LO **{ilo*1e3:.2f}** mA vs ≤ {D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}** [SCH+HAND]\n"
        f"- Corner fails: {cfail or 'none'}\n"
        f"- All-16 fails: {bad16 or 'none'}\n"
    )
    overall = (mc_ok and ph_ok and d7_ok and fl_ok and fmax_pass
               and su_ok and not cfail)
    if overall:
        lines.append(
            "\n## Gate\n\n**PASS** — accept measured loads as VHF layout "
            f"values. Trunk **{MEAS_TRUNK:.1f}** fF, branches "
            f"**{MEAS_BRANCH:.1f}** fF. I_LO **{ilo*1e3:.2f}** mA, "
            f"mean+3σ **{m3:.3f}°**, f_max **{(fmax_ok_f or 0)/1e9:.2f}** GHz, "
            f"floor **{L_sum:.1f}** [SCH].\n"
        )
        rc = 0
    else:
        lines.append(
            "\n## Gate\n\n**FAIL** — measured trunk not accepted. "
            "Re-floorplan with converter central to the 12 buffers and a "
            "short balanced spine; no converter upsizing "
            f"(I_LO now **{ilo*1e3:.2f}** mA of {D7_MA}).\n"
        )
        rc = 1

    path = os.path.join(OUT, "summary_vhf_measured_loads.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_MEASURED_" + ("PASS" if rc == 0 else "FAIL"), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
