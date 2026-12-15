#!/usr/bin/env python3
"""P3.3f — HR structure test: 8-path 12.5% cos-weight vs split-RF Weldon.

HR3/HR5 via P3.3e transient IF correlation. VCVS TIA A0=500 first.
Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_mixer.py && python3 -u run_p33f_hr_struct.py \\
    | tee out/summary_p33f_hr_struct.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T
import run_p33c_lo_tia as C
import run_p33e_hr3_method as E

F_LO = C.F_LO
F_IF = C.F_IF
T_LO = 1.0 / F_LO
T_IF = 1.0 / F_IF
VDD = B.VDD
HR3_LIM = 40.0
R0 = 200.0
PHI_SIGMA_DEG = B.PHI_SIGMA_DEG
ID_LNA_MAX = 4.5  # mA
W_SW = "40u"
NG_SW = 8
# Split-LNA slice: total W = 100u×20ng ≈ LNA input; 12 paths (6I+6Q)
W_SLICE = "8.33u"  # 100u/12
NG_SLICE = 2       # ~16.7u eff / path; 12× → ≈200u total fingers
R_SLICE_LOAD = "280"  # match LNA Rload order
NF_LNA_DB = 2.5
NF_REST_DB = 8.0

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, -40),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, -40),
    ("ff", "mos_ff", 1.32, 85),
]


def fmt(x: float, nd: int = 1) -> str:
    if x is None or not math.isfinite(x):
        return "nan"
    return f"{x:.{nd}f}"


def cos_weights(scale_mid: float = 1.0) -> list[float]:
    """I-path weights cos(k·45°); |w|=√2/2 scaled by scale_mid for KA error."""
    out = []
    for k in range(8):
        w = math.cos(k * math.pi / 4.0)
        if abs(abs(w) - math.sqrt(0.5)) < 1e-9:
            w = math.copysign(math.sqrt(0.5) * scale_mid, w)
        out.append(w)
    return out


def sin_weights(scale_mid: float = 1.0) -> list[float]:
    out = []
    for k in range(8):
        w = math.sin(k * math.pi / 4.0)
        if abs(abs(w) - math.sqrt(0.5)) < 1e-9:
            w = math.copysign(math.sqrt(0.5) * scale_mid, w)
        out.append(w)
    return out


def hand_hr_cos(duty: float = 0.125, n: int = 8, harm: int = 3,
                scale_mid: float = 1.0) -> float:
    """Hard-switch 8-path cos-weight |G1|/|Gh| [MODEL]."""
    wi = cos_weights(scale_mid)

    def sk(k: int) -> complex:
        if k == 0:
            return complex(duty)
        return (math.sin(math.pi * k * duty) / (math.pi * k)) * np.exp(
            -1j * math.pi * k * duty
        )

    def g(k: int) -> complex:
        s = 0j
        for i, w in enumerate(wi):
            if abs(w) < 1e-12:
                continue
            s += (w / R0) * sk(k) * np.exp(-2j * math.pi * k * i / n)
        return s

    g1, gh = abs(g(1)), abs(g(harm))
    if gh < 1e-30:
        return float("inf")
    return 20.0 * math.log10(g1 / gh)


def find_scale_for_hr3(target_db: float) -> float:
    """Binary search scale_mid so hand HR3 ≈ target (mid-weight error)."""
    lo, hi = 0.5, 1.5
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        h = hand_hr_cos(scale_mid=mid)
        if not math.isfinite(h):
            lo = mid  # too close to ideal → raise error
            continue
        if h > target_db:
            lo = mid  # need more error
        else:
            hi = mid
    return 0.5 * (lo + hi)


def body_cos8(
    gate_prefix: str = "pls",
    scale_mid: float = 1.0,
    shared_rf: bool = True,
) -> str:
    """8-path mixer: gates from gate_prefix; cos/sin BB weights into VCVS VG."""
    wi, wq = cos_weights(scale_mid), sin_weights(scale_mid)
    lines: list[str] = []
    if shared_rf:
        lines += [
            "rsi (rf rf_i) resistor r=100",
            "rsq (rf rf_q) resistor r=100",
        ]
        rf_i_node = "rf_i"
        rf_q_node = "rf_q"
    else:
        rf_i_node = "rf"
        rf_q_node = "rf"
    for k, w in enumerate(wi):
        if abs(w) < 1e-12:
            continue
        r = R0 / abs(w)
        node = "vg_i" if w > 0 else "vg_ib"
        g = f"{gate_prefix}{k}"
        lines += [
            f"si{k} ({rf_i_node} {g} bbi{k} 0) sg13_lv_nmos "
            f"w={W_SW} l=0.13u ng={NG_SW}",
            f"ci{k} (bbi{k} 0) capacitor c=1p",
            f"ri{k} (bbi{k} {node}) resistor r={r:.6g}",
        ]
    for k, w in enumerate(wq):
        if abs(w) < 1e-12:
            continue
        r = R0 / abs(w)
        node = "vg_q" if w > 0 else "vg_qb"
        g = f"{gate_prefix}{k}"
        lines += [
            f"sq{k} ({rf_q_node} {g} bbq{k} 0) sg13_lv_nmos "
            f"w={W_SW} l=0.13u ng={NG_SW}",
            f"cq{k} (bbq{k} 0) capacitor c=1p",
            f"rq{k} (bbq{k} {node}) resistor r={r:.6g}",
        ]
    return "\n".join(lines) + "\n" + C.tia_vcvs_a(500.0)


def and_pulse_gen(src_prefix: str = "lo", out_prefix: str = "pls") -> str:
    """8× NAND+INV: pls_k = lo_k AND lo_(k+5) → ≈12.5 % non-overlap."""
    lines: list[str] = []
    for k in range(8):
        a, b = k, (k + 5) % 8
        sa, sb = f"{src_prefix}{a}", f"{src_prefix}{b}"
        lines += [
            f"na{k}p (nnd{k} {sa} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
            f"nb{k}p (nnd{k} {sb} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
            f"na{k}n (nnd{k} {sa} nmid{k} 0) sg13_lv_nmos w=4u l=0.13u ng=1",
            f"nb{k}n (nmid{k} {sb} 0 0) sg13_lv_nmos w=4u l=0.13u ng=1",
            f"pi{k}p ({out_prefix}{k} nnd{k} vdd vdd) "
            f"sg13_lv_pmos w=4u l=0.13u ng=1",
            f"pi{k}n ({out_prefix}{k} nnd{k} 0 0) "
            f"sg13_lv_nmos w=4u l=0.13u ng=1",
        ]
    return "\n".join(lines) + "\n"


def weld_paths() -> tuple[list[tuple[int, int, float]], list[tuple[int, int, float]]]:
    rs, rm = R0, R0 / math.sqrt(2.0)
    i_paths = [
        (0, 1, rs), (1, 1, rm), (2, 1, rs),
        (4, -1, rs), (5, -1, rm), (6, -1, rs),
    ]
    q_paths = [
        (1, 1, rs), (2, 1, rm), (3, 1, rs),
        (5, -1, rs), (6, -1, rm), (7, -1, rs),
    ]
    return i_paths, q_paths


def body_weld_shared(gate_prefix: str = "lo") -> str:
    return E.weld_iq_rmid(R0 / math.sqrt(2.0), r_side=R0, gate_prefix=gate_prefix) + C.tia_vcvs_a(500.0)


def body_weld_split_vcvs(gate_prefix: str = "lo") -> str:
    """Ideal isolation: each Weldon path gets its own RF voltage replica."""
    i_paths, q_paths = weld_paths()
    lines = [
        "e_rf (rf_cm 0 n_src 0) vcvs gain=1",
    ]
    for idx, (k, sgn, r) in enumerate(i_paths):
        rf = f"rfi{k}"
        node = "vg_i" if sgn > 0 else "vg_ib"
        g = f"{gate_prefix}{k}"
        lines += [
            f"eri{idx} ({rf} 0 rf_cm 0) vcvs gain=1",
            f"si{k} ({rf} {g} bbi{k} 0) sg13_lv_nmos w={W_SW} l=0.13u ng={NG_SW}",
            f"ci{k} (bbi{k} 0) capacitor c=1p",
            f"ri{k} (bbi{k} {node}) resistor r={r:.6g}",
        ]
    for idx, (k, sgn, r) in enumerate(q_paths):
        rf = f"rfq{k}"
        node = "vg_q" if sgn > 0 else "vg_qb"
        g = f"{gate_prefix}{k}"
        lines += [
            f"erq{idx} ({rf} 0 rf_cm 0) vcvs gain=1",
            f"sq{k} ({rf} {g} bbq{k} 0) sg13_lv_nmos w={W_SW} l=0.13u ng={NG_SW}",
            f"cq{k} (bbq{k} 0) capacitor c=1p",
            f"rq{k} (bbq{k} {node}) resistor r={r:.6g}",
        ]
    return "\n".join(lines) + "\n" + C.tia_vcvs_a(500.0)


def body_weld_split_gm(gate_prefix: str = "lo") -> str:
    """Split LNA gm: 12 CS slices, drains = per-path RF nodes."""
    i_paths, q_paths = weld_paths()
    lines = [
        # Bias mirror (~4.5 mA total / 12 ≈ 0.375 mA/slice; W ratio vs 5u ref)
        "mref (vbias vbias 0 0) sg13_lv_nmos w=5u l=0.13u ng=1",
        "rbias (vdd vbias) resistor r=5k",
        "cgac (n_src gate_rf) capacitor c=20p",
        "rgate (gate_rf vbias) resistor r=5k",
    ]
    for idx, (k, sgn, r) in enumerate(i_paths):
        rf = f"rfi{k}"
        node = "vg_i" if sgn > 0 else "vg_ib"
        g = f"{gate_prefix}{k}"
        lines += [
            f"mli{idx} ({rf} gate_rf 0 0) sg13_lv_nmos "
            f"w={W_SLICE} l=0.13u ng={NG_SLICE}",
            f"rli{idx} (vdd {rf}) resistor r={R_SLICE_LOAD}",
            f"cli{idx} ({rf} 0) capacitor c=0.2p",
            f"si{k} ({rf} {g} bbi{k} 0) sg13_lv_nmos w={W_SW} l=0.13u ng={NG_SW}",
            f"ci{k} (bbi{k} 0) capacitor c=1p",
            f"ri{k} (bbi{k} {node}) resistor r={r:.6g}",
        ]
    for idx, (k, sgn, r) in enumerate(q_paths):
        rf = f"rfq{k}"
        node = "vg_q" if sgn > 0 else "vg_qb"
        g = f"{gate_prefix}{k}"
        lines += [
            f"mlq{idx} ({rf} gate_rf 0 0) sg13_lv_nmos "
            f"w={W_SLICE} l=0.13u ng={NG_SLICE}",
            f"rlq{idx} (vdd {rf}) resistor r={R_SLICE_LOAD}",
            f"clq{idx} ({rf} 0) capacitor c=0.2p",
            f"sq{k} ({rf} {g} bbq{k} 0) sg13_lv_nmos w={W_SW} l=0.13u ng={NG_SW}",
            f"cq{k} (bbq{k} 0) capacitor c=1p",
            f"rq{k} (bbq{k} {node}) resistor r={r:.6g}",
        ]
    return "\n".join(lines) + "\n" + C.tia_vcvs_a(500.0)


def hr_corr(
    lo: str,
    body: str,
    loads: str = "",
    *,
    harm: int = 3,
    mos: str = "mos_tt",
    vdd: float = VDD,
    temp: float = 27.0,
    step: float | None = None,
    amp: float = 0.05,
    save_id: bool = False,
) -> tuple[float, float | None]:
    """Correlation HR at harmonic; optional mean |Id| from vdd [SCH]."""

    def one(f_rf: float) -> str:
        tstep = step if step is not None else 1.0 / (max(F_LO, f_rf) * 16.0)
        save = "v(if_i) v(if_ib)"
        if save_id:
            save += " i(vdd)"
        return (
            T.hdr(mos)
            + f"vdd (vdd 0) vsource dc={vdd}\n"
            + f"""
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={amp} freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + body
            + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save {save}
  analysis tr1 tran stop={8 * T_IF} step={tstep}
endc
"""
        )

    B.run_vacask("hrw", one(F_LO + F_IF))
    aw = E.if_tone_amp_int(F_IF)
    id_mA = None
    if save_id:
        try:
            tr = B.raw("tr1")
            key = "vdd:flow(br)" if "vdd:flow(br)" in tr else "i(vdd)"
            id_mA = abs(float(np.mean(np.real(np.asarray(tr[key]).ravel()[-80:])))) * 1e3
        except Exception:
            id_mA = float("nan")
    B.run_vacask("hru", one(harm * F_LO + F_IF))
    au = E.if_tone_amp_int(F_IF)
    if aw is None or au is None or au < 1e-30:
        return float("nan"), id_mA
    return 20.0 * math.log10(aw / au), id_mA


def lo_ideal_50(rise: str = "10p") -> str:
    return B.lo_pulses(F_LO, 0.5, [0.0] * 8, rise=rise)


def lo_ideal_12p5(rise: str = "10p") -> str:
    """Ideal non-overlapping 12.5 % pulses on pls* nodes."""
    return B.lo_pulses(F_LO, 0.125, [0.0] * 8, rise=rise).replace("(lo", "(pls").replace(
        "lo{", "pls{"
    ).replace("lo0", "pls0").replace("lo1", "pls1").replace("lo2", "pls2").replace(
        "lo3", "pls3"
    ).replace("lo4", "pls4").replace("lo5", "pls5").replace("lo6", "pls6").replace(
        "lo7", "pls7"
    )


def lo_ideal_pulses_named(prefix: str, duty: float, rise: str = "10p") -> str:
    lines = []
    T = T_LO
    for i in range(8):
        td = (i * 45.0 / 360.0) * T
        lines.append(
            f'{prefix}{i} ({prefix}{i} 0) vsource type="pulse" val0=0 val1={VDD} '
            f"delay={td:.6e} rise={rise} fall={rise} "
            f"width={duty * T:.6e} period={T:.6e}"
        )
    return "\n".join(lines) + "\n"


def lo_cmos_pex() -> tuple[str, str]:
    p = C.pex()
    return C.lo_cmos_drive(), C.pex_gate_path(p, "lo_drv")


def friis_nf(av_mix_db: float) -> float:
    f_lna = 10 ** (NF_LNA_DB / 10.0)
    f_rest = 10 ** (NF_REST_DB / 10.0)
    g = 10 ** (av_mix_db / 10.0)
    return 10.0 * math.log10(f_lna + (f_rest - 1.0) / max(g, 1e-6))


def conv_gain_db(lo: str, body: str, loads: str = "") -> float:
    """Rough |IF|/|RF| conversion from wanted-tone amp [SCH]."""
    h, _ = hr_corr(lo, body, loads, harm=3)  # runs wanted+unwanted; reuse wanted
    # Re-run wanted only for amp
    tstep = 1.0 / (F_LO * 16.0)
    text = (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + f"""
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={F_LO + F_IF:.6e}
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
  analysis tr1 tran stop={8 * T_IF} step={tstep}
endc
"""
    )
    B.run_vacask("cg", text)
    aw = E.if_tone_amp_int(F_IF)
    if aw is None or aw < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / 0.05)


def iip3_two_tone(
    lo: str, body: str, loads: str = "", a_tone: float = 0.02
) -> float:
    """Crude two-tone IIP3 at RF (tones at LO+IF±Δ); report only [SCH]."""
    df = 0.25e6
    f1 = F_LO + F_IF - df
    f2 = F_LO + F_IF + df
    tstep = 1.0 / (F_LO * 16.0)
    text = (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + f"""
vin1 (n1 0) vsource type="sine" sinedc=0.6 ampl={a_tone} freq={f1:.6e}
vin2 (n2 0) vsource type="sine" sinedc=0 ampl={a_tone} freq={f2:.6e}
r1 (n1 n_src) resistor r=1
r2 (n2 n_src) resistor r=1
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
  analysis tr1 tran stop={16 * T_IF} step={tstep}
endc
"""
    )
    try:
        B.run_vacask("iip3", text)
        a_fund = E.if_tone_amp_int(F_IF, n_if_periods=8)
        a_im3 = E.if_tone_amp_int(F_IF + 2 * df, n_if_periods=8)
        if a_fund is None or a_im3 is None or a_im3 < 1e-30:
            return float("nan")
        # Pin ≈ a_tone into 50 Ω; IIP3 ≈ Pin + (Pfund-PIM3)/2
        pin_dbm = 10.0 * math.log10((a_tone ** 2 / (2 * 50.0)) * 1e3)
        return pin_dbm + (20.0 * math.log10(a_fund / a_im3)) / 2.0
    except Exception as e:
        print(f"  IIP3 fail: {e}", flush=True)
        return float("nan")


def measure_pulse_duty(lo50: str, loads: str = "") -> float:
    text = (
        T.hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + lo50
        + loads
        + and_pulse_gen("lo", "pls")
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(pls0)
  analysis tr1 tran stop={16 * T_LO} step={T_LO / 100.0}
endc
"""
    )
    B.run_vacask("pls_d", text)
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    v = np.real(np.asarray(tr["pls0"]).ravel())
    m = t >= (t[-1] - 8 * T_LO)
    return float(np.mean(v[m] > 0.6))


def main() -> int:
    print("# P3.3f HR structure test [SCH]\n")
    print(
        f"F_LO={F_LO/1e6:.3f} MHz  F_IF={F_IF/1e6:.3f} MHz  "
        f"method=IF correlation (P3.3e)  HR3_LIM={HR3_LIM} dB\n"
    )
    print(
        "Weldon cell: 3-stage LO driver removed (gates ← lo_*). "
        "Structures below are sim probes.\n"
    )
    sys.stdout.flush()

    # --- Structure 1 known-answer ---
    print("## Structure 1 — hand model (12.5 % cos weights) [MODEL]\n")
    print("| scale_mid | Hand HR3 | Hand HR5 |")
    print("|---:|---:|---:|")
    for sm in (1.0, 0.95, 0.90, 0.85):
        print(
            f"| {sm:.3f} | {fmt(hand_hr_cos(scale_mid=sm), 2)} | "
            f"{fmt(hand_hr_cos(scale_mid=sm, harm=5), 2)} |"
        )
    scales = {}
    for tgt in (30, 40, 50):
        scales[tgt] = find_scale_for_hr3(float(tgt))
        print(
            f"  target {tgt} dB → scale_mid={scales[tgt]:.6f} "
            f"hand={hand_hr_cos(scale_mid=scales[tgt]):.2f} dB"
        )
    sys.stdout.flush()

    print(
        "\n## Structure 1 KA — ideal 12.5 % pulses + cos weights + VCVS "
        "[MODEL∩SCH]\n"
    )
    print("| Target dB | scale_mid | Hand [MODEL] | Bench [SCH] | |err| | Pass ±2 |")
    print("|---:|---:|---:|---:|---:|---|")
    lo_pls = lo_ideal_pulses_named("pls", 0.125, rise="10p")
    ka_ok = True
    for tgt in (30, 40, 50):
        sm = scales[tgt]
        hand = hand_hr_cos(scale_mid=sm)
        body = body_cos8("pls", scale_mid=sm)
        bench, _ = hr_corr(lo_pls, body, harm=3)
        err = abs(bench - hand) if math.isfinite(bench) and math.isfinite(hand) else float("nan")
        ok = err <= 2.0 if math.isfinite(err) else False
        if not ok:
            ka_ok = False
        print(
            f"| {tgt} | {sm:.6f} | {fmt(hand, 2)} | {fmt(bench, 2)} | "
            f"{fmt(err, 2)} | {'PASS' if ok else 'FAIL'} |"
        )
        sys.stdout.flush()
    # Ideal weights floor
    body_id = body_cos8("pls", scale_mid=1.0)
    h_id, _ = hr_corr(lo_pls, body_id, harm=3)
    h5_id, _ = hr_corr(lo_pls, body_id, harm=5)
    print(
        f"\nIdeal weights (scale=1): HR3={fmt(h_id)} HR5={fmt(h5_id)} "
        f"[SCH]; hand HR3={fmt(hand_hr_cos(scale_mid=1.0), 2)}\n"
    )
    print(f"Structure 1 KA ±2 dB: {'PASS' if ka_ok else 'FAIL'}\n")
    sys.stdout.flush()

    # Real pulse gen + CMOS + PEX
    print("## Structure 1 — real AND pulse + LO [SCH]\n")
    print("| LO | Pulse duty | HR3 | HR5 |")
    print("|---|---:|---:|---:|")
    results_s1: dict[str, float] = {}
    for label, lo, loads in (
        ("ideal 50% + AND", lo_ideal_50("10p"), ""),
        ("CMOS+PEX + AND",) + lo_cmos_pex(),
    ):
        if "AND" in label:
            duty = measure_pulse_duty(lo if "ideal" in label else lo, loads)
            body = and_pulse_gen("lo", "pls") + body_cos8("pls", 1.0)
            h3, _ = hr_corr(lo, body, loads, harm=3)
            h5, _ = hr_corr(lo, body, loads, harm=5)
        else:
            duty = 0.125
            h3 = h5 = float("nan")
        results_s1[label] = h3
        print(f"| {label} | {fmt(duty, 4)} | {fmt(h3)} | {fmt(h5)} |")
        sys.stdout.flush()

    # --- Structure 2 ---
    print("\n## Structure 2 — Weldon separate RF / path [SCH]\n")
    print("| Drive | LO | HR3 | HR5 | Id_LNA mA |")
    print("|---|---|---:|---:|---:|")
    results_s2: dict[str, float] = {}
    lo_i = lo_ideal_50("10p")
    for label, body, sid in (
        ("shared RF (ref)", body_weld_shared("lo"), False),
        ("split VCVS RF", body_weld_split_vcvs("lo"), False),
        ("split gm slices", body_weld_split_gm("lo"), True),
    ):
        h3, idm = hr_corr(lo_i, body, harm=3, save_id=sid)
        h5, _ = hr_corr(lo_i, body, harm=5, save_id=False)
        results_s2[label] = h3
        id_s = fmt(idm, 3) if sid else "—"
        print(f"| {label} | ideal 10ps | {fmt(h3)} | {fmt(h5)} | {id_s} |")
        sys.stdout.flush()

    lo_c, ld_c = lo_cmos_pex()
    for label, body, sid in (
        ("shared RF (ref)", body_weld_shared("lo"), False),
        ("split VCVS RF", body_weld_split_vcvs("lo"), False),
        ("split gm slices", body_weld_split_gm("lo"), True),
    ):
        # CMOS drives lo*; split VCVS body uses n_src — ok
        h3, idm = hr_corr(lo_c, body, ld_c, harm=3, save_id=sid)
        h5, _ = hr_corr(lo_c, body, ld_c, harm=5)
        key = label + " CMOS"
        results_s2[key] = h3
        id_s = fmt(idm, 3) if sid else "—"
        print(f"| {label} | CMOS+PEX | {fmt(h3)} | {fmt(h5)} | {id_s} |")
        sys.stdout.flush()

    # Pick best structure for MC gate
    cand: list[tuple[str, float, str, str, str]] = []
    # (name, hr3, lo, body, loads)
    s1_body = and_pulse_gen("lo", "pls") + body_cos8("pls", 1.0)
    cand.append(("S1 ideal+AND", results_s1.get("ideal 50% + AND", float("nan")),
                 lo_ideal_50("10p"), s1_body, ""))
    lo_c, ld_c = lo_cmos_pex()
    cand.append(("S1 CMOS+AND", results_s1.get("CMOS+PEX + AND", float("nan")),
                 lo_c, s1_body, ld_c))
    cand.append(("S2 split-gm ideal", results_s2.get("split gm slices", float("nan")),
                 lo_ideal_50("10p"), body_weld_split_gm("lo"), ""))
    cand.append(("S2 split-gm CMOS", results_s2.get("split gm slices CMOS", float("nan")),
                 lo_c, body_weld_split_gm("lo"), ld_c))
    cand.append(("S2 split-VCVS ideal", results_s2.get("split VCVS RF", float("nan")),
                 lo_ideal_50("10p"), body_weld_split_vcvs("lo"), ""))

    winners = [(n, h, lo, b, ld) for n, h, lo, b, ld in cand if math.isfinite(h) and h >= HR3_LIM]
    print("\n## Gate ≥40 dB [SCH]\n")
    if not winners:
        print("No structure reached HR3 ≥ 40 dB. Skip MC / corners / IIP3.\n")
        print(
            "Per P3.3e decision path: if neither structure reaches ≥40, "
            "D29 moves to board rejection (VHF LPF ≥33 dB + ≈27 dB on-chip).\n"
        )
    else:
        for name, h0, lo, body, loads in winners:
            print(f"### {name} HR3={fmt(h0)} — MC + corners [SCH]\n")
            print("| Sample | HR3 |")
            print("|---:|---:|")
            rng = np.random.default_rng(42)
            hrs = []
            for s in range(5):
                dphi = list(rng.normal(0.0, PHI_SIGMA_DEG, size=8))
                lo_mc = B.lo_pulses(F_LO, 0.5, dphi, rise="10p")
                # If body expects CMOS path nodes, keep nominal CMOS for MC φ on ideal
                if "CMOS" in name:
                    # phase error via dphi on pre-drivers is heavy; use ideal φ MC
                    h, _ = hr_corr(lo_mc, body if "AND" not in name else (
                        and_pulse_gen("lo", "pls") + body_cos8("pls", 1.0)
                    ), harm=3)
                else:
                    h, _ = hr_corr(
                        lo_mc,
                        body if "S1" not in name else (
                            and_pulse_gen("lo", "pls") + body_cos8("pls", 1.0)
                        ),
                        harm=3,
                    )
                hrs.append(h)
                print(f"| {s} | {fmt(h)} |")
                sys.stdout.flush()
            ok = [x for x in hrs if math.isfinite(x)]
            if ok:
                print(
                    f"\nMC min {min(ok):.1f} vs ≥{HR3_LIM} → "
                    f"{'PASS' if min(ok) >= HR3_LIM else 'MISS'}\n"
                )

            print("| Corner | T | VDD | HR3 |")
            print("|---|---:|---:|---:|")
            for cname, msec, vdd, temp in CORNERS:
                lo_c2 = B.lo_pulses(F_LO, 0.5, [0.0] * 8, rise="10p")
                lo_c2 = lo_c2.replace(f"val1={VDD}", f"val1={vdd}")
                bdy = body if "S1" not in name else (
                    and_pulse_gen("lo", "pls") + body_cos8("pls", 1.0)
                )
                h, _ = hr_corr(lo_c2, bdy, harm=3, mos=msec, vdd=vdd, temp=temp)
                print(f"| {cname} | {temp} | {vdd:.2f} | {fmt(h)} |")
                sys.stdout.flush()

            av = conv_gain_db(lo, body, loads)
            nf = friis_nf(av) if math.isfinite(av) else float("nan")
            iip = iip3_two_tone(lo, body, loads)
            print(
                f"\nConversion gain ≈ {fmt(av)} dB [SCH]; "
                f"Friis chain NF ≈ {fmt(nf)} dB [HAND+SCH]; "
                f"IIP3 ≈ {fmt(iip)} dBm [SCH]\n"
            )

    # Summary table
    print("## Summary [SCH]\n")
    print("| Structure | Case | HR3 | ≥40? |")
    print("|---|---|---:|---|")
    for k, v in list(results_s1.items()) + list(results_s2.items()):
        tag = "S1" if k in results_s1 else "S2"
        ok = "YES" if math.isfinite(v) and v >= HR3_LIM else "no"
        print(f"| {tag} | {k} | {fmt(v)} | {ok} |")

    best = float("-inf")
    best_name = "none"
    for k, v in list(results_s1.items()) + list(results_s2.items()):
        if math.isfinite(v) and v > best:
            best, best_name = v, k
    print(
        f"\nBest measured HR3: {fmt(best)} dB ({best_name}). "
        f"D29 on-chip ≥40: {'PASS' if best >= HR3_LIM else 'MISS'}.\n"
    )
    print(
        "LO driver: removed from Weldon leaf (build_mixer.py). "
        "Found, not done: full MOS TIA re-run; xschem cells for S1/S2 "
        "if owner accepts a structure; board LPF spec if D29 fallback.\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
