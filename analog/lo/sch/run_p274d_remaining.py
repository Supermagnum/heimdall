#!/usr/bin/env python3
"""P2.7.4d remaining after VHF MC I=0.35 PASS: floors, swing, D7, UHF random.

Uses re-extracted tops and vhf_i_latch=0.35 mA. Summary is source of truth.
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)

import circuit as C  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274d_vmin1231 as R  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_stage_noise_pex as PEXN  # noqa: E402

N_UHF_START = 16
F_UHF_START = 3.20e9


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, vhf_i_latch=0.35e-3, b2=4.0,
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
        "# P2.7.4d remaining — floors / swing / D7 / UHF random "
        "[SCH+PEX-RC]\n\n",
        f"- vhf_i_latch **0.35 mA**; V_min **{R.V_MIN} V** [SCH]\n",
        f"- Loads UHF Cy **{loads['uhf']['cy_ff']:.2f} fF**, "
        f"VHF Cy **{loads['vhf']['cy_ff']:.2f} fF** [PEX-RC]\n\n",
    ]

    # --- floors ---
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
    SN.TARGET_UHF = R.UHF_FLOOR
    floor_ok = True
    print("FLOORS", flush=True)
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
        lines.append(
            f"- **{band.upper()}**: Cy={Cy*1e15:.1f} fF, "
            f"S_v={sv*1e9:.2f} nV, L_sum **{L_sum:.1f}** vs ≤ {tgt:.0f} "
            f"→ **{g}** [SCH+PEX-RC]\n"
        )
        print(f"  {band} {L_sum:.1f} vs {tgt} {g}", flush=True)
    SN.write_run = _orig
    lines.append(f"\nFloor gate **{'PASS' if floor_ok else 'FAIL'}**\n\n")

    # --- buffer swing ---
    print("SWING", flush=True)
    lines.append("## Buffer swing @ 4.20 GHz ss V_min\n\n")
    swing_ok = False
    try:
        r, d = R.one("vhf", "ss", "mos_ss", R.V_MIN, 125, 4.20e9,
                     loads["vhf"], tag="_buf", c_ck=R.BUF_CK_FF)
        n0 = int(0.7 * len(np.real(d["time"])))
        ckp = np.real(d["ckp"])[n0:]
        ckn = np.real(d["ckn"])[n0:]
        swing = float(0.25 * ((ckp.max() - ckp.min())
                              + (ckn.max() - ckn.min())))
        swing_ok = bool(r["ok"] and swing >= R.BUF_SWING_MIN - 0.01)
        g = "PASS" if swing_ok else "FAIL"
        lines.append(
            f"- Swing **{swing:.3f} V**/side (≥ {R.BUF_SWING_MIN}) → "
            f"**{g}** [SCH+PEX-RC]\n\n"
        )
        print(f"  swing={swing:.3f} {g}", flush=True)
        R.drop_raw(os.path.join(OUT, "lo_p274d_vhf_ss_buf.sim"))
    except Exception as e:
        lines.append(f"- Swing **did not run**: {e} [TOOL]\n\n")
        print(f"  EXC {e}", flush=True)

    # --- D7 + VR_LO load ---
    print("D7", flush=True)
    lines.append("## D7 current + VR_LO load\n\n")
    worst_ilo = 0.0
    worst_chain = 0.0
    typ_ilo = None
    for band, f, cname, mos, vdd, temp in (
        ("uhf", 3.84e9, "tt", "mos_tt", 1.20, 27),
        ("vhf", 4.20e9, "tt", "mos_tt", 1.20, 27),
        ("vhf", 4.20e9, "ss", "mos_ss", R.V_MIN, 125),
        ("uhf", 3.84e9, "ss", "mos_ss", R.V_MIN, 125),
    ):
        r, d = R.one(band, cname, mos, vdd, temp, f, loads[band],
                     tag=f"_i{cname}")
        ib = CUR.mean_flow(d, "vbufs")
        ic = CUR.mean_flow(d, "vdvs")
        iv = CUR.mean_flow(d, "vcvs")
        ig = CUR.mean_flow(d, "vdgs")
        chain = ib + ic + iv + ig
        ilo = chain + CUR.VCO_TYP + CUR.PLL_HAND + R.VR_LO_IQ + R.COUT_IG
        worst_ilo = max(worst_ilo, ilo)
        worst_chain = max(worst_chain, chain)
        if band == "vhf" and cname == "tt":
            typ_ilo = ilo
        lines.append(
            f"- {band} {cname}: chain **{chain*1e3:.2f} mA**, "
            f"D7-total **{ilo*1e3:.2f} mA** "
            f"(+VCO+PLL+VR_LO Iq+C_out Ig) [SCH]\n"
        )
        print(f"  {band} {cname} chain={chain*1e3:.2f} "
              f"total={ilo*1e3:.2f} mA", flush=True)
        R.drop_raw(os.path.join(OUT, f"lo_p274d_{band}_{cname}_i{cname}.sim"))

    d7_ok = typ_ilo is not None and typ_ilo * 1e3 <= R.D7_MA + 0.05
    # VR_LO divider-domain design rating ~7 mA [HAND / LDO sizing]
    VR_LO_RATING_MA = 7.0
    vr_ok = worst_chain * 1e3 <= VR_LO_RATING_MA + 0.05
    lines.append(
        f"\n- D7 typical VHF **{typ_ilo*1e3:.2f} mA** vs ≤ {R.D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}** [SCH]\n"
        f"- I_max D7-total **{worst_ilo*1e3:.2f} mA**; "
        f"VR_LO Iq **{R.VR_LO_IQ*1e6:.0f} µA** + "
        f"C_out Ig **{R.COUT_IG*1e6:.1f} µA** incl. [SCH]\n"
        f"- VR_LO divider-domain chain I_max **{worst_chain*1e3:.2f} mA** "
        f"vs rating ≈ {VR_LO_RATING_MA:.0f} mA → "
        f"**{'PASS' if vr_ok else 'FAIL'}** [SCH/HAND]\n\n"
    )

    # --- UHF random-state start-up ---
    print("UHF RANDOM START", flush=True)
    lines.append("## UHF random-state start-up\n\n")
    fails = []
    C.USE_KEEPERS = False
    C.L2.UHF_ALL_CML = False
    C.L2.LOCAL_CKBUF = True
    for i in range(N_UHF_START):
        print(f"  start uhf {i+1}/{N_UHF_START}", flush=True)
        vdd = R.V_MIN
        mos, temp = "mos_ss", 125
        f = F_UHF_START
        body, names, ideal, ndiv, duty = C.build_band_body("uhf", vdd)
        rng = np.random.default_rng(2000 + i)
        ic = ""
        for nd in ("x_q1", "x_q2"):
            v0 = float(rng.uniform(0.05, vdd - 0.05))
            sign = 1e-3 if v0 > vdd / 2 else -1e-3
            ic += (f"iic_{i}_{nd} (0 {nd}) isource type=\"pulse\" "
                   f"val0=0 val1={sign} delay=50p rise=5p fall=5p "
                   f"width=100p\n")
        i_l = C.I_LATCH
        en = ('en_lodiv (en_lodiv 0) vsource type="pulse" val0=0 '
              f'val1={vdd} delay=2n rise=100p fall=100p width=1\n')
        sup = (f'type="pulse" val0=0 val1={vdd} delay=0.2n rise=1n '
               f"fall=1n width=1")
        _, rl, _ = C.L1.cml_params(i_l, vdd)
        vref = vdd - i_l * rl / 2
        body = re.sub(
            r"^vref \(vref 0\) vsource dc=\S+",
            f"vref (vref 0) vsource dc={vref:.3f}",
            body, flags=re.M,
        )
        tb = (
            f"vbufs (vbuf 0) vsource {sup}\n"
            f"vdvs (vdv 0) vsource {sup}\n"
            f"vcvs (vcv 0) vsource {sup}\n"
            f"vdgs (vdg 0) vsource {sup}\n"
            f"vdds (vdd 0) vsource {sup}\n"
            + en + EQ.nbias_standin(i_l) + ic
        )
        stop = 5e-9 + 40 * 8 / f
        name = f"lo_p274d_uhf_rnd_{i}"
        path = os.path.join(OUT, name + ".sim")
        a = EQ.tank_amp(f)
        open(path, "w").write(
            C.HEADER.format(
                title=name, mos=mos, f=f, amp=a, vcm=vdd / 2,
                shape=0.0, offs=0.0, t0=-1.0, tr=1e-12,
            )
            + tb + "xtank (tp tn) clk\n" + body
            + "\ncontrol\n  abort always\n  options rawfile=\"binary\"\n"
            f"  options temp={temp}\n"
            f"  analysis tr tran stop={stop:.4e} step=5p maxstep=5p\n"
            "endc\n"
        )
        R.inject(path, loads["uhf"]["cy_ff"] * 1e-15,
                 loads["uhf"]["phase_c_ff"], loads["uhf"].get("r_ser"))
        d = EQ.run(path)
        rr = EQ.analyse(d, names, ideal, ndiv, duty, vdd, f)
        R.drop_raw(path)
        if not rr["ok"]:
            fails.append(i)
            print("    FAIL", flush=True)
        else:
            print(f"    OK phi={rr['max_phase_err']:.3f}", flush=True)

    n_ok = N_UHF_START - len(fails)
    uhf_ok = len(fails) == 0
    lines.append(
        f"- Random N={N_UHF_START} ss/{F_UHF_START/1e9:.2f} GHz/V_min: "
        f"**{n_ok}/{N_UHF_START}** → "
        f"**{'PASS' if uhf_ok else 'FAIL'}** [SCH+PEX-RC]\n"
    )
    if fails:
        lines.append(f"- Fail indices: {fails}\n")

    gate = floor_ok and swing_ok and d7_ok and vr_ok and uhf_ok
    lines.append(
        f"\n## Gate\n\n**{'PASS' if gate else 'FAIL'}** — remaining "
        f"P2.7.4d items (VHF MC already PASS at I=0.35).\n"
    )
    path_sum = os.path.join(OUT, "summary_p274d_remaining.txt")
    open(path_sum, "w").write("".join(lines))
    print(f"WROTE {path_sum} GATE={'PASS' if gate else 'FAIL'}", flush=True)
    return 0 if gate else 1


if __name__ == "__main__":
    sys.exit(main())
