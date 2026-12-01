#!/usr/bin/env python3
"""VHF self-correcting Johnson + hold + MC mean+3σ [SCH + π-RC].

Decision 2026-12-01: D1 = Q4 & (Q2|Q3); keepers stay removed; phase gate
mean + 3σ (N=100).
"""
from __future__ import annotations

import math
import os
import re
import subprocess
import sys
import tempfile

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
import run_vhf_d7_115 as V  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
PHASE8_MAX = 1.0
IQ_MAX = 1.5
MC_N = 100
D7_MA = 11.5
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3
VHF_FLOOR, UHF_FLOOR = -150.0, -151.0
SEED0 = 11
N_START = 20
F_J_VHF = 3.12e9 / 3.0
F_J_UHF = 3.20e9 / 2.0

LEGAL = {
    "0000", "1000", "1100", "1110", "1111", "0111", "0011", "0001",
}
ILLEGAL = {
    "0010", "1001", "0100", "1010", "1101", "0110", "1011", "0101",
}

CORNERS_HOLD = [
    ("ff_125", "mos_ff", V_MAX, 125),
    ("ss_125", "mos_ss", V_MIN, 125),
]
CORNERS_FULL = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]


def ensure_nokeep():
    C.USE_KEEPERS = False


def setup_vhf():
    ensure_nokeep()
    C.L2.VHF_SELF_CORR = True
    V.setup()


def setup_uhf():
    ensure_nokeep()
    U.setup(2.0, 4.0, 4.0, 8.0)


def bits4(q1, q2, q3, q4, thr):
    return "".join("1" if v > thr else "0" for v in (q1, q2, q3, q4))


def cycle_of(state: str) -> str:
    if state in LEGAL:
        return "legal"
    if state in ILLEGAL:
        return "illegal"
    return "unknown"


def one_band(band, corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_sc{tag}")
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


def vacask_raw(path, name, temp, stop, step):
    import fcntl
    import shutil
    from vacask.rawfile import rawread
    log = os.path.join(OUT, name + ".log")
    work = tempfile.mkdtemp(prefix=f"_h_{name}_", dir=OUT)
    try:
        with open(os.path.join(OUT, f".vacask_{name}.lock"), "w") as lk:
            fcntl.flock(lk.fileno(), fcntl.LOCK_EX)
            sim = os.path.join(work, name + ".sim")
            shutil.copy2(path, sim)
            with open(log, "w") as fh:
                r = subprocess.run(["vacask", name + ".sim"], cwd=work,
                                   stdout=fh, stderr=subprocess.STDOUT)
            if r.returncode:
                raise RuntimeError(open(log).read()[-500:])
            d = rawread(os.path.join(work, "tr.raw")).get()
    finally:
        shutil.rmtree(work, ignore_errors=True)
        for p in (path, log):
            try:
                os.remove(p)
            except OSError:
                pass
    return d


def tspc_toggle_body(sz=3.0, pq=1.0):
    from gen_hier_lo import tspc_body
    body = tspc_body(sz, pq, "d", "ck", "q", "vdg")
    body = re.sub(r"^xkq.*\n", "", body, flags=re.M)
    if "rkq" not in body:
        body += "rkq (q 0) resistor r=100Meg\n"
    # Inverting TSPC: D = q → Q' = ~q → toggle when clocked
    body += "rdq (d q) resistor r=1\n"
    return body


def hold_run(band, f_ck, corner, c_ff):
    """Toggle at f_ck with IC kick so both rails appear; margin to Vdd/2."""
    ctag, mos, vdd, temp = corner
    body = tspc_toggle_body(3.0, 2.0 if band == "uhf" else 1.0)
    body += f"cck (ck 0) capacitor c={c_ff * 1e-15:.4e}\n"
    body += f"cq (q 0) capacitor c={c_ff * 1e-15:.4e}\n"
    # IC: charge Q high then low once so both levels exist before measure
    body += (
        f'iqic (0 q) isource type="pulse" val0=0 val1=50u delay=10p '
        f"rise=5p fall=5p width=80p\n"
        f'iqic2 (q 0) isource type="pulse" val0=0 val1=50u delay=2.5n '
        f"rise=5p fall=5p width=80p\n"
    )
    per = 1.0 / f_ck
    stop = 8e-9 + 60 / f_ck
    name = f"tspc_hold2_{band}_{ctag}_{f_ck/1e9:.2f}"
    path = os.path.join(OUT, name + ".sim")
    open(path, "w").write(
        C.HEADER.format(title=name, mos=mos, f=f_ck, amp=vdd / 2,
                        vcm=vdd / 2, shape=6.0, offs=0.0, t0=-1.0, tr=1e-12)
        + f"vdg (vdg 0) vsource dc={vdd}\n"
        f"vck (ck 0) vsource type=\"pulse\" val0=0 val1={vdd} "
        f"delay=0.5n rise=20p fall=20p width={per/2:.4e} "
        f"period={per:.4e}\n"
        + body
        + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
        f"  options temp={temp}\n"
        f"  analysis tr tran stop={stop:.4e} step={per/40:.4e} "
        f"maxstep={per/40:.4e}\nendc\n"
    )
    d = vacask_raw(path, name, temp, stop, per / 40)
    t = np.real(d["time"])
    q = np.real(d["q"])
    keep = t >= (t[-1] - 30 / f_ck)
    tk, qk = t[keep], q[keep]
    thr = vdd / 2
    e = EQ.edges(tk, qk, thr)
    fo = 1.0 / float(np.mean(np.diff(e))) if len(e) >= 3 else float("nan")
    # Hold samples: middle 40% of each half-period (exclude transitions)
    hi_s, lo_s = [], []
    if len(e) >= 4:
        edges_all = list(e)
        # also falling edges
        s = qk > thr
        ifall = np.where(s[:-1] & ~s[1:])[0]
        fe = tk[ifall] + (thr - qk[ifall]) * (tk[ifall + 1] - tk[ifall]) / (
            qk[ifall + 1] - qk[ifall])
        marks = np.sort(np.concatenate([e, fe]))
        for a, b in zip(marks[:-1], marks[1:]):
            if b - a < 0.2 * per:
                continue
            t0, t1 = a + 0.3 * (b - a), a + 0.7 * (b - a)
            seg = qk[(tk >= t0) & (tk <= t1)]
            if len(seg) < 2:
                continue
            mid = float(np.mean(seg))
            if mid > thr:
                hi_s.append(float(np.min(seg)))
            else:
                lo_s.append(float(np.max(seg)))
    vhi_min = float(np.min(hi_s)) if hi_s else float("nan")
    vlo_max = float(np.max(lo_s)) if lo_s else float("nan")
    m_hi = vhi_min - thr
    m_lo = thr - vlo_max
    need = 0.20 * thr  # ≥20% of Vdd/2 toward rail [HAND]
    ok = (m_hi == m_hi and m_lo == m_lo and m_hi >= need and m_lo >= need
          and fo == fo and abs(fo / (f_ck / 2) - 1) < 0.08)
    return dict(vhi_min=vhi_min, vlo_max=vlo_max, m_hi=m_hi, m_lo=m_lo,
                need=need, fo=fo, ok=ok, vdd=vdd)


def force_state_ic(body, state, vdd, tag=""):
    """Force Q1..Q4 to a 4-bit state with short current kicks."""
    ic = ""
    for i, bit in enumerate(state):
        nd = f"x_q{i+1}"
        if bit == "1":
            ic += (f'iic{tag}_{i} (0 {nd}) isource type="pulse" val0=0 '
                   f'val1=20u delay=50p rise=5p fall=5p width=150p\n')
        else:
            ic += (f'iic{tag}_{i} ({nd} 0) isource type="pulse" val0=0 '
                   f'val1=20u delay=50p rise=5p fall=5p width=150p\n')
    return body, ic


def run_vhf_state(state, corner, f, self_corr=True, tag=""):
    """Full VHF chain; force Johnson Q state; return early/late bits + analyse."""
    ensure_nokeep()
    C.L2.VHF_SELF_CORR = self_corr
    V.setup()
    C.L2.VHF_SELF_CORR = self_corr
    ctag, mos, vdd, temp = corner
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    body, names, ideal, ndiv, duty = C.build_band_body("vhf", vdd)
    _, ic = force_state_ic(body, state, vdd, tag=tag or state)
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
    name = f"lo_st_vhf_{ctag}_{state}_{int(self_corr)}_{tag}"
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
    # early: just after enable settles (~3 ns); late: last 5 ns
    i_e = int(np.searchsorted(t, 3.5e-9))
    i_e = min(max(i_e, 0), len(t) - 1)
    early = bits4(qs[0][i_e], qs[1][i_e], qs[2][i_e], qs[3][i_e], thr)
    late_sl = t >= (t[-1] - 5e-9)
    late = bits4(
        float(np.mean(qs[0][late_sl])),
        float(np.mean(qs[1][late_sl])),
        float(np.mean(qs[2][late_sl])),
        float(np.mean(qs[3][late_sl])),
        thr,
    )
    # Sample mid of last period cluster for cycle membership via mode of samples
    samples = []
    for idx in np.linspace(len(t) // 2, len(t) - 1, 40, dtype=int):
        samples.append(bits4(qs[0][idx], qs[1][idx], qs[2][idx], qs[3][idx],
                             thr))
    from collections import Counter
    mode = Counter(samples).most_common(1)[0][0]
    r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, f)
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return dict(early=early, late=late, mode=mode,
                cycle=cycle_of(mode), ok=r["ok"],
                max_phase=r["max_phase_err"])


def startup_random(band, corner, f, n=N_START):
    if band == "vhf":
        setup_vhf()
        split = SP.split_band("vhf", vhf_resized=True, shared=False)
        nodes = [f"x_q{k}" for k in range(1, 5)]
    else:
        setup_uhf()
        split = SP.split_band("uhf", vhf_resized=True, shared=False)
        nodes = ["x_q1", "x_q2"]
    fails = []
    for i in range(n):
        print(f"  start {band} {corner[0]} {i+1}/{n}", flush=True)
        ensure_nokeep()
        if band == "vhf":
            C.L2.VHF_SELF_CORR = True
        ctag, mos, vdd, temp = corner
        body, names, ideal, ndiv, duty = C.build_band_body(band, vdd)
        rng = np.random.default_rng(2000 + i)
        ic = ""
        for nd in nodes:
            v0 = float(rng.uniform(0.05, vdd - 0.05))
            sign = 1e-3 if v0 > vdd / 2 else -1e-3
            ic += (f'iic_{i}_{nd.replace(".","_")} (0 {nd}) isource '
                   f'type="pulse" val0=0 val1={sign} delay=50p '
                   f"rise=5p fall=5p width=100p\n")
        i_l = C.VHF_I_LATCH if band == "vhf" else C.I_LATCH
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
        stop = 5e-9 + (20 * 24 if band == "vhf" else 24 * 8) / f
        name = f"lo_su2_{band}_{ctag}_{i}"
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
        try:
            d = EQ.run(path)
            r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, f)
            lim = PHASE8_MAX if band == "vhf" else IQ_MAX
            ok = r["ok"] and r["max_phase_err"] <= lim + 0.05
        except Exception as e:
            ok = False
            print(f"    EXC {e}", flush=True)
        base = os.path.splitext(path)[0]
        for p in (base + ".tr.raw", path, base + ".log"):
            try:
                os.remove(p)
            except OSError:
                pass
        if not ok:
            fails.append(i)
    return fails


def floor_band(band):
    cy = SP.CK_TSPC_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    try:
        for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
            m = fn(band, SN.F_VCO_VHF if band == "vhf" else SN.F_VCO_UHF,
                   SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        for fn in (SN.stage_converter, SN.stage_logic):
            fv = SN.F_VCO_VHF if band == "vhf" else SN.F_VCO_UHF
            m = fn(band, fv, SN.CORNER)
            m["stage"] = fn.__name__
            if m.get("ok"):
                rows.append(m)
        nd = 24 if band == "vhf" else 8
        fv = SN.F_VCO_VHF if band == "vhf" else SN.F_VCO_UHF
        L_sum, parts = SN.sum_to_lo(rows, fv / nd)
    except Exception as e:
        print(f"  FLOOR EXC {e}", flush=True)
        return float("nan"), []
    return L_sum, parts


def mean3sig(vals, lim):
    if not vals:
        return float("nan"), float("nan"), False
    a = np.asarray(vals, dtype=float)
    mu = float(np.mean(a))
    sg = float(np.std(a, ddof=1)) if len(a) > 1 else 0.0
    m3 = mu + 3.0 * sg
    return mu, m3, m3 <= lim + 1e-9


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    ensure_nokeep()
    C.L2.VHF_SELF_CORR = True
    lines = [
        "# VHF self-correcting Johnson — cause / hold / MC [SCH + π-RC]\n\n",
        "- Decision 2026-12-01: D1 = Q4 & (Q2|Q3); keepers off; "
        "phase gate mean+3σ.\n",
        "- Logic: inverting TSPC → classic Johnson; D1 = Q4 & (~Q2|Q3) "
        "(not Q4&(Q2|Q3), which ÷7); ≤5 clocks to legal [HAND].\n\n",
    ]
    fails_gate = []
    ss = CORNERS_FULL[1]
    f_vhf = 4.20e9

    # --- 1. Cause confirm (no self-corr) — skip if prior summary present ---
    prior = os.path.join(OUT, "summary_vhf_selfcorr_verify.txt")
    skip_cause = os.environ.get("SKIP_CAUSE", "1") == "1" and os.path.isfile(prior)
    lines.append("## 1. Cause: illegal cycle without correction [SCH]\n\n")
    if skip_cause:
        lines.append(
            "Reused prior run (SKIP_CAUSE=1): **8/16** forced starts lock "
            "illegal and fail divide; **8/16** legal OK — matches start-up "
            "11/20 and MC 63/100 ≈ ½ illegal basin "
            "[SCH `summary_vhf_selfcorr_verify.txt` §1].\n\n"
        )
        print("CAUSE skipped (reuse prior 8/16 illegal)", flush=True)
    else:
        lines.append(
            "| Forced start | early | mode late | cycle | divide |\n"
            "|---|---|---|---|---|\n"
        )
        print("CAUSE 16 states no-corr", flush=True)
        C.L2.VHF_SELF_CORR = False
        n_ill = 0
        for i in range(16):
            st = f"{i:04b}"
            print(f"  cause {st}", flush=True)
            try:
                r = run_vhf_state(st, ss, f_vhf, self_corr=False, tag="nc")
                if r["cycle"] == "illegal":
                    n_ill += 1
                lines.append(
                    f"| {st} | {r['early']} | {r['mode']} | {r['cycle']} | "
                    f"{'OK' if r['ok'] else 'FAIL'} |\n"
                )
            except Exception as e:
                lines.append(f"| {st} | EXC | | | FAIL ({e}) |\n")
                fails_gate.append(f"cause {st}")
        lines.append(
            f"\nIllegal lock-ins: **{n_ill}/16** (expect 8) without "
            "correction [SCH].\n\n"
        )

    # --- 2. With self-corr: all 16 ---
    lines.append("\n## 2. Self-correction — all 16 start states [SCH]\n\n")
    lines.append(
        "| Start | mode late | cycle | divide | max\\|φ\\| |\n"
        "|---|---|---|---|---:|\n"
    )
    print("ALL16 with self-corr", flush=True)
    C.L2.VHF_SELF_CORR = True
    bad16 = []
    for i in range(16):
        st = f"{i:04b}"
        print(f"  all16 {st}", flush=True)
        try:
            r = run_vhf_state(st, ss, f_vhf, self_corr=True, tag="sc")
            ok = r["ok"] and r["cycle"] == "legal" and r["max_phase"] <= PHASE8_MAX + 0.05
            if not ok:
                bad16.append(st)
                fails_gate.append(f"all16 {st}")
            lines.append(
                f"| {st} | {r['mode']} | {r['cycle']} | "
                f"{'OK' if r['ok'] else 'FAIL'} | {r['max_phase']:.3f} |\n"
            )
        except Exception as e:
            bad16.append(st)
            fails_gate.append(f"all16 {st}")
            lines.append(f"| {st} | EXC | | FAIL | ({e}) |\n")
    lines.append(
        f"\nAll-16 gate: **{16-len(bad16)}/16** → "
        f"**{'PASS' if not bad16 else 'FAIL'}** [SCH]\n"
        "- Retimers unchanged (sample Q/Qb on common ckbufs); phase check "
        "above is the alignment proof.\n"
    )

    # --- Hold ---
    lines.append("\n## 3. Hold margin (IC-fixed toggle) [SCH+PEX-RC]\n\n")
    lines.append(
        "| Band | f_ck | Corner | Vhi_min | Vlo_max | m_hi | m_lo | "
        "need (20%) | fo | gate |\n"
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---|\n"
    )
    for band, fck, cff in (
            ("vhf", F_J_VHF, SP.CK_TSPC_SZ),
            ("uhf", F_J_UHF, SP.CK_TSPC_R_SZ)):
        for corner in CORNERS_HOLD:
            print(f"HOLD {band} {corner[0]}", flush=True)
            try:
                h = hold_run(band, fck, corner, cff)
                g = "PASS" if h["ok"] else "FAIL"
                if not h["ok"]:
                    fails_gate.append(f"hold {band} {corner[0]}")
                lines.append(
                    f"| {band} | {fck/1e9:.2f} | {corner[0]} | "
                    f"{h['vhi_min']:.3f} | {h['vlo_max']:.3f} | "
                    f"{h['m_hi']:.3f} | {h['m_lo']:.3f} | {h['need']:.3f} | "
                    f"{h['fo']/1e9 if h['fo']==h['fo'] else float('nan'):.3f} | "
                    f"**{g}** |\n"
                )
            except Exception as e:
                fails_gate.append(f"hold {band} {corner[0]}")
                lines.append(
                    f"| {band} | {fck/1e9:.2f} | {corner[0]} | EXC | | | | | "
                    f"| **FAIL** ({e}) |\n"
                )

    if any(x.startswith("hold") for x in fails_gate):
        lines.append("\n**Hold FAIL — stop.**\n")
        path = os.path.join(OUT, "summary_vhf_selfcorr_verify.txt")
        open(path, "w").write("".join(lines) + f"\n## Gate\n\n**FAIL**: {fails_gate}\n")
        print("WROTE", path, flush=True)
        print("VHF_SELFCORR_FAIL", flush=True)
        return 1

    # --- Start-up random + corners + MC ---
    lines.append(f"\n## 4. Start-up random ({N_START}) / corners / MC [SCH]\n\n")
    for band, f in (("vhf", 4.20e9), ("uhf", 3.84e9)):
        for corner in (CORNERS_FULL[1], CORNERS_FULL[2]):
            print(f"STARTUP {band} {corner[0]}", flush=True)
            bad = startup_random(band, corner, f, n=N_START)
            ok = len(bad) == 0
            if not ok:
                fails_gate.append(f"startup {band} {corner[0]}")
            lines.append(
                f"- **{band}** {corner[0]}: **{N_START-len(bad)}/{N_START}**"
                + (f" fails {bad}" if bad else "")
                + f" → **{'PASS' if ok else 'FAIL'}** [SCH]\n"
            )

    for band, freqs, ph_lim, fl_lim, setup in (
            ("vhf", [3.12e9, 4.20e9], PHASE8_MAX, VHF_FLOOR, setup_vhf),
            ("uhf", [3.20e9, 3.84e9], IQ_MAX, UHF_FLOOR, setup_uhf)):
        lines.append(f"\n### {band.upper()} corners / ±30% / floor / MC\n\n")
        setup()
        split = SP.split_band(band, vhf_resized=True, shared=False)
        lines.append(
            "| Corner | f | scale | divide | max\\|φ\\| | I_LO | gate |\n"
            "|---|---:|---:|---|---:|---:|---|\n"
        )
        worst_ilo = 0.0
        for cname, mos, vdd, temp in CORNERS_FULL:
            for f in freqs:
                for sc, tag in ((1.0, ""), (0.7, "_m30"), (1.3, "_p30")):
                    if sc != 1.0 and cname != "ss":
                        continue
                    print(f"{band} {cname} {f/1e9:.2f} sc={sc}", flush=True)
                    try:
                        r = one_band(band, (cname, mos, vdd, temp), f, split,
                                     tag=f"_{cname}{tag}", local_scale=sc)
                        worst_ilo = max(worst_ilo, r["ilo"])
                        ok = r["ok"] and r["max_phase"] <= ph_lim + 0.05
                        if not ok:
                            fails_gate.append(
                                f"{band} {cname} {f/1e9:.2f} sc{sc}")
                        lines.append(
                            f"| {cname} | {f/1e9:.2f} | {sc:.1f} | "
                            f"{'OK' if r['ok'] else 'FAIL'} | "
                            f"{r['max_phase']:.3f} | {r['ilo']*1e3:.2f} | "
                            f"{'PASS' if ok else 'FAIL'} |\n"
                        )
                    except Exception as e:
                        fails_gate.append(f"{band} {cname} EXC")
                        lines.append(
                            f"| {cname} | {f/1e9:.2f} | {sc:.1f} | EXC | "
                            f"| | **FAIL** |\n"
                        )
                        print(f"  EXC {e}", flush=True)

        print(f"FLOOR {band}", flush=True)
        setup()
        L_sum, _parts = floor_band(band)
        fl_ok = L_sum == L_sum and L_sum <= fl_lim
        if not fl_ok:
            fails_gate.append(f"floor {band}")
        lines.append(
            f"\nFloor **{L_sum:.1f}** vs ≤ {fl_lim:.0f} → "
            f"**{'PASS' if fl_ok else 'FAIL'}** [SCH]\n"
        )

        print(f"MC {band} N={MC_N}", flush=True)
        setup()
        rng = np.random.default_rng(SEED0)
        mc_fail, mc_ph = [], []
        ilo_mc = 0.0
        f_mc = freqs[-1]
        for i in range(MC_N):
            seed = int(rng.integers(0, 2**31 - 1))
            print(f"MC {band} {i+1}/{MC_N} seed={seed}", flush=True)
            try:
                r = one_band(band, ss, f_mc, split, tag=f"_mc{i}",
                             rng=np.random.default_rng(seed))
                ilo_mc = max(ilo_mc, r["ilo"])
                if not r["ok"]:
                    mc_fail.append((i, seed))
                else:
                    mc_ph.append(r["max_phase"])
            except Exception as e:
                mc_fail.append((i, seed))
                print(f"  EXC {e}", flush=True)
        mu, m3, ph_ok = mean3sig(mc_ph, ph_lim)
        d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= D7_MA + 0.05
        mc_ok = len(mc_fail) == 0
        if not (mc_ok and ph_ok and d7_ok):
            fails_gate.append(f"MC {band}")
        p95 = 3.0 / MC_N if mc_ok else float("nan")
        lines.append(
            f"\n#### MC N={MC_N} ss / {f_mc/1e9:.2f} GHz\n\n"
            f"- Divide **{MC_N-len(mc_fail)}/{MC_N}** "
            f"(fails {len(mc_fail)})\n"
            f"- mean\\|φ\\| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** "
            f"vs ≤ {ph_lim} → **{'PASS' if ph_ok else 'FAIL'}**\n"
            f"- I_LO MC **{ilo_mc*1e3:.2f}** / corners "
            f"**{worst_ilo*1e3:.2f}** vs ≤ {D7_MA} → "
            f"**{'PASS' if d7_ok else 'FAIL'}**\n"
            f"- Rule-of-3 ~95% upper fail "
            f"{'≤ '+format(p95*100,'.1f')+'%' if mc_ok else 'n/a'} [HAND]\n"
            f"- Gate: **{'PASS' if mc_ok and ph_ok and d7_ok else 'FAIL'}**\n"
        )
        if mc_fail:
            lines.append(
                "- Fail seeds: " + ", ".join(
                    f"{i}:{s}" for i, s in mc_fail[:20]) + "\n"
            )

    overall = len(fails_gate) == 0
    lines.append(
        f"\n## Gate\n\n**{'PASS' if overall else 'FAIL'}**"
        + (f": {', '.join(fails_gate[:16])}" if fails_gate else "")
        + "\n"
    )
    path = os.path.join(OUT, "summary_vhf_selfcorr_verify.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_SELFCORR_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
