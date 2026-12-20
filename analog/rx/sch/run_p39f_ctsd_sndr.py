#!/usr/bin/env python3
"""P3.9f — CT Sigma-Delta SNDR over 200 kHz, schematic and PEX-RC.

N=8192, tt/27, VDD 1.20, Vdiff 0.40 V. The tone is the P3.8b in-band
tone, which sits inside 200 kHz. SNDR integrates to 200 kHz. The earlier
12.5 kHz record at N=8192 is not this measurement.

Run inside the container from analog/rx/sch:
  python3 -u run_p39f_ctsd_sndr.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p33_tia as T  # noqa: E402
import run_p37g_ctsd_hr3 as G  # noqa: E402
import run_p38b_ctsd_remap as R  # noqa: E402
import run_p39d_ctsd_pex as P  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39f_ctsd_sndr.txt")
N = 8192
VDIFF = 0.40
VDD = 1.20
BW = 200e3


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def deck(kind: str, f_tone: float) -> str:
    tper = 1.0 / G.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    tstop = N * tper
    tstep = tper / 8.0
    aname = f"p39f_ctsd_{kind}"
    if kind == "sch":
        head = (
            T.hdr("mos_tt")
            + f'include "{os.path.join(HERE, "netlists", "rx_ctsd.inc")}"\n'
        )
        inst = "rx_ctsd"
    else:
        head = P.header()
        inst = "rx_ctsd_pex"
    return (
        head
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5 / max(f_tone, 1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5 * tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + f"xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) {inst}\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) i(vsup)
  analysis {aname}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )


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


def run_one(kind: str, f_tone: float) -> dict:
    aname = f"p39f_ctsd_{kind}"
    say(f"vacask {aname} f={f_tone:.1f} Hz")
    B.run_vacask(aname, deck(kind, f_tone))
    tr = B.raw(f"{aname}_tr")
    ys = G._sample_bits(tr, N, 1.0 / G.FS, VDD)
    G.BW = BW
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
        "# P3.9f CT Sigma-Delta SNDR over 200 kHz\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "One channel. N=8192. tt/27. VDD 1.20. Vdiff 0.40 V.\n"
        "SNDR band 200 kHz. Tone is the P3.8b in-band tone.\n\n"
    )
    if not os.path.isfile(P.PEX):
        say(f"missing {P.PEX}")
        return 1
    P.convert()
    f_tone = R.inband_tone(N)
    say(f"tone {f_tone:.1f} Hz, band {BW:.0f} Hz, N={N}")
    say("")
    say("| Src | SNDR dB | duty | toggles | Id mA | nfft | k_bw | Tag |")
    say("|---|---:|---:|---:|---:|---:|---:|---|")
    rows = []
    for kind, tag in (("sch", "SCH"), ("pex", "PEX-RC")):
        row = run_one(kind, f_tone)
        rows.append(row)
        say(
            f"| {tag} tt/27 | {row['sndr']:.1f} | {row['duty']:.3f} | "
            f"{row['tog']} | {row['id_ma']:.3f} | {row['nfft']} | "
            f"{row['k_bw']} | {tag} |"
        )
    say("")
    say(
        f"PEX minus schematic SNDR {rows[1]['sndr'] - rows[0]['sndr']:.1f} dB "
        "[SCH, PEX-RC]."
    )
    say(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
