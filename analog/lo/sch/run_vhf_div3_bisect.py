#!/usr/bin/env python3
"""VHF ÷3 full-chain: waveforms + mismatch bisection [SCH + π-RC].

Owner 2026-11-30: standalone healthy; find which block's mismatch kills
the three failing seeds; classify wrong-mode vs collapsed swing.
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
FAIL_SEEDS = [1529378280, 278687433, 1335484845]
PASS_SEED = 287335974  # MC_base 1/20 under SEED0=11 [SCH]
BLOCKS = [
    ("buffer", ("xb",)),
    ("div3", ("mga", "mgb", "mgr", "mtg", "mam", "mas", "mbm", "mbs")),
    ("converter", ("xcv", "xca", "xcb", "xcx")),
    ("bias", ("xenb", "tgn", "tgp", "mpd")),
    ("ckbuf", ("xcf", "xcra", "xcrb")),
    ("johnson", ("xf", "xr", "xo", "xi")),
]


def in_block(name: str, prefixes: tuple[str, ...]) -> bool:
    nl = name.lower()
    return any(nl == p or nl.startswith(p) for p in prefixes)


def mismatch_skip(text, rng, skip_prefixes=None):
    """Full mismatch draw; devices in skip_prefixes get dVt=0 and nominal W/L.

    RNG advances for every device so the rest of the chain keeps the same
    mismatch sequence as a full run [SCH].
    """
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
        # Always draw (keep sequence)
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
    V.setup()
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
    # Separate supplies for bounce (same as EQ.build naming)
    # Use dc after settle via pulse — measure vdv node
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
    name = f"lo_bis_vhf_{ctag}_{F/1e9:.2f}{tag}"
    path = os.path.join(OUT, name + ".sim")
    a = EQ.tank_amp(F)
    open(path, "w").write(
        C.HEADER.format(title=f"VHF bisect {name}", mos=mos,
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
        return r, d if keep_raw else None, meta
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
    # frequency on differential
    v = vd - np.mean(vd)
    s = np.sign(v)
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    if len(i) < 3:
        fo = float("nan")
        nedge = len(i)
    else:
        tz = t[keep][i] - v[i] * (
            t[keep][i + 1] - t[keep][i]) / (v[i + 1] - v[i] + 1e-30)
        fo = (len(tz) - 1) / (tz[-1] - tz[0])
        nedge = len(i)
    swing = float(np.ptp(vd) / 2)
    cm = float(0.5 * (np.mean(vp) + np.mean(vn)))
    return fo, swing, cm, nedge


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
    fo = 1.0 / float(np.mean(np.diff(e)))
    return fo, float(np.ptp(v) / 2), float(np.mean(v)), len(e)


def supply_bounce(d, node, keep_frac=0.45):
    t = np.real(d["time"])
    keep = t >= t[-1] * keep_frac
    try:
        v = np.real(d[node])[keep]
    except Exception:
        return float("nan"), float("nan")
    return float(np.mean(v)), float(np.ptp(v))


def classify(fo_q2, swing_q2, f_vco):
    """wrong_mode | collapsed_feedthrough | ok | unknown."""
    if not (fo_q2 == fo_q2):
        return "no_toggle"
    if abs(fo_q2 / (f_vco / 3) - 1) < 0.05 and swing_q2 >= 0.12:
        return "ok_div3"
    if abs(fo_q2 / f_vco - 1) < 0.05:
        return "wrong_mode_f_vco"
    if abs(fo_q2 / (f_vco / 2) - 1) < 0.08:
        return "wrong_mode_div2"
    if swing_q2 < 0.08 and fo_q2 == fo_q2:
        return "collapsed_swing"
    return f"other_fo_{fo_q2/1e9:.2f}G"


def waveform_one(seed, label):
    print(f"=== WAVE {label} seed={seed} ===", flush=True)
    r, d, meta = build_case(seed, tag=f"_w{label}", keep_raw=True)
    vdd = meta["vdd"]
    fo_q2, sw_q2, cm_q2, _ = fo_swing_cm(d, "q2p", "q2n", vdd)
    fo_ck, sw_ck, cm_ck, _ = fo_swing_cm(d, "ckp", "ckn", vdd)
    fo_xclk, sw_xclk, cm_xclk, _ = fo_single(d, "x_clk", vdd)
    fo_cf1, sw_cf1, cm_cf1, _ = fo_single(d, "x_ck_f1", vdd)
    vdv_m, vdv_pp = supply_bounce(d, "vdv")
    vbuf_m, vbuf_pp = supply_bounce(d, "vbuf")
    kind = classify(fo_q2, sw_q2, F)
    # cleanup raw
    base = os.path.splitext(meta["path"])[0]
    for p in (base + ".tr.raw", meta["path"], base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return dict(
        seed=seed, label=label, lo_ok=r["ok"],
        fo_q2=fo_q2, sw_q2=sw_q2, cm_q2=cm_q2,
        fo_ck=fo_ck, sw_ck=sw_ck, cm_ck=cm_ck,
        fo_xclk=fo_xclk, sw_xclk=sw_xclk, cm_xclk=cm_xclk,
        fo_cf1=fo_cf1, sw_cf1=sw_cf1, cm_cf1=cm_cf1,
        vdv_m=vdv_m, vdv_pp=vdv_pp, vbuf_m=vbuf_m, vbuf_pp=vbuf_pp,
        kind=kind, max_phase=r["max_phase_err"],
    )


def bisect_one(seed):
    print(f"=== BISECT seed={seed} ===", flush=True)
    rows = []
    # full mismatch baseline
    r0, _, meta0 = build_case(seed, tag=f"_bfull", keep_raw=False)
    rows.append(("(none — full MM)", r0["ok"], meta0["applied"][:3]))
    print(f"  full MM → {'OK' if r0['ok'] else 'FAIL'}", flush=True)
    for bname, pref in BLOCKS:
        r, _, meta = build_case(seed, tag=f"_b{bname}", skip_block=bname,
                               keep_raw=False)
        rows.append((bname, r["ok"], meta["applied"][:3]))
        print(f"  skip {bname} → {'OK' if r['ok'] else 'FAIL'} "
              f"(cleared {len(meta['skipped'])} devs)", flush=True)
    return rows


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# VHF ÷3 full-chain waveforms + mismatch bisection [SCH + π-RC]\n\n",
        f"- ss / {V_MIN} V / 125 °C / {F/1e9:.2f} GHz; "
        f"fail seeds {FAIL_SEEDS}; pass seed {PASS_SEED}.\n",
        "- Bisection: draw full mismatch sequence; zero one block "
        "(dVt=0, nominal W/L); rest unchanged.\n\n",
    ]

    # --- 1. Waveforms ---
    lines.append("## 1. Waveforms\n\n")
    lines.append(
        "| seed | role | LO ok | q2 fo/exp GHz | q2 swing/CM V | "
        "ck swing/CM | x_clk fo/swing | ck_f1 fo/swing | "
        "vdv mean/pp | class |\n"
        "|---:|---|---|---|---|---|---|---|---|---|\n"
    )
    waves = []
    for i, seed in enumerate(FAIL_SEEDS):
        w = waveform_one(seed, f"fail{i}")
        waves.append(w)
    waves.append(waveform_one(PASS_SEED, "pass"))

    for w in waves:
        exp = F / 3
        lines.append(
            f"| {w['seed']} | {w['label']} | "
            f"{'OK' if w['lo_ok'] else 'FAIL'} | "
            f"{w['fo_q2']/1e9 if w['fo_q2']==w['fo_q2'] else float('nan'):.3f}/"
            f"{exp/1e9:.3f} | "
            f"{w['sw_q2']:.3f}/{w['cm_q2']:.3f} | "
            f"{w['sw_ck']:.3f}/{w['cm_ck']:.3f} | "
            f"{w['fo_xclk']/1e9 if w['fo_xclk']==w['fo_xclk'] else float('nan'):.3f}/"
            f"{w['sw_xclk']:.3f} | "
            f"{w['fo_cf1']/1e9 if w['fo_cf1']==w['fo_cf1'] else float('nan'):.3f}/"
            f"{w['sw_cf1']:.3f} | "
            f"{w['vdv_m']:.3f}/{w['vdv_pp']*1e3:.1f}m | "
            f"**{w['kind']}** |\n"
        )

    lines.append(
        "\nClassification: `wrong_mode_*` = ÷3 period wrong with usable "
        "swing; `collapsed_swing` = small q2 swing (counter may see "
        "feed-through); `ok_div3` = fo≈f/3 and swing≥0.12 V [SCH].\n\n"
    )

    # --- 2. Bisection ---
    lines.append("## 2. Mismatch bisection\n\n")
    culprit_votes = {}
    for seed in FAIL_SEEDS:
        rows = bisect_one(seed)
        lines.append(f"### Seed {seed}\n\n")
        lines.append("| Block MM removed | divides | note |\n|---|---|---|\n")
        # Blocks whose removal restores divide are culprits
        culprits = []
        for bname, ok, top in rows:
            note = ""
            if bname != "(none — full MM)" and ok:
                culprits.append(bname)
                note = "restores"
            if top and bname == "(none — full MM)":
                note = "top |dVt| kept: " + ", ".join(
                    f"`{n}`={dvt*1e3:.1f}mV" for _, dvt, n, *_ in top[:3]
                )
            lines.append(
                f"| {bname} | {'yes' if ok else 'no'} | {note} |\n"
            )
        lines.append("\n")
        if not culprits:
            lines.append(
                "- **No single-block removal restores divide** "
                "(multi-block or non-mismatch cause) [SCH].\n\n"
            )
        else:
            lines.append(
                f"- Culprit block(s): **{', '.join(culprits)}** [SCH]\n\n"
            )
            for c in culprits:
                culprit_votes[c] = culprit_votes.get(c, 0) + 1

    lines.append("### Culprit vote\n\n")
    if culprit_votes:
        for b, n in sorted(culprit_votes.items(), key=lambda x: -x[1]):
            lines.append(f"- **{b}**: {n}/{len(FAIL_SEEDS)} seeds\n")
    else:
        lines.append(
            "- None — single-block bisection did not isolate a cause.\n"
        )

    # Pairwise if none? optional — if no culprit, try div3+buffer
    if not culprit_votes:
        lines.append(
            "\n### Pair skip (div3+buffer, div3+converter)\n\n"
        )
        for seed in FAIL_SEEDS:
            for pair in (("div3", "buffer"), ("div3", "converter"),
                         ("buffer", "converter")):
                # custom skip both
                V.setup()
                prefs = ()
                for bn, pref in BLOCKS:
                    if bn in pair:
                        prefs = prefs + pref
                # reuse build with combined prefixes via skip_block hack
                # build_case only takes one — inline:
                print(f"=== PAIR {pair} seed={seed} ===", flush=True)
                split = SP.split_band("vhf", vhf_resized=True, shared=False)
                ctag, mos, vdd, temp = SS
                body, names, ideal, ndiv, duty = C.build_band_body("vhf", vdd)
                rng = np.random.default_rng(seed)
                body, skipped, applied = mismatch_skip(body, rng, prefs)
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
                name = f"lo_bis_pair_{seed}_{pair[0]}_{pair[1]}"
                path = os.path.join(OUT, name + ".sim")
                a = EQ.tank_amp(F)
                open(path, "w").write(
                    C.HEADER.format(title=name, mos=mos, f=F, amp=a,
                                    vcm=vdd / 2, shape=0.0, offs=0.0,
                                    t0=-1.0, tr=1e-12)
                    + tb + "xtank (tp tn) clk\n" + body
                    + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
                    f"  options temp={temp}\n"
                    f"  analysis tr tran stop={stop:.4e} step=5p "
                    f"maxstep=5p\nendc\n"
                )
                L = {"phase_c_ff": {n: 10.0 for _, n in names},
                     "r_series_ohm": {n: 8.0 for _, n in names}}
                SPL.inject_split(path, L, split, trunk_scale=1.0,
                                 local_scale=1.0)
                try:
                    d = EQ.run(path)
                    r = EQ.analyse(d, names, ideal, ndiv, duty, vdd, F)
                    ok = r["ok"]
                except Exception as e:
                    ok = False
                    print(f"  EXC {e}", flush=True)
                base = os.path.splitext(path)[0]
                for p in (base + ".tr.raw", path, base + ".log"):
                    try:
                        os.remove(p)
                    except OSError:
                        pass
                lines.append(
                    f"| seed {seed} skip {'+'.join(pair)} | "
                    f"{'yes' if ok else 'no'} |\n"
                )
                print(f"  → {'OK' if ok else 'FAIL'}", flush=True)

    path = os.path.join(OUT, "summary_vhf_div3_bisect.txt")
    open(path, "w").write("".join(lines))
    # machine-readable culprit
    open(os.path.join(OUT, "vhf_div3_bisect_culprit.txt"), "w").write(
        repr(culprit_votes) + "\n")
    print("WROTE", path, flush=True)
    print("VHF_DIV3_BISECT_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
