#!/usr/bin/env python3
"""P3.5 — CT 1-bit Σ-Δ leaf (CIFB-3, RZ DAC, fs=f_ref).

Coefficient map from summary_p34_ctsd_arch.txt [MODEL]:
  a1=0.04, a2=0.15, a3=0.4 → CT: 1/(Ri Ci) = ai·fs
  Default fs=36 MHz, Ci=2 pF → R1=1/(a1 fs C)= 1/(0.04·36e6·2e-12)=347.2 kΩ
  R2=92.6 kΩ, R3=34.7 kΩ. DAC Rf = R1 (CIFB a1 path).

OTA: FD cascode, sized for GBW ≫ fs (target ≥ 200 MHz) and Id I+Q ≤ 4 mA.
Comparator: CTSD_CMP=ideal (vcvs), mos (StrongARM+SR), or dff (PMOS preamp +
sg13g2_dfrbp_1). RZ DAC mid return.

Run: python3 -u build_ctsd.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

FS = float(os.environ.get("CTSD_FS", "36e6"))
CINT = float(os.environ.get("CTSD_CINT", "2e-12"))
# Default ideal vcvs (P3.7 StrongARM stuck); set CTSD_CMP=mos to try latch
CMP = os.environ.get("CTSD_CMP", "ideal").strip().lower()
# P3.8b: pulse nrz|rz; ELD path weight k_eld (1/(R_eld Ci)=k_eld·fs)
PULSE = os.environ.get("CTSD_PULSE", "nrz").strip().lower()
A1 = float(os.environ.get("CTSD_A1", "0.04"))
A2 = float(os.environ.get("CTSD_A2", "0.15"))
A3 = float(os.environ.get("CTSD_A3", "0.4"))
C2 = float(os.environ.get("CTSD_C2", "0.15"))
C3 = float(os.environ.get("CTSD_C3", "0.4"))
K_ELD = float(os.environ.get("CTSD_K_ELD", "0.14"))


def _refresh_map() -> None:
    """Re-read FS/CINT/CMP/pulse/coeffs from env (P3.8b remap)."""
    global FS, CINT, CMP, PULSE, A1, A2, A3, C2, C3, K_ELD
    global R1, R2, R3, RDAC, R_ELD, CINT_S
    FS = float(os.environ.get("CTSD_FS", "36e6"))
    CINT = float(os.environ.get("CTSD_CINT", "2e-12"))
    CMP = os.environ.get("CTSD_CMP", "ideal").strip().lower()
    PULSE = os.environ.get("CTSD_PULSE", "nrz").strip().lower()
    A1 = float(os.environ.get("CTSD_A1", "0.04"))
    A2 = float(os.environ.get("CTSD_A2", "0.15"))
    A3 = float(os.environ.get("CTSD_A3", "0.4"))
    C2 = float(os.environ.get("CTSD_C2", "0.15"))
    C3 = float(os.environ.get("CTSD_C3", "0.4"))
    K_ELD = float(os.environ.get("CTSD_K_ELD", "0.14"))
    R1 = _r_of(A1)
    R2 = _r_of(A2)
    R3 = _r_of(A3)
    RDAC = R1
    R_ELD = _r_of(K_ELD) if K_ELD > 1e-9 else None
    CINT_S = f"{CINT*1e12:.4g}p"


def _cmp_strongarm() -> str:
    """StrongARM + SR latch (P3.7; KA failed — kept for reference)."""
    return "\n".join([
        "// rx_ctsd_cmp — StrongARM + SR latch (P3.7)",
        "subckt rx_ctsd_cmp (inp inn out outb clk vdd vss)",
        "  mtail (tail clk vss vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  minp (xp inp tail vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  minn (xn inn tail vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  mlp (op op xp vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mln (op op on vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  mlp2 (on on xn vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mln2 (on on op vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  mpc1 (xp clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mpc2 (xn clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mpc3 (op clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  mpc4 (on clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  na1p (s on vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  na1n1 (s on mid_s vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  na1n2 (mid_s r vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  na2p (r op vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  na2n1 (r op mid_r vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  na2n2 (mid_r s vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  bo1 (out s vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  bo2 (out s vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  bi1 (outb r vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  bi2 (outb r vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "ends",
        "",
    ]) + "\n"


def _cmp_dff() -> str:
    """PMOS-input preamp + sg13g2_dfrbp_1 (P3.7c). Caller must prepend DFF subckt."""
    return "\n".join([
        "// rx_ctsd_cmp — PMOS preamp + sg13g2_dfrbp_1 (P3.7c)",
        "subckt rx_ctsd_cmp (inp inn out outb clk vdd vss)",
        "  mbi (pbias pbias vdd vdd) sg13_lv_pmos w=2u l=1.0u ng=1",
        "  rbi (pbias vss) resistor r=40k",
        "  mtail (tail pbias vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=2",
        # Swap gates so inp>inn → dm high → D high → Q high
        "  mip (dp inp tail vdd) sg13_lv_pmos w=4u l=0.13u ng=2",
        "  mim (dm inn tail vdd) sg13_lv_pmos w=4u l=0.13u ng=2",
        "  mln (dp dp vss vss) sg13_lv_nmos w=2u l=0.5u ng=1",
        "  mlm (dm dp vss vss) sg13_lv_nmos w=2u l=0.5u ng=1",
        "  inv1p (mid dm vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv1n (mid dm vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  inv2p (d mid vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1",
        "  inv2n (d mid vss vss) sg13_lv_nmos w=1u l=0.13u ng=1",
        "  xdff (dq dqb clk d vdd vdd vss) sg13g2_dfrbp_1",
        # dfrbp_1 Q is 0.74u/1.12u. The DAC gates need a buffer.
        "  xbuf (out dq vdd vss) sg13g2_buf_16",
        "  xbufb (outb dqb vdd vss) sg13g2_buf_16",
        "ends",
        "",
    ]) + "\n"


def _cmp() -> str:
    if CMP == "dff":
        return _cmp_dff()
    return _cmp_strongarm()


def _r_of(a: float) -> str:
    r = 1.0 / (a * FS * CINT)
    if r >= 1e3:
        return f"{r/1e3:.4g}k"
    return f"{r:.4g}"


R1 = _r_of(A1)
R2 = _r_of(A2)
R3 = _r_of(A3)
RDAC = R1  # CIFB input DAC weight ≈ a1
R_ELD = _r_of(K_ELD) if K_ELD > 1e-9 else None
CINT_S = f"{CINT*1e12:.4g}p"

L_OTA = "1.0u"
W_TAIL = "20u"
NG_TAIL = 2
W_IN = "40u"
NG_IN = 4
W_LOAD = "40u"
NG_LOAD = 4
W_CM = "8u"
NG_CM = 2
# Optional bias R: lower → more tail current (P3.7f INT1 noise lever)
RBIAS_OTA = "20k"


def _refresh_ota_size() -> None:
    """P3.7f: CTSD_NG_* / CTSD_RBIAS scale first-integrator OTA current/noise."""
    global NG_TAIL, NG_IN, NG_LOAD, NG_CM, W_TAIL, W_IN, W_LOAD, W_CM
    global RBIAS_OTA, L_OTA
    L_OTA = os.environ.get("CTSD_LOTA", "1.0u")
    W_TAIL = os.environ.get("CTSD_WTAIL", "20u")
    W_IN = os.environ.get("CTSD_WIN", "40u")
    W_LOAD = os.environ.get("CTSD_WLOAD", "40u")
    W_CM = os.environ.get("CTSD_WCM", "8u")
    NG_TAIL = int(os.environ.get("CTSD_NG_TAIL", "2"))
    NG_IN = int(os.environ.get("CTSD_NG_IN", "4"))
    NG_LOAD = int(os.environ.get("CTSD_NG_LOAD", "4"))
    NG_CM = int(os.environ.get("CTSD_NG_CM", "2"))
    RBIAS_OTA = os.environ.get("CTSD_RBIAS", "20k")


def _ota() -> str:
    _refresh_ota_size()
    return "\n".join([
        f"// rx_ctsd_ota — FD cascode (ng_t/in/ld={NG_TAIL}/{NG_IN}/{NG_LOAD} Rbias={RBIAS_OTA})",
        "subckt rx_ctsd_ota (inp inn outp outn vdd vss)",
        "  rcmh (vdd vcm) resistor r=20k",
        "  rcml (vcm vss) resistor r=20k",
        "  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  rbias (vdd nbias) resistor r={RBIAS_OTA}",
        f"  mtail (tail nbias vss vss) sg13_lv_nmos w={W_TAIL} l={L_OTA} ng={NG_TAIL}",
        # Gate swap: MOS OTA open-loop is inverting; crossed Cfb (out→inn) needs
        # non-inverting OTA to match ideal VCVS + verified CIFB loop sign [P3.8e].
        f"  minp (xip inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  minn (xin inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        "  rnd1 (vdd vncas) resistor r=10k",
        "  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  mcn_p (outp vncas xip vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mcn_n (outn vncas xin vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        f"  mln (outn vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        "  rcm1 (outp vsense) resistor r=20k",
        "  rcm2 (outn vsense) resistor r=20k",
        f"  mct (ctail nbias vss vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
        # CMFB: vsense high → mep on → vcmfb up → weaken PMOS loads (restore CM)
        f"  mep (nplus vsense ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
        f"  men (nminus vcm ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng={NG_CM}",
        f"  mpd (nplus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng={NG_CM}",
        f"  mpm (nminus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng={NG_CM}",
        "  rcmfb (nminus vcmfb) resistor r=1k",
        "  ccmfb (vcmfb vss) capacitor c=0.2p",
        "ends",
        "",
    ]) + "\n"


def _leaf() -> str:
    """CIFB-3 + DAC (NRZ default P3.8b) + optional ELD into INT3."""
    # Feedback weights c2/c3 via DAC taps to INT2/INT3 (CIFB).
    # Model: dx2 = a2*(x1 - c2*dac) ⇒ DAC weight a2*c2 ⇒ R_fb2 = 1/(a2*c2*fs*Ci)
    # = R2/c2. Same for INT3. (P3.8c: was wrongly _r_of(C2)=R of c2 alone.)
    r_fb2 = _r_of(A2 * C2) if C2 > 1e-9 else None
    r_fb3 = _r_of(A3 * C3) if C3 > 1e-9 else None
    lines = [
        f"// rx_ctsd — CIFB-3 + {PULSE.upper()} DAC + ELD (P3.8b)",
        f"// fs={FS:.3e} Ci={CINT_S} a={A1}/{A2}/{A3} c={C2}/{C3} "
        f"k_eld={K_ELD} R1/R2/R3={R1}/{R2}/{R3} cmp={CMP}",
        "subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)",
        f"  rin_p (ainp n1p) resistor r={R1}",
        f"  rin_n (ainn n1n) resistor r={R1}",
        "  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota",
        f"  c1p (x1p n1n) capacitor c={CINT_S}",
        f"  c1n (x1n n1p) capacitor c={CINT_S}",
        f"  r2p (x1p n2p) resistor r={R2}",
        f"  r2n (x1n n2n) resistor r={R2}",
        "  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota",
        f"  c2p (x2p n2n) capacitor c={CINT_S}",
        f"  c2n (x2n n2p) capacitor c={CINT_S}",
        f"  r3p (x2p n3p) resistor r={R3}",
        f"  r3n (x2n n3n) resistor r={R3}",
        "  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota",
        f"  c3p (x3p n3n) capacitor c={CINT_S}",
        f"  c3n (x3n n3p) capacitor c={CINT_S}",
    ]
    if CMP in ("mos", "dff"):
        lines.append("  xcmp (x3p x3n bit bitb clk vdd vss) rx_ctsd_cmp")
    else:
        lines += [
            "  ecmp (cmp_raw 0 x3p x3n) vcvs gain=1e4",
            "  rclip_p (cmp_raw vdd) resistor r=10k",
            "  rclip_n (cmp_raw vss) resistor r=10k",
            "  inv1_p (bit_n cmp_raw vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
            "  inv1_n (bit_n cmp_raw vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
            "  inv2_p (bit bit_n vdd vdd) sg13_lv_pmos w=8u l=0.13u ng=1",
            "  inv2_n (bit bit_n vss vss) sg13_lv_nmos w=4u l=0.13u ng=1",
            "  invb_p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
            "  invb_n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        ]
    lines += [
        f"  rdac_p (tap_p n1p) resistor r={RDAC}",
        f"  rdac_n (tap_n n1n) resistor r={RDAC}",
        "  rmid_p (vrefp vmid) resistor r=10k",
        "  rmid_n (vrefn vmid) resistor r=10k",
        "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
        "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
    ]
    if PULSE == "rz":
        lines += [
            "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
            "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        ]
    # CIFB feedback to INT2/INT3 (c2/c3) from same DAC taps
    if r_fb2:
        lines += [
            f"  rfb2_p (tap_p n2p) resistor r={r_fb2}",
            f"  rfb2_n (tap_n n2n) resistor r={r_fb2}",
        ]
    if r_fb3:
        lines += [
            f"  rfb3_p (tap_p n3p) resistor r={r_fb3}",
            f"  rfb3_n (tap_n n3n) resistor r={r_fb3}",
        ]
    # Excess-loop-delay compensation into INT3
    if R_ELD:
        lines += [
            f"  reld_p (tap_p n3p) resistor r={R_ELD}",
            f"  reld_n (tap_n n3n) resistor r={R_ELD}",
        ]
    lines += ["ends", ""]
    return "\n".join(lines) + "\n"


def _dff_subckt() -> str:
    """DFF and output-buffer bodies from rx_ctsd_cmp.inc (required when CMP=dff)."""
    path = os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")
    text = open(path).read()
    start = text.index("subckt sg13g2_dfrbp_1")
    # The buffer body follows the DFF body. Keep both.
    end = text.index("ends", text.index("subckt sg13g2_buf_16")) + 4
    return text[start:end] + "\n\n"


def build() -> None:
    _refresh_map()
    _refresh_ota_size()
    nl = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    head = _dff_subckt() if CMP == "dff" else ""
    body = head + _ota() + (_cmp() if CMP in ("mos", "dff") else "") + _leaf()
    open(nl, "w").write(body)
    print(f"wrote {nl}")
    print(
        f"  map: fs={FS/1e6:.0f} MHz Ci={CINT_S} pulse={PULSE} "
        f"a={A1}/{A2}/{A3} k_eld={K_ELD} R1={R1} R2={R2} R3={R3} "
        f"Reld={R_ELD} cmp={CMP} ota ng={NG_TAIL}/{NG_IN}/{NG_LOAD} "
        f"Rbias={RBIAS_OTA}"
    )

    path = os.path.join(HERE, "rx_ctsd.sch")
    s = Sch("rx_ctsd", path)
    s.title(f"rx_ctsd_P35_CIFB3_RZ_fs{FS/1e6:.0f}M")
    ports = [
        "ainp", "ainn", "bit", "bitb", "clk", "clkb",
        "vrefp", "vrefn", "vdd", "vss",
    ]
    for p in ports:
        s.iopin(
            p,
            side="left"
            if p.startswith("a") or p in ("vdd", "vss", "clk", "clkb")
            else "right",
        )
    s.res("rin_p", "ainp", "n1p", R1)
    s.capa("c1p", "x1p", "n1n", CINT_S)
    s.nmos("mtail", "tail", "nbias", "vss", "vss", W_TAIL, L_OTA, NG_TAIL)
    s.write()
    write_sym(os.path.join(HERE, "rx_ctsd.sym"), "rx_ctsd", ports)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
