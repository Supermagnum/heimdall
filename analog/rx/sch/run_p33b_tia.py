#!/usr/bin/env python3
"""P3.3b — folded-cascode TIA OP + HR3 on corrected (C-only) LO."""
from __future__ import annotations

import math
import sys

import run_p32c_hr3 as B
import run_p33_tia as T
import run_p33b_recon as R


def mos_body() -> str:
    return (
        "rsi (rf rf_i) resistor r=100\n"
        "rsq (rf rf_q) resistor r=100\n"
        + T.weld_i().replace("(rf ", "(rf_i ")
        + T.weld_q()
        + f'include "{T.INC_TIA}"\n'
        + "xti (vg_i vg_ib if_i if_ib vdd 0) rx_tia_core\n"
        + "xtq (vg_q vg_qb if_q if_qb vdd 0) rx_tia_core\n"
    )


def main() -> int:
    print("## Folded-cascode TIA OP / A0 [SCH]\n")
    print("| Corner | T | VDD | CM | Id mA | A0 | Zin | latch |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    tia_ok = True
    idm = 0.0
    a0s = []
    for cname, msec, vdd, temp in B.CORNERS:
        try:
            d = T.tia_op_ac(msec, temp, vdd)
        except Exception as e:
            print(f"| {cname} | {temp} | {vdd:.2f} | FAIL {e} |")
            tia_ok = False
            continue
        latch = d["outp"] < 0.15 or d["outp"] > 1.05
        if latch:
            tia_ok = False
        idm = max(idm, d["id_mA"])
        a0s.append(d["av"])
        print(
            f"| {cname} | {temp} | {vdd:.2f} | {d['cm']:.3f} | {d['id_mA']:.3f} | "
            f"{d['av']:.1f} | {d['zin_ohm']:.1f} | "
            f"{'LATCH' if latch else 'ok'} |"
        )
        sys.stdout.flush()
    print(f"\nI+Q ~ {2*idm:.3f} mA; min A0 {min(a0s) if a0s else float('nan'):.1f}\n")

    p = R.pex()
    cmap = p.get("phase_c_ff") or {}
    cloads = "\n".join(
        f"cpex{i} (lo{i} 0) capacitor c="
        f"{float(cmap.get(n) or 67)*1e-15 + R.C_SW_F:.6e}"
        for i, n in enumerate(R.NAMES)
    ) + "\n"
    lo = B.lo_pulses(R.F_LO, 0.5, [0.0] * 8, rise="10p")
    print("## MOS TIA HR3, C-only LO [SCH]\n")
    h3 = R.hr3_custom_lo(lo, mos_body(), cloads)
    h5 = float("nan")
    try:
        # reuse body, harm 5
        def hr5():
            # monkey: call with 5f by duplicating one()
            import run_p33_tia as TT
            # simpler: copy hr3_custom with harm 5
            return None
        from run_p33b_recon import F_IF, F_LO
        # local 5th
        def one(f_rf):
            Tif = 1.0 / F_IF
            tstop = 8 * Tif
            tstep = 1.0 / (max(F_LO, f_rf) * 16.0)
            return (
                T.hdr()
                + f"""
vdd (vdd 0) vsource dc={B.VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
                + lo + cloads + mos_body()
                + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
            )
        B.run_vacask("hrw", one(5 * F_LO + F_IF))
        au = B.if_tone_amp(F_IF)
        B.run_vacask("hrw3", one(F_LO + F_IF))
        # already have h3; for HR5 need wanted from first wanted run
    except Exception:
        pass
    print(f"| MOS TIA C-only HR3 | {h3:.1f} |")
    # GBW points with fixed pole model
    print("\n## VCVS GBW (input-pole model), C-only, A0=500 [SCH]\n")
    print("| GBW | HR3 |")
    print("|---|---:|")
    for gbw in (None, 200e6, 1e9, 5e9):
        h = R.hr3_custom_lo(
            lo, R.body_iq_vcvs(500, gbw, 0.0), cloads
        )
        gbw_s = "inf" if gbw is None else f"{gbw/1e6:.0f} MHz"
        print(f"| {gbw_s} | {h:.1f} |")
        sys.stdout.flush()
    print()
    ok = tia_ok and h3 == h3 and h3 >= 40.0
    print(f"TIA latch {tia_ok}; MOS HR3 {h3:.1f} vs >=40 -> "
          f"{'PASS' if ok else 'MISS'}\n")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
