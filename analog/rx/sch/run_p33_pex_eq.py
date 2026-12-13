#!/usr/bin/env python3
"""P3.3 extra: equalize PEX LO R; C-only. VCVS I+Q 100ohm."""
from __future__ import annotations

import run_p32c_hr3 as B
import run_p33_tia as T


def pex_eq(mode: str) -> str:
    pex = B.load_pex_lumped()
    rmap = pex.get("r_series_ohm") or {}
    cmap = pex.get("phase_c_ff") or {}
    names = ["x_r1", "x_r2", "x_r3", "x_r4", "x_r1b", "x_r2b", "x_r3b", "x_r4b"]
    rs = [float(rmap.get(n) or 100.0) for n in names]
    rmax = max(rs)
    lines = []
    for i, n in enumerate(names):
        c = float(cmap.get(n) or 67.0) * 1e-15
        if mode == "c_only":
            lines.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
        elif mode == "r_eq":
            lines.append(f"rpex{i} (lo{i}_src lo{i}) resistor r={rmax:.4g}")
            lines.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
        else:
            r = rs[i]
            lines.append(f"rpex{i} (lo{i}_src lo{i}) resistor r={r:.4g}")
            lines.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    return "\n".join(lines) + "\n"


def hr(mode: str) -> float:
    body = (
        "rsi (rf rf_i) resistor r=100\n"
        "rsq (rf rf_q) resistor r=100\n"
        + T.weld_i().replace("(rf ", "(rf_i ")
        + T.weld_q()
        + T.tia_vcvs(500)
        + "eq (if_q vcm vg_q vcm) vcvs gain=-500\n"
        "eqb (if_qb vcm vg_qb vcm) vcvs gain=-500\n"
        "rf_q (if_q vg_q) resistor r=2k\n"
        "rf_qb (if_qb vg_qb) resistor r=2k\n"
    )
    f_lo, f_if, harm = 146e6, 2e6, 3
    dphi = [0.0] * 8
    lo = B.lo_pulses(f_lo, 0.5, dphi, rise="10p")
    loads = pex_eq(mode)
    if mode != "c_only":
        lo = B.rewrite_lo_nodes_for_pex(lo)

    def one(f_rf: float) -> str:
        Tif = 1.0 / f_if
        tstop = 8 * Tif
        tstep = 1.0 / (max(f_lo, f_rf) * 16.0)
        return (
            T.hdr()
            + f"""
vdd (vdd 0) vsource dc={B.VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + body
            + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
        )

    B.run_vacask("hrw", one(f_lo + f_if))
    aw = B.if_tone_amp(f_if)
    B.run_vacask("hru", one(harm * f_lo + f_if))
    au = B.if_tone_amp(f_if)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    import math
    return 20.0 * math.log10(aw / au)


def main() -> None:
    print("| PEX mode | HR3 VCVS I+Q |")
    print("|---|---:|")
    for mode in ("as_built", "c_only", "r_eq"):
        h = hr(mode)
        print(f"| {mode} | {h:.1f} |")


if __name__ == "__main__":
    main()
