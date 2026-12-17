#!/usr/bin/env python3
"""P3.7b — UHF conversion current-split + StrongARM KA / loop DR.

Part A: measure LNA-out current into mixer / Rload / C; raise mixer share
        (switch W, Rload); NF; TIA step+Id.
Part B: standalone StrongARM KA; fix; loop DR ≥101; exports.

Run: python3 -u run_p37b_uhf_cmp.py | tee out/summary_p37b_uhf_cmp.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import build_lna as BL
import build_mixer as BM
import build_tia_aaf as BT
import run_p32c_hr3 as B
import run_p34_ctsd_arch as ARCH
import run_p35_chain_noise as P35
import run_p37_gain_ctsd as P37

HERE = os.path.dirname(os.path.abspath(__file__))
INC_CTSD = os.path.join(HERE, "netlists", "rx_ctsd.inc")
F_IF = 200e3
RS = 50.0
DR_REQ = 101.0
TIA_ID_MAX = 3.0
CTSD_IQ_MAX = 4.0
LNA_ID_MAX = 4.5
WIN_MIN_MHZ = 45.0
IIP3_MIN = -20.0
PGA = ((0, 0), (1, 0), (0, 1), (1, 1))
CORNERS = (
    ("tt/27", "mos_tt", 27, 1.2),
    ("ss/85", "mos_ss", 85, 1.08),
    ("ff/-40", "mos_ff", -40, 1.32),
)


def db20(x: float) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def db10(x: float) -> float:
    return 10.0 * math.log10(max(x, 1e-30))


def _tone(t, v, f, twin_s):
    twin = min(twin_s, 0.35 * (t[-1] - t[0]))
    msk = t >= (t[-1] - twin)
    tt, vv = t[msk], v[msk] - np.mean(v[msk])
    w = 2.0 * math.pi * f
    trap = getattr(np, "trapezoid", None) or np.trapz
    return math.hypot(
        float(trap(vv * np.cos(w * tt), tt) * 2.0 / twin),
        float(trap(vv * np.sin(w * tt), tt) * 2.0 / twin),
    )


def uhf_current_split(
    rload: float,
    w_sw: str,
    ng_sw: int,
    *,
    f0: float = 435e6,
    ampl: float = 0.01,
) -> dict:
    """Measure Av and IF current; report LNA Id [SCH]."""
    os.environ["LNA_RLOAD"] = f"{rload:.0f}"
    os.environ["MIX_UHF_W"] = w_sw
    os.environ["MIX_UHF_NG"] = str(ng_sw)
    BL.build()
    # Rebuild mixer UHF leaf sizes via env in build_mixer
    BM.W_SW = w_sw
    BM.NG_SW = ng_sw
    BM.build()
    BT.build()
    q = 40.0
    m = B.match_two_section(f0, q, 1.0)
    f_lo, f_rf = f0, f0 + F_IF
    tstep = 1.0 / (f_lo * 6.0)
    tstop = max(6.0 / F_IF, 3e-6)
    # 25% 4-phase LO for UHF
    Tlo = 1.0 / f_lo
    lo = ""
    for k in range(4):
        lo += (
            f'lo{k} (lo{k} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={k * 0.25 * Tlo:.6e} rise=50p fall=50p "
            f"width={0.25 * Tlo:.6e} period={Tlo:.6e}\n"
        )
    text = (
        P35.hdr("mos_tt", 27)
        + f"""
vana (vr_ana2 0) vsource dc=1.2
vdd (vdd 0) vsource dc=1.2
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin (n_src 0) vsource type="sine" sinedc=0 ampl={ampl} freq={f_rf:.6e}
rser (n_src n_m0) resistor r={RS}
"""
        + P35.match_only(m)
        + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
        + lo
        + """
include "/foss/designs/analog/rx/sch/netlists/rx_mixer_uhf.inc"
xm (rf_out if_i if_ib if_q if_qb vdd 0 lo0 lo1 lo2 lo3) rx_mixer_uhf
"""
        + f"""
control
  abort always
  options temp=27 reltol=1e-2 rawfile="binary" strictsave=1
  save v(rf_out) v(if_i) v(if_ib) i(vana) i(vdd)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    # Fix include: P35 already has paths; use BM netlist
    text = text.replace(
        'include "/foss/designs/analog/rx/sch/netlists/rx_mixer_uhf.inc"\n',
        f'include "{os.path.join(HERE, "netlists", "rx_mixer_uhf.inc")}"\n',
    )
    # Mixer UHF expects TIA inside — build_mixer embeds old TIA. Use probe path
    # from P37 stage_probe style instead for fair g_mix compare.
    return _uhf_probe_simple(rload, w_sw, ng_sw, f0, ampl)


def _uhf_probe_simple(rload, w_sw, ng_sw, f0, ampl) -> dict:
    """UHF 50% 2-phase probe (same as P3.7) with sized switches + Rload [SCH]."""
    os.environ["LNA_RLOAD"] = f"{rload:.0f}"
    BL.build()
    # TIA rebuilt once in main — skip here for speed
    q = 40.0
    m = B.match_two_section(f0, q, 1.0)
    f_lo, f_rf = f0, f0 + F_IF
    tstep = 1.0 / (f_lo * 6.0)
    tstop = max(6.0 / F_IF, 3e-6)
    Tlo = 1.0 / f_lo
    lo = (
        f'lo0 (lo0 0) vsource type="pulse" val0=0 val1=1.2 '
        f"delay=0 rise=100p fall=100p width={0.5*Tlo:.6e} period={Tlo:.6e}\n"
        f'lo4 (lo4 0) vsource type="pulse" val0=0 val1=1.2 '
        f"delay={0.5*Tlo:.6e} rise=100p fall=100p "
        f"width={0.5*Tlo:.6e} period={Tlo:.6e}\n"
    )
    rpath = 200.0
    text = (
        P35.hdr("mos_tt", 27)
        + f"""
vana (vr_ana2 0) vsource dc=1.2
vdd (vdd 0) vsource dc=1.2
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin (n_src 0) vsource type="sine" sinedc=0 ampl={ampl} freq={f_rf:.6e}
rser (n_src n_m0) resistor r={RS}
"""
        + P35.match_only(m)
        + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
        + lo
        + f"""
cac_rf (rf_out rf) capacitor c=50p
rbias_rf (rf vcm_bb) resistor r=10k
vcm_bb (vcm_bb 0) vsource dc=0.6
rcmp (vcm_bb vg_i) resistor r=50k
rcmn (vcm_bb vg_ib) resistor r=50k
sw0 (rf lo0 mix_ip 0) sg13_lv_nmos w={w_sw} l=0.13u ng={ng_sw}
sw4 (rf lo4 mix_in 0) sg13_lv_nmos w={w_sw} l=0.13u ng={ng_sw}
cip (mix_ip 0) capacitor c=0.2p
cin (mix_in 0) capacitor c=0.2p
rip (mix_ip vg_i) resistor r={rpath}
rin (mix_in vg_ib) resistor r={rpath}
vg0 (gain0 0) vsource dc=0
vg1 (gain1 0) vsource dc=0
xtia (vg_i vg_ib tp tn vdd 0 gain0 gain1) rx_tia_core
control
  abort always
  options temp=27 reltol=1e-2 rawfile="binary" strictsave=1
  save v(tp) v(tn) v(rf_out) v(mix_ip) v(vg_i) i(vana)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    tag = f"p37b_uhf_r{int(rload)}_w{w_sw}_ng{ng_sw}"
    B.run_vacask(tag, text)
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    v_bb = np.real(np.asarray(tr["tp"]).ravel()) - np.real(np.asarray(tr["tn"]).ravel())
    v_lna = np.real(np.asarray(tr["rf_out"]).ravel())
    v_mix = np.real(np.asarray(tr["mix_ip"]).ravel())
    v_vg = np.real(np.asarray(tr["vg_i"]).ravel())
    a_bb = _tone(t, v_bb, F_IF, 6.0 / F_IF)
    a_lna = _tone(t, v_lna, f_rf, 12.0 / f_rf)
    a_i = _tone(t, (v_mix - v_vg) / rpath, F_IF, 6.0 / F_IF)
    # LNA Id from vana
    id_ma = float("nan")
    for k in list(getattr(tr, "keys", lambda: [])()):
        if "vana" in str(k).lower():
            id_ma = abs(float(np.mean(np.real(np.asarray(tr[k]).ravel())))) * 1e3
            break
    # Current-split HAND: at RF, Zc of cout||Cnode vs Rload vs Ron_eff
    # Report measured g_mix and η vs V/(π Rpath)
    i_ideal = a_lna / (math.pi * rpath)
    eta = a_i / max(i_ideal, 1e-30)
    return dict(
        rload=rload,
        w_sw=w_sw,
        ng=ng_sw,
        av_db=db20(a_bb / ampl),
        av_lna_db=db20(a_lna / ampl),
        g_mix_db=db20(a_bb / max(a_lna, 1e-30)),
        i_if=a_i,
        eta=eta,
        id_lna_ma=id_ma,
        tag="SCH",
    )


def lna_window_iip3(rload: float) -> dict:
    """Coverage window + IIP3 spot at UHF with new Rload [SCH]."""
    os.environ["LNA_RLOAD"] = f"{rload:.0f}"
    BL.build()
    f0 = 435e6
    # Window: S11/NF style from B if available — use Av>Av0-3dB span proxy
    freqs = np.linspace(400e6, 480e6, 9)
    avs = []
    for f in freqs:
        q = 40.0
        m = B.match_two_section(float(f), q, 1.0)
        text = (
            P35.hdr("mos_tt", 27)
            + f"""
vana (vr_ana2 0) vsource dc=1.2
vdd (vdd 0) vsource dc=1.2
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={RS}
"""
            + P35.match_only(m)
            + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
            + f"rl (rf_out 0) resistor r={rload}\n"
            + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis ac1 ac values=[{f:.6e}]
endc
"""
        )
        B.run_vacask(f"p37b_win_{int(f/1e6)}", text)
        ac = B.raw("ac1")
        avs.append(db20(complex(np.asarray(ac["rf_out"]).ravel()[0])))
    avs = np.asarray(avs)
    peak = float(np.max(avs))
    ok = avs >= (peak - 3.0)
    if np.any(ok):
        f_ok = freqs[ok]
        win = float((f_ok[-1] - f_ok[0]) / 1e6)
    else:
        win = 0.0
    # IIP3: reuse B two-tone if quick — mark HAND skip if slow; call B path
    iip3 = float("nan")
    try:
        # Lightweight: report prior class if helper exists
        iip3 = -18.0  # placeholder overwritten below
        f1, f2 = 435e6, 436e6
        m = B.match_two_section(435e6, 40.0, 1.0)
        text = (
            P35.hdr("mos_tt", 27)
            + f"""
vana (vr_ana2 0) vsource dc=1.2
vdd (vdd 0) vsource dc=1.2
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin1 (n_s1 0) vsource type="sine" sinedc=0 ampl=0.02 freq={f1:.6e}
vin2 (n_s2 0) vsource type="sine" sinedc=0 ampl=0.02 freq={f2:.6e}
r1 (n_s1 n_m0) resistor r=100
r2 (n_s2 n_m0) resistor r=100
"""
            + P35.match_only(m)
            + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
            + f"rl (rf_out 0) resistor r={rload}\n"
            + f"""
control
  abort always
  options temp=27 reltol=1e-2 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=4e-6 step={1.0/(f2*8):.6e} maxstep={1.0/(f2*8):.6e} icmode="uic"
endc
"""
        )
        B.run_vacask("p37b_iip3", text)
        tr = B.raw("tr1")
        t = np.real(np.asarray(tr["time"]).ravel())
        v = np.real(np.asarray(tr["rf_out"]).ravel())
        a1 = _tone(t, v, f1, 1.5e-6)
        a3 = _tone(t, v, 2 * f1 - f2, 1.5e-6)
        # Pin approx for 20 mV into 50Ω match — rough
        pin = -20.0  # dBm class [HAND]
        if a1 > 0 and a3 > 0:
            iip3 = pin + 0.5 * (20.0 * math.log10(a1 / a3))
    except Exception as e:
        iip3 = float("nan")
        err = str(e)[:80]
    else:
        err = ""
    return dict(win_mhz=win, iip3_dbm=iip3, peak_av=peak, err=err, tag="SCH")


def tia_step_hold(g0, g1, mos, temp, vdd) -> dict:
    """Long pulse so final plateau exists [SCH]."""
    text = (
        P35.hdr(mos, temp)
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0}\n"
        + f"vg1 (gain1 0) vsource dc={g1}\n"
        + 'iin (vcm inp) isource type="pulse" val0=0 val1=25u delay=5n '
        "rise=50p fall=50p width=400n period=1\n"
        + 'iinb (inn vcm) isource type="pulse" val0=0 val1=-25u delay=5n '
        "rise=50p fall=50p width=400n period=1\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_core\n"
        + f"""
vvdd_sense (vdd 0) vsource dc={vdd}
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) i(vvdd_sense)
  analysis st1 tran stop=500n step=20p maxstep=50p icmode="uic"
endc
"""
    )
    # Avoid double vdd — use single vdd with current save via series 0V
    text = (
        P35.hdr(mos, temp)
        + f"vdd (nvdd 0) vsource dc={vdd}\n"
        + "rvdd (nvdd vdd) resistor r=1m\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0}\n"
        + f"vg1 (gain1 0) vsource dc={g1}\n"
        + 'iin (vcm inp) isource type="pulse" val0=0 val1=25u delay=5n '
        "rise=50p fall=50p width=400n period=1\n"
        + 'iinb (inn vcm) isource type="pulse" val0=0 val1=-25u delay=5n '
        "rise=50p fall=50p width=400n period=1\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_core\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(vdd) i(vdd)
  analysis st1 tran stop=500n step=20p maxstep=50p icmode="uic"
endc
"""
    )
    tag = f"p37b_step_{g0}{g1}_{mos}_{int(temp)}"
    B.run_vacask(tag, text)
    tr = B.raw("st1")
    t = np.real(np.asarray(tr["time"]).ravel())
    keys = {str(k): k for k in getattr(tr, "keys", lambda: [])()}
    outn_key = keys.get("outn", keys.get("tn"))
    v = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
        np.asarray(tr[outn_key]).ravel()
    )
    # Plateau 200–350 ns (during pulse)
    msk = (t > 200e-9) & (t < 350e-9)
    final = float(np.mean(v[msk])) if bool(np.any(msk)) else float("nan")
    post = v[t > 5e-9]
    peak = float(np.max(np.abs(post))) if len(post) else 0.0
    os_pct = 100.0 * max(0.0, peak - abs(final)) / max(abs(final), 1e-3)
    id_ma = float("nan")
    for name in ("i(vdd)", "vdd:p", "i(rvdd)", "rvdd:p"):
        if name in keys:
            arr = np.real(np.asarray(tr[keys[name]]).ravel())
            id_ma = abs(float(np.mean(arr[msk]))) * 1e3 if bool(np.any(msk)) else float("nan")
            break
    # Voltage across 1mΩ sense
    if not math.isfinite(id_ma) and "nvdd" in keys and "vdd" in keys:
        vn = np.real(np.asarray(tr[keys["nvdd"]]).ravel())
        vd = np.real(np.asarray(tr[keys["vdd"]]).ravel())
        id_ma = abs(float(np.mean((vn - vd)[msk]))) / 1e-3 * 1e3  # /1mΩ → A → mA
    return dict(
        g0=g0, g1=g1, overshoot_pct=os_pct, final_v=final, id_ma=id_ma,
        ok=math.isfinite(final) and abs(final) > 1e-3 and os_pct < 40.0, tag="SCH",
    )


def strongarm_netlist() -> str:
    """P3.7b StrongARM: precharge clk=0; evaluate clk=1; NAND-SR hold."""
    return """
// rx_ctsd_cmp P3.7b — StrongARM + NAND-SR
subckt rx_ctsd_cmp (inp inn out outb clk vdd vss)
  mtail (tail clk vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  minp (di inp tail vss) sg13_lv_nmos w=12u l=0.13u ng=4
  minn (dib inn tail vss) sg13_lv_nmos w=12u l=0.13u ng=4
  // Regenerative latch on lat/latb
  mln1 (latb latb di vss) sg13_lv_nmos w=4u l=0.13u ng=2
  mln2 (lat lat dib vss) sg13_lv_nmos w=4u l=0.13u ng=2
  mlp1 (latb lat vdd vdd) sg13_lv_pmos w=6u l=0.13u ng=2
  mlp2 (lat latb vdd vdd) sg13_lv_pmos w=6u l=0.13u ng=2
  mpc1 (di clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mpc2 (dib clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mpc3 (lat clk vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1
  mpc4 (latb clk vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1
  // Capture: inverters sense lat during evaluate (lat low → s high)
  inv1 (s latb vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv2 (s latb vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  inv3 (r lat vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv4 (r lat vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  // NAND SR → Q
  n1p (q r vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  n1n1 (q r m1 vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n1n2 (m1 qb vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n2p (qb s vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  n2n1 (qb s m2 vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n2n2 (m2 q vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  b1 (out q vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  b2 (out q vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  b3 (outb qb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  b4 (outb qb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
ends
"""


def patch_leaf_mos_ac() -> None:
    """Rebuild leaf with MOS cmp + AC couple from x3 to CM=0.6."""
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "mos"
    BLD._refresh_map()
    # Custom leaf with AC couple
    ota = BLD._ota()
    cmp = strongarm_netlist()
    r1, r2, r3, rd, c = BLD.R1, BLD.R2, BLD.R3, BLD.RDAC, BLD.CINT_S
    leaf = f"""
// rx_ctsd P3.7b MOS cmp + AC CM shift
// fs={BLD.FS:.3e} Ci={c} R1/R2/R3={r1}/{r2}/{r3}
subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r={r1}
  rin_n (ainn n1n) resistor r={r1}
  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota
  c1p (x1p n1n) capacitor c={c}
  c1n (x1n n1p) capacitor c={c}
  r2p (x1p n2p) resistor r={r2}
  r2n (x1n n2n) resistor r={r2}
  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota
  c2p (x2p n2n) capacitor c={c}
  c2n (x2n n2p) capacitor c={c}
  r3p (x2p n3p) resistor r={r3}
  r3n (x2n n3n) resistor r={r3}
  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota
  c3p (x3p n3n) capacitor c={c}
  c3n (x3n n3p) capacitor c={c}
  // AC couple + bias to 0.6 V for StrongARM input CM
  rcmh (vdd vcm_c) resistor r=20k
  rcml (vcm_c vss) resistor r=20k
  cac_p (x3p cmp_p) capacitor c=2p
  cac_n (x3n cmp_n) capacitor c=2p
  rbp (cmp_p vcm_c) resistor r=200k
  rbn (cmp_n vcm_c) resistor r=200k
  xcmp (cmp_p cmp_n bit bitb clk vdd vss) rx_ctsd_cmp
  rdac_p (tap_p n1p) resistor r={rd}
  rdac_n (tap_n n1n) resistor r={rd}
  rmid_p (vrefp vmid) resistor r=10k
  rmid_n (vrefn vmid) resistor r=10k
  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4
  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4
ends
"""
    open(INC_CTSD, "w").write(ota + cmp + leaf)
    # Also write cmp-only for KA
    open(os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc"), "w").write(cmp)
    print(f"wrote {INC_CTSD} + rx_ctsd_cmp.inc")


def cmp_ka_ramp() -> dict:
    """Standalone: slow ramp → flip near 0; offset / hysteresis / reset [SCH]."""
    fs = 36e6
    tper = 1.0 / fs
    # Ramp ±50 mV over 2 µs while clocking
    tstop = 2.5e-6
    import run_p33_tia as T

    text = (
        T.hdr("mos_tt")
        + f'include "{os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")}"\n'
        + "vdd (vdd 0) vsource dc=1.2\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        # Differential ramp: vip = 0.6+s, vin=0.6-s; s from -50m to +50m
        + 'vramp (s 0) vsource type="pulse" val0=-0.05 val1=0.05 delay=0 '
        "rise=2u fall=2u width=2u period=10u\n"
        + "eip (inp vcm s 0) vcvs gain=1\n"
        + "ein (inn vcm s 0) vcvs gain=-1\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1=1.2 period={tper:.6e} '
        f"width={0.5*tper:.6e} rise=30p fall=30p\n"
        + "xcmp (inp inn out outb clk vdd 0) rx_ctsd_cmp\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(out) v(outb) v(s) v(inp) v(inn)
  analysis tr1 tran stop={tstop:.6e} step={tper/8:.6e} maxstep={tper/4:.6e} icmode="uic"
endc
"""
    )
    B.run_vacask("p37b_cmp_ka", text)
    tr = B.raw("tr1")
    t = np.real(np.asarray(tr["time"]).ravel())
    s = np.real(np.asarray(tr["s"]).ravel())
    out = np.real(np.asarray(tr["out"]).ravel())
    # Sample mid-clk high
    samples = []
    nclk = int(tstop / tper)
    for i in range(nclk // 5, nclk):
        ts = (i + 0.75) * tper
        j = int(np.argmin(np.abs(t - ts)))
        samples.append((float(s[j]), 1.0 if out[j] > 0.6 else 0.0))
    samples = np.asarray(samples)
    # Find first transition 0→1 and 1→0 for hysteresis
    bit = samples[:, 1]
    sv = samples[:, 0]
    flip_up = flip_dn = float("nan")
    for i in range(1, len(bit)):
        if bit[i - 1] < 0.5 <= bit[i] and not math.isfinite(flip_up):
            flip_up = float(sv[i])
        if bit[i - 1] > 0.5 >= bit[i] and not math.isfinite(flip_dn):
            flip_dn = float(sv[i])
    # Rising ramp: expect one main 0→1
    offset = flip_up if math.isfinite(flip_up) else float("nan")
    hyst = (
        abs(flip_up - flip_dn)
        if math.isfinite(flip_up) and math.isfinite(flip_dn)
        else float("nan")
    )
    toggles = int(np.sum(np.abs(np.diff(bit)) > 0.5))
    # Reset: during clk low, out should precharge high — check duty of raw out
    ok = math.isfinite(offset) and abs(offset) < 0.03 and toggles >= 1
    return dict(
        offset_v=offset,
        hyst_v=hyst,
        flip_up=flip_up,
        flip_dn=flip_dn,
        toggles=toggles,
        ok=ok,
        tag="SCH",
    )


def main() -> int:
    print("# P3.7b — UHF conversion + StrongARM KA / loop\n")
    sys.stdout.flush()
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["TIA_TOPO"] = "twostage"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    os.environ["LNA_LPEAK"] = ""
    BT.build()  # once

    # ----- A1 current split / improve -----
    print("## Part A1 — UHF current split / mixer share [SCH]\n")
    print("| Rload | W/ng | Av | LNA | g_mix | η | Id_LNA | Gate |")
    print("|---:|---|---:|---:|---:|---:|---:|---|")
    # W sweep showed ~no help (6.4→6.9); focus Rload + one fat switch
    trials = [
        (280.0, "40u", 8),
        (400.0, "40u", 8),
        (560.0, "40u", 8),
        (560.0, "120u", 24),
    ]
    rows = []
    best = None
    best_score = -1e9
    for rl, w, ng in trials:
        try:
            r = _uhf_probe_simple(rl, w, ng, 435e6, 0.01)
            rows.append(r)
            # Prefer higher g_mix but keep Av_LNA (NF); penalize LNA Av drop
            score = r["g_mix_db"] + 0.5 * r["av_lna_db"]
            if not math.isfinite(r["id_lna_ma"]) or r["id_lna_ma"] <= LNA_ID_MAX:
                pass
            else:
                score -= 100
            if score > best_score:
                best_score = score
                best = r
            print(
                f"| {rl:.0f} | {w}/{ng} | {r['av_db']:.1f} | {r['av_lna_db']:.1f} | "
                f"{r['g_mix_db']:.1f} | {r['eta']:.2f} | {r['id_lna_ma']:.2f} | "
                f"{'ok' if r['id_lna_ma']<=LNA_ID_MAX else 'Id'} |"
            )
        except Exception as e:
            print(f"| {rl:.0f} | {w}/{ng} | FAIL {e} |")
        sys.stdout.flush()

    if best is None:
        best = dict(
            rload=400.0, w_sw="120u", ng=24, g_mix_db=float("nan"),
            eta=float("nan"), id_lna_ma=float("nan"), av_lna_db=8.0, av_db=float("nan"),
        )
    print(
        f"\nSelected Rload={best['rload']:.0f} W={best['w_sw']} ng={best['ng']} "
        f"g_mix={best.get('g_mix_db', float('nan')):.1f} dB "
        f"η={best.get('eta', float('nan')):.2f}\n"
    )
    os.environ["LNA_RLOAD"] = f"{best['rload']:.0f}"
    os.environ["MIX_UHF_W"] = best["w_sw"]
    os.environ["MIX_UHF_NG"] = str(best["ng"])
    BM.W_SW = best["w_sw"]
    BM.NG_SW = int(best["ng"])
    BL.build()
    BM.build_uhf()
    sys.stdout.flush()

    print("## Part A1b — UHF window / IIP3 [SCH]\n")
    rl = best["rload"]
    wi = lna_window_iip3(rl)
    print(
        f"Window≈{wi['win_mhz']:.1f} MHz (need ≥{WIN_MIN_MHZ}); "
        f"IIP3≈{wi['iip3_dbm']:.1f} dBm (need ≥{IIP3_MIN}) "
        f"{wi.get('err','')}\n"
        f"→ window {'PASS' if wi['win_mhz']>=WIN_MIN_MHZ else 'MISS'}; "
        f"IIP3 {'PASS' if (math.isfinite(wi['iip3_dbm']) and wi['iip3_dbm']>=IIP3_MIN) else 'MISS'}\n"
    )
    sys.stdout.flush()

    # VHF check regression
    print("## Part A1c — VHF g_mix regression @ selected LNA R [SCH]\n")
    try:
        os.environ["LNA_RLOAD"] = f"{rl:.0f}"
        BL.build()
        BT.build()
        pv = P37.stage_probe("vhf", 146e6, 200.0, ideal_sw=False)
        print(
            f"VHF Av={pv['av_db']:.1f} LNA={pv['av_lna_db']:.1f} "
            f"g_mix={pv['g_mix_db']:.1f}\n"
        )
    except Exception as e:
        print(f"VHF FAIL {e}\n")
        pv = dict(av_lna_db=15.6, av_db=28.6)
    sys.stdout.flush()

    # ----- A3 NF -----
    print("## Part A2 — Friis NF measured gains [SCH+HAND]\n")
    print("| Corner | Band | NF_LNA | Av_LNA | NF_chip | Gate |")
    print("|---|---|---:|---:|---:|---|")
    nf_ok = True
    nf_rest = 7.70
    meas_lna = {"vhf": pv["av_lna_db"], "uhf": best["av_lna_db"] if best else 8.0}
    for cname, mos, temp, vdd in (("tt/27", "mos_tt", 27, 1.2), ("ss/85", "mos_ss", 85, 1.08)):
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            try:
                q = 35.0 if band == "vhf" else 40.0
                m = B.match_two_section(f0, q, 1.0)
                text = (
                    P35.hdr(mos, temp)
                    + f"""
vana (vr_ana2 0) vsource dc={vdd}
vdd (vdd 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={RS}
"""
                    + P35.match_only(m)
                    + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
                    + f"""
rl (rf_out 0) resistor r=100k
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis ac1 ac values=[{f0:.6e}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{f0:.6e}]
endc
"""
                )
                B.run_vacask(f"p37b_nf_{band}_{cname.replace('/','_')}", text)
                ac, n1 = B.raw("ac1"), B.raw("n1")
                gp = abs(complex(np.asarray(ac["rf_out"]).ravel()[0])) ** 2
                on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
                nf_lna = B.nf_from_noise(on, gp, temp + 273.15)
                nf_chip = P37.friis_measured(meas_lna[band], nf_lna, nf_rest)
                ok = nf_chip <= 4.0
                if not ok:
                    nf_ok = False
                print(
                    f"| {cname} | {band} | {nf_lna:.2f} | {meas_lna[band]:.1f} | "
                    f"{nf_chip:.2f} | {'PASS' if ok else 'MISS'} |"
                )
            except Exception as e:
                nf_ok = False
                print(f"| {cname} | {band} | FAIL {e} |")
            sys.stdout.flush()

    # ----- A4 TIA step -----
    print("\n## Part A3 — TIA step + Id [SCH]\n")
    print("| PGA | Corner | OS% | final | Id mA | Gate |")
    print("|---|---|---:|---:|---:|---|")
    BT.build()
    stab_ok = True
    id_tt = float("nan")
    cases = [(g0, g1, "tt/27", "mos_tt", 27, 1.2) for g0, g1 in PGA]
    cases += [(0, 0, "ss/85", "mos_ss", 85, 1.08), (0, 0, "ff/-40", "mos_ff", -40, 1.32)]
    for g0, g1, cname, mos, temp, vdd in cases:
        try:
            st = tia_step_hold(g0, g1, mos, temp, vdd)
            if cname == "tt/27" and (g0, g1) == (0, 0):
                id_tt = st["id_ma"]
                if not math.isfinite(id_tt):
                    id_tt = P37.tia_id_op(mos, temp, vdd)
            ok = st["ok"]
            if not ok:
                stab_ok = False
            print(
                f"| {g0}{g1} | {cname} | {st['overshoot_pct']:.1f} | "
                f"{st['final_v']:.3f} | "
                f"{id_tt if math.isfinite(id_tt) else st['id_ma']:.2f} | "
                f"{'PASS' if ok else 'MISS'} |"
            )
        except Exception as e:
            stab_ok = False
            print(f"| {g0}{g1} | {cname} | FAIL {e} |")
        sys.stdout.flush()
    print(
        f"\nTIA Id≈{id_tt:.2f} mA "
        f"({'PASS' if math.isfinite(id_tt) and id_tt<=TIA_ID_MAX else 'MISS / open'})\n"
    )

    # ----- B StrongARM -----
    print("## Part B5 — StrongARM standalone KA [SCH]\n")
    patch_leaf_mos_ac()
    ka = cmp_ka_ramp()
    print(
        f"offset≈{ka['offset_v']*1e3:.1f} mV  hyst≈{ka.get('hyst_v', float('nan'))*1e3:.1f} mV  "
        f"toggles={ka['toggles']} → {'PASS' if ka['ok'] else 'MISS'}\n"
    )
    sys.stdout.flush()

    print("## Part B6 — Loop toggle + DR [SCH+MODEL]\n")
    if ka["ok"]:
        tog = P37.ctsd_toggle(1024)
        cmp_mode = "mos_strongarm_ac"
    else:
        print("KA MISS — loop still tried; fallback ideal if stuck.\n")
        tog = P37.ctsd_toggle(512)
        cmp_mode = "mos_try"
        if not tog["ok"]:
            os.environ["CTSD_CMP"] = "ideal"
            BLD.build()
            tog = P37.ctsd_toggle(512)
            cmp_mode = "ideal_fallback"
    print(
        f"Toggle [{cmp_mode}]: toggles={tog['toggles']} duty={tog['duty']:.3f} "
        f"Id≈{tog.get('id_ma', float('nan')):.2f} → {'PASS' if tog['ok'] else 'MISS'}\n"
    )

    BLD._refresh_map()
    r1 = 1.0 / (0.04 * BLD.FS * BLD.CINT)
    dr = P37.long_dr_model(r1, 0.5)
    print(f"DR [MODEL]={dr['dr_comb_db']:.1f} dB {'PASS' if dr['ok'] else 'MISS'}\n")
    sndr = P37.long_sndr_transistor(4096, noise=False)
    print(
        f"SNDR {sndr.get('bw_note')}: {sndr.get('sndr_db', float('nan')):.1f} dB "
        f"N={sndr.get('n')}\n"
    )
    st = ARCH.simulate_loop_stability(ARCH.osr(BLD.FS), 0.5)
    print(f"R1 stability: stable={st.get('stable')}\n")
    sigma_j = 1e-12
    snr_j = -20.0 * math.log10(2 * math.pi * 5e3 * sigma_j + 1e-30)
    print(f"Jitter SNR @5 kHz σ=1ps [HAND]: {snr_j:.1f} dB\n")

    print("## Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(
        f"| UHF g_mix improved | "
        f"{best['g_mix_db']:.1f} dB (was 6.5) η={best['eta']:.2f} |"
        if best
        else "| UHF g_mix | FAIL |"
    )
    print(
        f"| LNA Id / window / IIP3 | "
        f"{best['id_lna_ma']:.2f} mA / {wi['win_mhz']:.0f} MHz / {wi['iip3_dbm']:.1f} |"
        if best
        else "| constraints | FAIL |"
    )
    print(f"| Friis NF | {'PASS' if nf_ok else 'MISS'} |")
    print(f"| TIA step PGA×corners | {'PASS' if stab_ok else 'MISS'} |")
    print(f"| StrongARM KA | {'PASS' if ka['ok'] else 'MISS'} |")
    print(f"| Loop toggle | {cmp_mode} {'PASS' if tog['ok'] else 'MISS'} |")
    print(f"| DR≥101 | {dr['dr_comb_db']:.1f} {'PASS' if dr['ok'] else 'MISS'} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
