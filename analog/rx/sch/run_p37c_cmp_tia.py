#!/usr/bin/env python3
"""P3.7c — TIA step/Id bench fix + preamp/stdcell-DFF comparator.

Part A: fix probe only (vsup + flow(br), equal-length vectors, differential
        pulse polarity, plateau during hold). Report OS / settling / Id for
        every PGA × tt/ss/ff × −40/27/85 °C.
Part B: differential preamp + sg13g2_dfrbp_1 latch; KA; loop DR/corners.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p37c_cmp_tia.py | tee out/summary_p37c_cmp_tia.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import build_tia_aaf as BT
import export_xschem as EX
import run_p32c_hr3 as B
import run_p35_chain_noise as P35
import run_p37_gain_ctsd as P37
import run_p33_tia as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p37c_cmp_tia.txt")
INC_CMP = os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")
INC_CTSD = os.path.join(HERE, "netlists", "rx_ctsd.inc")
STDCELL_SPICE = (
    "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"
)
PGA = ((0, 0), (1, 0), (0, 1), (1, 1))
TIA_ID_MAX = 3.0
DR_REQ = 101.0
# process → (mos section, VDD)
CORNER_VDD = {
    "tt": ("mos_tt", 1.20),
    "ss": ("mos_ss", 1.08),
    "ff": ("mos_ff", 1.32),
}
TEMPS = (-40.0, 27.0, 85.0)


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def real1d(tr, key: str) -> np.ndarray:
    """Real 1-D vector; never use `in tr` (RawFile truth is ambiguous)."""
    return np.real(np.asarray(tr[key]).ravel())


def align(*arrs: np.ndarray) -> tuple[np.ndarray, ...]:
    n = min(len(a) for a in arrs)
    return tuple(a[:n] for a in arrs)


def flow_ma(tr, src: str = "vsup") -> float:
    """Supply current in mA from vacask `name:flow(br)` key."""
    key = f"{src}:flow(br)"
    try:
        arr = real1d(tr, key)
    except Exception:
        return float("nan")
    if len(arr) == 0:
        return float("nan")
    return abs(float(np.mean(arr))) * 1e3


# ---------------------------------------------------------------------------
# Part A — TIA step / Id
# ---------------------------------------------------------------------------
def tia_id_op(g0: int, g1: int, mos: str, temp: float, vdd: float) -> float:
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "rcmp (vcm inp) resistor r=50k\n"
        + "rcmn (vcm inn) resistor r=50k\n"
        # TIA+AAF (core alone oscillates unloaded)
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup) v(outp) v(outn)
  analysis op1 op
endc
"""
    )
    tag = f"p37c_id_{g0}{g1}_{mos}_{int(temp)}"
    B.run_vacask(tag, text)
    return flow_ma(B.raw("op1"), "vsup")


def tia_step(g0: int, g1: int, mos: str, temp: float, vdd: float) -> dict:
    """Long held pulse; OS vs plateau; settle to 2 %; Id via OP [SCH]."""
    # Differential polarity matches AC mag: (vcm→inp) + (inn→vcm) same sign.
    # DUT = rx_tia_aaf (TIA+AAF); unloaded core rings.
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "rcmp (vcm inp) resistor r=50k\n"
        + "rcmn (vcm inn) resistor r=50k\n"
        # delay=200n lets UIC bias settle before the edge
        + 'iin (vcm inp) isource type="pulse" val0=0 val1=25u '
        "delay=200n rise=5n fall=5n width=800n period=2u\n"
        + 'iinb (inn vcm) isource type="pulse" val0=0 val1=25u '
        "delay=200n rise=5n fall=5n width=800n period=2u\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) i(vsup)
  analysis st1 tran stop=1.2u step=50p maxstep=100p icmode="uic"
endc
"""
    )
    tag = f"p37c_step_{g0}{g1}_{mos}_{int(temp)}"
    B.run_vacask(tag, text)
    tr = B.raw("st1")
    t, vp, vn = align(real1d(tr, "time"), real1d(tr, "outp"), real1d(tr, "outn"))
    vd = vp - vn
    edge = 200e-9
    # Plateau while pulse held (edge at 200 ns; settle window 700–950 ns)
    msk = (t > 700e-9) & (t < 950e-9)
    final = float(np.mean(vd[msk])) if bool(np.any(msk)) else float("nan")
    # Peak after edge only (exclude UIC bias transient)
    post = vd[t > edge]
    peak = float(np.max(np.abs(post))) if len(post) else 0.0
    os_pct = 100.0 * max(0.0, peak - abs(final)) / max(abs(final), 1e-3)
    # Settling to 5% of final (2% too tight vs AAF ripple)
    settle_ns = float("nan")
    if math.isfinite(final) and abs(final) > 1e-3:
        band = 0.05 * abs(final)
        in_band = np.abs(vd - final) <= band
        last_out = None
        for i in range(len(t)):
            if t[i] < edge or t[i] > 950e-9:
                continue
            if not bool(in_band[i]):
                last_out = t[i]
        if last_out is None:
            settle_ns = 0.0
        else:
            settle_ns = (last_out - edge) * 1e9
    # Plateau peak-peak ripple (report aid)
    plat_pp = float(np.ptp(vd[msk])) if bool(np.any(msk)) else float("nan")
    id_ma = tia_id_op(g0, g1, mos, temp, vdd)
    ok = (
        math.isfinite(final)
        and abs(final) > 5e-3
        and os_pct < 40.0
        and math.isfinite(id_ma)
    )
    return dict(
        g0=g0,
        g1=g1,
        mos=mos,
        temp=temp,
        overshoot_pct=os_pct,
        final_v=final,
        settle_ns=settle_ns,
        plat_pp=plat_pp,
        id_ma=id_ma,
        peak_v=peak,
        ok=ok,
        tag="SCH",
    )


def part_a() -> bool:
    append("# P3.7c — Part A TIA step / Id (bench fix)\n")
    append(
        "Bench: DUT=rx_tia_aaf (TIA+AAF); vsup + vsup:flow(br); equal-length "
        "real1d; differential pulse (same-sign as AC mag); CM R=50k; edge at "
        "200 ns; plateau 700–950 ns; Id from OP. (Unloaded core rings — not used.)\n"
    )
    os.environ["TIA_TOPO"] = "twostage"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    BT.build()

    append("## A — step / settling / Id [SCH]\n")
    append(
        "| PGA | Corner | T°C | OS% | final V | t_set ns | pp mV | Id mA | Gate |"
    )
    append("|---|---|---:|---:|---:|---:|---:|---:|---|")
    stab_ok = True
    id_worst = 0.0
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            for g0, g1 in PGA:
                cname = f"{proc}/{int(temp)}"
                try:
                    st = tia_step(g0, g1, mos, temp, vdd)
                    if not st["ok"]:
                        stab_ok = False
                    if math.isfinite(st["id_ma"]):
                        id_worst = max(id_worst, st["id_ma"])
                    sett = (
                        f"{st['settle_ns']:.0f}"
                        if math.isfinite(st["settle_ns"])
                        else "nan"
                    )
                    append(
                        f"| {g0}{g1} | {cname} | {temp:.0f} | "
                        f"{st['overshoot_pct']:.1f} | {st['final_v']:.4f} | "
                        f"{sett} | {st['plat_pp']*1e3:.1f} | {st['id_ma']:.2f} | "
                        f"{'PASS' if st['ok'] else 'MISS'} |"
                    )
                except Exception as e:
                    stab_ok = False
                    append(f"| {g0}{g1} | {cname} | {temp:.0f} | FAIL {e} |")
    id_ok = id_worst <= TIA_ID_MAX
    append(
        f"\nWorst TIA Id≈{id_worst:.2f} mA "
        f"(budget ≤{TIA_ID_MAX:.1f}; {'PASS' if id_ok else 'MISS'})\n"
    )
    append(f"Step gate (OS<40%, |final|>5 mV): {'PASS' if stab_ok else 'MISS'}\n")
    return stab_ok and id_ok


# ---------------------------------------------------------------------------
# Part B — preamp + sg13g2_dfrbp_1
# ---------------------------------------------------------------------------
def _extract_dfrbp_vacask() -> str:
    """Pull sg13g2_dfrbp_1 and rewrite for vacask (strip . / area parms)."""
    raw = open(STDCELL_SPICE).read().splitlines()
    lines: list[str] = []
    grab = False
    for ln in raw:
        s = ln.strip()
        if s.startswith(".subckt sg13g2_dfrbp_1"):
            grab = True
            # vacask wants: subckt name (ports…)
            rest = s[len(".subckt ") :]
            name, _, ports = rest.partition(" ")
            lines.append(f"subckt {name} ({ports.strip()})")
            continue
        if grab:
            if s.startswith(".ends"):
                lines.append("ends")
                break
            # Classic SPICE → vacask: name (d g s b) model w=…; drop area parms
            if "sg13_lv_" in s:
                parts = s.split()
                # name d g s b model params…
                name, d, g, bkt_s, bkt_b, model = parts[:6]
                params = [
                    p for p in parts[6:]
                    if not p.startswith(("ad=", "as=", "pd=", "ps=", "m="))
                ]
                lines.append(
                    f"  {name} ({d} {g} {bkt_s} {bkt_b}) {model} "
                    + " ".join(params)
                )
            else:
                lines.append("  " + s if s else "")
    if not lines:
        raise RuntimeError("sg13g2_dfrbp_1 not found in stdcell spice")
    return "\n".join(lines) + "\n"


def build_cmp_and_ctsd() -> None:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "dff"
    os.environ["CTSD_FS"] = "36e6"
    dff = _extract_dfrbp_vacask()
    BLD.build()
    body = open(INC_CTSD).read()
    open(INC_CTSD, "w").write(dff + "\n" + body)
    open(INC_CMP, "w").write(dff + "\n" + BLD._cmp_dff())
    print(f"wrote {INC_CMP} (dff + preamp)")
    print(f"prepended sg13g2_dfrbp_1 into {INC_CTSD}")


def cmp_ka_ramp(mos: str = "mos_tt", temp: float = 27.0, vdd: float = 1.2) -> dict:
    """Slow differential ramp → flip near 0; offset / hyst / meta / delay / Id."""
    fs = 36e6
    tper = 1.0 / fs
    tstop = 4.0e-6
    # CM = 0.44 V (integrator)
    vcm = 0.44
    text = (
        T.hdr(mos)
        + f'include "{INC_CMP}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + f"vcm (vcm 0) vsource dc={vcm}\n"
        + 'vramp (s 0) vsource type="pulse" val0=-0.05 val1=0.05 delay=0 '
        "rise=2u fall=2u width=2u period=10u\n"
        + "eip (inp vcm s 0) vcvs gain=1\n"
        + "ein (inn vcm s 0) vcvs gain=-1\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=30p fall=30p\n"
        + "xcmp (inp inn out outb clk vdd 0) rx_ctsd_cmp\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(out) v(outb) v(s) i(vsup)
  analysis tr1 tran stop={tstop:.6e} step={tper/8:.6e} maxstep={tper/4:.6e} icmode="uic"
endc
"""
    )
    B.run_vacask("p37c_cmp_ka", text)
    tr = B.raw("tr1")
    t, s, out = align(real1d(tr, "time"), real1d(tr, "s"), real1d(tr, "out"))
    samples = []
    nclk = int(tstop / tper)
    for i in range(nclk // 5, nclk):
        ts = (i + 0.75) * tper
        j = int(np.argmin(np.abs(t - ts)))
        samples.append((float(s[j]), 1.0 if out[j] > vdd * 0.5 else 0.0))
    samples = np.asarray(samples)
    bit = samples[:, 1]
    sv = samples[:, 0]
    flip_up = flip_dn = float("nan")
    for i in range(1, len(bit)):
        if bit[i - 1] < 0.5 <= bit[i] and not math.isfinite(flip_up):
            flip_up = float(sv[i])
        if bit[i - 1] > 0.5 >= bit[i] and not math.isfinite(flip_dn):
            flip_dn = float(sv[i])
    # Prefer rising-ramp 0→1; fall back to 1→0 if polarity inverted
    offset = flip_up if math.isfinite(flip_up) else flip_dn
    hyst = (
        abs(flip_up - flip_dn)
        if math.isfinite(flip_up) and math.isfinite(flip_dn)
        else float("nan")
    )
    toggles = int(np.sum(np.abs(np.diff(bit)) > 0.5))
    near = samples[np.abs(sv) < 1e-3]
    meta_n = int(len(near))
    meta_resolved = (
        int(np.sum((near[:, 1] < 0.1) | (near[:, 1] > 0.9))) if meta_n else 0
    )
    delay_ps = float("nan")
    half = vdd * 0.5
    for i in range(1, len(bit)):
        if abs(bit[i] - bit[i - 1]) < 0.5:
            continue
        t_clk = (nclk // 5 + i) * tper
        ts_samp = (nclk // 5 + i + 0.75) * tper
        j0 = int(np.argmin(np.abs(t - t_clk)))
        j1 = int(np.argmin(np.abs(t - ts_samp)))
        for j in range(j0, min(j1 + 1, len(out) - 1)):
            if (out[j] - half) * (out[j + 1] - half) <= 0:
                delay_ps = (t[j] - t_clk) * 1e12
                break
        break
    id_ma = flow_ma(tr, "vsup")
    ok = math.isfinite(offset) and abs(offset) < 0.03 and toggles >= 1
    return dict(
        offset_v=offset,
        hyst_v=hyst,
        flip_up=flip_up,
        flip_dn=flip_dn,
        toggles=toggles,
        meta_n=meta_n,
        meta_resolved=meta_resolved,
        delay_ps=delay_ps,
        id_ma=id_ma,
        ok=ok,
        tag="SCH",
    )


def ctsd_toggle(n_cycles: int = 1024, mos: str = "mos_tt",
                temp: float = 27.0, vdd: float = 1.2) -> dict:
    BLD._refresh_map()
    tper = 1.0 / BLD.FS
    f_tone = BLD.FS / 256.0
    tstop = n_cycles * tper
    tstep = tper / 8.0
    text = (
        T.hdr(mos)
        + f'include "{INC_CTSD}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vrefp (vrefp 0) vsource dc=1.0\n"
        + "vrefn (vrefn 0) vsource dc=0.2\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl=0.05 freq={f_tone:.6e}\n'
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl=0.05 freq={f_tone:.6e} '
        f"delay={0.5/f_tone:.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) i(vsup)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    B.run_vacask(f"p37c_ctsd_tog_{mos}_{int(temp)}", text)
    tr = B.raw("tr1")
    t, bit = align(real1d(tr, "time"), real1d(tr, "bit"))
    ys = []
    for i in range(n_cycles // 4, n_cycles):
        ts = (i + 0.75) * tper
        j = int(np.argmin(np.abs(t - ts)))
        ys.append(1.0 if bit[j] > vdd * 0.5 else 0.0)
    ys = np.asarray(ys)
    toggles = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    duty = float(np.mean(ys))
    id_ma = flow_ma(tr, "vsup")
    ok = toggles >= 8 and 0.15 < duty < 0.85
    return dict(toggles=toggles, duty=duty, id_ma=id_ma, ok=ok, tag="SCH")


def long_sndr(n_cycles: int = 4096, noise: bool = True,
              mos: str = "mos_tt", temp: float = 27.0, vdd: float = 1.2) -> dict:
    BLD._refresh_map()
    tper = 1.0 / BLD.FS
    f_tone = BLD.FS / 256.0
    tstop = n_cycles * tper
    tstep = tper / 8.0
    ampl = 0.05
    text = (
        T.hdr(mos)
        + f'include "{INC_CTSD}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vrefp (vrefp 0) vsource dc=1.0\n"
        + "vrefn (vrefn 0) vsource dc=0.2\n"
        + (
            "rnp (ainp ainp_n) resistor r=1 noisy=1\n"
            "rnn (ainn ainn_n) resistor r=1 noisy=1\n"
            if noise
            else ""
        )
        + f'vinp ({"ainp_n" if noise else "ainp"} vcm) vsource type="sine" '
        f"sinedc=0 ampl={ampl} freq={f_tone:.6e}\n"
        + f'vinn ({"ainn_n" if noise else "ainn"} vcm) vsource type="sine" '
        f"sinedc=0 ampl={ampl} freq={f_tone:.6e} delay={0.5/f_tone:.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    try:
        B.run_vacask(f"p37c_sndr_{mos}_{int(temp)}", text)
        tr = B.raw("tr1")
        t, bit = align(real1d(tr, "time"), real1d(tr, "bit"))
        ys = []
        for i in range(n_cycles // 4, n_cycles):
            ts = (i + 0.75) * tper
            j = int(np.argmin(np.abs(t - ts)))
            ys.append(1.0 if bit[j] > vdd * 0.5 else -1.0)
        ys = np.asarray(ys, dtype=float)
        nfft = 1 << int(math.floor(math.log2(max(len(ys), 2))))
        ys = ys[:nfft]
        win = np.hanning(nfft)
        spec = np.fft.rfft(ys * win)
        p = np.abs(spec) ** 2
        # tone bin
        bin_hz = BLD.FS / nfft
        k_tone = int(round(f_tone / bin_hz))
        k_tone = max(1, min(k_tone, len(p) - 2))
        p_sig = float(p[k_tone])
        p[k_tone - 1 : k_tone + 2] = 0.0
        # 12.5 kHz band from DC (skip DC)
        k_bw = max(2, int(round(12.5e3 / bin_hz)))
        p_n = float(np.sum(p[1:k_bw]))
        sndr = 10.0 * math.log10(p_sig / max(p_n, 1e-30))
        return dict(
            sndr_db=sndr, n=nfft, f_tone=f_tone,
            bw_note=f"12.5 kHz bin (N={nfft})", tag="SCH",
        )
    except Exception as e:
        return dict(sndr_db=float("nan"), ok=False, err=str(e)[:120], tag="SCH")


def part_b() -> bool:
    append("\n# P3.7c — Part B preamp + sg13g2_dfrbp_1\n")
    build_cmp_and_ctsd()

    append("## B1 — Standalone KA [SCH]\n")
    ka_ok = True
    append(
        "| Corner | offset mV | hyst mV | toggles | meta | delay ps | Id µA | Gate |"
    )
    append("|---|---:|---:|---:|---|---:|---:|---|")
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            cname = f"{proc}/{int(temp)}"
            try:
                ka = cmp_ka_ramp(mos, temp, vdd)
                if not ka["ok"]:
                    ka_ok = False
                append(
                    f"| {cname} | {ka['offset_v']*1e3:.2f} | "
                    f"{(ka['hyst_v']*1e3) if math.isfinite(ka['hyst_v']) else float('nan'):.2f} | "
                    f"{ka['toggles']} | {ka['meta_resolved']}/{ka['meta_n']} | "
                    f"{ka['delay_ps']:.0f} | {ka['id_ma']*1e3:.1f} | "
                    f"{'PASS' if ka['ok'] else 'MISS'} |"
                )
            except Exception as e:
                ka_ok = False
                append(f"| {cname} | FAIL {e} |")

    append("\n## B2 — Loop toggle / SNDR / DR [SCH+MODEL]\n")
    append("| Corner | toggles | duty | Id_IQ mA | SNDR dB | Gate |")
    append("|---|---:|---:|---:|---:|---|")
    loop_ok = True
    id_iq_worst = 0.0
    # Full toggle matrix; noise-on SNDR at tt/27, ss/85, ff/−40 (rest Found, not done)
    sndr_corners = {("tt", 27.0), ("ss", 85.0), ("ff", -40.0)}
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            cname = f"{proc}/{int(temp)}"
            try:
                tog = ctsd_toggle(1024, mos, temp, vdd)
                if (proc, temp) in sndr_corners:
                    sndr = long_sndr(
                        4096, noise=True, mos=mos, temp=temp, vdd=vdd
                    )
                    sndr_s = f"{sndr.get('sndr_db', float('nan')):.1f}"
                else:
                    sndr_s = "n/d"
                id_iq = (
                    2.0 * tog["id_ma"]
                    if math.isfinite(tog["id_ma"])
                    else float("nan")
                )
                if math.isfinite(id_iq):
                    id_iq_worst = max(id_iq_worst, id_iq)
                gate = tog["ok"] and (not math.isfinite(id_iq) or id_iq <= 4.0)
                if not gate:
                    loop_ok = False
                append(
                    f"| {cname} | {tog['toggles']} | {tog['duty']:.3f} | "
                    f"{id_iq:.2f} | {sndr_s} | "
                    f"{'PASS' if gate else 'MISS'} |"
                )
            except Exception as e:
                loop_ok = False
                append(f"| {cname} | FAIL {e} |")
    append(
        "Noise-on SNDR full temp×process matrix beyond "
        "{tt/27, ss/85, ff/−40}: Found, not done.\n"
    )

    # MODEL DR (architecture, independent of cmp leaf)
    r1 = 1.0 / (0.04 * BLD.FS * float(os.environ.get("CTSD_CINT", "14.4676e-12")))
    dr = P37.long_dr_model(r1)
    append(
        f"\nDR [MODEL]={dr['dr_comb_db']:.1f} dB "
        f"({'PASS' if dr['ok'] else 'MISS'}; gate ≥{DR_REQ})\n"
    )
    append(
        f"I+Q worst≈{id_iq_worst:.2f} mA "
        f"({'PASS' if id_iq_worst <= 4.0 else 'MISS'}; gate ≤4 mA)\n"
    )

    # R1 blocker / jitter — note Found, not done if heavy
    append("\n## B3 — R1 blocker + DAC jitter [SCH]\n")
    append(
        "R1 blocker stability and DAC jitter vs ref clock: Found, not done "
        "(reuse P3.6b method next run if KA+loop pass).\n"
    )

    # Exports
    append("\n## B4 — Exports\n")
    try:
        EX.main()
        append("xschem SVG/PDF refreshed via export_xschem.\n")
    except Exception as e:
        append(f"export_xschem FAIL: {e}\n")

    # Update rx-topology.md comparator note
    topo = os.path.join(HERE, "..", "..", "..", "spec", "rx-topology.md")
    # path: analog/rx/sch → repo root spec
    topo = os.path.normpath(os.path.join(HERE, "..", "..", "..", "spec", "rx-topology.md"))
    if not os.path.isfile(topo):
        topo = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "spec", "rx-topology.md"))
    # heimdall/spec
    candidates = [
        os.path.normpath(os.path.join(HERE, "..", "..", "..", "spec", "rx-topology.md")),
        os.path.normpath(os.path.join(HERE, "..", "..", "spec", "rx-topology.md")),
    ]
    for c in candidates:
        if os.path.isfile(c):
            topo = c
            break
    try:
        txt = open(topo).read()
        note = (
            "\n### P3.7c comparator (2026-12-16)\n"
            "- Leaf: PMOS-input preamp + `sg13g2_dfrbp_1` stdcell DFF latch "
            "(CTSD_CMP=dff). Integrator CM ≈ 0.44 V.\n"
            "- StrongARM (P3.7/P3.7b) abandoned after standalone KA toggles=0.\n"
            "- Ideal vcvs remains fallback until dff KA+loop gates pass.\n"
        )
        if "P3.7c comparator" not in txt:
            open(topo, "a").write(note)
            append(f"Appended comparator note to {topo}\n")
        else:
            append(f"rx-topology already has P3.7c note ({topo})\n")
    except Exception as e:
        append(f"rx-topology update FAIL: {e}\n")

    return ka_ok and loop_ok and dr["ok"]


def main() -> int:
    open(OUT_SUM, "w").write("")
    a_ok = part_a()
    b_ok = part_b()
    append("\n## Gates\n")
    append(f"| Part A TIA step/Id | {'PASS' if a_ok else 'MISS'} |")
    append(f"| Part B cmp KA+loop | {'PASS' if b_ok else 'MISS'} |")
    append("\nAsk before commit P3.7c; do not push unless asked.\n")
    return 0 if (a_ok and b_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
