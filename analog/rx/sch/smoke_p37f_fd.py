#!/usr/bin/env python3
"""P3.7f: FD Miller, PMOS input + PMOS CS stage2, cascoded loads, dual MOS CMFB."""
from __future__ import annotations

import math
import os

import numpy as np

import run_p32c_hr3 as B
import run_p35_chain_noise as P35

HERE = os.path.dirname(os.path.abspath(__file__))
INC = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")


def write(
    *,
    itail_ua=1000,
    ng1=20,
    ng2=10,
    l1="1.0u",
    l2="0.5u",
    cm="25p",
    rm=500,
    cf="66p",
    cascode=True,
):
    wp, wn, lc = "40u", "20u", "1.0u"
    rs = f"{0.75/(itail_ua*1e-6)/1e3:.4g}k"
    rms = f"{rm/1e3:.4g}k" if rm >= 1e3 else f"{rm:.4g}"
    # Stage1: PMOS pair, optional NMOS cascode loads steered by CMFB1
    if cascode:
        # Telescopic: Mp drains share Mn-cascode drains (d1/d2); CMFB steers bottom loads
        s1 = f"""
  mptail (ptail nbias_p vdd vdd) sg13_lv_pmos w={wp} l={lc} ng={ng1}
  mp_p (d1 inp ptail vdd) sg13_lv_pmos w={wp} l={l1} ng={ng1}
  mp_n (d2 inn ptail vdd) sg13_lv_pmos w={wp} l={l1} ng={ng1}
  mnc_p (d1 ncas s1p vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
  mnc_n (d2 ncas s1n vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
  mn_l1 (s1p vcmfb1 vss vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
  mn_l2 (s1n vcmfb1 vss vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
  rcas_h (vdd ncas) resistor r=30k
  rcas_l (ncas vss) resistor r=40k
"""
    else:
        s1 = f"""
  mptail (ptail nbias_p vdd vdd) sg13_lv_pmos w={wp} l={lc} ng={ng1}
  mp_p (d1 inp ptail vdd) sg13_lv_pmos w={wp} l={l1} ng={ng1}
  mp_n (d2 inn ptail vdd) sg13_lv_pmos w={wp} l={l1} ng={ng1}
  mn_l1 (d1 vcmfb1 vss vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
  mn_l2 (d2 vcmfb1 vss vss) sg13_lv_nmos w={wn} l={l1} ng={ng1}
"""
    open(INC, "w").write(f"""// FD Miller PMOS-in + PMOS-CS2 cas={cascode} I={itail_ua} ng={ng1}/{ng2}
subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)
  rref (vdd nref) resistor r={rs}
  mref_n (nref nref vss vss) sg13_lv_nmos w={wn} l={lc} ng={ng1}
  mcopy_n (nbias_p nref vss vss) sg13_lv_nmos w={wn} l={lc} ng={ng1}
  mref_p (nbias_p nbias_p vdd vdd) sg13_lv_pmos w={wp} l={lc} ng={ng1}
{s1}
  // stage2 PMOS CS crossed vs stage1 so inp->outp is inverting (direct Rf = NFB)
  mp2_p (outp d2 vdd vdd) sg13_lv_pmos w={wp} l={l2} ng={ng2}
  mp2_n (outn d1 vdd vdd) sg13_lv_pmos w={wp} l={l2} ng={ng2}
  mn2_p (outp vcmfb2 vss vss) sg13_lv_nmos w={wn} l={l2} ng={ng2}
  mn2_n (outn vcmfb2 vss vss) sg13_lv_nmos w={wn} l={l2} ng={ng2}
  rm_p (outp cmn_p) resistor r={rms}
  cm_p (cmn_p d2) capacitor c={cm}
  rm_n (outn cmn_n) resistor r={rms}
  cm_n (cmn_n d1) capacitor c={cm}
  rs1_p (d1 cms1) resistor r=40k
  rs1_n (d2 cms1) resistor r=40k
  rs2_p (outp cms2) resistor r=40k
  rs2_n (outn cms2) resistor r=40k
  rdiv_h (vdd vcmref) resistor r=34k
  rdiv_l (vcmref vss) resistor r=20k
  mref_c (nbias_c nbias_c vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias_c (vdd nbias_c) resistor r=40k
  mct1 (ct1 nbias_c vss vss) sg13_lv_nmos w=8u l=0.5u ng=2
  me1p (n1p cms1 ct1 vss) sg13_lv_nmos w=8u l=0.5u ng=2
  me1n (n1n vcmref ct1 vss) sg13_lv_nmos w=8u l=0.5u ng=2
  mp1d (n1p n1p vdd vdd) sg13_lv_pmos w=8u l=0.5u ng=2
  mp1m (n1n n1p vdd vdd) sg13_lv_pmos w=8u l=0.5u ng=2
  rcm1 (n1n vcmfb1) resistor r=1k
  cc1 (vcmfb1 vss) capacitor c=2p
  mct2 (ct2 nbias_c vss vss) sg13_lv_nmos w=8u l=0.5u ng=2
  me2p (n2p cms2 ct2 vss) sg13_lv_nmos w=8u l=0.5u ng=2
  me2n (n2n vcmref ct2 vss) sg13_lv_nmos w=8u l=0.5u ng=2
  mp2d (n2p n2p vdd vdd) sg13_lv_pmos w=8u l=0.5u ng=2
  mp2m (n2n n2p vdd vdd) sg13_lv_pmos w=8u l=0.5u ng=2
  rcm2 (n2n vcmfb2) resistor r=1k
  cc2 (vcmfb2 vss) capacitor c=2p
  r0p (outp inp) resistor r=4000 noisy=1
  r0n (outn inn) resistor r=4000 noisy=1
  c0p (outp inp) capacitor c={cf}
  c0n (outn inn) capacitor c={cf}
  rdg0 (gain0 vss) resistor r=1e9
  rdg1 (gain1 vss) resistor r=1e9
ends
subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)
  xtia (inp inn tp tn vdd vss gain0 gain1) rx_tia_core
  rs1p (tp n1p) resistor r=2000
  rs1n (tn n1n) resistor r=2000
  c1p (n1p vss) capacitor c=99.47p
  c1n (n1n vss) capacitor c=99.47p
  rs2p (n1p outp) resistor r=2000
  rs2n (n1n outn) resistor r=2000
  c2p (outp vss) capacitor c=99.47p
  c2n (outn vss) capacitor c=99.47p
ends
""")
    print(
        f"wrote cas={cascode} I={itail_ua} ng={ng1}/{ng2} Cm={cm} Rm={rm}",
        flush=True,
    )


def meas(tag, mos="mos_tt", temp=27.0, vdd=1.2, vin_cm=0.44, core_only=False):
    hdr = P35.hdr(mos, temp)
    dut = "rx_tia_core" if core_only else "rx_tia_aaf"
    text = hdr + f"""
vsup (vdd 0) vsource dc={vdd}
vcm (vcm 0) vsource dc={vin_cm}
vg0 (gain0 0) vsource dc=0
vg1 (gain1 0) vsource dc=0
rcmp (vcm inp) resistor r=50k
rcmn (vcm inn) resistor r=50k
iin (vcm inp) isource dc=0 mag=1u
iinb (inn vcm) isource dc=0 mag=1u
xt (inp inn outp outn vdd 0 gain0 gain1) {dut}
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup) v(inp) v(inn) v(outp) v(outn)
  analysis op1 op
  analysis ac1 ac values=[1e3,1e4,1e5,5e5,1e6]
endc
"""
    B.run_vacask(f"p37f_p2_{tag}", text)
    tr = B.raw("op1")
    id_ma = abs(float(np.mean(np.real(np.asarray(tr["vsup:flow(br)"]).ravel())))) * 1e3
    cmi = float(np.real(np.asarray(tr["inp"]).ravel()[0]))
    cmo = float(np.real(np.asarray(tr["outp"]).ravel()[0]))
    ac = B.raw("ac1")
    def zt_at(i):
        vp = complex(np.asarray(ac["outp"]).ravel()[i])
        vn = complex(np.asarray(ac["outn"]).ravel()[i])
        ip = complex(np.asarray(ac["inp"]).ravel()[i])
        inn = complex(np.asarray(ac["inn"]).ravel()[i])
        zt = (vp - vn) / 2e-6
        zin = (ip - inn) / 2e-6
        return zt, zin
    zt, zin = zt_at(0)
    a0 = abs(zt) / max(abs(zin), 1e-9)
    # phase at 100k / 500k for PM estimate
    zt1e5, _ = zt_at(2)
    zt5e5, _ = zt_at(3)
    ph1e5 = float(np.angle(zt1e5, deg=True))
    ph5e5 = float(np.angle(zt5e5, deg=True))
    os_pct, final = float("nan"), float("nan")
    # soft step: 1uA, 50n rise, measure after settle
    text = hdr + f"""
vsup (vdd 0) vsource dc={vdd}
vcm (vcm 0) vsource dc={vin_cm}
vg0 (gain0 0) vsource dc=0
vg1 (gain1 0) vsource dc=0
rcmp (vcm inp) resistor r=50k
rcmn (vcm inn) resistor r=50k
iin (vcm inp) isource type="pulse" val0=0 val1=1u delay=500n rise=50n fall=50n width=2u period=5u
iinb (inn vcm) isource type="pulse" val0=0 val1=1u delay=500n rise=50n fall=50n width=2u period=5u
xt (inp inn outp outn vdd 0 gain0 gain1) {dut}
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis st1 tran stop=4u step=200p maxstep=500p
endc
"""
    try:
        B.run_vacask(f"p37f_p2st_{tag}", text)
        tr = B.raw("st1")
        t = np.real(np.asarray(tr["time"]).ravel())
        vd = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
            np.asarray(tr["outn"]).ravel()
        )
        n = min(len(t), len(vd))
        t, vd = t[:n], vd[:n]
        msk = (t > 2.0e-6) & (t < 2.4e-6)
        final = float(np.mean(vd[msk])) if np.any(msk) else float("nan")
        peak = float(np.max(np.abs(vd[t > 500e-9]))) if np.any(t > 500e-9) else 0.0
        os_pct = 100.0 * max(0.0, peak - abs(final)) / max(abs(final), 1e-3)
        # also print early/late for latch detect
        early = float(np.mean(vd[(t > 0.1e-6) & (t < 0.4e-6)])) if np.any((t > 0.1e-6) & (t < 0.4e-6)) else float("nan")
    except Exception as e:
        print(f"  [{tag}] step FAIL {str(e)[-80:]}", flush=True)
        early = float("nan")
    expect = -2.0 * 1e-6 * 4000  # ~ -8 mV differential for 1u into each with Rf=4k
    latched = abs(final) > 0.2
    ok = (
        id_ma <= 3
        and (os_pct <= 10.5 if math.isfinite(os_pct) else False)
        and a0 >= 100
        and abs(zin) <= 40
        and 0.3 < cmo < 0.7
        and not latched
    )
    print(
        f"  [{tag}] Id={id_ma:.2f} CMi={cmi:.2f} CMo={cmo:.2f} "
        f"A0={a0:.1f} Zin={abs(zin):.1f} Zt={abs(zt):.0f} "
        f"ph1e5={ph1e5:.0f} ph5e5={ph5e5:.0f} "
        f"OS={os_pct:.1f}% fin={final*1e3:.1f}mV early={early*1e3:.1f}mV "
        f"exp={expect*1e3:.1f}mV {'PASS' if ok else 'MISS'}",
        flush=True,
    )


def main():
    cfgs = [
        dict(itail_ua=1000, ng1=20, ng2=10, cm="25p", rm=500, cascode=True),
        dict(itail_ua=1000, ng1=20, ng2=10, cm="40p", rm=300, cascode=True),
        dict(itail_ua=1200, ng1=24, ng2=12, cm="30p", rm=400, cascode=True),
        dict(itail_ua=1000, ng1=20, ng2=10, cm="25p", rm=500, cascode=False),
        dict(itail_ua=800, ng1=16, ng2=8, cm="50p", rm=200, cascode=True),
    ]
    for i, kw in enumerate(cfgs):
        print(f"=== c{i} core ===", flush=True)
        write(**kw)
        meas(f"c{i}_core", core_only=True)
        print(f"=== c{i} aaf ===", flush=True)
        meas(f"c{i}_aaf", core_only=False)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
