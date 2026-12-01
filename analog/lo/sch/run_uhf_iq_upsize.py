#!/usr/bin/env python3
"""UHF I/Q: upsize NAND / retimer TSPC for mean+3σ ≤ ≈1.2° [SCH + Pelgrom].

Decision 2026-12-01: gate not relaxed; target mean+3σ ≤ 1.2° (N=100 ss).
Also f_max ≥ 4.42 GHz ss, floor ≤ −151, I_LO ≤ 11.5 mA.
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
import run_uhf_common_retim as U  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
SS = ("ss", "mos_ss", V_MIN, 125)
IQ_TARGET = 1.2
MC_N = 100
SEED0 = 11
D7_MA = 11.5
UHF_FLOOR = -151.0
NEED_FMAX = 4.42e9
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.20e9, 3.84e9]
FMAX_SWEEP = [3.84e9, 4.00e9, 4.20e9, 4.42e9, 4.50e9]

# (name, nand_w, tspc_sz_r, pq, buf last Wn/Wp)
CANDS = [
    ("W2_sz6_pq2_buf48", 2.0, 6.0, 2.0, (2.0, 4.0, 4.0, 8.0)),
    ("W2_sz6_pq3_buf48", 2.0, 6.0, 3.0, (2.0, 4.0, 4.0, 8.0)),
    ("W3_sz9_pq2_buf48", 3.0, 9.0, 2.0, (2.0, 4.0, 4.0, 8.0)),
    ("W2_sz6_pq2_buf612", 2.0, 6.0, 2.0, (3.0, 6.0, 6.0, 12.0)),
    ("W3_sz9_pq3_buf612", 3.0, 9.0, 3.0, (3.0, 6.0, 6.0, 12.0)),
]


def setup(nand_w, sz_r, pq, buf):
    C.USE_KEEPERS = False
    wn1, wp1, wn2, wp2 = buf
    U.setup(wn1, wp1, wn2, wp2)
    C.L2.NAND_W = float(nand_w)
    C.L2.TSPC_SZ_R = float(sz_r)
    C.L2.PQ = float(pq)
    C.USE_KEEPERS = False


def one(corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "uhf", f, corner, rng=rng, tag=f"_iq{tag}")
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
    cy = SP.CK_TSPC_R_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
        m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    for fn in (SN.stage_converter, SN.stage_logic):
        m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    return SN.sum_to_lo(rows, SN.F_VCO_UHF / 8)


def mc_probe(nand_w, sz_r, pq, buf, n=20):
    """Fast MC N=20 to rank candidates before N=100."""
    setup(nand_w, sz_r, pq, buf)
    split = SP.split_band("uhf", uhf_common_retimer=True, vhf_resized=True,
                         shared=False)
    rng = np.random.default_rng(SEED0)
    fails, phs, ilo = [], [], 0.0
    for i in range(n):
        seed = int(rng.integers(0, 2**31 - 1))
        r = one(SS, 3.84e9, split, tag=f"_p{i}",
                rng=np.random.default_rng(seed))
        ilo = max(ilo, r["ilo"])
        if not r["ok"]:
            fails.append(seed)
        else:
            phs.append(r["max_phase"])
    mu, m3, _ = mean3sig(phs, IQ_TARGET)
    return dict(fails=fails, mu=mu, m3=m3, ilo=ilo, n_ok=len(phs))


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# UHF I/Q upsizing — NAND / tspc_dff_r [SCH + Pelgrom/HAND]\n\n",
        f"- Target mean+3σ ≤ **{IQ_TARGET}°** (N={MC_N} ss); "
        f"prior 1.632° [SCH].\n",
        "- Pelgrom: 1.632/1.2 ≈ 1.36 → area ×≈1.85; try W×2–3 [HAND].\n\n",
    ]
    # Quick N=20 screen
    lines.append("## 1. Screen MC N=20\n\n")
    ranked = []
    for name, nw, sz, pq, buf in CANDS:
        print(f"PROBE {name}", flush=True)
        p = mc_probe(nw, sz, pq, buf, n=20)
        print(f"  fails={len(p['fails'])} m3={p['m3']:.3f} "
              f"I={p['ilo']*1e3:.2f}", flush=True)
        lines.append(
            f"- **{name}**: {p['n_ok']}/20 OK, mean+3σ **{p['m3']:.3f}°**, "
            f"I_LO **{p['ilo']*1e3:.2f}** mA\n"
        )
        ranked.append((p["m3"] if p["m3"] == p["m3"] else 99.0,
                       len(p["fails"]), name, nw, sz, pq, buf, p))
    ranked.sort()
    # Prefer 0 fails and lowest m3 under target, else best m3
    chosen = None
    for m3, nf, name, nw, sz, pq, buf, p in ranked:
        if nf == 0 and m3 <= IQ_TARGET + 0.15:  # headroom before N=100
            chosen = (name, nw, sz, pq, buf)
            break
    if chosen is None and ranked:
        # take best m3 with 0 fails, else best overall
        for m3, nf, name, nw, sz, pq, buf, p in ranked:
            if nf == 0:
                chosen = (name, nw, sz, pq, buf)
                break
        if chosen is None:
            m3, nf, name, nw, sz, pq, buf, p = ranked[0]
            chosen = (name, nw, sz, pq, buf)

    name, nw, sz, pq, buf = chosen
    lines.append(f"\n## 2. Full verify `{name}` "
                 f"(NAND={nw}u, sz_r={sz}, pq={pq}, buf={buf})\n\n")
    setup(nw, sz, pq, buf)
    split = SP.split_band("uhf", uhf_common_retimer=True, vhf_resized=True,
                         shared=False)

    worst_ilo = 0.0
    cfail = []
    lines.append(
        "| Corner | f | scale | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---|---:|---:|---|---:|---:|---|\n"
    )
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            for sc, tag in ((1.0, ""), (0.7, "_m30"), (1.3, "_p30")):
                if sc != 1.0 and cname != "ss":
                    continue
                print(f"uhf {cname} {f/1e9:.2f} sc={sc}", flush=True)
                r = one((cname, mos, vdd, temp), f, split,
                        tag=f"_{cname}{tag}", local_scale=sc)
                worst_ilo = max(worst_ilo, r["ilo"])
                ok = r["ok"] and r["max_phase"] <= IQ_TARGET + 0.3
                if not ok:
                    cfail.append((cname, f, sc))
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | {sc:.1f} | "
                    f"{'OK' if r['ok'] else 'FAIL'} | {r['max_phase']:.3f} | "
                    f"{r['ilo']*1e3:.2f} | {'PASS' if ok else 'FAIL'} |\n"
                )

    # f_max
    print("FMAX", flush=True)
    fmax_ok_f = None
    for f in FMAX_SWEEP:
        r = one(SS, f, split, tag=f"_fm{f/1e9:.2f}")
        ok = r["ok"]
        print(f"  fmax {f/1e9:.2f} {'OK' if ok else 'FAIL'}", flush=True)
        if ok:
            fmax_ok_f = f
        else:
            break
    fmax_pass = fmax_ok_f is not None and fmax_ok_f >= NEED_FMAX - 1e6
    lines.append(
        f"\nf_max ss last OK **{(fmax_ok_f or 0)/1e9:.2f}** GHz vs ≥ "
        f"{NEED_FMAX/1e9:.2f} → **{'PASS' if fmax_pass else 'FAIL'}**\n"
    )

    L_sum, _ = floor_db()
    fl_ok = L_sum == L_sum and L_sum <= UHF_FLOOR
    lines.append(
        f"Floor **{L_sum:.1f}** vs ≤ {UHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL'}**\n"
    )

    print(f"MC N={MC_N}", flush=True)
    rng = np.random.default_rng(SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{MC_N} seed={seed}", flush=True)
        try:
            r = one(SS, 3.84e9, split, tag=f"_mc{i}",
                    rng=np.random.default_rng(seed))
            ilo_mc = max(ilo_mc, r["ilo"])
            if not r["ok"]:
                mc_fail.append((i, seed))
            else:
                mc_ph.append(r["max_phase"])
        except Exception as e:
            mc_fail.append((i, seed))
            print(f"  EXC {e}", flush=True)
    mu, m3, ph_ok = mean3sig(mc_ph, IQ_TARGET)
    d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    lines.append(
        f"\n### MC N={MC_N} ss / 3.84 GHz\n\n"
        f"- Divide **{MC_N-len(mc_fail)}/{MC_N}**\n"
        f"- mean\\|φ\\| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** "
        f"vs ≤ {IQ_TARGET} → **{'PASS' if ph_ok else 'FAIL'}**\n"
        f"- I_LO **{max(worst_ilo, ilo_mc)*1e3:.2f}** vs ≤ {D7_MA}\n"
        f"- Rule-of-3 ≤ {3.0/MC_N*100:.1f}% [HAND] if 100/100\n"
    )
    overall = mc_ok and ph_ok and d7_ok and fl_ok and fmax_pass and not cfail
    lines.append(
        f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}** "
        f"sizes NAND={nw}u sz_r={sz} pq={pq} buf={buf}\n"
    )
    path = os.path.join(OUT, "summary_uhf_iq_upsize.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "uhf_iq_upsize_knobs.txt"), "w").write(
        repr(dict(name=name, nand_w=nw, sz_r=sz, pq=pq, buf=buf)) + "\n")
    print("WROTE", path, flush=True)
    print("UHF_IQ_UPSIZE_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
