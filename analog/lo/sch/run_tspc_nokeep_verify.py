#!/usr/bin/env python3
"""TSPC without keepers: hold, start-up, corners, MC N=100 [SCH + π-RC].

Owner 2026-12-01: drop Q staticizers. Dynamic FF while LO clocked ≥≈1 GHz.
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

# Lowest Johnson clocks [HAND from band edges]
F_J_VHF = 3.12e9 / 3.0   # 1.04 GHz
F_J_UHF = 3.20e9 / 2.0   # 1.60 GHz (prompt ≈1.56)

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
    V.setup()


def setup_uhf():
    ensure_nokeep()
    U.setup(2.0, 4.0, 4.0, 8.0)  # common-retimer 4/8 that passed


def one_band(band, corner, f, split, tag="", rng=None, local_scale=1.0):
    path, names, ideal, ndiv, duty, v = EQ.build(
        band, f, corner, rng=rng, tag=f"_nk{tag}")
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


def tspc_toggle_body(sz=3.0, pq=1.0):
    """Standalone TSPC ÷2 (Q → D via inv), no keepers [SCH]."""
    # Use gen body without feedback, then wire inv
    from gen_hier_lo import tspc_body
    body = tspc_body(sz, pq, "d", "ck", "q", "vdg")
    # Ensure no keepers
    body = re.sub(r"^xkq.*\n", "", body, flags=re.M)
    if "rkq" not in body:
        body += "rkq (q 0) resistor r=100Meg\n"
    # Inverting feedback: d = not q
    body += (
        "xip (d q vdg vdg) sg13_lv_pmos w=1.5u l=0.13u\n"
        "xin (d q 0 0) sg13_lv_nmos w=0.75u l=0.13u\n"
    )
    return body


def hold_run(band, f_ck, corner, c_ff):
    """Toggle at f_ck; measure Q high/low margin to Vdd/2 over last cycles."""
    ctag, mos, vdd, temp = corner
    body = tspc_toggle_body(3.0, 2.0 if band == "uhf" else 1.0)
    # PEX-ish C on ck and q
    body += f"cck (ck 0) capacitor c={c_ff * 1e-15:.4e}\n"
    body += f"cq (q 0) capacitor c={c_ff * 1e-15:.4e}\n"
    stop = 5e-9 + 40 / f_ck
    name = f"tspc_hold_{band}_{ctag}_{f_ck/1e9:.2f}"
    path = os.path.join(OUT, name + ".sim")
    # Single-ended clock: shape square-ish via clk.va on ckp only — use vsource
    # Drive ck with pulse train
    per = 1.0 / f_ck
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
    # Run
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
                raise RuntimeError(open(log).read()[-400:])
            d = rawread(os.path.join(work, "tr.raw")).get()
    finally:
        shutil.rmtree(work, ignore_errors=True)
        for p in (path, log):
            try:
                os.remove(p)
            except OSError:
                pass
    t = np.real(d["time"])
    q = np.real(d["q"])
    keep = t >= t[-1] * 0.5
    tk, qk = t[keep], q[keep]
    thr = vdd / 2
    # High samples: above thr; low below
    hi = qk[qk > thr]
    lo = qk[qk <= thr]
    vhi_min = float(np.min(hi)) if len(hi) else float("nan")
    vlo_max = float(np.max(lo)) if len(lo) else float("nan")
    m_hi = vhi_min - thr
    m_lo = thr - vlo_max
    # Also fo check
    e = EQ.edges(tk, qk, thr)
    fo = 1.0 / float(np.mean(np.diff(e))) if len(e) >= 3 else float("nan")
    ok = (m_hi > 0.05 * vdd) and (m_lo > 0.05 * vdd) and (
        fo == fo and abs(fo / (f_ck / 2) - 1) < 0.05)
    return dict(vhi_min=vhi_min, vlo_max=vlo_max, m_hi=m_hi, m_lo=m_lo,
                fo=fo, ok=ok, vdd=vdd)


def startup_band(band, corner, f, n=N_START):
    """Random IC kicks on johnson nodes; count correct lock."""
    if band == "vhf":
        setup_vhf()
        split = SP.split_band("vhf", vhf_resized=True, shared=False)
        nodes = [f"x_q{k}" for k in range(1, 5)] + [
            f"x_r{k}" for k in range(1, 5)] + [f"x_r{k}b" for k in range(1, 5)]
    else:
        setup_uhf()
        split = SP.split_band("uhf", vhf_resized=True, shared=False)
        nodes = ["x_q1", "x_q2", "x_p0", "x_p1", "x_p2", "x_p3"]
    fails = []
    for i in range(n):
        # Build with IC via monkeypatch after body — use EQ.build then inject
        # Simpler: use one() which has D15 enable; add random kick by
        # temporarily wrapping build
        print(f"  start {band} {corner[0]} {i+1}/{n}", flush=True)
        # Patch: inject IC sources into a custom build
        ensure_nokeep()
        ctag, mos, vdd, temp = corner
        body, names, ideal, ndiv, duty = C.build_band_body(band, vdd)
        rng = np.random.default_rng(2000 + i)
        ic = ""
        for nd in nodes:
            if nd not in body and f"({nd} " not in body:
                # still kick; node may be created by devices
                pass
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
        name = f"lo_su_{band}_{ctag}_{i}"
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


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    ensure_nokeep()
    lines = [
        "# TSPC without keepers — hold / start-up / MC [SCH + π-RC + HAND]\n\n",
        "- Decision 2026-12-01: remove Q staticizers; dynamic while clocked.\n",
        f"- MC N={MC_N}; D7 ≤ {D7_MA} mA; VHF 8-ph ≤≈{PHASE8_MAX}°; "
        f"UHF I/Q ≤{IQ_MAX}°.\n\n",
    ]
    fails_gate = []

    # --- Hold ---
    lines.append("## 1. Hold margin (standalone TSPC ÷2) [SCH+PEX-RC]\n\n")
    lines.append(
        "| Band | f_ck GHz | Corner | Vhi_min | Vlo_max | "
        "m_hi V | m_lo V | fo GHz | gate |\n"
        "|---|---:|---|---:|---:|---:|---:|---:|---|\n"
    )
    for band, fck, cff in (
            ("vhf", F_J_VHF, SP.CK_TSPC_SZ),
            ("uhf", F_J_UHF, SP.CK_TSPC_R_SZ)):
        for corner in CORNERS_HOLD:
            print(f"HOLD {band} {corner[0]} {fck/1e9:.2f}", flush=True)
            try:
                h = hold_run(band, fck, corner, cff)
                g = "PASS" if h["ok"] else "FAIL"
                if not h["ok"]:
                    fails_gate.append(f"hold {band} {corner[0]}")
                lines.append(
                    f"| {band} | {fck/1e9:.2f} | {corner[0]} | "
                    f"{h['vhi_min']:.3f} | {h['vlo_max']:.3f} | "
                    f"{h['m_hi']:.3f} | {h['m_lo']:.3f} | "
                    f"{h['fo']/1e9 if h['fo']==h['fo'] else float('nan'):.3f} | "
                    f"**{g}** |\n"
                )
            except Exception as e:
                fails_gate.append(f"hold {band} {corner[0]}")
                lines.append(
                    f"| {band} | {fck/1e9:.2f} | {corner[0]} | "
                    f"EXC | | | | | **FAIL** ({e}) |\n"
                )

    # --- Start-up ---
    lines.append(
        f"\n## 2. Start-up ({N_START} random IC) [SCH]\n\n"
        "- D15 `en_lodiv` delay 2 ns after supplies (existing).\n"
        "- IC: 100 ps current kicks on Johnson nodes before settle.\n\n"
    )
    for band, f in (("vhf", 4.20e9), ("uhf", 3.84e9)):
        for corner in (CORNERS_FULL[1], CORNERS_FULL[2]):  # ss, ff_m40
            print(f"STARTUP {band} {corner[0]}", flush=True)
            bad = startup_band(band, corner, f, n=N_START)
            ok = len(bad) == 0
            if not ok:
                fails_gate.append(f"startup {band} {corner[0]}")
            lines.append(
                f"- **{band}** {corner[0]} @ {f/1e9:.2f} GHz: "
                f"**{N_START-len(bad)}/{N_START}** OK"
                + (f" fails {bad}" if bad else "")
                + f" → **{'PASS' if ok else 'FAIL'}** [SCH]\n"
            )

    if any("startup" in x for x in fails_gate):
        lines.append(
            "\nStart-up FAIL: D15 enable exists but random IC still "
            "mislocks. Need explicit Johnson reset or self-correction "
            "(not added this run if later MC also fails).\n"
        )

    # --- Full verify per band ---
    for band, freqs, ph_lim, fl_lim, setup in (
            ("vhf", [3.12e9, 4.20e9], PHASE8_MAX, VHF_FLOOR, setup_vhf),
            ("uhf", [3.20e9, 3.84e9], IQ_MAX, UHF_FLOOR, setup_uhf)):
        lines.append(f"\n## 3. {band.upper()} corners / ±30% / MC / floor\n\n")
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
                        continue  # ±30% only at ss to save time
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
        L_sum, parts = floor_band(band)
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
        ss = CORNERS_FULL[1]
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
        max_ph = max(mc_ph) if mc_ph else float("nan")
        d7_ok = max(worst_ilo, ilo_mc) * 1e3 <= D7_MA + 0.05
        mc_ok = len(mc_fail) == 0
        ph_ok = (not mc_ph) or max_ph <= ph_lim + 0.05
        if not (mc_ok and ph_ok and d7_ok):
            fails_gate.append(f"MC {band}")
        p95 = 3.0 / MC_N if mc_ok else float("nan")
        lines.append(
            f"\n### MC N={MC_N} ss / {f_mc/1e9:.2f} GHz\n\n"
            f"- Divide **{MC_N-len(mc_fail)}/{MC_N}** "
            f"(fails {len(mc_fail)})\n"
            f"- max\\|φ\\| **{max_ph:.3f}°** vs ≤ {ph_lim}\n"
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
        + (f": {', '.join(fails_gate[:12])}" if fails_gate else "")
        + "\n"
    )
    path = os.path.join(OUT, "summary_tspc_nokeep_verify.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("TSPC_NOKEEP_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
