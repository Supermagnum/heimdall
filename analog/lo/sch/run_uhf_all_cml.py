#!/usr/bin/env python3
"""UHF all-CML ÷2×3 chain checks [SCH] — decisions 2026-11-29 CML/CMOS boundary.

Corners, f_max, duty, I/Q MC, floor (per-stage + wiring C), D7 current.
Also regenerates lo_uhf_top xschem + SVG/PDF export.
"""
from __future__ import annotations

import math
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
import run_stage_noise as SN  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
IQ_MAX = 0.46
MC_N = 20
D7_MA = 10.0
VCO_TYP = 3.59e-3
PLL_HAND = 1.5e-3
# Compact CML interconnect C per stage [HAND]
C_WIRE_FF = 15.0
MARGIN = 1.15

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [3.20e9, 3.84e9]
# Extra freqs for f_max search at ss
FMAX_SWEEP = [3.20e9, 3.50e9, 3.84e9, 4.00e9, 4.20e9, 4.41e9, 5.00e9]


def setup():
    C.apply_knobs(i_latch=0.75e-3, swing=0.5, b2=4.0, k=1.5,
                  vhf_tailless=True, ckdrv=1.0)
    C.L2.UHF_ALL_CML = True
    # Defaults in run_step2; keep kicks empty (silicon has none) [SCH]
    C.L1.kick = lambda node: ""


def inject_wire_c(path: str, c_ff: float = C_WIRE_FF):
    """Estimated compact-layout C on CML and LO nets [HAND]."""
    text = open(path).read()
    if "c_w_qp" in text:
        return
    nets = ["qp", "qn", "qbp", "qbn", "qcp", "qcn", "mcp", "mcn",
            "x_p0", "x_p1", "x_p2", "x_p3", "ckp", "ckn"]
    parts = []
    for i, n in enumerate(nets):
        if f"({n} " in text or f" {n} " in text or f" {n})" in text:
            parts.append(f"c_w_{n} ({n} 0) capacitor c={c_ff}f\n")
    i = text.lower().find("\ncontrol\n")
    if i < 0:
        return
    open(path, "w").write(text[: i + 1] + "".join(parts) + text[i + 1 :])


def one(corner, f, tag="", rng=None, wire=True):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "uhf", f, corner, rng=rng, tag=f"_ac{tag}")
    if wire:
        inject_wire_c(path)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ibuf"], r["icml"], r["iconv"], r["ilogic"] = ib, ic, iv, ig
    r["ichain"] = chain
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    # Drop regenerable raw/sim (disk) [repo rule]
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r, None


def stage_cml_at(i_latch, f_in, f_out, name, corner, c_ff=C_WIRE_FF):
    """Isolated CML ÷2 floor; isource tails (matches all-CML sch) [SCH]."""
    ctag, mos, vdd, temp = corner
    C.L1.VARIANT["tailless"] = False
    C.L1.VARIANT["k"] = 1.5
    i_, rl, w = C.L2.cml_params_i(i_latch, vdd)
    body_cml, out = C.L1.div_body(2, i_, rl, w, vdd)
    body_cml = body_cml.replace("(vdd ", "(vdv ")
    body = (f"vdvs (vdv 0) vsource dc={vdd}\n"
            + f"cckp (ckp 0) capacitor c={c_ff}f\n"
            + f"cckn (ckn 0) capacitor c={c_ff}f\n"
            + SN.noisy(body_cml))
    hdr = C.HEADER.format(title=name, mos=mos, f=f_in, amp=0.55,
                          vcm=vdd - 0.55, shape=0.0, offs=0.0, t0=-1, tr=1e-12)
    hdr += "xck (ckp ckn) clk\n"
    th = vdd - i_ * rl / 2
    return SN.write_run(name, mos, temp, hdr, body, out[0], f_out, vdd, th=th)


def stage_conv_lo(f_lo, corner, c_ff=C_WIRE_FF):
    ctag, mos, vdd, temp = corner
    conv = C.L2.converter_lo("t", "dp", "dn", "x_p0")
    body = (f"vcvs (vcv 0) vsource dc={vdd}\n"
            f"ccko (x_p0 0) capacitor c={c_ff}f\n" + SN.noisy(conv))
    hdr = C.HEADER.format(title="conv_lo", mos=mos, f=f_lo, amp=0.25,
                          vcm=vdd - 0.25, shape=0.0, offs=0.0, t0=-1, tr=1e-12)
    hdr += "xck (dp dn) clk\n"
    return SN.write_run("st_uhf_conv_lo", mos, temp, hdr, body, "x_p0", f_lo, vdd)


def run_floors():
    f_vco = 3.84e9
    f_lo = f_vco / 8
    corner = SN.CORNER
    rows = []
    print("FLOOR buffer", flush=True)
    m = SN.stage_buffer("uhf", f_vco, corner)
    m["stage"] = "uhf_buffer"
    if m.get("ok"):
        rows.append(m)
    print(f"  buffer ok={m.get('ok')} L={m.get('L', float('nan')):.1f}",
          flush=True)
    stages = [
        ("cml1", 0.75e-3, f_vco, f_vco / 2),
        ("cml2", C.L2.UHF_I2, f_vco / 2, f_vco / 4),
        ("cml3", C.L2.UHF_I3, f_vco / 4, f_vco / 8),
        # Interstage buffers: same floor method as ÷2 at buffer I [SCH]
        ("buf1", C.L2.UHF_IBUF, f_vco / 2, f_vco / 2),
        ("buf2", C.L2.UHF_IBUF, f_vco / 4, f_vco / 4),
    ]
    for name, i, fi, fo in stages:
        print(f"FLOOR {name} I={i*1e3:.2f}mA", flush=True)
        m = stage_cml_at(i, fi, fo, f"st_uhf_{name}", corner)
        m["stage"] = f"uhf_{name}"
        print(f"  {name} ok={m.get('ok')} L={m.get('L', float('nan')):.1f}",
              flush=True)
        if m.get("ok"):
            rows.append(m)
    print("FLOOR conv_lo", flush=True)
    m = stage_conv_lo(f_lo, corner)
    m["stage"] = "uhf_conv"
    print(f"  conv ok={m.get('ok')} L={m.get('L', float('nan')):.1f}",
          flush=True)
    if m.get("ok"):
        rows.append(m)
    L_sum, parts = SN.sum_to_lo(rows, f_lo)
    return L_sum, parts, rows


def gen_xschem_uhf():
    """Regenerate flat lo_uhf_top from all-CML body; export SVG/PDF."""
    import gen_xschem as GX  # noqa: E402
    import export_xschem as EX  # noqa: E402
    GX.write_xschemrc()
    setup()
    sch, devs, meta = GX.gen_band("uhf")
    print(f"xschem lo_uhf_top: {len(devs)} devices, ndiv={meta['ndiv']}",
          flush=True)
    info = EX.export_one(os.path.join(HERE, "lo_uhf_top.sch"))
    print(f"export svg={info['svg']} pdf={info['pdf']} "
          f"rc={info['net_rc']}/{info['print_rc']}", flush=True)
    return len(devs)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    setup()
    lines = [
        "# UHF all-CML ÷2×3 chain [SCH]\n\n",
        "- Topology: CML ÷2 (0.75 mA) → CML buf → ÷2 (I2) → CML buf → "
        "MS ÷2 I/Q (I3) → CML→CMOS at LO [decisions 2026-11-29].\n",
        f"- Currents: I1=0.75, I2={C.L2.UHF_I2*1e3:.2f}, "
        f"I3={C.L2.UHF_I3*1e3:.2f}, Ibuf={C.L2.UHF_IBUF*1e3:.2f} mA/latch "
        f"or buffer [SCH].\n",
        "- Ideal isource tails (en_lodiv TG cannot pass Σ≈4.3 mA MOSFET "
        "mirror); layout bias tree is Found-not-done.\n",
        f"- Wiring C estimate **{C_WIRE_FF:.0f} fF**/net [HAND].\n",
        "- Johnson / TSPC UHF path removed. D13 25 % duty superseded by "
        "~50 % CML I/Q [SCH].\n\n",
    ]

    # --- 1. Corners ---
    lines += [
        "## Corners / division / duty / phase [SCH]\n\n",
        "| Corner | f GHz | divide | max\\|φ\\| ° | duty % | "
        "I_chain mA | I_LO mA | gate |\n",
        "|---|---:|---|---:|---|---:|---:|---|\n",
    ]
    fails = 0
    fail_notes = []
    worst_ilo = 0.0
    for cname, mos, vdd, temp in CORNERS:
        for f in FREQS:
            print(f"CORNER {cname} {f/1e9:.2f}", flush=True)
            r = None
            try:
                r, _ = one((cname, mos, vdd, temp), f,
                           tag=f"_{cname}_{f/1e9:.2f}")
                ok = bool(r["ok"])
                mpe = float(r["max_phase_err"])
                ds = (f"{r['duty_min']:.1f}/{r['duty_max']:.1f}"
                      if r.get("duty_min") is not None else "—")
                gate = ("PASS" if ok and mpe <= IQ_MAX + 0.05 else "FAIL")
                ilo = r["ilo"]
                ich = r["ichain"]
                worst_ilo = max(worst_ilo, ilo)
            except Exception as e:
                ok, mpe, ds, gate = False, float("nan"), "—", "FAIL"
                ilo = ich = float("nan")
                print(f"  EXC {e}", flush=True)
            if gate != "PASS":
                fails += 1
                fail_notes.append(f"{cname} {f/1e9:.2f}")
            lines.append(
                f"| {cname} | {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | "
                f"{mpe:.3f} | {ds} | {ich*1e3:.2f} | "
                f"{ilo*1e3:.2f} | **{gate}** |\n"
            )

    # --- 2. f_max at ss ---
    lines += [
        "\n## f_max ss / 125 / V_min [SCH]\n\n",
        f"Need ≥ {3.84*MARGIN:.2f} GHz (3.84 × {MARGIN:.0%} margin).\n\n",
        "| f GHz | divide | max\\|φ\\| | note |\n",
        "|---:|---|---:|---|\n",
    ]
    f_max = 0.0
    for f in FMAX_SWEEP:
        print(f"FMAX {f/1e9:.2f}", flush=True)
        try:
            r, _ = one(("ss", "mos_ss", V_MIN, 125), f, tag=f"_fm{f/1e9:.2f}")
            ok = bool(r["ok"]) and r["max_phase_err"] <= IQ_MAX + 0.05
            mpe = float(r["max_phase_err"])
        except Exception as e:
            ok, mpe = False, float("nan")
            print(f"  EXC {e}", flush=True)
        if ok:
            f_max = f
        lines.append(
            f"| {f/1e9:.2f} | {'OK' if ok else 'FAIL'} | {mpe:.3f} | "
            f"{'in run' if ok else 'break'} |\n"
        )
        if not ok and f > 3.84e9:
            break
    need = 3.84e9 * MARGIN
    fmax_gate = "PASS" if f_max + 1e6 >= need else "FAIL"
    if fmax_gate != "PASS":
        fails += 1
        fail_notes.append(f"f_max {f_max/1e9:.2f} < {need/1e9:.2f}")
    lines.append(
        f"\n**f_max = {f_max/1e9:.2f} GHz** → **{fmax_gate}** "
        f"(need ≥ {need/1e9:.2f}) [SCH]\n"
    )

    # --- 3. MC I/Q ---
    lines += [
        f"\n## Monte Carlo I/Q N={MC_N} at ss / 125 / V_min / 3.84 GHz [SCH]\n\n",
    ]
    rng = np.random.default_rng(42)
    mc_errs = []
    mc_ok = 0
    for i in range(MC_N):
        print(f"MC {i+1}/{MC_N}", flush=True)
        try:
            r, _ = one(("ss", "mos_ss", V_MIN, 125), 3.84e9,
                       tag=f"_mc{i}", rng=np.random.default_rng(
                           int(rng.integers(0, 2**31 - 1))))
            if r["ok"]:
                mc_ok += 1
                mc_errs.append(float(r["max_phase_err"]))
        except Exception as e:
            print(f"  EXC {e}", flush=True)
    if mc_errs:
        p95 = float(np.percentile(mc_errs, 95))
        mx = float(np.max(mc_errs))
        mc_gate = "PASS" if mx <= IQ_MAX + 0.05 else "FAIL"
    else:
        p95, mx, mc_gate = float("nan"), float("nan"), "FAIL"
    if mc_gate != "PASS":
        fails += 1
        fail_notes.append("MC I/Q")
    lines.append(
        f"- Divide OK: **{mc_ok}/{MC_N}**\n"
        f"- max\\|φ\\| max **{mx:.3f}°**, p95 **{p95:.3f}°** "
        f"vs ≤ {IQ_MAX}° → **{mc_gate}** [SCH]\n"
    )

    # --- 4. Floor ---
    lines += ["\n## UHF floor per-stage [SCH + HAND wiring C]\n\n"]
    try:
        L_sum, parts, _ = run_floors()
        floor_gate = "PASS" if L_sum <= -151.0 else "FAIL"
        lines += [
            "| Stage | L@f_out | L→LO | jit fs |\n",
            "|---|---:|---:|---:|\n",
        ]
        for name, Lm, Llo, jit in parts:
            lines.append(
                f"| {name} | {Lm:.1f} | {Llo:.1f} | {jit*1e15:.0f} |\n"
            )
        lines.append(
            f"\n**Summed LO floor: {L_sum:.1f} dBc/Hz** vs ≤ −151 → "
            f"**{floor_gate}** [SCH]\n"
        )
        if floor_gate != "PASS":
            fails += 1
            fail_notes.append(f"floor {L_sum:.1f}")
    except Exception as e:
        L_sum, floor_gate = float("nan"), "FAIL"
        fails += 1
        fail_notes.append("floor tool")
        lines.append(f"Floor tool did not complete: {e}\n")
        print(f"FLOOR EXC {e}", flush=True)

    # --- 5. D7 ---
    d7_gate = "PASS" if worst_ilo * 1e3 <= D7_MA + 0.05 else "FAIL"
    if d7_gate != "PASS":
        fails += 1
        fail_notes.append("D7")
    lines += [
        "\n## D7 current\n\n",
        f"- Worst I_LO (chain+VCO+PLL) **{worst_ilo*1e3:.2f} mA** "
        f"vs ≤ {D7_MA:.0f} → **{d7_gate}** [SCH+HAND]\n",
        f"- VCO {VCO_TYP*1e3:.2f} mA [SCH] + PLL {PLL_HAND*1e3:.1f} mA [HAND]\n",
    ]

    # --- 6. xschem ---
    lines += ["\n## xschem\n\n"]
    try:
        ndev = gen_xschem_uhf()
        lines.append(
            f"- Regenerated `lo_uhf_top.sch` ({ndev} devices); "
            f"SVG/PDF under `exports/` [TOOL].\n"
        )
    except Exception as e:
        lines.append(f"- xschem export did not complete: {e}\n")
        print(f"XSCHEM EXC {e}", flush=True)

    # --- Gate ---
    overall = "PASS" if fails == 0 else "FAIL"
    lines += [
        "\n## Gate\n\n",
        f"**{overall}** — fails={fails}",
    ]
    if fail_notes:
        lines.append(": " + ", ".join(fail_notes))
    lines.append("\n")
    if fails:
        lines.append(
            "\nIf fail: report failing gate and options; stop for owner.\n"
        )

    path = os.path.join(OUT, "summary_uhf_all_cml.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print(f"UHF_ALL_CML_{overall}", flush=True)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
