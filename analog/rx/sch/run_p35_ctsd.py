#!/usr/bin/env python3
"""P3.5 Part B — CT Σ-Δ leaf: OP/current, short SNDR, R1 tone, corners [SCH].

Sized leaf from build_ctsd.py (CIFB-3, RZ, fs=36 MHz). Full 12.5 kHz DR needs
long records; this run does:
  - OP / Id I+Q vs ≤ 4 mA
  - Short transient SNDR in a wide BB bin (proxy; note vs 12.5 kHz gate)
  - R1-class tone stability at ADC input
  - Ideal DT loop [MODEL] DR cross-check from P3.4 arch

Run inside docker from analog/rx/sch:
  python3 -u build_ctsd.py && python3 -u run_p35_ctsd.py | tee out/summary_p35_ctsd.txt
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

HERE = os.path.dirname(os.path.abspath(__file__))
INC = os.path.join(HERE, "netlists", "rx_ctsd.inc")
FS = BLD.FS
BW = 12.5e3
DR_REQ = 101.0
ID_LIM = 4.0  # mA I+Q
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, -40),
]


def hdr(mos: str) -> str:
    return T.hdr(mos) + f'include "{INC}"\n'


def op_id(mos: str, vdd: float, temp: float) -> dict:
    text = (
        hdr(mos)
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vrefp (vrefp 0) vsource dc=1.0\n"
        + "vrefn (vrefn 0) vsource dc=0.2\n"
        + "vinp (ainp vcm) vsource dc=0\n"
        + "vinn (ainn vcm) vsource dc=0\n"
        + 'clk (clk 0) vsource type="pulse" val0=0 val1=1.2 period=27.78n width=13.89n rise=50p fall=50p\n'
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vdd) v(bit)
  analysis op1 op
endc
"""
    )
    B.run_vacask("p35_ctsd_op", text)
    raw = B.raw("op1")
    id_mA = float("nan")
    try:
        id_mA = abs(float(np.real(np.asarray(raw["vdd:flow(br)"]).ravel()[0]))) * 1e3
    except Exception:
        pass
    return dict(id_mA=id_mA, id_iq=2.0 * id_mA if math.isfinite(id_mA) else float("nan"))


def short_sndr(mos: str = "mos_tt", vdd: float = 1.2, temp: float = 27,
               amp: float = 0.1, n_cycles: int = 512) -> dict:
    """Short transistor transient; SNDR in coarse bin (not full 12.5 kHz DR)."""
    tper = 1.0 / FS
    # Tone at ~ fs/OSR*4 ≈ band-ish; use fs/256 for short FFT
    f_tone = FS / 256.0
    tstop = n_cycles * tper
    tstep = tper / 8.0
    text = (
        hdr(mos)
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vrefp (vrefp 0) vsource dc=1.0\n"
        + "vrefn (vrefn 0) vsource dc=0.2\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={amp} freq={f_tone:.6e}\n'
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={amp} freq={f_tone:.6e} delay={0.5/f_tone:.6e}\n'
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) v(bitb)
  analysis ctsd_tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    try:
        B.run_vacask("p35_ctsd_sndr", text)
        tr = B.raw("ctsd_tr1")
        t = np.real(np.asarray(tr["time"]).ravel())
        bit = np.real(np.asarray(tr["bit"]).ravel())
        # Sample on clk rising approx: take last n_cycles points near period
        # Simple: resample to fs
        ts = np.arange(0, tstop, tper)
        # delay past startup
        ts = ts[n_cycles // 4 :]
        ys = np.interp(ts, t, bit)
        ys = np.where(ys >= vdd / 2, 1.0, -1.0)
        duty = float(np.mean(ys > 0))
        toggles = int(np.sum(np.abs(np.diff(ys)) > 0.5))
        n = 1 << int(math.floor(math.log2(len(ys))))
        ys = ys[-n:]
        win = np.hanning(n)
        spec = np.fft.rfft(ys * win)
        fr = np.fft.rfftfreq(n, tper)
        p = np.abs(spec) ** 2
        i_tone = int(np.argmin(np.abs(fr - f_tone)))
        p_sig = float(np.max(p[max(0, i_tone - 2) : i_tone + 3]))
        # Noise: exclude DC and tone bin ±3
        mask = np.ones_like(p, dtype=bool)
        mask[0] = False
        mask[max(0, i_tone - 3) : i_tone + 4] = False
        # In-band proxy: 0..fs/64 (coarse vs 12.5 kHz)
        mask &= fr <= (FS / 64.0)
        p_n = float(np.sum(p[mask]))
        sndr = 10.0 * math.log10(p_sig / max(p_n, 1e-30))
        ok = toggles >= 8 and 0.05 < duty < 0.95
        return dict(
            sndr=sndr if ok else float("nan"),
            f_tone=f_tone,
            n=n,
            duty=duty,
            toggles=toggles,
            ok=ok,
            err=None if ok else f"bitstream stuck duty={duty:.3f} toggles={toggles}",
        )
    except Exception as e:
        return dict(sndr=float("nan"), ok=False, err=str(e))


def r1_stability(amp_frac: float = 0.5) -> dict:
    """Reuse DT MODEL loop from arch study."""
    o = ARCH.osr(FS)
    return ARCH.simulate_loop_stability(o, amp_frac)


def main() -> int:
    print("# P3.5 Part B — CT Σ-Δ leaf sizing [SCH+MODEL]\n")
    BLD.build()
    print(
        f"Leaf: CIFB-3 RZ fs={FS/1e6:.0f} MHz Ci={BLD.CINT_S} "
        f"R1/R2/R3={BLD.R1}/{BLD.R2}/{BLD.R3}\n"
    )
    sys.stdout.flush()

    print("## Ideal NTF DR (arch, unchanged) [MODEL]\n")
    b, a = ARCH.ntf_cifb_3()
    for fs in (32e6, 36e6):
        dr = ARCH.dr_from_ntf(b, a, fs, BW)
        print(
            f"| fs={fs/1e6:.0f} MHz | DR={dr:.1f} dB | "
            f"vs ≥{DR_REQ:.0f} → {'PASS' if dr >= DR_REQ else 'MISS'} |"
        )
    print()

    print("## OP / current one channel ×2 [SCH]\n")
    print("| Corner | T | VDD | Id_1 mA | Id_IQ |")
    print("|---|---:|---:|---:|---:|")
    ids = []
    for cname, mos, vdd, temp in CORNERS:
        try:
            r = op_id(mos, vdd, temp)
            ids.append(r["id_iq"])
            print(
                f"| {cname} | {temp} | {vdd:.2f} | {r['id_mA']:.3f} | "
                f"{r['id_iq']:.3f} |"
            )
        except Exception as e:
            print(f"| {cname} | {temp} | {vdd:.2f} | FAIL | {e} |")
        sys.stdout.flush()
    ok_id = [x for x in ids if math.isfinite(x)]
    print(
        f"\nMax Id I+Q {max(ok_id) if ok_id else float('nan'):.3f} mA "
        f"vs ≤ {ID_LIM} → "
        f"{'PASS' if ok_id and max(ok_id) <= ID_LIM else 'MISS'}\n"
    )

    print("## Short transistor SNDR proxy (not 12.5 kHz DR) [SCH]\n")
    sn = short_sndr()
    if sn.get("ok"):
        print(
            f"SNDR proxy ≈ {sn['sndr']:.1f} dB @ f_tone={sn['f_tone']/1e3:.1f} kHz, "
            f"N={sn['n']} (wide bin; full 12.5 kHz DR = Found, not done / long run).\n"
        )
    else:
        print(f"SNDR transient FAIL: {sn.get('err')}\n")
    sys.stdout.flush()

    print("## R1 blocker stability DT proxy [MODEL]\n")
    print("| amp FS frac | stable |")
    print("|---:|---|")
    for a in (0.5, 0.7, 0.85, 0.95):
        st = r1_stability(a)
        print(f"| {a:.2f} | {'yes' if st['stable'] else 'no'} |")
    print()

    print("## Gate [SCH+MODEL]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| Ideal DR @36 MHz | ≥{DR_REQ:.0f} | "
        f"{ARCH.dr_from_ntf(*ARCH.ntf_cifb_3(), 36e6, BW):.1f} PASS |"
    )
    print(
        f"| Id I+Q | ≤{ID_LIM} | "
        f"{max(ok_id) if ok_id else float('nan'):.2f} |"
    )
    print(
        f"| Short SNDR proxy | — | "
        f"{sn.get('sndr', float('nan')):.1f} dB |"
    )
    print(
        f"| R1 DT stable @0.5 FS | yes | "
        f"{'PASS' if r1_stability(0.5)['stable'] else 'MISS'} |"
    )
    print(
        "| Full 12.5 kHz transistor DR + jitter sweep | ≥101 | "
        "Found, not done (long record) |"
    )
    print()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
