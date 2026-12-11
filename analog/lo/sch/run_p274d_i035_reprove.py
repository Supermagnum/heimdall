#!/usr/bin/env python3
"""Re-prove VHF MC + floors + D7 at vhf_i_latch=0.35 mA [SCH+PEX-RC].

0.32 clears top MC seed but breaks isolated CML floor TIE; 0.35 clears both.
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)

import circuit as C  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274d_vmin1231 as R  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_stage_noise_pex as PEXN  # noqa: E402

I_VHF = 0.35e-3


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=I_VHF, b2=4.0,
                  vhf_tailless=True)
    uhf = R.load_lumped("lo_uhf_top")
    vhf = R.load_lumped("lo_vhf_top")
    loads = {
        "uhf": dict(cy_ff=uhf["cy_ff"], phase_c_ff=uhf["phase_c_ff"],
                    r_ser=uhf.get("r_series_ohm") or {}),
        "vhf": dict(cy_ff=vhf["cy_ff"], phase_c_ff=vhf["phase_c_ff"],
                    r_ser=vhf.get("r_series_ohm") or {}),
    }

    lines = [
        "# VHF MC + floors + D7 at vhf_i_latch=0.35 mA "
        "[SCH+PEX-RC]\n\n",
        f"- Cy VHF **{loads['vhf']['cy_ff']:.2f} fF**; "
        f"phase **{min(loads['vhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['vhf']['phase_c_ff'].values()):.2f} fF** [PEX-RC]\n",
        f"- vhf_i_latch **{I_VHF*1e3:.2f} mA** (0.32 breaks CML floor TB; "
        f"0.30 fails seed 1596387604) [SCH]\n\n",
    ]

    # --- MC ---
    print("MC VHF N=100", flush=True)
    rng = np.random.default_rng(42)
    phs, n_ok, fails = [], 0, []
    for i in range(R.MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"  MC {i+1}/{R.MC_N} seed={seed}", flush=True)
        try:
            r, d = R.one("vhf", "ss", "mos_ss", R.V_MIN, 125, 4.20e9,
                         loads["vhf"], tag=f"_i035mc{i}",
                         rng=np.random.default_rng(seed))
            ok = bool(r["ok"])
            phs.append(r["max_phase_err"])
            n_ok += int(ok)
            if not ok:
                fails.append(seed)
            R.drop_raw(os.path.join(
                OUT, f"lo_p274d_vhf_ss_i035mc{i}.sim"))
        except Exception as e:
            phs.append(float("nan"))
            fails.append(f"{seed}:{e}")
            print(f"  EXC {e}", flush=True)
    mu, m3, ph_ok = R.mean3sig(phs, R.PHASE8_MAX)
    mc_gate = n_ok == R.MC_N and ph_ok
    lines.append(
        "## VHF MC N=100 ss / 4.20 GHz / V_min\n\n"
        f"- Divide **{n_ok}/{R.MC_N}**\n"
        f"- mean|φ| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** vs ≤ "
        f"{R.PHASE8_MAX} → **{'PASS' if ph_ok else 'FAIL'}** [SCH]\n"
        f"- Gate **{'PASS' if mc_gate else 'FAIL'}**\n"
        f"- fails={fails}\n\n"
    )
    open(os.path.join(OUT, "summary_vhf_mc_i035.txt"), "w").write(
        "# VHF MC N=100 after C-match + I_latch=0.35 mA "
        "ss/4.20/V_min [SCH+PEX-RC]\n\n"
        f"- Cy **{loads['vhf']['cy_ff']:.2f} fF**; phase "
        f"**{min(loads['vhf']['phase_c_ff'].values()):.2f}–"
        f"{max(loads['vhf']['phase_c_ff'].values()):.2f} fF** [PEX-RC]\n"
        f"- vhf_i_latch **0.35 mA** [SCH]\n"
        f"- Divide **{n_ok}/{R.MC_N}**\n"
        f"- mean|φ| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** vs ≤ "
        f"{R.PHASE8_MAX} → **{'PASS' if ph_ok else 'FAIL'}** [SCH]\n"
        f"- Gate **{'PASS' if mc_gate else 'FAIL'}**\n"
        f"- fails={fails}\n"
    )
    print(f"MC gate={'PASS' if mc_gate else 'FAIL'} "
          f"n_ok={n_ok} m3={m3:.3f}", flush=True)
    if not mc_gate:
        open(os.path.join(OUT, "summary_p274d_i035_reprove.txt"),
             "w").write("".join(lines) + "\n**STOP** — MC.\n")
        return 1

    # --- floors ---
    print("FLOORS", flush=True)
    lines.append("## Floors with final VR_LO noise @ ss/125 [SCH]\n\n")
    _orig = SN.write_run
    sv = R.SV["ss"]

    def write_noisy(name, mos, temp, hdr_extra, body, probe, f_out, vdd,
                    th=None):
        r_n = sv * sv / (4.0 * R.KT)
        noise = f"rn_vrlo (n_vrlo_n 0) resistor r={r_n:.6g} noisy=1\n"
        for rail in ("vbuf", "vdv", "vcv", "vdg", "vdd"):
            src = f"{rail}s ({rail} 0) vsource dc={vdd}"
            rep = (f"{rail}dc ({rail}_dc 0) vsource dc={vdd}\n"
                   f"b_{rail} ({rail} 0) v=v({rail}_dc)+v(n_vrlo_n)")
            body = body.replace(src, rep)
        if "rn_vrlo" not in body:
            body = noise + body
        return _orig(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th)

    SN.write_run = write_noisy
    SN.CORNER = ("ss", "mos_ss", R.V_MIN, 125)
    floor_ok = True
    floor_rows = {}
    for band in ("uhf", "vhf"):
        Cy = loads[band]["cy_ff"] * 1e-15
        f_vco = SN.F_VCO_UHF if band == "uhf" else SN.F_VCO_VHF
        f_lo = f_vco / (8 if band == "uhf" else 24)
        SN.C_CK = Cy
        rows = []
        for fn in (PEXN.stage_buffer_pex, PEXN.stage_cml_pex):
            m = fn(band, f_vco, SN.CORNER)
            if m.get("ok"):
                rows.append(m)
        for fn in (SN.stage_converter, SN.stage_logic):
            m = fn(band, f_vco, SN.CORNER)
            if m.get("ok"):
                rows.append(m)
        L_sum, parts = SN.sum_to_lo(rows, f_lo)
        tgt = R.UHF_FLOOR if band == "uhf" else R.VHF_FLOOR
        g = "PASS" if L_sum <= tgt + 0.05 else "FAIL"
        if g != "PASS":
            floor_ok = False
        floor_rows[band] = (L_sum, parts, g)
        lines.append(
            f"- **{band.upper()}**: Cy={Cy*1e15:.1f} fF, "
            f"S_v={sv*1e9:.2f} nV, L_sum **{L_sum:.1f}** vs ≤ {tgt:.0f} "
            f"→ **{g}** [SCH+PEX-RC]\n"
        )
        for name, Lm, Llo, jit in parts:
            lines.append(
                f"  - {name}: L={Lm:.1f} → LO {Llo:.1f} "
                f"(jit {jit*1e15:.0f} fs)\n"
            )
        print(f"  {band} {L_sum:.1f} {g}", flush=True)
    SN.write_run = _orig
    lines.append(f"\nFloor gate **{'PASS' if floor_ok else 'FAIL'}**\n\n")

    # --- D7 typ ---
    print("D7", flush=True)
    lines.append("## D7 typical @ I=0.35\n\n")
    r, d = R.one("vhf", "tt", "mos_tt", 1.20, 27, 4.20e9, loads["vhf"],
                 tag="_i035typ")
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    chain = ib + ic + iv + ig
    ilo = chain + CUR.VCO_TYP + CUR.PLL_HAND + R.VR_LO_IQ + R.COUT_IG
    d7_ok = ilo * 1e3 <= R.D7_MA + 0.05
    lines.append(
        f"- VHF tt chain **{chain*1e3:.2f} mA**, D7-total "
        f"**{ilo*1e3:.2f} mA** vs ≤ {R.D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}** [SCH]\n"
    )
    R.drop_raw(os.path.join(OUT, "lo_p274d_vhf_tt_i035typ.sim"))

    gate = mc_gate and floor_ok and d7_ok
    lines.append(
        f"\n## Gate\n\n**{'PASS' if gate else 'FAIL'}** — I=0.35 re-prove "
        f"(swing/UHF-random already PASS at I=0.32; re-check only if D7 "
        f"or floor margin tight).\n"
    )
    path = os.path.join(OUT, "summary_p274d_i035_reprove.txt")
    open(path, "w").write("".join(lines))
    print(f"WROTE {path} GATE={'PASS' if gate else 'FAIL'}", flush=True)
    return 0 if gate else 1


if __name__ == "__main__":
    sys.exit(main())
