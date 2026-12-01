#!/usr/bin/env python3
"""Clear VHF residual MC seeds via smallest ÷3 knob change [SCH].

Bisection: ÷3 MM only (wrong fo 1.05–1.20 vs 1.40 GHz). Self-corr on.
"""
from __future__ import annotations

import math
import os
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
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
SS = ("ss", "mos_ss", V_MIN, 125)
F = 4.20e9
PHASE8_MAX = 1.0
D7_MA = 11.5
VHF_FLOOR = -150.0
MC_N = 100
SEED0 = 11
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
FAIL_SEEDS = [2106495999, 1862584618, 276509287, 1561210571]
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.12e9, 4.20e9]

# (name, kwargs for apply_knobs / L1.VARIANT)
CANDS = [
    ("I0.35", dict(vhf_i_latch=0.35e-3)),
    ("I0.40", dict(vhf_i_latch=0.40e-3)),
    ("K2.0", dict(k=2.0)),
    ("K2.5", dict(k=2.5)),
    ("wlat1.5", dict(wlat=1.5)),
    ("wlat2.0", dict(wlat=2.0)),
    ("wck1.5", dict(wck=1.5)),
    ("wck2.0", dict(wck=2.0)),
    ("wscale1.5", dict(wscale=1.5)),
    ("I0.35_K2", dict(vhf_i_latch=0.35e-3, k=2.0)),
    ("I0.35_wlat1.5", dict(vhf_i_latch=0.35e-3, wlat=1.5)),
    ("wlat1.5_wck1.5", dict(wlat=1.5, wck=1.5)),
]


def setup(**kw):
    C.USE_KEEPERS = False
    base = dict(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                vhf_tailless=True, ckdrv=1.0, k=1.5, swing=0.5,
                wck=1.0, wlat=1.0, wscale=1.0)
    base.update(kw)
    C.apply_knobs(**{k: v for k, v in base.items()
                     if k in ("i_latch", "vhf_i_latch", "b2", "k", "swing",
                              "ckdrv", "wck", "wlat", "wscale",
                              "vhf_tailless")})
    # Ensure VARIANT mirrors knobs (apply_knobs should set these)
    C.L1.VARIANT["k"] = base.get("k", 1.5)
    C.L1.VARIANT["wck"] = base.get("wck", 1.0)
    C.L1.VARIANT["wlat"] = base.get("wlat", 1.0)
    C.L1.VARIANT["wscale"] = base.get("wscale", 1.0)
    C.L1.VARIANT["tailless"] = True
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    C.L2.VHF_ONE_BUF_PER_FF = True
    C.L2.VHF_SELF_CORR = True
    C.L2.TSPC_SZ = 3.0
    C.L2.CKBUF_WN1, C.L2.CKBUF_WP1 = 1.0, 2.0
    C.L2.CKBUF_WN2, C.L2.CKBUF_WP2 = 2.0, 4.0
    C.L1.kick = lambda n: ""
    C.USE_KEEPERS = False


def one(corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "vhf", f, corner, rng=rng, tag=f"_d3f{tag}")
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=local_scale)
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


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    lines = [
        "# VHF ÷3 residual fix screen [SCH]\n\n",
        "- Culprit: ÷3 MM (wrong fo); self-corr on; keepers off.\n",
        f"- Seeds {FAIL_SEEDS}.\n\n",
    ]
    chosen = None
    for name, kw in CANDS:
        print(f"=== {name} {kw} ===", flush=True)
        setup(**kw)
        bad = []
        for seed in FAIL_SEEDS:
            r = one(SS, F, split, tag=f"_{name}",
                    rng=np.random.default_rng(seed))
            ok = r["ok"]
            print(f"  {seed} {'OK' if ok else 'FAIL'} "
                  f"φ={r['max_phase']:.3f}", flush=True)
            if not ok:
                bad.append(seed)
        lines.append(f"- **{name}**: bad {bad or 'none'}\n")
        if not bad:
            chosen = dict(name=name, **kw)
            break
    if not chosen:
        path = os.path.join(OUT, "summary_vhf_div3_residual_fix.txt")
        open(path, "w").write("".join(lines) + "\nNo candidate clears 4 seeds. Stop.\n")
        print("WROTE", path, flush=True)
        print("VHF_DIV3_RESIDUAL_STOP", flush=True)
        return 1

    lines.append(f"\n## Chosen `{chosen['name']}` — corners / MC\n\n")
    setup(**{k: v for k, v in chosen.items() if k != "name"})
    # Persist defaults into circuit module globals used by later builds
    C.VHF_I_LATCH = chosen.get("vhf_i_latch", C.VHF_I_LATCH)

    worst_ilo = 0.0
    cfail = []
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---|---:|---|---:|---:|---|\n"
    )
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            for sc, tag in ((1.0, ""), (0.7, "_m30"), (1.3, "_p30")):
                if sc != 1.0 and cname != "ss":
                    continue
                print(f"corner {cname} {f/1e9:.2f} sc={sc}", flush=True)
                r = one((cname, mos, vdd, temp), f, split,
                        tag=f"_{cname}{tag}", local_scale=sc)
                worst_ilo = max(worst_ilo, r["ilo"])
                ok = r["ok"] and r["max_phase"] <= PHASE8_MAX + 0.05
                if not ok:
                    cfail.append((cname, f, sc))
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | {'OK' if r['ok'] else 'FAIL'} | "
                    f"{r['max_phase']:.3f} | {r['ilo']*1e3:.2f} | "
                    f"{'PASS' if ok else 'FAIL'} |\n"
                )

    L_sum, _ = floor_db()
    fl_ok = L_sum == L_sum and L_sum <= VHF_FLOOR
    lines.append(f"\nFloor **{L_sum:.1f}** vs ≤ {VHF_FLOOR:.0f} → "
                 f"**{'PASS' if fl_ok else 'FAIL'}**\n")

    # all 16 start states — reuse selfcorr helper lightly
    print("ALL16", flush=True)
    import run_vhf_selfcorr_verify as SC
    SC.setup_vhf = lambda: setup(**{k: v for k, v in chosen.items() if k != "name"})
    # force knobs before
    setup(**{k: v for k, v in chosen.items() if k != "name"})
    bad16 = []
    for i in range(16):
        st = f"{i:04b}"
        print(f"  all16 {st}", flush=True)
        try:
            rr = SC.run_vhf_state(st, SS, F, self_corr=True, tag="fx")
            if not (rr["ok"] and rr["cycle"] == "legal"):
                bad16.append(st)
        except Exception as e:
            print(f"    EXC {e}", flush=True)
            bad16.append(st)
    lines.append(f"\nAll-16: **{16-len(bad16)}/16**"
                 + (f" fails {bad16}" if bad16 else "") + "\n")

    print(f"MC N={MC_N}", flush=True)
    rng = np.random.default_rng(SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{MC_N} seed={seed}", flush=True)
        try:
            setup(**{k: v for k, v in chosen.items() if k != "name"})
            r = one(SS, F, split, tag=f"_mc{i}",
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
    d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    lines.append(
        f"\n### MC N={MC_N}\n\n"
        f"- Divide **{MC_N-len(mc_fail)}/{MC_N}**\n"
        f"- mean+3σ **{m3:.3f}°** vs ≤ {PHASE8_MAX}\n"
        f"- I_LO **{max(worst_ilo, ilo_mc)*1e3:.2f}** vs ≤ {D7_MA}\n"
        f"- Rule-of-3 ≤ {3.0/MC_N*100:.1f}% [HAND] if 100/100\n"
    )
    if mc_fail:
        lines.append("- Fails: " + ", ".join(f"{i}:{s}" for i, s in mc_fail[:20]) + "\n")

    overall = (mc_ok and ph_ok and d7_ok and not cfail and fl_ok
               and not bad16)
    lines.append(f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}** "
                 f"chosen={chosen}\n")
    path = os.path.join(OUT, "summary_vhf_div3_residual_fix.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "vhf_div3_residual_knobs.txt"), "w").write(
        repr(chosen) + "\n")
    print("WROTE", path, flush=True)
    print("VHF_DIV3_RESIDUAL_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
