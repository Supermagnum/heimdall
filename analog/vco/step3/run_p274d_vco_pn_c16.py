#!/usr/bin/env python3
"""P2.7.4d — worst-corner VCO PN with measured 16.1 fF CML/buffer-clock load.

Replaces the +0.5 dB CML HAND bound in P2.7.3b with a sch load of
C_ck = 16.1 fF/side on ckp/ckn after the real P2.4 LO buffer
(lo_buffer leaf wiring max [PEX-RC]). Worst point: ss / 85 °C / 4.20 GHz
(same as prior P2.7.3b / real_buf).
"""
from __future__ import annotations

import importlib.util
import os
import sys

import numpy as np
from vacask.rawfile import rawread

import run_step3 as s3
from compare import fundamental_amplitude

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out")
C_CK_FF = 16.1  # [PEX-RC] lo_buffer max(ckp,ckn)
BASE_NOBANK = -119.4  # ss85 4.20 [SCH] summary_pn_nobank
BANK_SW_DB = 0.59
DET_DB = 0.0
LIM_VHF = -116.0
GROUPS = ("tail", "var")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L3 = _load("lo_step3_c16", "analog/lo/step3/run_step3.py")
s3.OUT = OUT
s3.S2.OUT = OUT
os.makedirs(OUT, exist_ok=True)


def lo_load_c16():
    L2 = L3.L2
    return (
        "vbufs (vbuf 0) vsource dc=1.2\n"
        + L2.buffer()
        + f"clckp (ckp 0) capacitor c={C_CK_FF:.1f}f\n"
        + f"clckn (ckn 0) capacitor c={C_CK_FF:.1f}f\n"
    )


def pnoise(code, vt, f0, itail, temp, tag):
    vals = ", ".join(f"{x:.0f}" for x in s3.OFFS)
    last = None
    for opts, npts in (
        ("reltol=1e-6 pss_tolscale=1e-3", 8000),
        ("reltol=1e-6 pss_tolscale=1e-3", 16000),
        ("reltol=1e-5 pss_tolscale=1e-2", 4000),
    ):
        sim = s3.S2.netlist(
            f"p274d_pn_c16_{tag}", code, vt, itail=itail, bypass=True,
            bypass_groups=GROUPS, standin_buffer=False,
            analysis=(
                f"  options temp={temp} {opts} pss_minpts={npts}\n"
                '  analysis warm tran stop=60n step=5p maxstep=5p store="ss"\n'
                f'  analysis pn pnoise oscillator=1 tper={1/f0:.6e} tstab=0 '
                f'ic="ss" icmode="uic" maxharm=32 truncharm=16 in="iin" '
                f'out=["tp", "tn"] outharm=1 values=[{vals}] writepss=1'
            ),
            extra="iin (0 tp) isource dc=0\n" + lo_load_c16(),
        )
        try:
            s3.S2.run(sim)
            last = None
            break
        except RuntimeError as e:
            last = e
            print(f"  pss fail ({opts},{npts}): "
                  f"{[x for x in str(e).splitlines() if x.strip()][-2:]}",
                  flush=True)
    else:
        return None, last
    pss = rawread(os.path.join(OUT, "pn.pss.raw")).get()
    a, fp = fundamental_amplitude(
        pss["time"], np.real(pss["tp"]) - np.real(pss["tn"]))
    pn = rawread(os.path.join(OUT, "pn.raw")).get()
    off = np.real(pn["frequency"])
    l = 10 * np.log10(np.real(pn["onoise"]) / (a * a / 2))
    return dict(f=fp, amp=a, L={float(o): float(x) for o, x in zip(off, l)}), None


def main() -> int:
    lines = [
        "# P2.7.4d — VCO PN with measured 16.1 fF clock load "
        "[SCH + PEX-RC]\n\n",
        f"Load: real P2.4 buffer + C_ck = **{C_CK_FF:.1f} fF**/side on "
        f"ckp/ckn [PEX-RC]. Replaces CML +0.5 dB [HAND] for this point.\n",
        "Corner: **ss / 85 °C / 4.20 GHz** (worst prior). Bank bypass "
        "omitted (PSS); tail+var on. Bank-switch bound +0.59 dB [SCH] "
        "still applied; detector +0.0; **CML HAND not added**.\n\n",
    ]
    _, meas = s3.load_sizing()
    tag, mos, cap, temp, f0, code = (
        "ss85_4.20", "mos_ss", "cap_typ", 85, 4.20e9, 21)
    s3.set_corner(mos, cap)
    it = s3.itail_for(f0, meas)
    print(f"PN {tag} I_tail={it*1e3:.2f} mA C_ck={C_CK_FF}", flush=True)
    r, err = pnoise(code, s3.S2.VTUNE_MID, f0, it, temp, tag)
    if r is None:
        lines += [
            f"## Result\n\nPSS/pnoise **did not converge** [TOOL]: {err}\n",
            "Fallback: keep prior bank-omitted L = −119.4 + bank 0.59 + "
            "CML 0.5 → **−118.3** vs ≤ −116 (margin +2.3 dB) [SCH/HAND].\n",
            "Measured 16.1 vs assumed ~15 fF: ΔC/C ≈ 7 %; if L scales "
            "weakly with load, expected ΔL ≪ 0.5 dB [HAND] — bound still "
            "holds but is **not** replaced by SCH.\n",
        ]
        gate = "FAIL_TOOL"
        l1 = None
    else:
        l1 = r["L"][1e6]
        l1_b = l1 + BANK_SW_DB + DET_DB  # no CML HAND
        prior_hand = BASE_NOBANK + BANK_SW_DB + DET_DB + 0.5
        mar = LIM_VHF - l1_b
        lines += [
            "## Result [SCH]\n\n",
            f"| quantity | value | tag |\n|---|---:|---|\n",
            f"| f_osc | {r['f']/1e9:.4f} GHz | [SCH] |\n",
            f"| Amp | {r['amp']:.3f} V | [SCH] |\n",
            f"| L@1 MHz (raw) | **{l1:.1f}** dBc/Hz | [SCH] |\n",
            f"| + bank-switch | {BANK_SW_DB:.2f} dB | [SCH] |\n",
            f"| L@1 MHz (no CML HAND) | **{l1_b:.1f}** | [SCH] |\n",
            f"| prior with CML +0.5 HAND | {prior_hand:.1f} | [SCH/HAND] |\n",
            f"| Δ vs prior HAND total | {l1_b - prior_hand:+.2f} dB | [SCH] |\n",
            f"| vs ≤ {LIM_VHF:.0f} | margin **{mar:+.1f}** dB | [SCH] |\n",
            f"| stand-in nobank baseline | {BASE_NOBANK:.1f} | [SCH] |\n",
            f"| ΔL vs nobank (raw) | {l1 - BASE_NOBANK:+.2f} dB | [SCH] |\n\n",
        ]
        gate = "PASS" if mar >= 0 else "FAIL"
        lines.append(f"**Gate:** **{gate}** (CML +0.5 dB HAND replaced by "
                     f"{C_CK_FF:.1f} fF sch load).\n")
    path = os.path.join(OUT, "summary_p274d_vco_pn_c16.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0 if gate == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
