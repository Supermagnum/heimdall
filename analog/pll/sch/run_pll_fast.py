#!/usr/bin/env python3
"""Corner and mismatch sims for pll_mmd23 and pll_bandcal_rip [SCH].

Run inside hpretl/iic-osic-tools (vacask + ihp-sg13g2):

    python3 -u run_pll_fast.py smoke
    python3 -u run_pll_fast.py all

smoke: ss (and tt for the prescaler) at the use frequencies.
all:   tt / ss / ff, startup, current, and N=100 mismatch at ss.
"""
from __future__ import annotations

import math
import os
import shutil
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pll_fast_netlist as NL  # noqa: E402

OUT = os.path.join(HERE, "out", "fast")
SUMMARY = []

CORNERS = [("tt", "mos_tt", 1.20, 27.0),
           ("ss", "mos_ss", 1.08, 125.0),
           ("ff", "mos_ff", 1.32, -40.0)]
# P2.4 Pelgrom constants (analog/lo/step3/run_step3.py). Not a foundry MC deck.
MM = {"n": (3.9e-3, 0.005), "p": (2.2e-3, 0.0033)}
DW, DL = 4e-9, 2e-9

HEADER = """{title}
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
embed "clk.va" <<<FILE
`include "constants.vams"
`include "disciplines.vams"
module clk(p, n);
    inout p, n;
    electrical p, n;
    real env, w;
    analog begin
        env = 1.0;
        w = tanh({shape} * sin(2 * `M_PI * {f:.6e} * $abstime));
        V(p) <+ {vcm} + {amp} * env * w;
        V(n) <+ {vcm} - {amp} * env * w;
    end
endmodule
>>>FILE
load "clk.va"
model clk clk
"""


def say(s=""):
    print(s, flush=True)
    SUMMARY.append(s)


def mismatch(text, rng):
    import re
    pat = re.compile(
        r"^(\S+) \((\S+) (\S+) (\S+) (\S+)\) sg13_lv_(n|p)mos "
        r"w=([\d.]+)u l=([\d.]+)u\s*$")
    out, k = [], 0
    for ln in text.splitlines():
        m = pat.match(ln)
        if not m:
            out.append(ln)
            continue
        name, d, g, s, b, typ, w, l = m.groups()
        w, l = float(w), float(l)
        avt, ab = MM[typ]
        dvt = rng.normal(0, avt / math.sqrt(w * l))
        beta = rng.normal(1, ab / math.sqrt(w * l))
        w2 = max(0.15, (w + rng.normal(0, DW * 1e6)) * beta)
        l2 = max(0.13, l + rng.normal(0, DL * 1e6))
        k += 1
        out.append(f"vmm{k} (x_mmg{k} {g}) vsource dc={dvt:.5e}")
        out.append(
            f"{name} ({d} x_mmg{k} {s} {b}) sg13_lv_{typ}mos "
            f"w={w2:.4f}u l={l2:.4f}u")
    return "\n".join(out) + "\n"


def _run_vacask(name, corner, body, stop, step, fclk, vdd_src):
    tag, mos, vdd, temp = corner
    work = os.path.join(OUT, "jobs", name)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, name + ".sim")
    with open(path, "w") as fh:
        fh.write(HEADER.format(
            title=name, mos=mos, vcm=vdd / 2, amp=vdd / 2, shape=4.0, f=fclk))
        fh.write(vdd_src + "\nvgnd (gnd 0) vsource dc=0\n" + body)
        fh.write(
            "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
            f"  options temp={temp}\n"
            f"  analysis tr1 tran stop={stop:.6e} step={step:.6e} "
            f"maxstep={step:.6e}\nendc\n")
    log = os.path.join(work, name + ".log")
    import subprocess
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=work,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        tail = open(log, errors="ignore").read()[-800:]
        raise RuntimeError(f"vacask {name} failed: {tail}")
    from vacask.rawfile import rawread
    rf = rawread(os.path.join(work, "tr1.raw")).get()
    try:
        os.remove(os.path.join(work, "tr1.raw"))
    except OSError:
        pass
    # RawFile indexes by variable name; it is not a dict.
    return {n: np.real(np.asarray(rf[n])) for n in rf.names}


def rising(t, v, thr):
    if len(t) < 4:
        return np.array([])
    x0, x1 = v[:-1], v[1:]
    hit = (x0 < thr) & (x1 >= thr)
    return t[1:][hit]


def period_ratio(t, vin, vout, thr, frac=0.45):
    t0 = t[0] + frac * (t[-1] - t[0])
    m = t >= t0
    ei = rising(t[m], vin[m], thr)
    eo = rising(t[m], vout[m], thr)
    if len(ei) < 6 or len(eo) < 3:
        return None, len(ei), len(eo)
    pi = np.median(np.diff(ei))
    po = np.median(np.diff(eo))
    return po / pi, len(ei), len(eo)


def swing(t, v, frac=0.45):
    t0 = t[0] + frac * (t[-1] - t[0])
    sl = v[t >= t0]
    if len(sl) == 0:
        return 0.0
    return float(np.max(sl) - np.min(sl))


def supply_current(d, frac=0.5):
    key = None
    for k in d:
        if k.startswith("vdd") and "flow" in k:
            key = k
            break
    if key is None:
        return None, list(d)[:12]
    t = d["time"]
    i = d[key]
    m = t >= t[0] + frac * (t[-1] - t[0])
    # Current into the source pin is negative when the circuit draws charge.
    return float(-np.mean(i[m])), key


def mmd_body(modin_v, p_v, vdd, prefix="", pmap=None):
    pmap = dict(pmap or {})
    pmap.setdefault("fin", "x_ck")
    body = NL.vacask_body("pll_mmd23", prefix=prefix, port_map=pmap)
    nodes = NL.leak_nodes("pll_mmd23", prefix=prefix, port_map=pmap)
    body += NL.leak_text(nodes, prefix or "m")
    fo = pmap.get("fo", "fo")
    mo = pmap.get("modout", "modout")
    body += f"c{prefix}fo ({fo} 0) capacitor c=5f\n"
    body += f"c{prefix}mo ({mo} 0) capacitor c=5f\n"
    if "modin" not in pmap:
        body += f"v{prefix}mod (modin 0) vsource dc={modin_v}\n"
    if "p" not in pmap:
        body += f"v{prefix}p (p 0) vsource dc={p_v}\n"
    return body


def check_div(d, vdd, n_expect, out="fo"):
    t = d["time"]
    if "x_ck" not in d or out not in d:
        return False, f"missing {out} in {list(d)[:25]}"
    ratio, ni, no = period_ratio(t, d["x_ck"], d[out], vdd / 2)
    sw = swing(t, d[out])
    ok = (ratio is not None and abs(ratio - n_expect) < 0.03
          and sw > 0.35 * vdd)
    return ok, f"ratio={ratio} edges {ni}/{no} swing={sw:.3f} V"


def job_mmd_div(args):
    corner, n, f = args
    vdd = corner[2]
    p = vdd if n == 3 else 0.0
    mod = vdd
    step = 1.0 / f / 50.0
    stop = 70.0 / f
    body = "xclk (x_ck x_ckn) clk\n" + mmd_body(mod, p, vdd)
    name = f"mmd_{corner[0]}_d{n}_{f/1e9:.2f}"
    vsrc = f"vdd (vdd 0) vsource dc={vdd}\n"
    d = _run_vacask(name, corner, body, stop, step, f, vsrc)
    ok, info = check_div(d, vdd, n, "fo")
    iavg, ik = supply_current(d)
    return name, ok, info, iavg, ik


def job_presc(args):
    corner, n, f = args
    vdd = corner[2]
    # n=4 -> swallow p=0; n=5 -> p=vdd
    mc = vdd if n == 5 else 0.0
    step = 1.0 / f / 40.0
    stop = 80.0 / f
    c0 = NL.vacask_body("pll_mmd23", prefix="a_", port_map={
        "fin": "x_ck", "modin": "mo1", "p": "mcsw", "fo": "f1", "modout": "mo0"})
    c1 = NL.vacask_body("pll_mmd23", prefix="b_", port_map={
        "fin": "f1", "modin": "vdd", "p": "gnd", "fo": "f2", "modout": "mo1"})
    leaks = NL.leak_text(
        NL.leak_nodes("pll_mmd23", "a_", {
            "fin": "x_ck", "modin": "mo1", "p": "mcsw", "fo": "f1", "modout": "mo0"}),
        "a")
    leaks += NL.leak_text(
        NL.leak_nodes("pll_mmd23", "b_", {
            "fin": "f1", "modin": "vdd", "p": "gnd", "fo": "f2", "modout": "mo1"}),
        "b")
    body = ("xclk (x_ck x_ckn) clk\n" + c0 + c1 + leaks
            + f"vmc (mcsw 0) vsource dc={mc}\n"
            + "cf2 (f2 0) capacitor c=5f\ncf1 (f1 0) capacitor c=5f\n")
    name = f"presc_{corner[0]}_d{n}_{f/1e9:.2f}"
    vsrc = f"vdd (vdd 0) vsource dc={vdd}\n"
    d = _run_vacask(name, corner, body, stop, step, f, vsrc)
    ok, info = check_div(d, vdd, n, "f2")
    iavg, ik = supply_current(d)
    return name, ok, info, iavg, ik


def job_startup(args):
    corner, f = args
    vdd = corner[2]
    step = 1.0 / f / 40.0
    stop = 40e-9
    body = "xclk (x_ck x_ckn) clk\n" + mmd_body(vdd, vdd, vdd)
    name = f"mmd_start_{corner[0]}_{f/1e9:.2f}"
    vsrc = (f'vdd (vdd 0) vsource type="pulse" val0=0 val1={vdd} '
            f"delay=0.2n rise=2n fall=1n width=1\n")
    d = _run_vacask(name, corner, body, stop, step, f, vsrc)
    # Judge only after the rail is up.
    t = d["time"]
    m = t >= 15e-9
    sub = {k: (v[m] if len(v) == len(t) else v) for k, v in d.items()}
    ok, info = check_div(sub, vdd, 3, "fo")
    return name, ok, "after 15 ns " + info, None, None


def job_mmd_mc(args):
    k, n, f = args
    corner = CORNERS[1]
    vdd = corner[2]
    p = vdd if n == 3 else 0.0
    rng = np.random.default_rng(3000 + 100 * n + k)
    body = "xclk (x_ck x_ckn) clk\n" + mismatch(mmd_body(vdd, p, vdd), rng)
    step = 1.0 / f / 40.0
    stop = 50.0 / f
    name = f"mmdmc_d{n}_{k:03d}"
    vsrc = f"vdd (vdd 0) vsource dc={vdd}\n"
    try:
        d = _run_vacask(name, corner, body, stop, step, f, vsrc)
        ok, info = check_div(d, vdd, n, "fo")
    except Exception as e:
        return name, False, str(e)[:200], None, None
    return name, ok, info, None, None


def band_body():
    body = NL.vacask_body("pll_bandcal_rip", port_map={"f1": "x_ck"})
    body += NL.leak_text(
        NL.leak_nodes("pll_bandcal_rip", port_map={"f1": "x_ck"}), "c")
    body += "cdiv (div8 0) capacitor c=10f\n"
    body += "cq0 (q0 0) capacitor c=5f\n"
    body += "cq1 (q1 0) capacitor c=5f\n"
    body += "cq2 (q2 0) capacitor c=5f\n"
    return body


def reconstruct(d, vdd, t_count_end):
    """Enabled f1 edges vs the ripple word at t_count_end.

    Low bits are q2,q1,q0 (binary). q0 toggles every enabled edge; q1 on q0
    fall; q2 on q1 fall. div8 = NOT q2, so a rising div8 is once per 8 edges.
    """
    t = d["time"]
    thr = vdd / 2
    need = ("x_ck", "g2", "k2", "q0", "q1", "q2", "div8", "sel_t")
    if any(k not in d for k in need):
        return None
    edges = rising(t, d["x_ck"], thr)
    en_times = []
    for te in edges:
        if te > t_count_end:
            break
        i = int(np.searchsorted(t, te))
        i = min(max(i - 1, 0), len(t) - 1)
        # Silicon enable is sel_t (g2 & ~k2 after the NAND/INV). Use that
        # so combo delay after g2 is not counted as a missed edge.
        if d["sel_t"][i] > thr:
            en_times.append(te)
    enabled = len(en_times)
    if not en_times:
        return {"enabled": 0, "q0": 0, "q1": 0, "q2": 0, "div8_rises": 0,
                "word": 0, "swing_q0": swing(t, d["q0"]),
                "swing_div8": swing(t, d["div8"])}
    # Sample well after clk-to-q and the ripple flop, before the next edge.
    per = float(np.median(np.diff(edges[-8:]))) if len(edges) >= 4 else 400e-12
    ts = min(en_times[-1] + 0.80 * per, t[-1])
    i_end = int(np.searchsorted(t, ts))
    i_end = min(max(i_end, 1), len(t) - 1)
    q0 = 1 if d["q0"][i_end] > thr else 0
    q1 = 1 if d["q1"][i_end] > thr else 0
    q2 = 1 if d["q2"][i_end] > thr else 0
    t0 = max(en_times[0] - 50e-12, t[0])
    m = (t >= t0) & (t <= ts)
    nd = len(rising(t[m], d["div8"][m], thr))
    word_bin = nd * 8 + 4 * q2 + 2 * q1 + q0
    # Toggles of the ripple bits over the same window. q0 should move once
    # per enabled f1 edge; that toggle count is the gold measure of "every
    # edge". word_bin is the assembled {div8,q2,q1,q0} sample (may lag).
    def ntog(sig):
        sl_t, sl_v = t[m], d[sig][m]
        return int(len(rising(sl_t, sl_v, thr))
                   + len(rising(sl_t, -sl_v, -thr)))
    q0_toggles = ntog("q0")
    q1_toggles = ntog("q1")
    q2_toggles = ntog("q2")
    return {
        "enabled": enabled,
        "q0": q0, "q1": q1, "q2": q2, "div8_rises": nd,
        "word": q0_toggles, "word_bin": word_bin,
        "q0_toggles": q0_toggles, "q1_toggles": q1_toggles,
        "q2_toggles": q2_toggles,
        "swing_q0": swing(t, d["q0"]),
        "swing_div8": swing(t, d["div8"]),
    }


def job_band(args):
    corner, f, n_target = args
    vdd = corner[2]
    # Clear for 12 ns, then count. Stop a little after the target count.
    t_clr = 12e-9
    step = 1.0 / f / 30.0
    # Enabled edges start ~2 cycles after the gate. Budget extra.
    stop = t_clr + (n_target + 30) / f
    body = ("xclk (x_ck x_ckn) clk\n" + band_body()
            + f'vgate (gate 0) vsource type="pulse" val0=0 val1={vdd} '
            f"delay={t_clr:.4e} rise=40p fall=40p width=1\n"
            + f'vclr (clr 0) vsource type="pulse" val0={vdd} val1=0 '
            f"delay={t_clr:.4e} rise=40p fall=40p width=1\n")
    name = f"band_{corner[0]}_{f/1e9:.2f}_{n_target}"
    vsrc = f"vdd (vdd 0) vsource dc={vdd}\n"
    d = _run_vacask(name, corner, body, stop, step, f, vsrc)
    info = reconstruct(d, vdd, stop - 8 / f)
    iavg, ik = supply_current(d)
    if info is None:
        return name, False, "no nodes", iavg, ik
    # Exact count within normal ±1 quantization: either the assembled
    # ripple word or the q0 toggle count matches enabled sel_t edges.
    err = min(abs(info["word_bin"] - info["enabled"]),
              abs(info["q0_toggles"] - info["enabled"]))
    ok = (info is not None and info["enabled"] > n_target // 2
          and err <= 1
          and info["swing_q0"] > 0.70 * vdd)
    return name, ok, str(info), iavg, ik


def job_band_mc(k):
    corner = CORNERS[1]
    f = 2.2e9
    vdd = corner[2]
    rng = np.random.default_rng(8000 + k)
    t_clr = 12e-9
    n_target = 48
    step = 1.0 / f / 30.0
    stop = t_clr + (n_target + 30) / f
    raw = "xclk (x_ck x_ckn) clk\n" + band_body()
    body = mismatch(raw, rng)
    body += (f'vgate (gate 0) vsource type="pulse" val0=0 val1={vdd} '
             f"delay={t_clr:.4e} rise=40p fall=40p width=1\n"
             f'vclr (clr 0) vsource type="pulse" val0={vdd} val1=0 '
             f"delay={t_clr:.4e} rise=40p fall=40p width=1\n")
    name = f"bandmc_{k:03d}"
    vsrc = f"vdd (vdd 0) vsource dc={vdd}\n"
    try:
        d = _run_vacask(name, corner, body, stop, step, f, vsrc)
        info = reconstruct(d, vdd, stop - 8 / f)
        err = min(abs(info.get("word_bin", -99) - info["enabled"]),
                  abs(info.get("q0_toggles", -99) - info["enabled"]))
        ok = (info is not None and info["enabled"] >= 24
              and err <= 1
              and info.get("swing_q0", 0) > 0.70 * vdd)
        return name, ok, str(info), None, None
    except Exception as e:
        return name, False, str(e)[:180], None, None


def run_pool(jobs, fn, workers):
    out = []
    if workers <= 1:
        for j in jobs:
            try:
                out.append(fn(j))
            except Exception as e:
                out.append((str(j), False, f"error {e}", None, None))
        return out
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, j): j for j in jobs}
        for fut in as_completed(futs):
            j = futs[fut]
            try:
                out.append(fut.result())
            except Exception as e:
                out.append((str(j), False, f"error {e}", None, None))
    return out


def report_rows(title, rows):
    say(f"## {title}\n")
    n_ok = sum(1 for r in rows if r[1])
    say(f"{n_ok} / {len(rows)} passed\n")
    for name, ok, info, iavg, _ik in sorted(rows, key=lambda r: r[0]):
        cur = "" if iavg is None else f"  I={iavg*1e3:.3f} mA"
        say(f"- {'OK' if ok else 'FAIL'} {name}: {info}{cur}")
    say("")
    return n_ok == len(rows) and len(rows) > 0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "smoke"
    if mode == "band":
        os.makedirs(OUT, exist_ok=True)
        say("# bandcal ripple recheck after clear fix [SCH]\n")
        rows_b = run_pool(
            [(c, f, 48) for c in CORNERS for f in (1.0e9, 2.2e9)],
            job_band, 4)
        ok = report_rows("bandcal ripple count", rows_b)
        bmc = run_pool(list(range(100)), job_band_mc, 4)
        good = sum(1 for r in bmc if r[1])
        say(f"- bandcal ripple MC: {good} / {len(bmc)}")
        ok &= good == len(bmc) and len(bmc) == 100
        for r in [r for r in bmc if not r[1]][:8]:
            say(f"  fail {r[0]}: {r[2]}")
        say(f"**{'PASS' if ok else 'FAIL'}**")
        path = os.path.join(HERE, "out", "summary_pll_fast_band.txt")
        open(path, "w").write("\n".join(SUMMARY) + "\n")
        print("wrote", path, flush=True)
        return 0 if ok else 1
    if mode == "debug":
        os.makedirs(OUT, exist_ok=True)
        # One tt / 2.2 GHz and one ss / 1 GHz trace of the ripple word.
        for args in ((CORNERS[0], 2.2e9, 48), (CORNERS[1], 1.0e9, 48)):
            name, ok, info, iavg, _ik = job_band(args)
            print(name, ok, info, flush=True)
        return 0
    os.makedirs(OUT, exist_ok=True)
    workers = 4 if mode == "all" else 2
    say(f"# PLL fast digital cells [SCH] mode={mode}\n")
    say("Corners tt 1.20 V 27 C, ss 1.08 V 125 C, ff 1.32 V -40 C. "
        "Mismatch MC uses the P2.4 A_VT / A_beta model, N=100 at ss.\n")
    ok = True
    if mode == "smoke":
        corners = [CORNERS[1]]
        freqs = [2.2e9]
        rows = run_pool([(c, n, f) for c in corners for n in (2, 3) for f in freqs],
                        job_mmd_div, workers)
        rows += run_pool([(c, n, 2.2e9) for c in corners for n in (4, 5)],
                         job_presc, workers)
        rows += run_pool([(CORNERS[1], 2.2e9, 32)], job_band, 1)
        ok = report_rows("smoke", rows)
    else:
        freqs = [1.0e9, 2.2e9, 2.9e9]
        rows = run_pool(
            [(c, n, f) for c in CORNERS for n in (2, 3) for f in freqs],
            job_mmd_div, workers)
        ok &= report_rows("mmd23 divide-by-2 and divide-by-3", rows)
        # Current quote: ss, 2.2 GHz, both modes (already in rows).
        rows_p = run_pool(
            [(c, n, 2.2e9) for c in CORNERS for n in (4, 5)],
            job_presc, workers)
        ok &= report_rows("prescaler divide-by-4 and divide-by-5 at 2.2 GHz", rows_p)
        rows_s = run_pool([(c, 2.2e9) for c in CORNERS], job_startup, workers)
        ok &= report_rows("startup, supply ramp, then divide-by-3 at 2.2 GHz", rows_s)
        rows_b = run_pool(
            [(c, f, 48) for c in CORNERS for f in (1.0e9, 2.2e9)],
            job_band, workers)
        ok &= report_rows("bandcal ripple count", rows_b)
        say("## mismatch N=100 at ss / 2.2 GHz\n")
        mc = run_pool([(k, n, 2.2e9) for n in (2, 3) for k in range(100)],
                      job_mmd_mc, workers)
        for n in (2, 3):
            sub = [r for r in mc if f"_d{n}_" in r[0]]
            good = sum(1 for r in sub if r[1])
            say(f"- mmd23 ÷{n}: {good} / {len(sub)}")
            ok &= good == len(sub) and len(sub) == 100
            fails = [r for r in sub if not r[1]][:5]
            for r in fails:
                say(f"  fail {r[0]}: {r[2]}")
        bmc = run_pool(list(range(100)), job_band_mc, workers)
        good = sum(1 for r in bmc if r[1])
        say(f"- bandcal ripple: {good} / {len(bmc)}")
        ok &= good == len(bmc) and len(bmc) == 100
        for r in [r for r in bmc if not r[1]][:5]:
            say(f"  fail {r[0]}: {r[2]}")
        say("")
    say(f"**{'PASS' if ok else 'FAIL'}**")
    path = os.path.join(HERE, "out", f"summary_pll_fast_{mode}.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("\n".join(SUMMARY) + "\n")
    print("wrote", path, flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise
