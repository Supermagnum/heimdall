#!/usr/bin/env python3
"""VHF CML ÷3: sensitivity curve, self-osc, start-up [SCH].

Owner 2026-11-30: wrong-mode MC fails at cml_div3. Standalone ÷3 (tailless,
0.30 mA, k=1.5) driven by ideal diff sine — not the full LO chain.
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
import run_equiv as EQ  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
BUF_SWING_SS_420 = 0.516  # V/side @ 4.20 GHz ss V_min [SCH a3]
FAIL_SEEDS = [1529378280, 278687433, 1335484845]  # MC6/15/19 [SCH]
FREQS = [1.0e9, 2.0e9, 3.0e9, 3.12e9, 4.0e9, 4.20e9, 5.0e9, 6.0e9]
AMPS = [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70]
CORNERS = [
    ("ss", "mos_ss", V_MIN, 125),
    ("tt", "mos_tt", 1.20, 27),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
N_START = 20


def setup(wck=1.0, wlat=1.0, wscale=1.0, k=1.5, i_latch=0.30e-3):
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=i_latch, b2=4.0,
                  vhf_tailless=True, ckdrv=1.0, k=k,
                  wck=wck, wlat=wlat, wscale=wscale)
    C.L1.VARIANT["tailless"] = True
    C.L1.kick = lambda n: ""  # silicon has no kick [step3]


def div3_body(vdd, i_latch, rng=None):
    i_, rl, w = C.L1.cml_params(i_latch, vdd)
    body, outs = C.L1.div_body(3, i_, rl, w, vdd)
    body = body.replace("(vdd ", "(vdv ")
    if rng is not None:
        body = EQ.mismatch(body, rng)
    # D15-style enable on ideal NOR/latch tails if present
    body = C.L1.enable_at(body, 2e-9) if hasattr(C.L1, "enable_at") else body
    return body, outs, i_, rl, w


def write_run(tag, corner, f, amp, body, self_osc=False, ic_seed=None):
    ctag, mos, vdd, temp = corner
    vcm = vdd - 0.55 * vdd / 1.2
    a = 0.0 if self_osc else amp
    # Hold CM when self-osc (no AC)
    if self_osc:
        clk = (f"vckp (ckp 0) vsource dc={vcm:.4f}\n"
               f"vckn (ckn 0) vsource dc={vcm:.4f}\n")
        f_use = max(f, 1e9)
    else:
        clk = "xclk (ckp ckn) clk\n"
        f_use = f
    stop = 5e-9 + 80 * 3 / f_use
    name = f"div3_{tag}_{ctag}_{f_use/1e9:.2f}_a{a:.2f}"
    if ic_seed is not None:
        name += f"_ic{ic_seed}"
    path = os.path.join(OUT, name + ".sim")
    # Optional IC: random voltages on q1/q2 via short kick into nodes
    ic = ""
    if ic_seed is not None:
        rng = np.random.default_rng(ic_seed)
        for nd in ("q1p", "q1n", "q2p", "q2n", "man", "map", "mbn", "mbp"):
            v0 = float(rng.uniform(0.1, vdd - 0.1))
            ic += (f'iic_{nd} (0 {nd}) isource type="pulse" val0=0 '
                   f'val1={1e-3 if v0 > vdd/2 else -1e-3} '
                   f"delay=10p rise=5p fall=5p width=80p\n")
    open(path, "w").write(
        C.HEADER.format(title=f"VHF div3 {name}", mos=mos,
                        f=f_use, amp=a, vcm=vcm, shape=0.0, offs=0.0,
                        t0=-1.0, tr=1e-12)
        + f"vdvs (vdv 0) vsource dc={vdd}\n"
        + clk + ic + body
        + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
        f"  options temp={temp}\n"
        f"  analysis tr tran stop={stop:.4e} step={min(5e-12, 1/f_use/40):.4e} "
        f"maxstep={min(5e-12, 1/f_use/40):.4e}\nendc\n"
    )
    return path


def run_path(path):
    import fcntl
    import shutil
    from vacask.rawfile import rawread
    name = os.path.basename(path)[:-4]
    log = os.path.join(OUT, name + ".log")
    work = tempfile.mkdtemp(prefix=f"_d3_{name}_", dir=OUT)
    lock = os.path.join(OUT, f".vacask_{name}.lock")
    try:
        with open(lock, "w") as lk:
            fcntl.flock(lk.fileno(), fcntl.LOCK_EX)
            sim = os.path.join(work, name + ".sim")
            shutil.copy2(path, sim)
            with open(log, "w") as fh:
                r = subprocess.run(["vacask", name + ".sim"], cwd=work,
                                   stdout=fh, stderr=subprocess.STDOUT)
            if r.returncode:
                raise RuntimeError(open(log).read()[-400:])
            raw_src = os.path.join(work, "tr.raw")
            raw_dst = os.path.join(OUT, name + ".tr.raw")
            shutil.move(raw_src, raw_dst)
            d = rawread(raw_dst).get()
    finally:
        shutil.rmtree(work, ignore_errors=True)
        for p in (path, log, os.path.join(OUT, name + ".tr.raw")):
            try:
                os.remove(p)
            except OSError:
                pass
    return d


def fo_ok(d, f_in, vdd, n=3):
    t = np.real(d["time"])
    keep = t >= t[-1] * 0.45
    try:
        v = np.real(d["q2p"])[keep] - np.real(d["q2n"])[keep]
    except Exception:
        return False, float("nan"), 0.0
    fo, amp = _freq(t[keep], v)
    ok = (fo == fo) and abs(fo * n / f_in - 1.0) < 0.03 and amp > 0.10
    return bool(ok), float(fo), float(amp)


def _freq(t, v):
    v = v - np.mean(v)
    s = np.sign(v)
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    if len(i) < 3:
        return float("nan"), float(np.ptp(v) / 2)
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i] + 1e-30)
    return (len(tz) - 1) / (tz[-1] - tz[0]), float(np.ptp(v) / 2)


def divides(corner, f, amp, tag, rng=None, i_latch=0.30e-3):
    body, outs, *_ = div3_body(corner[2], i_latch, rng=rng)
    path = write_run(tag, corner, f, amp, body)
    try:
        d = run_path(path)
        return fo_ok(d, f, corner[2])
    except Exception as e:
        print(f"  EXC {e}", flush=True)
        return False, float("nan"), 0.0


def amin_at(corner, f, tag, rng=None, i_latch=0.30e-3):
    """Smallest amp in AMPS that divides; nan if none."""
    for a in AMPS:
        ok, fo, amp = divides(corner, f, a, tag=f"{tag}_a{a:.2f}",
                              rng=rng, i_latch=i_latch)
        print(f"  {corner[0]} {f/1e9:.2f}G amp={a:.2f} "
              f"{'OK' if ok else 'FAIL'} fo={fo/1e9:.3f}", flush=True)
        if ok:
            return a, fo
    return float("nan"), float("nan")


def self_osc(corner, tag, i_latch=0.30e-3):
    body, *_ = div3_body(corner[2], i_latch)
    path = write_run(tag + "_sosc", corner, 1e9, 0.0, body, self_osc=True)
    try:
        d = run_path(path)
        t = np.real(d["time"])
        keep = t >= t[-1] * 0.4
        v = np.real(d["q2p"])[keep] - np.real(d["q2n"])[keep]
        fo, amp = _freq(t[keep], v)
        return fo, amp
    except Exception as e:
        print(f"  sosc EXC {e}", flush=True)
        return float("nan"), 0.0


def startup(corner, f, amp, n=N_START, i_latch=0.30e-3):
    """Random IC kicks; count wrong-mode locks."""
    wrong, fails = [], 0
    for i in range(n):
        body, *_ = div3_body(corner[2], i_latch)
        path = write_run(f"su{i}", corner, f, amp, body, ic_seed=1000 + i)
        try:
            d = run_path(path)
            ok, fo, _ = fo_ok(d, f, corner[2])
        except Exception:
            ok, fo = False, float("nan")
        print(f"  start {i+1}/{n} fo={fo/1e9:.3f} {'OK' if ok else 'BAD'}",
              flush=True)
        if not ok:
            fails += 1
            wrong.append((i, fo))
    return fails, wrong


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    setup()
    lines = [
        "# VHF CML ÷3 sensitivity / self-osc / start-up [SCH]\n\n",
        "- Tailless CML, I_latch **0.30 mA**, k=1.5, wck=wlat=wscale=1 "
        "(baseline before fix).\n",
        f"- Buffer swing reference: **{BUF_SWING_SS_420:.3f} V/side** at "
        "4.20 GHz ss V_min [SCH a3].\n",
        "- Pass at a frequency if fo = f/3 ± 3 % and diff swing > 0.10 V.\n\n",
    ]

    # --- Sensitivity ---
    lines.append("## Amin (V/side) vs frequency\n\n")
    lines.append(
        "| Case | " + " | ".join(f"{f/1e9:.2f}" for f in FREQS) + " |\n"
    )
    lines.append("|---|" + "|".join(["---:"] * len(FREQS)) + "|\n")

    table = {}
    for corner in CORNERS:
        row = []
        for f in FREQS:
            print(f"=== sens {corner[0]} {f/1e9:.2f} ===", flush=True)
            a, _ = amin_at(corner, f, tag=f"nom_{corner[0]}")
            row.append(a)
        table[corner[0]] = row
        cells = " | ".join(
            f"{a:.2f}" if a == a else "—" for a in row)
        lines.append(f"| {corner[0]} nom | {cells} |\n")

    for si, seed in enumerate(FAIL_SEEDS):
        corner = CORNERS[0]  # ss
        row = []
        for f in FREQS:
            print(f"=== sens MC seed {seed} {f/1e9:.2f} ===", flush=True)
            rng = np.random.default_rng(seed)
            a, _ = amin_at(corner, f, tag=f"mc{si}", rng=rng)
            row.append(a)
        table[f"mc{si}"] = row
        cells = " | ".join(
            f"{a:.2f}" if a == a else "—" for a in row)
        lines.append(f"| ss MC seed {seed} | {cells} |\n")

    # Margin vs buffer at 4.20 ss
    a420 = table["ss"][FREQS.index(4.20e9)]
    lines.append(
        f"\nAt 4.20 GHz ss: Amin = "
        f"{f'{a420:.2f}' if a420==a420 else 'FAIL'} V; "
        f"buffer delivers **{BUF_SWING_SS_420:.3f} V** → margin "
    )
    if a420 == a420:
        lines.append(f"**{BUF_SWING_SS_420 - a420:+.3f} V** [SCH].\n\n")
    else:
        lines.append("**none** (does not divide at any amp in table) [SCH].\n\n")

    # --- Self-osc ---
    lines.append("## Self-oscillation (no AC input, CM hold)\n\n")
    lines.append("| Corner | f_osc GHz | amp V |\n|---|---:|---:|\n")
    for corner in CORNERS:
        print(f"=== sosc {corner[0]} ===", flush=True)
        fo, amp = self_osc(corner, tag=corner[0])
        lines.append(
            f"| {corner[0]} | "
            f"{fo/1e9 if fo==fo else float('nan'):.3f} | {amp:.3f} |\n"
        )

    # --- Start-up ---
    lines.append(
        f"\n## Start-up from random IC ({N_START} trials) "
        "ss / 4.20 GHz / 0.516 V\n\n"
    )
    print("=== startup ===", flush=True)
    fails, wrong = startup(CORNERS[0], 4.20e9, BUF_SWING_SS_420, n=N_START)
    lines.append(
        f"- Wrong / fail: **{fails}/{N_START}** "
        f"({'PASS' if fails == 0 else 'FAIL — wrong-mode lock-in'}) [SCH]\n"
    )
    if wrong:
        sample = ", ".join(
            f"#{i} fo={fo/1e9:.3f}" for i, fo in wrong[:8])
        lines.append(f"- Samples: {sample}\n")

    path = os.path.join(OUT, "summary_vhf_div3_sens.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("VHF_DIV3_SENS_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
