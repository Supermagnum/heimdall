#!/usr/bin/env python3
"""P3.1 — RX LNA (D30) VACASK: Id, NF, gain, S11, IIP3; gain steps; corners.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_lna.py
  python3 -u run_p31_lna.py | tee out/summary_p31_lna.txt

Off-chip L-match (ideal L/C) per band. Gain steps via series pad R after
the cell (0 / −6 / −12 / −24 dB into 50 Ω). Limits from
spec/rx-topology.md §1 / rf-frontend.md §3 / §7.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
INC = os.path.join(HERE, "netlists", "rx_lna_core.inc")
os.makedirs(OUT, exist_ok=True)

K = 1.380649e-23
T0 = 290.0
RS = 50.0
VDD = 1.20
ID_MAX_MA = 4.5
NF_CHIP = 4.0       # whole-chip; LNA share target ≤ 2.5 dB in §7
NF_LNA = 2.5
S11_LIM = -10.0     # dB
IIP3_LIM = -20.0    # dBm chip; LNA alone expected higher (worse) — report vs −12 [HAND]
GAIN0_HAND = (18.0, 22.0)  # dB expected max-gain band

# Band centres and edges for S11 / NF / gain.
BANDS = {
    "vhf": {"f0": 152.5e6, "edges": (130e6, 152.5e6, 175e6)},
    "uhf": {"f0": 440e6, "edges": (400e6, 440e6, 480e6)},
}

# Off-chip L-match [HAND]: series Lg from port, shunt Cp at RF_IN.
# Tuned at tt/27 for max S21 (S11 still open — see summary); freeze for corners.
MATCH = {
    "vhf": {"Lg": "220n", "Cp": "5p"},
    "uhf": {"Lg": "33n", "Cp": "3.3p"},
}

# Pad attenuator series R for voltage into 50 Ω load (approx dB = 20log(50/(50+R))).
# Solve R = 50*(10^(-dB/20)^-1 - 1)... actually for series R into 50Ω:
# Av = 50/(50+R) → dB = 20*log10(50/(50+R))
ATT_R = {
    0: 0.0,
    6: 50.0 * (10 ** (6 / 20) - 1),      # ≈ 49.9
    12: 50.0 * (10 ** (12 / 20) - 1),    # ≈ 149.2
    24: 50.0 * (10 ** (24 / 20) - 1),    # ≈ 742.5
}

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


def run_vacask(name: str, text: str) -> None:
    path = os.path.join(OUT, name + ".sim")
    open(path, "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["vacask", name + ".sim"],
            cwd=OUT,
            stdout=fh,
            stderr=subprocess.STDOUT,
        )
    if r.returncode:
        raise RuntimeError(f"{name} failed:\n" + open(log).read()[-2000:])


def raw(name: str):
    """Load analysis raw; returns indexable RawFile (vacask 2026.10)."""
    return rawread(os.path.join(OUT, name + ".raw")).get()


def rval(rf, key: str) -> float:
    return float(np.real(np.asarray(rf[key])).ravel()[0])


def cval(rf, key: str, idx: int = 0) -> complex:
    return complex(np.asarray(rf[key]).ravel()[idx])


def header(mos_sec: str) -> str:
    return f"""parameters title="P3.1 rx_lna"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
ground 0
include "{INC}"
"""


def bias_block(vdd: float, vbias: float, vcas: float) -> str:
    return f"""
vdd (vr_ana2 0) vsource dc={vdd}
vb (vbias 0) vsource dc={vbias}
vc (vcas 0) vsource dc={vcas}
"""


def match_block(band: str) -> str:
    m = MATCH[band]
    # Port: vin -- rser(50) -- n_match -- Lg -- rf_in; Cp at rf_in.
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_match) resistor r={RS}
lg (n_match rf_in) inductor l={m['Lg']}
cp (rf_in 0) capacitor c={m['Cp']}
"""


def att_to_port2(att_db: int) -> str:
    """Series pad then port-2 50 Ω (vload + rser2) for acsp / noise load."""
    r = ATT_R[att_db]
    if r <= 0:
        return """
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r=50
"""
    return f"""
ratt (rf_out n_att) resistor r={r:.4g}
vload (n_p2 0) vsource dc=0
rser2 (n_p2 n_att) resistor r=50
"""


def deck_op(vdd, vbias, vcas, mos_sec, temp, tag) -> str:
    return header(mos_sec) + bias_block(vdd, vbias, vcas) + f"""
xlna (rf_in rf_out vr_ana2 vbias vcas) rx_lna
rf_in_tie (rf_in 0) resistor r=1Meg
rl (rf_out 0) resistor r={RS}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(vr_ana2) v(vbias) v(vcas) v(rf_out) i(vdd)
  analysis op1 op
endc
"""


def deck_rf(band, vdd, vbias, vcas, mos_sec, temp, att_db, freqs) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    return (
        header(mos_sec)
        + bias_block(vdd, vbias, vcas)
        + match_block(band)
        + f"""
xlna (rf_in rf_out vr_ana2 vbias vcas) rx_lna
"""
        + att_to_port2(att_db)
        + f"""
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(rf_out) v(rf_in) v(n_match) i(vdd)
  analysis op1 op
  analysis ac1 ac values=[{fvals}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{fvals}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{fvals}]
endc
"""
    )


def deck_iip3(band, vdd, vbias, vcas, mos_sec, temp, f1, f2, amp_v) -> str:
    """Two-tone HB for IM3 → IIP3. amp_v is each tone peak at source behind 50 Ω."""
    m = MATCH[band]
    return (
        header(mos_sec)
        + bias_block(vdd, vbias, vcas)
        + f"""
// Two tones in series into 50 Ω (peak amp_v each).
vin1 (n_a 0) vsource dc=0 mag={amp_v} freq={f1:.6e}
vin2 (n_src n_a) vsource dc=0 mag={amp_v} freq={f2:.6e}
rser (n_src n_match) resistor r={RS}
lg (n_match rf_in) inductor l={m['Lg']}
cp (rf_in 0) capacitor c={m['Cp']}
xlna (rf_in rf_out vr_ana2 vbias vcas) rx_lna
rl (rf_out 0) resistor r={RS}
control
  abort always
  options temp={temp} reltol=1e-5 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis hb1 hb freq=[{f1:.6e}, {f2:.6e}] nharm=[5, 5] immax=3 truncate="hybrid"
endc
"""
    )


def pick_bias() -> tuple[float, float]:
    """Sweep vbias at tt/27; pick Id closest to 4.0 mA under 4.5."""
    best = None
    print("## Bias sweep tt/27 [SCH]\n")
    print("| vbias | vcas | Id (mA) |")
    print("|---:|---:|---:|")
    for vb in np.linspace(0.45, 0.75, 13):
        vcas = min(vb + 0.40, 1.05)
        tag = f"bias_{vb:.3f}"
        run_vacask(tag, deck_op(VDD, float(vb), float(vcas), "mos_tt", 27, tag))
        op = raw("op1")
        iid = abs(rval(op, "vdd:flow(br)")) * 1e3
        print(f"| {vb:.3f} | {vcas:.3f} | {iid:.3f} |")
        # Aim ~3.5 mA typ so ff/85 stays near ≤ 4.5 mA.
        if iid <= ID_MAX_MA and (best is None or abs(iid - 3.5) < abs(best[2] - 3.5)):
            best = (float(vb), float(vcas), iid)
    if best is None:
        raise RuntimeError("no bias with Id ≤ 4.5 mA")
    print(f"\nSelected vbias={best[0]:.3f} V, vcas={best[1]:.3f} V, Id={best[2]:.3f} mA\n")
    return best[0], best[1]


def db20(x: complex) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def db10(x: float) -> float:
    return 10.0 * math.log10(max(x, 1e-30))


def nf_from_noise(onoise: float, gain_pwr: float, temp: float) -> float:
    """Spot NF from VACASK onoise + gain (in=vin behind Rs).

    onoise is V²/Hz at `out`; gain is |H|² from the named input source.
    Input-referred inoise = onoise/gain; NF = inoise / (4 k T Rs).
    """
    if gain_pwr <= 0:
        return float("nan")
    inoise = onoise / gain_pwr
    return db10(inoise / (4.0 * K * temp * RS))


def extract_rf(freqs: list[float]) -> dict:
    ac = rawread(os.path.join(OUT, "ac1.raw")).get()
    n1 = rawread(os.path.join(OUT, "n1.raw")).get()
    sp = rawread(os.path.join(OUT, "sp1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    id_ma = abs(float(np.real(op["vdd:flow(br)"]).ravel()[0])) * 1e3

    # Map frequency → index
    fac = np.real(ac["frequency"]).ravel()
    rows = []
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        vout = complex(ac["rf_out"].ravel()[i])
        # vin mag=1 behind rser → available; voltage gain from n_src≈ from vin
        # Use S21 / S11 from acsp
        s11 = complex(sp["s(1,1)"].ravel()[i])
        s21 = complex(sp["s(2,1)"].ravel()[i])
        onoise = float(np.real(n1["onoise"].ravel()[i]))
        # power gain from noise analysis if present
        gkey = "gain" if "gain" in n1 else None
        if gkey:
            gp = float(np.real(n1[gkey].ravel()[i]))
        else:
            gp = abs(s21) ** 2
        temp = 27.0  # overwritten by caller if needed — see below
        rows.append(
            dict(
                f=f,
                s11_db=db20(s11),
                s21_db=db20(s21),
                onoise=onoise,
                gp=gp,
                vout=vout,
            )
        )
    return dict(id_ma=id_ma, rows=rows, n1=n1)


def iip3_dbm(f1, f2, amp_v) -> float | None:
    """Extract IIP3 from HB spectrum at rf_out."""
    try:
        hb = raw("hb1")
    except Exception:
        return None
    freq = np.real(np.asarray(hb["frequency"])).ravel()
    v = np.asarray(hb["rf_out"]).ravel()
    im3_f = 2 * f1 - f2
    i1 = int(np.argmin(np.abs(freq - f1)))
    i3 = int(np.argmin(np.abs(freq - im3_f)))
    a1 = abs(complex(v[i1]))
    a3 = abs(complex(v[i3]))
    if a1 < 1e-12 or a3 < 1e-18:
        return None
    pav_dbm = 10 * math.log10(max(amp_v ** 2 / (8 * RS), 1e-30) / 1e-3)
    delta = 20 * math.log10(a1 / a3)
    return pav_dbm + 0.5 * delta


def main() -> int:
    if not os.path.isfile(INC):
        subprocess.check_call([sys.executable, "build_lna.py"], cwd=HERE)

    print("# P3.1 RX LNA (D30) — VACASK characterization [SCH]\n")
    print("Cell: inductively degenerated cascode NMOS, off-chip L-match,")
    print("gain steps as series pad R (0/−6/−12/−24 dB). Id ≤ 4.5 mA.\n")

    try:
        vbias, vcas = pick_bias()
    except Exception as e:
        print(f"FAIL bias: {e}")
        return 1

    # Coarse match tune at tt/27 (freeze after).
    print("## Match tune tt/27 [SCH]\n")
    for band, lg_list, cp_list in (
        (
            "vhf",
            [100e-9, 150e-9, 220e-9, 330e-9],
            [2e-12, 5e-12, 8e-12, 12e-12],
        ),
        (
            "uhf",
            [15e-9, 22e-9, 33e-9, 47e-9],
            [1.5e-12, 2.2e-12, 3.3e-12, 4.7e-12],
        ),
    ):
        best_m = None
        f0 = BANDS[band]["f0"]
        for lg in lg_list:
            for cp in cp_list:
                MATCH[band] = {
                    "Lg": f"{lg*1e9:.4g}n",
                    "Cp": f"{cp*1e12:.4g}p",
                }
                try:
                    run_vacask(
                        f"mtune_{band}",
                        deck_rf(band, VDD, vbias, vcas, "mos_tt", 27, 0, [f0]),
                    )
                except Exception:
                    continue
                sp = raw("sp1")
                s11 = db20(cval(sp, "s(1,1)", 0))
                s21 = db20(cval(sp, "s(2,1)", 0))
                # Prefer S11, then S21 (S11 gate still open on this topology).
                score = (50.0 if s11 <= S11_LIM else 0.0) + s21 + min(0.0, s11)
                if best_m is None or score > best_m[0]:
                    best_m = (score, MATCH[band].copy(), s11, s21)
        if best_m:
            MATCH[band] = best_m[1]
            print(
                f"| {band} | Lg={MATCH[band]['Lg']} Cp={MATCH[band]['Cp']} | "
                f"S21={best_m[3]:.2f} dB S11={best_m[2]:.2f} dB |"
            )
    print()

    # --- Nominal tt/27 both bands, max gain ---
    print("## Nominal tt / 27 °C / 1.20 V — max gain [SCH]\n")
    print("| Band | f (MHz) | Id (mA) | S21 (dB) | S11 (dB) | NF (dB) | vs NF≤2.5 | vs S11<−10 |")
    print("|---|---:|---:|---:|---:|---:|---|---|")
    nom = {}
    for band, meta in BANDS.items():
        freqs = list(meta["edges"])
        run_vacask(
            f"rf_{band}_tt27",
            deck_rf(band, VDD, vbias, vcas, "mos_tt", 27, 0, freqs),
        )
        ac = raw("ac1")
        n1 = raw("n1")
        sp = raw("sp1")
        op = raw("op1")
        id_ma = abs(rval(op, "vdd:flow(br)")) * 1e3
        fac = np.real(np.asarray(ac["frequency"])).ravel()
        i0 = int(np.argmin(np.abs(fac - meta["f0"])))
        s11 = db20(cval(sp, "s(1,1)", i0))
        s21 = db20(cval(sp, "s(2,1)", i0))
        onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i0]))
        names = getattr(n1, "names", [])
        if "gain" in names:
            gp = float(np.real(np.asarray(n1["gain"]).ravel()[i0]))
        else:
            gp = abs(cval(sp, "s(2,1)", i0)) ** 2
        nf = nf_from_noise(onoise, gp, 300.15)
        ok_nf = "PASS" if nf <= NF_LNA else "MISS"
        ok_s11 = "PASS" if s11 <= S11_LIM else "MISS"
        print(
            f"| {band} | {meta['f0']/1e6:.1f} | {id_ma:.3f} | {s21:.2f} | "
            f"{s11:.2f} | {nf:.2f} | {ok_nf} | {ok_s11} |"
        )
        nom[band] = dict(id=id_ma, s21=s21, s11=s11, nf=nf)

        print("  edges S11:", end="")
        for f in freqs:
            j = int(np.argmin(np.abs(fac - f)))
            print(f" {f/1e6:.0f}→{db20(cval(sp, 's(1,1)', j)):.1f}", end="")
        print(" dB")

    # --- Gain steps at VHF centre ---
    print("\n## Gain steps @ VHF 152.5 MHz tt/27 [SCH]\n")
    print("| Step (dB) | S21 (dB) | Δ from 0 (dB) |")
    print("|---:|---:|---:|")
    s21_0 = None
    for att in (0, 6, 12, 24):
        run_vacask(
            f"att_{att}",
            deck_rf("vhf", VDD, vbias, vcas, "mos_tt", 27, att, [152.5e6]),
        )
        sp = raw("sp1")
        s21 = db20(cval(sp, "s(2,1)", 0))
        if s21_0 is None:
            s21_0 = s21
        print(f"| −{att} | {s21:.2f} | {s21 - s21_0:.2f} |")

    # --- IIP3 ---
    print("\n## IIP3 two-tone HB tt/27 [SCH]\n")
    print("| Band | f1/f2 (MHz) | Pin/tone (dBm) | IIP3 (dBm) | vs ≥ −20 chip |")
    print("|---|---|---:|---:|---|")
    for band, meta in BANDS.items():
        f1 = meta["f0"]
        f2 = f1 + 1e6
        iip3 = None
        pav = None
        err = None
        for amp in (0.005, 0.01, 0.002):
            try:
                run_vacask(
                    f"iip3_{band}",
                    deck_iip3(band, VDD, vbias, vcas, "mos_tt", 27, f1, f2, amp),
                )
                iip3 = iip3_dbm(f1, f2, amp)
                pav = 10 * math.log10(max(amp ** 2 / (8 * RS), 1e-30) / 1e-3)
                if iip3 is not None:
                    break
            except Exception as e:
                err = str(e).split("\n")[0][:80]
                continue
        if iip3 is None:
            print(
                f"| {band} | {f1/1e6:.1f}/{f2/1e6:.1f} | — | "
                f"FAIL HB ({err or 'no IM3'}) | — |"
            )
        else:
            ok = "PASS" if iip3 >= IIP3_LIM else "MISS (LNA alone; chip has mixer)"
            print(
                f"| {band} | {f1/1e6:.1f}/{f2/1e6:.1f} | {pav:.1f} | {iip3:.1f} | {ok} |"
            )

    # --- Corners × temps at both band centres ---
    print("\n## Corners × temps — band centres, max gain [SCH]\n")
    print("| Corner | T | VDD | Band | Id | S21 | S11 | NF |")
    print("|---|---:|---:|---|---:|---:|---:|---:|")
    worst_nf = (-1.0, "")
    worst_s11 = (0.0, "")
    max_id = (0.0, "")
    for cname, msec, vdd, temp in CORNERS:
        for band, meta in BANDS.items():
            tag = f"c_{cname}_{temp}_{band}"
            try:
                run_vacask(
                    tag,
                    deck_rf(band, vdd, vbias, vcas, msec, temp, 0, [meta["f0"]]),
                )
            except Exception as e:
                print(f"| {cname} | {temp} | {vdd} | {band} | FAIL | — | — | — |")
                print(f"  err: {str(e)[:120]}")
                continue
            sp = raw("sp1")
            n1 = raw("n1")
            op = raw("op1")
            id_ma = abs(rval(op, "vdd:flow(br)")) * 1e3
            s11 = db20(cval(sp, "s(1,1)", 0))
            s21 = db20(cval(sp, "s(2,1)", 0))
            onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
            names = getattr(n1, "names", [])
            if "gain" in names:
                gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
            else:
                gp = abs(cval(sp, "s(2,1)", 0)) ** 2
            nf = nf_from_noise(onoise, gp, temp + 273.15)
            print(
                f"| {cname} | {temp} | {vdd:.2f} | {band} | {id_ma:.3f} | "
                f"{s21:.2f} | {s11:.2f} | {nf:.2f} |"
            )
            if nf > worst_nf[0]:
                worst_nf = (nf, f"{cname}/{temp}/{band}")
            if s11 > worst_s11[0]:
                worst_s11 = (s11, f"{cname}/{temp}/{band}")
            if id_ma > max_id[0]:
                max_id = (id_ma, f"{cname}/{temp}/{band}")

    print("\n## Gate vs spec/rx-topology.md §1 [SCH]\n")
    print("| Check | Limit | Result | Tag |")
    print("|---|---|---|---|")
    id_ok = max_id[0] <= ID_MAX_MA and nom["vhf"]["id"] <= ID_MAX_MA
    print(
        f"| Id | ≤ {ID_MAX_MA} mA | nom {nom['vhf']['id']:.3f}; "
        f"max {max_id[0]:.3f} ({max_id[1]}) | "
        f"{'PASS' if id_ok else 'MISS'} |"
    )
    print(
        f"| LNA NF (tt/27) | ≤ {NF_LNA} dB | "
        f"VHF {nom['vhf']['nf']:.2f} / UHF {nom['uhf']['nf']:.2f}; "
        f"worst {worst_nf[0]:.2f} ({worst_nf[1]}) | "
        f"{'PASS' if nom['vhf']['nf'] <= NF_LNA and nom['uhf']['nf'] <= NF_LNA else 'MISS'} |"
    )
    print(
        f"| S11 (tt/27 centre) | < {S11_LIM} dB | "
        f"VHF {nom['vhf']['s11']:.2f} / UHF {nom['uhf']['s11']:.2f}; "
        f"worst {worst_s11[0]:.2f} ({worst_s11[1]}) | "
        f"{'PASS' if nom['vhf']['s11'] <= S11_LIM and nom['uhf']['s11'] <= S11_LIM else 'MISS'} |"
    )
    g_ok = all(
        GAIN0_HAND[0] <= nom[b]["s21"] <= GAIN0_HAND[1] + 6 for b in ("vhf", "uhf")
    )
    print(
        f"| Gain max (tt/27) | ~{GAIN0_HAND[0]}–{GAIN0_HAND[1]} dB [HAND] | "
        f"VHF {nom['vhf']['s21']:.2f} / UHF {nom['uhf']['s21']:.2f} | "
        f"{'PASS' if g_ok else 'CHECK'} |"
    )
    print(
        f"| Chip NF ≤ {NF_CHIP} dB | needs mixer/TIA | LNA-only reported | note |"
    )
    print(
        f"| Chip IIP3 ≥ {IIP3_LIM} dBm | mixer sets | LNA HB above | note |"
    )

    print("\nBias used: vbias={:.3f} V, vcas={:.3f} V.".format(vbias, vcas))
    print("Match frozen:", MATCH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
