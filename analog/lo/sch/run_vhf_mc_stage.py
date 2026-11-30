#!/usr/bin/env python3
"""VHF MC: find first failing stage in the 3/20 samples; propose fix; re-MC [SCH].

Same seed / load-split as run_vhf_d7_115. Probes buffer → CML ÷3 → converter
→ local ckbuf → TSPC ring → retimer. Division failures = gate failures.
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
import run_vhf_d7_115 as V  # noqa: E402

V_MIN = 1.181
MC_N = 20
MC_N50 = 50
D7_MA = 11.5
F = 4.20e9
SS = ("ss", "mos_ss", V_MIN, 125)
SEED0 = 11

# Expected fo vs f_vco (tol 5 %)
STAGES = [
    ("buffer", "ckp", 1.0),
    ("cml_div3", "q2p", 1.0 / 3.0),
    ("converter", "x_clk", 1.0 / 3.0),
    ("local_ckbuf", "x_ck_f1", 1.0 / 3.0),
    ("tspc_ring", "x_q1", 1.0 / 24.0),
    ("retimer", "x_r1", 1.0 / 24.0),
]


def fo_of(d, node, vdd, keep_frac=0.45):
    t = np.real(d["time"])
    keep = t >= t[-1] * keep_frac
    try:
        v = np.real(d[node])[keep]
    except Exception:
        return float("nan"), 0
    e = EQ.edges(t[keep], v, vdd / 2)
    if len(e) < 3:
        return float("nan"), len(e)
    return 1.0 / float(np.mean(np.diff(e))), len(e)


def first_fail(d, vdd, f_vco):
    """Return (stage, fo, expect, note) for first non-toggling / wrong-f stage."""
    for name, node, ratio in STAGES:
        fo, nedge = fo_of(d, node, vdd)
        expect = f_vco * ratio
        if not (fo == fo) or nedge < 3:
            return name, fo, expect, f"no toggle (edges={nedge})"
        if abs(fo / expect - 1.0) > 0.05:
            return name, fo, expect, f"fo {fo/1e9:.3f} vs {expect/1e9:.3f} GHz"
    return None, float("nan"), float("nan"), "all stages OK"


def mismatch_log(text, rng):
    """Like EQ.mismatch but also returns ranked |dVt| list."""
    pat = re.compile(
        r"^(\S+) \((\S+) (\S+) (\S+) (\S+)\) sg13_lv_(n|p)mos "
        r"w=([\d.]+)u l=([\d.]+)u(.*)$"
    )
    out, k = [], 0
    ranks = []
    for ln in text.splitlines():
        m = pat.match(ln)
        if not m:
            out.append(ln)
            continue
        name, d, g, s, b, typ, w, l, rest = m.groups()
        w, l = float(w), float(l)
        avt, ab = EQ.MM[typ]
        dvt = rng.normal(0, avt / math.sqrt(max(w * l, 1e-6)))
        beta = rng.normal(1, ab / math.sqrt(max(w * l, 1e-6)))
        w2 = (w + rng.normal(0, EQ.DW * 1e6)) * beta
        l2 = l + rng.normal(0, EQ.DL * 1e6)
        k += 1
        ranks.append((abs(dvt), dvt, name, typ, w, l))
        out.append(f"vmm{k} (x_mmg{k} {g}) vsource dc={dvt:.5e}")
        out.append(
            f"{name} ({d} x_mmg{k} {s} {b}) sg13_lv_{typ}mos "
            f"w={max(w2, 0.15):.4f}u l={max(l2, 0.13):.4f}u{rest}"
        )
    ranks.sort(reverse=True)
    return "\n".join(out) + "\n", ranks


def build_logged(corner, f, seed, tag, local_scale=1.0):
    """Build with logged mismatch; keep raw for probing."""
    V.setup()
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    rng = np.random.default_rng(seed)
    # Monkey-patch: build then re-mismatch with log — use EQ.build path pieces
    ctag, mos, vdd, temp = corner
    body, names, ideal, ndiv, duty = C.build_band_body("vhf", vdd)
    body, ranks = mismatch_log(body, rng)
    # Finish like EQ.build
    i_l = C.VHF_I_LATCH
    i_bias = i_l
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
        + en + EQ.nbias_standin(i_bias)
    )
    stop = 3e-9 + 20 * 24 / f
    name = f"lo_eq_vhf_{ctag}_{f/1e9:.2f}_stg{tag}"
    path = os.path.join(OUT, name + ".sim")
    a = EQ.tank_amp(f)
    open(path, "w").write(
        C.HEADER.format(title=f"P2.7.4a2 equiv {name}", mos=mos,
                        f=f, amp=a, vcm=vdd / 2, shape=0.0, offs=0.0,
                        t0=-1.0, tr=1e-12)
        + tb + "xtank (tp tn) clk\n" + body
        + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
        f"  options temp={temp}\n"
        f"  analysis tr tran stop={stop:.4e} step=5p maxstep=5p\nendc\n"
    )
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=local_scale)
    return path, names, ideal, ndiv, duty, vdd, ranks


def stage_filter(ranks, stage):
    """Top mismatch devices likely belonging to a stage (name heuristics)."""
    # Exact / prefix match — do not use substrings like "q1"/"q2" (they hit TSPC).
    prefixes = {
        "buffer": ("xb", "xbuf"),
        "cml_div3": ("mga", "mgb", "mgr", "mtg", "mam", "mas", "mbm", "mbs"),
        "converter": ("xcv", "xca", "xcb", "xcx"),
        "local_ckbuf": ("xcf", "xcra", "xcrb"),
        "tspc_ring": ("xf1", "xf2", "xf3", "xf4"),
        "retimer": ("xr1", "xr2", "xr3", "xr4"),
    }.get(stage, ())
    hits = []
    for absd, dvt, name, typ, w, l in ranks:
        nl = name.lower()
        if any(nl == p or nl.startswith(p) for p in prefixes):
            hits.append((absd, dvt, name, typ, w, l))
        if len(hits) >= 8:
            break
    return hits or ranks[:5]


def propose_fix(stage) -> dict:
    """Smallest sch knob for the failing stage [HAND]."""
    # Baseline from V.setup()
    if stage == "buffer":
        return dict(note="widen VCO buffer last stage 4/8→6/12 µm",
                    kind="buffer", knobs={})
    if stage == "cml_div3":
        return dict(note="raise VHF_I_LATCH 0.30→0.35 mA",
                    kind="cml", knobs={"vhf_i_latch": 0.35e-3})
    if stage == "converter":
        return dict(note="CKDRV 1→1.5 (taper)",
                    kind="conv", knobs={"ckdrv": 1.5})
    if stage == "local_ckbuf":
        return dict(note="ckbuf last stage 2/4→3/6 µm",
                    kind="ckbuf",
                    knobs={"CKBUF_WN2": 3.0, "CKBUF_WP2": 6.0})
    if stage in ("tspc_ring", "retimer", None):
        return dict(note="ckbuf last stage 2/4→3/6 µm (edge rate into TSPC)",
                    kind="ckbuf",
                    knobs={"CKBUF_WN2": 3.0, "CKBUF_WP2": 6.0})
    return dict(note="unknown", kind="none", knobs={})


def apply_fix(fix):
    V.setup()
    k = fix["knobs"]
    if "vhf_i_latch" in k:
        C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=k["vhf_i_latch"], b2=4.0,
                      vhf_tailless=True, ckdrv=1.0)
        C.L2.LOCAL_CKBUF = True
        C.L2.VHF_ONE_BUF_PER_FF = True
        C.L2.TSPC_SZ = 3.0
    if "ckdrv" in k:
        C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.30e-3, b2=4.0,
                      vhf_tailless=True, ckdrv=k["ckdrv"])
        C.L2.LOCAL_CKBUF = True
        C.L2.VHF_ONE_BUF_PER_FF = True
        C.L2.TSPC_SZ = 3.0
    if "CKBUF_WN2" in k:
        C.L2.CKBUF_WN2 = k["CKBUF_WN2"]
        C.L2.CKBUF_WP2 = k["CKBUF_WP2"]
        C.L2.CKBUF_WN1 = k["CKBUF_WN2"] / 2
        C.L2.CKBUF_WP1 = k["CKBUF_WP2"] / 2


def run_mc(n, tag, fix=None):
    if fix:
        apply_fix(fix)
    else:
        V.setup()
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    rng = np.random.default_rng(SEED0)
    seeds, fails, worst_ilo = [], [], 0.0
    for i in range(n):
        seed = int(rng.integers(0, 2**31 - 1))
        seeds.append(seed)
        print(f"MC{tag} {i+1}/{n} seed={seed}", flush=True)
        try:
            r = V.one(SS, F, split, tag=f"{tag}_{i}",
                      rng=np.random.default_rng(seed))
            ok = bool(r["ok"])
            worst_ilo = max(worst_ilo, float(r["ilo"]))
            if not ok:
                fails.append((i, seed))
        except Exception as e:
            fails.append((i, seed))
            print(f"  EXC {e}", flush=True)
    return seeds, fails, worst_ilo


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# VHF MC failing-stage diagnosis + fix [SCH + π-RC + HAND]\n\n",
        f"- Replay seed chain from `run_vhf_d7_115` (SEED={SEED0}).\n",
        "- Probe order: buffer → CML ÷3 → converter → local ckbuf → "
        "TSPC ring → retimer.\n\n",
    ]

    # --- 1. Find failing samples ---
    print("=== baseline MC N=20 ===", flush=True)
    seeds, fails, ilo0 = run_mc(MC_N, "_base")
    lines.append(
        f"## Baseline MC N={MC_N} ss / 4.20 GHz\n\n"
        f"- Divide OK **{MC_N - len(fails)}/{MC_N}** "
        f"(fails **{len(fails)}**)\n"
        f"- I_LO worst **{ilo0*1e3:.2f} mA** vs ≤ {D7_MA:.1f}\n\n"
    )
    if not fails:
        lines.append("No failures to diagnose.\n")
        open(os.path.join(OUT, "summary_vhf_mc_stage.txt"), "w").write(
            "".join(lines))
        print("VHF_MC_STAGE_PASS", flush=True)
        return 0

    # --- 2. Stage probe each fail ---
    lines.append("## Failing samples — first dead stage\n\n")
    lines.append(
        "| MC# | seed | first fail | fo / expect GHz | note | "
        "top |dVt| in stage |\n"
        "|---:|---:|---|---|---|---|\n"
    )
    stage_votes = {}
    for i, seed in fails:
        print(f"PROBE MC{i} seed={seed}", flush=True)
        path, names, ideal, ndiv, duty, vdd, ranks = build_logged(
            SS, F, seed, tag=f"_p{i}")
        d = EQ.run(path)
        r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, F)
        st, fo, exp, note = first_fail(d, vdd, F)
        stage_votes[st or "unknown"] = stage_votes.get(st or "unknown", 0) + 1
        hits = stage_filter(ranks, st or "retimer")
        top = ", ".join(
            f"`{n}` {typ} W={w:g} ΔVt={dvt*1e3:.1f}mV"
            for _, dvt, n, typ, w, l in hits[:3]
        )
        lines.append(
            f"| {i} | {seed} | **{st}** | "
            f"{fo/1e9 if fo==fo else float('nan'):.3f} / {exp/1e9:.3f} | "
            f"{note}; LO_ok={r['ok']} | {top} |\n"
        )
        # cleanup large raw
        base = os.path.splitext(path)[0]
        for p in (base + ".tr.raw", path, base + ".log"):
            try:
                os.remove(p)
            except OSError:
                pass

    lines.append("\n### Stage vote\n\n")
    for st, n in sorted(stage_votes.items(), key=lambda x: -x[1]):
        lines.append(f"- **{st}**: {n}/{len(fails)}\n")

    # Majority stage → fix
    top_stage = max(stage_votes, key=stage_votes.get)
    fix = propose_fix(top_stage)
    lines.append(
        f"\n## Proposed fix\n\n"
        f"- Majority fail stage: **{top_stage}**\n"
        f"- Fix: {fix['note']} [HAND]\n\n"
    )

    # --- 3. Re-MC with fix ---
    print(f"=== fix MC N=20 ({fix['note']}) ===", flush=True)
    _, fails2, ilo2 = run_mc(MC_N, "_fx", fix=fix)
    d7 = ilo2 * 1e3 <= D7_MA + 0.05
    mc_pass = len(fails2) == 0
    lines.append(
        f"## Re-MC N={MC_N} with fix\n\n"
        f"- Divide OK **{MC_N - len(fails2)}/{MC_N}** "
        f"(fails **{len(fails2)}**)\n"
        f"- I_LO worst **{ilo2*1e3:.2f} mA** vs ≤ {D7_MA:.1f} → "
        f"**{'PASS' if d7 else 'FAIL'}**\n"
        f"- Gate: **{'PASS' if mc_pass and d7 else 'FAIL'}**\n\n"
    )

    if mc_pass and d7:
        print(f"=== fix MC N={MC_N50} ===", flush=True)
        _, fails50, ilo50 = run_mc(MC_N50, "_fx50", fix=fix)
        d7_50 = ilo50 * 1e3 <= D7_MA + 0.05
        lines.append(
            f"## Re-MC N={MC_N50}\n\n"
            f"- Divide OK **{MC_N50 - len(fails50)}/{MC_N50}** "
            f"(fails **{len(fails50)}**)\n"
            f"- I_LO **{ilo50*1e3:.2f} mA** D7 "
            f"{'PASS' if d7_50 else 'FAIL'}\n"
            f"- Gate: **{'PASS' if len(fails50)==0 and d7_50 else 'FAIL'}**\n\n"
        )
        overall = len(fails50) == 0 and d7_50
    else:
        lines.append(
            "N=50 not run (N=20 still fails or D7). "
            "Stop for owner if no smaller fix fits.\n\n"
        )
        overall = False

    lines.append(
        f"## Gate\n\n**{'PASS' if overall else 'FAIL'}** — "
        f"baseline fails {len(fails)}; fix `{fix['note']}`; "
        f"post-fix N=20 fails {len(fails2)}.\n"
    )
    path = os.path.join(OUT, "summary_vhf_mc_stage.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_MC_STAGE_" + ("PASS" if overall else "FAIL"), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
