#!/usr/bin/env python3
"""P3.12 — post-layout delay and 200 kHz SNDR of the packed rx_ctsd [PEX-RC].

Magic flatten of the packed parent succeeded. The extract has no clkb pin.
The DAC tap is rx_ctsd_pass_0.tap_p. N=8192, tt/27, VDD 1.20.
Reference is the P3.9j post-layout result, 65.9 dB, clock-to-tap 1.151 ns.

Run inside the container from analog/rx/sch:
  python3 -u run_p312_ctsd.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p37g_ctsd_hr3 as G  # noqa: E402
import run_p38b_ctsd_remap as R  # noqa: E402
import run_p38n_tia_pex as TP  # noqa: E402
import run_p39d_ctsd_pex as P  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_p310", "rx_ctsd",
    "rx_ctsd.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_ctsd_pex_p312.inc")
OUT = os.path.join(HERE, "out", "summary_p312_ctsd.txt")
N = 8192
VDIFF = 0.40
VDD = 1.20
PORTS = ["ainp", "ainn", "bit", "bitb", "clk",
         "vrefp", "vrefn", "vdd", "vss"]
PEX_TAP_P = "rx_ctsd_pass_0.tap_p"


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def convert() -> None:
    body = []
    n_mos = n_r = n_c = n_dev = n_neg = 0
    for raw in open(PEX):
        line = raw.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line[0] in "Rr":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = TP.sanitize(parts[1]), TP.sanitize(parts[2])
            body.append(f"r{TP.sanitize(parts[0])} ({a} {b}) resistor r={parts[3]}")
            n_r += 1
            continue
        if line[0] in "Cc":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = TP.sanitize(parts[1]), TP.sanitize(parts[2])
            if parts[3].startswith("-") or parts[3] in ("0", "0.0"):
                n_neg += 1
                continue
            body.append(
                f"c{TP.sanitize(parts[0])} ({a} {b}) capacitor c={parts[3]}")
            n_c += 1
            continue
        if line[0] not in "Xx":
            continue
        parts = line.split()
        model = ""
        for tok in parts[1:]:
            if tok in ("sg13_lv_nmos", "sg13_lv_pmos", "rhigh", "rppd",
                       "cap_rfcmim"):
                model = tok
                break
        if model in ("sg13_lv_nmos", "sg13_lv_pmos"):
            d, g, s, b = (TP.sanitize(parts[i]) for i in range(1, 5))
            wm = __import__("re").search(r"\bw=([0-9.]+u)", line)
            lm = __import__("re").search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({d} {g} {s} {b}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_mos += 1
        elif model in ("rhigh", "rppd"):
            a, b, bn = (TP.sanitize(parts[i]) for i in range(1, 4))
            wm = __import__("re").search(r"\bw=([0-9.]+u)", line)
            lm = __import__("re").search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({a} {b} {bn}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_dev += 1
        elif model == "cap_rfcmim":
            plus, minus, bn = (TP.sanitize(parts[i]) for i in range(1, 4))
            lm = __import__("re").search(r"\bl=([0-9.]+[a-zA-Z]*)", line)
            wm = __import__("re").search(r"\bw=([0-9.]+[a-zA-Z]*)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({plus} {minus} {bn}) cap_rfcmim "
                f"w={TP.spice_len_to_u(wm.group(1))} "
                f"l={TP.spice_len_to_u(lm.group(1))}")
            n_dev += 1
    cap_nodes, dc_nodes = set(), set()
    for ln in body:
        m = __import__("re").match(r"[rcx]\S* \(([^)]+)\)", ln)
        if not m:
            continue
        nodes = m.group(1).split()
        if ln.startswith("c"):
            cap_nodes.update(nodes)
        else:
            dc_nodes.update(nodes)
    bleeds = sorted(n for n in cap_nodes - dc_nodes if n != "0")
    for i, n in enumerate(bleeds):
        body.append(f"rflood{i} ({n} 0) resistor r=1e12")
    port_s = " ".join("0" if p == "vss" else p for p in PORTS)
    port_s += " " + TP.sanitize(PEX_TAP_P)
    inc = (
        "// rx_ctsd PEX-RC [P3.12 packed]\n"
        f"subckt rx_ctsd_pex ({port_s})\n"
        + "\n".join("  " + ln for ln in body)
        + "\nends\n"
    )
    open(INC, "w").write(inc)
    print(
        f"converted mos={n_mos} R={n_r} C={n_c} pdk={n_dev} "
        f"bleeds={len(bleeds)} dropped_nonpos_c={n_neg}",
        flush=True,
    )


def sources(f_tone: float) -> str:
    tper = 1.0 / G.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    return (
        f"vsup (vdd 0) vsource dc={VDD}\n"
        "vcm (vcm 0) vsource dc=0.6\n"
        f"vrefp (vrefp 0) vsource dc={vrp}\n"
        f"vrefn (vrefn 0) vsource dc={vrn}\n"
        f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5 / max(f_tone, 1):.6e}\n"
        f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5 * tper:.6e} rise=50p fall=50p\n"
    )


def deck(f_tone: float, n_cycles: int, save: str, aname: str) -> str:
    tper = 1.0 / G.FS
    tstop = n_cycles * tper
    tstep = tper / (16.0 if n_cycles <= 32 else 8.0)
    head = P.header().replace(P.INC, INC)
    ports = "ainp ainn bit bitb clk vrefp vrefn vdd 0 tap_p"
    return (
        head
        + sources(f_tone)
        + f"xadc ({ports}) rx_ctsd_pex\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save {save} i(vsup)
  analysis {aname} tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )


def wave(tr, name: str):
    names = list(getattr(tr, "names", []) or [])
    if name in names:
        key = name
    else:
        key = None
        for k in names:
            if str(k) == name or str(k).endswith(name):
                key = k
                break
        if key is None:
            raise KeyError(f"{name} not in {names[:12]}")
    t = np.real(np.asarray(tr["time"])).ravel()
    v = np.real(np.asarray(tr[key])).ravel()
    return t, v


def crossing(t, v, level: float, t_after: float, rising: bool):
    for i in range(1, len(t)):
        if t[i] < t_after:
            continue
        if rising and v[i - 1] < level <= v[i]:
            dv = v[i] - v[i - 1]
            if dv == 0:
                return float(t[i])
            return float(t[i - 1] + (level - v[i - 1]) * (t[i] - t[i - 1]) / dv)
        if (not rising) and v[i - 1] > level >= v[i]:
            dv = v[i] - v[i - 1]
            if dv == 0:
                return float(t[i])
            return float(t[i - 1] + (level - v[i - 1]) * (t[i] - t[i - 1]) / dv)
    return None


def measure_delay(f_tone: float) -> dict:
    tper = 1.0 / G.FS
    save = "v(clk) v(bit) v(tap_p)"
    aname = "p312_delay_pex"
    say(f"vacask {aname}")
    B.run_vacask(aname, deck(f_tone, 24, save, aname))
    tr = B.raw(aname)
    t, clk = wave(tr, "clk")
    _tb, bit = wave(tr, "bit")
    _tt, vt = wave(tr, "tap_p")
    bit_ds = []
    tap_ds = []
    t_edge = 4 * tper
    while True:
        t_clk = crossing(t, clk, 0.5 * VDD, t_edge, True)
        if t_clk is None or t_clk > t[-1] - tper:
            break
        t_rise = crossing(t, bit, 0.5 * VDD, t_clk, True)
        t_fall = crossing(t, bit, 0.5 * VDD, t_clk, False)
        cands = [
            x for x in (t_rise, t_fall)
            if x is not None and 0.0 <= x - t_clk < 0.45 * tper
        ]
        if cands:
            t_bit = min(cands)
            i0 = int(np.searchsorted(t, t_clk))
            i1 = int(np.searchsorted(t, t_clk + 0.45 * tper))
            v0 = float(vt[max(i0 - 1, 0)])
            v1 = float(vt[min(i1, len(vt) - 1)])
            t_tap = crossing(t, vt, 0.5 * (v0 + v1), t_clk, v1 >= v0)
            bit_ds.append(t_bit - t_clk)
            if t_tap is not None:
                tap_ds.append(t_tap - t_clk)
        t_edge = t_clk + 0.6 * tper
    if not bit_ds or not tap_ds:
        raise RuntimeError("pex found no toggling clock edge")
    return {
        "bit_ns": float(np.median(bit_ds)) * 1e9,
        "tap_ns": float(np.median(tap_ds)) * 1e9,
        "tap_v0": float(len(tap_ds)),
        "tap_v1": float(np.min(tap_ds)) * 1e9,
    }


def current_ma(tr) -> float:
    key = "vsup:flow(br)"
    names = list(getattr(tr, "names", []) or [])
    if key not in names:
        for k in names:
            if "vsup" in str(k).lower() and "flow" in str(k).lower():
                key = k
                break
    iv = np.asarray(tr[key], dtype=float).ravel()
    n0 = len(iv) // 4
    return abs(float(np.mean(np.real(iv[n0:])))) * 1e3


def run_sndr(f_tone: float) -> dict:
    aname = "p312_sndr_pex"
    say(f"vacask {aname} f={f_tone:.1f} Hz")
    B.run_vacask(aname, deck(f_tone, N, "v(bit)", aname))
    tr = B.raw(aname)
    ys = G._sample_bits(tr, N, 1.0 / G.FS, VDD)
    G.BW = 200e3
    m = G._band_sndr(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    try:
        id_ma = current_ma(tr)
    except Exception as exc:
        say(f"current probe warn: {exc}")
        id_ma = float("nan")
    return {
        "sndr": m["sndr_db"],
        "duty": m["duty"],
        "tog": tog,
        "id_ma": id_ma,
        "nfft": m["nfft"],
        "k_bw": m["k_bw"],
    }


def main() -> int:
    open(OUT, "w").write(
        "# P3.12 packed CT Sigma-Delta post-layout delay and SNDR\n\n"
        "k_eld 0. R_ELD removed. N=8192. tt/27. VDD 1.20. Vdiff 0.40 V. "
        "Band 200 kHz.\n"
        "Extract: Magic flatten of packed rx_ctsd, minres 50. "
        "Tap node rx_ctsd_pass_0.tap_p.\n\n"
    )
    if not os.path.isfile(PEX):
        say(f"missing {PEX}")
        return 1
    convert()
    f_tone = R.inband_tone(N)
    say(f"tone {f_tone:.1f} Hz")
    say("")
    say("| Src | clk to bit ns | clk to tap ns | Tag |")
    say("|---|---:|---:|---|")
    try:
        d = measure_delay(f_tone)
    except Exception as exc:
        say("| PEX-RC | FAIL | FAIL | PEX-RC |")
        say(f"  {exc}")
        return 1
    say(
        f"| PEX-RC tt/27 | {d['bit_ns']:.3f} | {d['tap_ns']:.3f} | PEX-RC |"
    )
    say(
        f"  toggling edges {d['tap_v0']:.0f}, "
        f"shortest clk-to-tap {d['tap_v1']:.3f} ns"
    )
    say("")
    say("| Src | SNDR dB | duty | toggles | Id mA | nfft | k_bw | Tag |")
    say("|---|---:|---:|---:|---:|---:|---:|---|")
    row = run_sndr(f_tone)
    say(
        f"| PEX-RC tt/27 | {row['sndr']:.1f} | {row['duty']:.3f} | "
        f"{row['tog']} | {row['id_ma']:.3f} | {row['nfft']} | "
        f"{row['k_bw']} | PEX-RC |"
    )
    say("")
    say(
        f"P3.9j reference post-layout SNDR 65.9 dB, clock-to-tap 1.151 ns, "
        f"current 1.413 mA [PEX-RC]."
    )
    say(
        f"This extract minus the reference SNDR "
        f"{row['sndr'] - 65.9:.1f} dB [PEX-RC]."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
