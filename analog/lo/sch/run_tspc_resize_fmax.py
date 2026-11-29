#!/usr/bin/env python3
"""VHF TSPC resize + tighter wiring C estimate → f_max ≥ 1.61 GHz [SCH + PEX-RC/HAND].

Baseline: Magic pex devices (sz≈2) + full wiring C → ss 1.60 / 1.40 GHz.
This run: schematic TSPC at size S with keepers; wiring C = wire_scale ×
leaf PEX port C on d/ck/q (HAND: tighter internal + shorter stubs).
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(HERE, "..", "step1"))
import run_step1 as S1  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
NEED = 1.40e9
MARGIN = 1.15  # → 1.61 GHz
TARGET = NEED * MARGIN
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
FREQS = [x * 1e9 for x in (
    1.0, 1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.5)]

# Leaf wiring C [PEX-RC] — device C stays in MOS
C_DFF = dict(d=12.977e-15, ck=11.938e-15, q=21.886e-15)
C_DFF_R = dict(d=13.170e-15, ck=12.393e-15, q=22.607e-15)


def tspc_sch(sz: float, pq: float = 1.0) -> str:
    """Inverting TSPC + weak Q keeper; toggle via d=q outside."""
    wn, wp = 0.5 * sz, 1.0 * sz
    wpo = wp * pq
    return (
        f"mp1 (x1 d vdg vdg) sg13_lv_pmos w={wp:g}u l=0.13u\n"
        f"mp2 (a ckp x1 vdg) sg13_lv_pmos w={wp:g}u l=0.13u\n"
        f"mn1 (a d 0 0) sg13_lv_nmos w={wn:g}u l=0.13u\n"
        f"mp3 (b ckp vdg vdg) sg13_lv_pmos w={wp:g}u l=0.13u\n"
        f"mn2 (b a x2 0) sg13_lv_nmos w={wn:g}u l=0.13u\n"
        f"mn3 (x2 ckp 0 0) sg13_lv_nmos w={wn:g}u l=0.13u\n"
        f"mp4 (q b vdg vdg) sg13_lv_pmos w={wpo:g}u l=0.13u\n"
        f"mn4 (q ckp x3 0) sg13_lv_nmos w={wn:g}u l=0.13u\n"
        f"mn5 (x3 b 0 0) sg13_lv_nmos w={wn:g}u l=0.13u\n"
        f"mkp (nk q vdg vdg) sg13_lv_pmos w={0.15*sz:g}u l=0.13u\n"
        f"mkn (nk q 0 0) sg13_lv_nmos w={0.075*sz:g}u l=0.13u\n"
        f"mk2p (q nk vdg vdg) sg13_lv_pmos w={0.15*sz:g}u l=0.13u\n"
        f"mk2n (q nk 0 0) sg13_lv_nmos w={0.075*sz:g}u l=0.13u\n"
        "rka (a 0) resistor r=100Meg\n"
        "rkb (b 0) resistor r=100Meg\n"
    )


def run_one(tag, sz, pq, caps, wire_scale, corner, f):
    _, mos, vdd, temp = corner
    body = tspc_sch(sz, pq)
    # Toggle: d ← q
    body = body.replace(" d ", " q ").replace("(d ", "(q ").replace(" d)", " q)")
    for net, c in caps.items():
        cc = c * wire_scale
        n = "ckp" if net == "ck" else ("q" if net == "q" else "q")  # d shorted
        if net == "d":
            # d load already on q when shorted — add once as extra on q
            body += f"cwd ({n} 0) capacitor c={cc:.6e}\n"
        elif net == "ck":
            body += f"cwk (ckp 0) capacitor c={cc:.6e}\n"
        else:
            body += f"cwq (q 0) capacitor c={cc:.6e}\n"
    body = f"vdg (vdg 0) vsource dc={vdd}\n" + body
    stop = (2 * 50 + 30) / f
    name = f"tspc_rsz_{tag}_{corner[0]}_{f/1e9:.2f}".replace(".", "p")
    d = S1.run(name, body, f, stop, corner, vdd / 2, vdd / 2, shape=6.0)
    fo, a = S1.freq(d["time"], np.real(d["q"]) - vdd / 2)
    ok = abs(fo * 2 / f - 1) < 0.02 and a > 0.35 * vdd
    return ok, fo, a


def fmax(tag, sz, pq, caps, wire_scale, corner):
    marks, runs = [], []
    for f in FREQS:
        print(f"  {tag} s={sz} w={wire_scale} {corner[0]} {f/1e9:.2f}",
              flush=True)
        try:
            ok, fo, a = run_one(tag, sz, pq, caps, wire_scale, corner, f)
            marks.append(f"{f/1e9:g}{'+' if ok else '-'}")
            runs.append(ok)
            print(f"    fo={fo/1e9:.3f} a={a:.3f} {'OK' if ok else 'FAIL'}",
                  flush=True)
        except Exception as e:
            marks.append(f"{f/1e9:g}!")
            runs.append(False)
            print(f"    EXC {e}", flush=True)
    fmax_v, started = 0.0, False
    for f, ok in zip(FREQS, runs):
        if ok:
            fmax_v, started = f, True
        elif started:
            break
    return fmax_v, " ".join(marks)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(S1.OUT, exist_ok=True)
    # Options: (name, sz, pq, caps, wire_scale, note)
    opts = [
        ("dff_s2_w1.0", 2.0, 1.0, C_DFF, 1.0,
         "baseline sch≈layout sz2, full PEX C"),
        ("dff_s3_w0.75", 3.0, 1.0, C_DFF, 0.75,
         "sz3; wiring C ×0.75 [HAND tighter]"),
        ("dff_s4_w0.70", 4.0, 1.0, C_DFF, 0.70,
         "sz4; wiring C ×0.70 [HAND]"),
        ("dffr_s2_pq2_w1.0", 2.0, 2.0, C_DFF_R, 1.0,
         "retimer Wp×2 baseline"),
        ("dffr_s3_pq2_w0.75", 3.0, 2.0, C_DFF_R, 0.75,
         "sz3 pq2; wiring ×0.75"),
        ("dffr_s4_pq2_w0.70", 4.0, 2.0, C_DFF_R, 0.70,
         "sz4 pq2; wiring ×0.70"),
    ]
    lines = [
        "# VHF TSPC resize f_max [SCH + PEX-RC/HAND]\n\n",
        f"- Target ss f_max ≥ **{TARGET/1e9:.2f} GHz** "
        f"(1.40 × 1.15) [decisions].\n",
        "- Device C in MOS models; added C = wire_scale × leaf PEX "
        "d/ck/q [PEX-RC×HAND].\n",
        "- Toggle d=q; ideal rail-to-rail ck.\n\n",
        "| Option | sz | pq | wire× | Corner | f_max GHz | "
        "vs 1.61 | gate | note |\n",
        "|---|---:|---:|---:|---|---:|---:|---|---|\n",
    ]
    best = {}
    for name, sz, pq, caps, ws, note in opts:
        cell = "dff" if "dffr" not in name else "dffr"
        for corner in CORNERS:
            fm, pat = fmax(name, sz, pq, caps, ws, corner)
            if corner[0] == "ss":
                gate = "PASS" if fm + 1e6 >= TARGET else "FAIL"
                if gate == "PASS":
                    best.setdefault(cell, (name, sz, pq, ws, fm, note))
            else:
                gate = "—"
            lines.append(
                f"| `{name}` | {sz:g} | {pq:g} | {ws:.2f} | {corner[0]} | "
                f"{fm/1e9:.2f} | {fm/TARGET:.2f}× | **{gate}** | {note} |\n"
            )
            lines.append(f"  - pattern: `{pat}` [SCH]\n")

    # Clock C delta vs baseline
    lines += ["\n## Added clock C vs leaf PEX\n\n"]
    for label, caps, ws in (
        ("dff wire×0.75", C_DFF, 0.75),
        ("dff wire×0.70", C_DFF, 0.70),
        ("dffr wire×0.75", C_DFF_R, 0.75),
        ("dffr wire×0.70", C_DFF_R, 0.70),
    ):
        ck0 = caps["ck"] * 1e15
        ck1 = ck0 * ws
        lines.append(
            f"- {label}: ck **{ck1:.2f} fF** (was {ck0:.2f}; "
            f"Δ {ck1-ck0:+.2f} fF) [PEX-RC×HAND]\n"
        )

    lines += ["\n## Gate\n\n"]
    ok_dff = "dff" in best
    ok_dffr = "dffr" in best
    if ok_dff and ok_dffr:
        lines.append("**PASS** — both reach ≥ 1.61 GHz at ss.\n")
        for cell, (name, sz, pq, ws, fm, note) in best.items():
            lines.append(
                f"- Pick `{name}`: sz={sz} pq={pq} wire×{ws} "
                f"f_max={fm/1e9:.2f} GHz — {note}\n"
            )
        rc = 0
    else:
        lines.append(
            "**FAIL** — cannot reach 1.61 GHz with tried sizes/wiring.\n"
        )
        lines.append(
            "\nCML-Johnson alternative current vs D7: see companion "
            "estimate if run; else **stop for owner**.\n"
        )
        rc = 1

    path = os.path.join(OUT, "summary_tspc_resize_fmax.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    # Persist pick for later steps
    if ok_dff and ok_dffr:
        open(os.path.join(OUT, "tspc_resize_pick.txt"), "w").write(
            f"dff={best['dff'][0]} sz={best['dff'][1]} "
            f"wire={best['dff'][3]}\n"
            f"dffr={best['dffr'][0]} sz={best['dffr'][1]} "
            f"pq={best['dffr'][2]} wire={best['dffr'][3]}\n"
        )
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
