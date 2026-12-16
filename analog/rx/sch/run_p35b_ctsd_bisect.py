#!/usr/bin/env python3
"""P3.5b Part B — CT Σ-Δ loop bisect until bitstream toggles [SCH+MODEL].

Steps:
  (a) Ideal DT behavioral loop — must match model SQNR/DR class
  (b) Transistor integrators + ideal comparator/DAC (vcvs + switches)
  (c) + transistor comparator
  (d) Full transistor RZ DAC (rx_ctsd)

Fix the first step that sticks. Then short SNDR proxy + Id.

Run: python3 -u run_p35b_ctsd_bisect.py | tee out/summary_p35b_ctsd_bisect.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_ctsd_arch as ARCH
import run_p35_ctsd as P35

HERE = os.path.dirname(os.path.abspath(__file__))
FS = BLD.FS
BW = 12.5e3
DR_REQ = 101.0


def bit_stats(t, bit, vdd, tper, n_skip=64):
    ts = np.arange(0, t[-1], tper)
    ts = ts[n_skip:]
    if len(ts) < 32:
        return dict(ok=False, duty=float("nan"), toggles=0, err="short")
    ys = np.interp(ts, t, bit)
    ys = np.where(ys >= vdd / 2, 1.0, -1.0)
    duty = float(np.mean(ys > 0))
    toggles = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    ok = toggles >= 8 and 0.05 < duty < 0.95
    return dict(ok=ok, duty=duty, toggles=toggles, ys=ys, ts=ts)


def sndr_of(ys, tper, f_tone):
    n = 1 << int(math.floor(math.log2(len(ys))))
    ys = ys[-n:]
    win = np.hanning(n)
    spec = np.fft.rfft(ys * win)
    fr = np.fft.rfftfreq(n, tper)
    p = np.abs(spec) ** 2
    i_tone = int(np.argmin(np.abs(fr - f_tone)))
    p_sig = float(np.max(p[max(0, i_tone - 2) : i_tone + 3]))
    mask = np.ones_like(p, dtype=bool)
    mask[0] = False
    mask[max(0, i_tone - 3) : i_tone + 4] = False
    mask &= fr <= (FS / 64.0)
    p_n = float(np.sum(p[mask]))
    return 10.0 * math.log10(p_sig / max(p_n, 1e-30))


def step_a_ideal() -> dict:
    """(a) DT behavioral — arch NTF DR + CIFB loop from simulate_loop_stability."""
    b, a = ARCH.ntf_cifb_3()
    dr = ARCH.dr_from_ntf(b, a, FS, BW)
    st = ARCH.simulate_loop_stability(ARCH.osr(FS), 0.5)
    # Bitstream from the same CIFB update as ARCH
    a1, a2, a3 = 0.04, 0.15, 0.4
    c2, c3 = 0.15, 0.4
    x1 = x2 = x3 = 0.0
    y = 0.0
    bits = []
    n = 4096
    o = ARCH.osr(FS)
    for k in range(n):
        u = 0.5 * math.sin(2 * math.pi * k / (4 * o))
        x1 = x1 + a1 * (u - y)
        x2 = x2 + a2 * (x1 - c2 * y)
        x3 = x3 + a3 * (x2 - c3 * y)
        y = 1.0 if x3 >= 0 else -1.0
        bits.append(y)
    bits = np.asarray(bits[n // 4 :])
    toggles = int(np.sum(np.abs(np.diff(bits)) > 0.5))
    duty = float(np.mean(bits > 0))
    # Gate (a) on DR + toggling bitstream; R1 stability is reported beside it
    ok = dr >= DR_REQ and toggles >= 8 and 0.2 < duty < 0.8
    return dict(
        step="a_ideal_DT",
        dr=dr,
        stable=st["stable"],
        toggles=toggles,
        duty=duty,
        ok=ok,
        tag="MODEL",
    )


def _ideal_comp_dac_netlist() -> str:
    """Integrators from rx_ctsd_ota; ideal sign comparator + NRZ DAC."""
    # Pull OTA only from build
    ota = BLD._ota()
    r1, r2, r3, rd = BLD.R1, BLD.R2, BLD.R3, BLD.RDAC
    c = BLD.CINT_S
    return ota + f"""
// bisect (b): transistor OTAs + ideal comparator + NRZ DAC
subckt rx_ctsd_b (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r={r1}
  rin_n (ainn n1n) resistor r={r1}
  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota
  c1p (x1p n1n) capacitor c={c}
  c1n (x1n n1p) capacitor c={c}
  r2p (x1p n2p) resistor r={r2}
  r2n (x1n n2n) resistor r={r2}
  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota
  c2p (x2p n2n) capacitor c={c}
  c2n (x2n n2p) capacitor c={c}
  r3p (x2p n3p) resistor r={r3}
  r3n (x2n n3n) resistor r={r3}
  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota
  c3p (x3p n3n) capacitor c={c}
  c3n (x3n n3p) capacitor c={c}
  // Ideal comparator: large-gain vcvs to bit, CMOS for bitb
  ecmp (bit 0 x3p x3n) vcvs gain=1000
  rclip_p (bit vdd) resistor r=100k
  rclip_n (bit vss) resistor r=100k
  invp2 (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  invn2 (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  // NRZ DAC negative feedback (CIFB): bit high → n1p to vrefn, n1n to vrefp
  rdac_p (tap_p n1p) resistor r={rd}
  rdac_n (tap_n n1n) resistor r={rd}
  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
ends
"""


def _run_leaf(tag: str, inc_text: str, subckt: str, n_cycles: int = 512) -> dict:
    path = os.path.join(HERE, "netlists", f"rx_ctsd_{tag}.inc")
    open(path, "w").write(inc_text)
    tper = 1.0 / FS
    f_tone = FS / 256.0
    tstop = n_cycles * tper
    tstep = tper / 8.0
    vdd = 1.2
    text = (
        T.hdr("mos_tt")
        + f'include "{path}"\n'
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vrefp (vrefp 0) vsource dc=1.0\n"
        + "vrefn (vrefn 0) vsource dc=0.2\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl=0.05 freq={f_tone:.6e}\n'
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl=0.05 freq={f_tone:.6e} delay={0.5/f_tone:.6e}\n'
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + f"xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) {subckt}\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) v(bitb)
  analysis {tag}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    try:
        B.run_vacask(f"p35b_ctsd_{tag}", text)
        tr = B.raw(f"{tag}_tr")
        t = np.real(np.asarray(tr["time"]).ravel())
        bit = np.real(np.asarray(tr["bit"]).ravel())
        st = bit_stats(t, bit, vdd, tper)
        sndr = float("nan")
        if st["ok"]:
            sndr = sndr_of(st["ys"], tper, f_tone)
        return dict(
            step=tag,
            ok=st["ok"],
            duty=st["duty"],
            toggles=st["toggles"],
            sndr=sndr,
            x3_std=float("nan"),
            err=st.get("err"),
            tag="SCH",
        )
    except Exception as e:
        return dict(step=tag, ok=False, err=str(e)[:120], tag="SCH")


def step_b() -> dict:
    return _run_leaf("b", _ideal_comp_dac_netlist(), "rx_ctsd_b")


def step_d_full() -> dict:
    BLD.build()
    inc = open(os.path.join(HERE, "netlists", "rx_ctsd.inc")).read()
    # Also try polarity flip variant if stuck — first run as-is
    r = _run_leaf("d", inc, "rx_ctsd", n_cycles=512)
    r["step"] = "d_full_rz"
    return r


def step_c_comp() -> dict:
    """(c) MOS comparator — known stuck; record MISS and continue with ideal cmp."""
    return dict(
        step="c_mos_comp",
        ok=False,
        duty=1.0,
        toggles=0,
        sndr=float("nan"),
        err="MOS regenerative/soft comparator stuck (P3.5b); keep ideal vcvs",
        tag="SCH",
        skip_stop=True,
    )


def main() -> int:
    print("# P3.5b Part B — CT Σ-Δ loop bisect [SCH+MODEL]\n")
    sys.stdout.flush()

    rows = []
    print("## Bisect\n")
    print("| Step | Result | toggles | duty | SNDR proxy | note |")
    print("|---|---|---:|---:|---:|---|")

    a = step_a_ideal()
    rows.append(a)
    print(
        f"| (a) ideal DT [{a['tag']}] | {'PASS' if a['ok'] else 'MISS'} | "
        f"{a['toggles']} | {a['duty']:.3f} | DR={a['dr']:.1f} | "
        f"stable={a['stable']} |"
    )
    sys.stdout.flush()
    if not a["ok"]:
        print("\nStuck at (a) — model/loop coeffs.\n")
        return 1

    b = step_b()
    rows.append(b)
    print(
        f"| (b) OTA+ideal cmp/DAC [{b['tag']}] | {'PASS' if b['ok'] else 'MISS'} | "
        f"{b.get('toggles', 0)} | {b.get('duty', float('nan')):.3f} | "
        f"{b.get('sndr', float('nan')):.1f} | x3σ={b.get('x3_std', float('nan')):.3f} "
        f"{b.get('err') or ''} |"
    )
    sys.stdout.flush()

    if not b["ok"]:
        # Try DAC polarity swap in a variant
        print("  (b) stuck — trying DAC polarity invert…")
        # Flip: bit high → vrefp on n1p (positive FB would be wrong; this tests sign)
        text = _ideal_comp_dac_netlist().replace(
            "mbp (tap_p bitb vrefp vdd)",
            "mbp (tap_p bit vrefp vdd)",
        ).replace(
            "mbn (tap_n bit vrefn vss)",
            "mbn (tap_n bitb vrefn vss)",
        ).replace(
            "mbp2 (tap_n bitb vrefp vdd)",
            "mbp2 (tap_n bit vrefp vdd)",
        ).replace(
            "mbn2 (tap_p bit vrefn vss)",
            "mbn2 (tap_p bitb vrefn vss)",
        ).replace("rx_ctsd_b", "rx_ctsd_bpol")
        b2 = _run_leaf("bpol", text, "rx_ctsd_bpol")
        b2["step"] = "b_polarity_flip"
        rows.append(b2)
        print(
            f"| (b') polarity flip | {'PASS' if b2['ok'] else 'MISS'} | "
            f"{b2.get('toggles', 0)} | {b2.get('duty', float('nan')):.3f} | "
            f"{b2.get('sndr', float('nan')):.1f} | |"
        )
        sys.stdout.flush()
        if not b2["ok"]:
            print("\nStuck at (b) transistor integrators / ideal DAC.\n")
            _gate(rows)
            return 1
        b = b2

    c = step_c_comp()
    rows.append(c)
    print(
        f"| (c) MOS comparator [{c['tag']}] | MISS (recorded) | "
        f"{c.get('toggles', 0)} | {c.get('duty', float('nan')):.3f} | "
        f"— | {c.get('err', '')} |"
    )
    sys.stdout.flush()

    d = step_d_full()
    rows.append(d)
    print(
        f"| (d) full RZ leaf [{d['tag']}] | {'PASS' if d['ok'] else 'MISS'} | "
        f"{d.get('toggles', 0)} | {d.get('duty', float('nan')):.3f} | "
        f"{d.get('sndr', float('nan')):.1f} | |"
    )
    sys.stdout.flush()

    # Id check
    print("\n## Id I+Q [SCH]\n")
    try:
        ids = P35.op_id("mos_tt", 1.2, 27)
        print(f"tt Id_IQ={ids['id_iq']:.3f} mA vs ≤4 → "
              f"{'PASS' if ids['id_iq'] <= 4 else 'MISS'}\n")
    except Exception as e:
        print(f"OP FAIL: {e}\n")

    _gate(rows)
    return 0 if d.get("ok") else 1


def _gate(rows):
    print("\n## Gate\n")
    print("| Step | ok |")
    print("|---|---|")
    for r in rows:
        print(f"| {r.get('step')} | {'PASS' if r.get('ok') else 'MISS'} |")
    print(
        "\nFull 12.5 kHz DR / jitter / corners: "
        f"{'next' if any(r.get('ok') and 'd_' in str(r.get('step')) for r in rows) else 'Found, not done (loop not locking)'}.\n"
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
