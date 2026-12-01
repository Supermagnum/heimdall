#!/usr/bin/env python3
"""VHF residual MC seeds: waveforms + bisection incl. correction gate [SCH].

Seeds 41/57/59/86 (SEED0=11) after self-corr accepted. Keepers off.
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
import run_p274e_split_sch as SPL  # noqa: E402
import run_vhf_d7_115 as V  # noqa: E402

V_MIN = 1.181
SS = ("ss", "mos_ss", V_MIN, 125)
F = 4.20e9
# From summary_vhf_selfcorr_verify.txt MC fails
FAIL_SEEDS = [2106495999, 1862584618, 276509287, 1561210571]
PASS_SEED = 287335974
BLOCKS = [
    ("buffer", ("xb",)),
    ("div3", ("mga", "mgb", "mgr", "mtg", "mam", "mas", "mbm", "mbs")),
    ("converter", ("xcv", "xca", "xcb", "xcx")),
    ("bias", ("xenb", "tgn", "tgp", "mpd")),
    ("ckbuf", ("xcf", "xcra", "xcrb")),
    ("johnson_core", ("xf", "xi")),          # ring FFs + inter-stage inv
    ("corr", ("xcor",)),                     # self-correct D1 gate
    ("retimers", ("xr", "xo")),              # output inv + retimer FFs
]


def setup():
    C.USE_KEEPERS = False
    C.L2.VHF_SELF_CORR = True
    V.setup()
    C.USE_KEEPERS = False
    C.L2.VHF_SELF_CORR = True


def in_block(name: str, prefixes: tuple[str, ...]) -> bool:
    nl = name.lower()
    return any(nl == p or nl.startswith(p) for p in prefixes)


def mismatch_skip(text, rng, skip_prefixes=None):
    skip_prefixes = skip_prefixes or ()
    pat = re.compile(
        r"^(\S+) \((\S+) (\S+) (\S+) (\S+)\) sg13_lv_(n|p)mos "
        r"w=([\d.]+)u l=([\d.]+)u(.*)$"
    )
    out, k = [], 0
    skipped, applied = [], []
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
        dw = rng.normal(0, EQ.DW * 1e6)
        dl = rng.normal(0, EQ.DL * 1e6)
        k += 1
        if in_block(name, skip_prefixes):
            dvt, w2, l2 = 0.0, w, l
            skipped.append((name, typ, w))
        else:
            w2 = (w + dw) * beta
            l2 = l + dl
            applied.append((abs(dvt), dvt, name, typ, w, l))
        out.append(f"vmm{k} (x_mmg{k} {g}) vsource dc={dvt:.5e}")
        out.append(
            f"{name} ({d} x_mmg{k} {s} {b}) sg13_lv_{typ}mos "
            f"w={max(w2, 0.15):.4f}u l={max(l2, 0.13):.4f}u{rest}"
        )
    applied.sort(reverse=True)
    return "\n".join(out) + "\n", skipped, applied


def build_case(seed, tag, skip_block=None, keep_raw=False):
    setup()
    split = SP.split_band("vhf", vhf_resized=True, shared=False)
    ctag, mos, vdd, temp = SS
    body, names, ideal, ndiv, duty = C.build_band_body("vhf", vdd)
    prefixes = ()
    if skip_block:
        for bn, pref in BLOCKS:
            if bn == skip_block:
                prefixes = pref
                break
    rng = np.random.default_rng(seed)
    body, skipped, applied = mismatch_skip(body, rng, prefixes)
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
        + en + EQ.nbias_standin(i_l)
    )
    stop = 3e-9 + 20 * 24 / F
    name = f"lo_res_vhf_{ctag}_{F/1e9:.2f}{tag}"
    path = os.path.join(OUT, name + ".sim")
    a = EQ.tank_amp(F)
    open(path, "w").write(
        C.HEADER.format(title=f"VHF residual {name}", mos=mos,
                        f=F, amp=a, vcm=vdd / 2, shape=0.0, offs=0.0,
                        t0=-1.0, tr=1e-12)
        + tb + "xtank (tp tn) clk\n" + body
        + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
        f"  options temp={temp}\n"
        f"  analysis tr tran stop={stop:.4e} step=5p maxstep=5p\nendc\n"
    )
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, F)
    meta = dict(skipped=skipped, applied=applied, names=names,
                ideal=ideal, ndiv=ndiv, duty=duty, vdd=vdd, path=path)
    if not keep_raw:
        base = os.path.splitext(path)[0]
        for p in (base + ".tr.raw", path, base + ".log"):
            try:
                os.remove(p)
            except OSError:
                pass
        return r, None, meta
    return r, d, meta


def fo_swing_cm(d, node_p, node_n, vdd, keep_frac=0.45):
    t = np.real(d["time"])
    keep = t >= t[-1] * keep_frac
    try:
        vp = np.real(d[node_p])[keep]
        vn = np.real(d[node_n])[keep]
    except Exception:
        return float("nan"), float("nan"), float("nan"), 0
    vd = vp - vn
    v = vd - np.mean(vd)
    s = np.sign(v)
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    if len(i) < 3:
        fo, nedge = float("nan"), len(i)
    else:
        tz = t[keep][i] - v[i] * (
            t[keep][i + 1] - t[keep][i]) / (v[i + 1] - v[i] + 1e-30)
        fo = (len(tz) - 1) / (tz[-1] - tz[0])
        nedge = len(i)
    return fo, float(np.ptp(vd) / 2), float(0.5 * (np.mean(vp) + np.mean(vn))), nedge


def fo_single(d, node, vdd, keep_frac=0.45):
    t = np.real(d["time"])
    keep = t >= t[-1] * keep_frac
    try:
        v = np.real(d[node])[keep]
    except Exception:
        return float("nan"), float("nan"), float("nan"), 0
    e = EQ.edges(t[keep], v, vdd / 2)
    if len(e) < 3:
        return float("nan"), float(np.ptp(v) / 2), float(np.mean(v)), len(e)
    return 1.0 / float(np.mean(np.diff(e))), float(np.ptp(v) / 2), float(np.mean(v)), len(e)


def classify(fo_q2, swing_q2, f_vco):
    if not (fo_q2 == fo_q2):
        return "no_toggle"
    if abs(fo_q2 / (f_vco / 3) - 1) < 0.05 and swing_q2 >= 0.12:
        return "ok_div3"
    if abs(fo_q2 / f_vco - 1) < 0.05:
        return "wrong_mode_f_vco"
    if abs(fo_q2 / (f_vco / 2) - 1) < 0.08:
        return "wrong_mode_div2"
    if swing_q2 < 0.08:
        return "collapsed_swing"
    return f"other_fo_{fo_q2/1e9:.2f}G"


def johnson_state(d, vdd, keep_frac=0.7):
    t = np.real(d["time"])
    keep = t >= t[-1] * keep_frac
    thr = vdd / 2
    bits = []
    for k in range(1, 5):
        try:
            v = np.real(d[f"x_q{k}"])[keep]
            bits.append("1" if float(np.mean(v)) > thr else "0")
        except Exception:
            bits.append("?")
    return "".join(bits)


def waveform_one(seed, label):
    print(f"=== WAVE {label} seed={seed} ===", flush=True)
    r, d, meta = build_case(seed, tag=f"_w{label}", keep_raw=True)
    vdd = meta["vdd"]
    fo_q2, sw_q2, cm_q2, _ = fo_swing_cm(d, "q2p", "q2n", vdd)
    fo_ck, sw_ck, cm_ck, _ = fo_swing_cm(d, "ckp", "ckn", vdd)
    fo_xclk, sw_xclk, _, _ = fo_single(d, "x_clk", vdd)
    fo_cf1, sw_cf1, _, _ = fo_single(d, "x_ck_f1", vdd)
    fo_q1, sw_q1, _, _ = fo_single(d, "x_q1", vdd)
    fo_d1, sw_d1, _, _ = fo_single(d, "x_d1", vdd)
    fo_r1, sw_r1, _, _ = fo_single(d, "x_r1", vdd)
    jst = johnson_state(d, vdd)
    kind = classify(fo_q2, sw_q2, F)
    base = os.path.splitext(meta["path"])[0]
    for p in (base + ".tr.raw", meta["path"], base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    top = meta["applied"][:5]
    return dict(
        seed=seed, label=label, lo_ok=r["ok"],
        fo_q2=fo_q2, sw_q2=sw_q2, cm_q2=cm_q2,
        fo_ck=fo_ck, sw_ck=sw_ck,
        fo_xclk=fo_xclk, sw_xclk=sw_xclk,
        fo_cf1=fo_cf1, sw_cf1=sw_cf1,
        fo_q1=fo_q1, sw_q1=sw_q1, fo_d1=fo_d1, sw_d1=sw_d1,
        fo_r1=fo_r1, sw_r1=sw_r1, jst=jst, kind=kind,
        max_phase=r["max_phase_err"], top_mm=top,
    )


def bisect_one(seed):
    print(f"=== BISECT seed={seed} ===", flush=True)
    rows = []
    r0, _, meta0 = build_case(seed, tag=f"_bfull", keep_raw=False)
    rows.append(("(none — full MM)", r0["ok"], meta0["applied"][:3]))
    print(f"  full MM → {'OK' if r0['ok'] else 'FAIL'}", flush=True)
    for bname, _pref in BLOCKS:
        r, _, meta = build_case(seed, tag=f"_b{bname}", skip_block=bname,
                               keep_raw=False)
        rows.append((bname, r["ok"], meta["applied"][:3]))
        print(f"  skip {bname} → {'OK' if r['ok'] else 'FAIL'} "
              f"(cleared {len(meta['skipped'])})", flush=True)
    return rows


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# VHF residual MC — waveforms + bisection [SCH + π-RC]\n\n",
        f"- ss / {V_MIN} V / 125 °C / {F/1e9:.2f} GHz; self-corr on; "
        "keepers off.\n",
        f"- Fail seeds {FAIL_SEEDS}; pass {PASS_SEED}.\n",
        "- Blocks: buffer, ÷3, converter, bias, ckbuf, johnson_core, "
        "**corr**, retimers.\n\n",
    ]
    lines.append("## 1. Waveforms\n\n")
    lines.append(
        "| seed | LO | q2 fo/sw | x_clk fo | q1 fo/sw | d1 fo/sw | "
        "r1 fo/sw | Q-state | class | top |dVt| |\n"
        "|---:|---|---|---|---|---|---|---|---|---|\n"
    )
    for i, seed in enumerate(FAIL_SEEDS):
        w = waveform_one(seed, f"fail{i}")
        top = ", ".join(f"{n}:{dv:+.0f}mV" for _, dv, n, *_ in w["top_mm"][:3])
        lines.append(
            f"| {w['seed']} | {'OK' if w['lo_ok'] else 'FAIL'} | "
            f"{w['fo_q2']/1e9 if w['fo_q2']==w['fo_q2'] else float('nan'):.3f}/"
            f"{w['sw_q2']:.2f} | "
            f"{w['fo_xclk']/1e9 if w['fo_xclk']==w['fo_xclk'] else float('nan'):.3f} | "
            f"{w['fo_q1']/1e9 if w['fo_q1']==w['fo_q1'] else float('nan'):.3f}/"
            f"{w['sw_q1']:.2f} | "
            f"{w['fo_d1']/1e9 if w['fo_d1']==w['fo_d1'] else float('nan'):.3f}/"
            f"{w['sw_d1']:.2f} | "
            f"{w['fo_r1']/1e9 if w['fo_r1']==w['fo_r1'] else float('nan'):.3f}/"
            f"{w['sw_r1']:.2f} | {w['jst']} | **{w['kind']}** | {top} |\n"
        )
    w = waveform_one(PASS_SEED, "pass")
    lines.append(
        f"| {w['seed']} | {'OK' if w['lo_ok'] else 'FAIL'} | "
        f"{w['fo_q2']/1e9:.3f}/{w['sw_q2']:.2f} | "
        f"{w['fo_xclk']/1e9:.3f} | {w['fo_q1']/1e9:.3f}/{w['sw_q1']:.2f} | "
        f"{w['fo_d1']/1e9 if w['fo_d1']==w['fo_d1'] else float('nan'):.3f}/"
        f"{w['sw_d1']:.2f} | "
        f"{w['fo_r1']/1e9:.3f}/{w['sw_r1']:.2f} | {w['jst']} | "
        f"**{w['kind']}** | — |\n"
    )

    lines.append("\n## 2. Mismatch bisection\n\n")
    culprit_votes = {}
    for seed in FAIL_SEEDS:
        rows = bisect_one(seed)
        lines.append(f"### Seed {seed}\n\n")
        lines.append("| Block MM removed | divides |\n|---|---|\n")
        culprits = []
        for bname, ok, _top in rows:
            lines.append(f"| {bname} | {'OK' if ok else 'FAIL'} |\n")
            if bname != "(none — full MM)" and ok:
                culprits.append(bname)
        culprit_votes[seed] = culprits
        lines.append(
            f"\nCulprits (removal restores): "
            f"**{', '.join(culprits) if culprits else 'none'}**\n\n"
        )

    # Vote
    from collections import Counter
    votes = Counter()
    for cs in culprit_votes.values():
        for c in cs:
            votes[c] += 1
    lines.append("## 3. Vote\n\n")
    for b, n in votes.most_common():
        lines.append(f"- **{b}**: restores {n}/{len(FAIL_SEEDS)} seeds\n")
    if votes:
        top = votes.most_common(1)[0][0]
        lines.append(f"\n**Primary suspect: `{top}`**\n")
    else:
        lines.append("\n**No single-block culprit.**\n")
        top = None

    path = os.path.join(OUT, "summary_vhf_residual_bisect.txt")
    open(path, "w").write("".join(lines))
    open(os.path.join(OUT, "vhf_residual_culprit.txt"), "w").write(
        repr(dict(votes=dict(votes), per_seed=culprit_votes, top=top)) + "\n"
    )
    print("WROTE", path, flush=True)
    print("VHF_RESIDUAL_BISECT_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
