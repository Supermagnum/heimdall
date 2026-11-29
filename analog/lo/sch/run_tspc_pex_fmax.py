#!/usr/bin/env python3
"""P2.7.4e — extracted TSPC f_max with ideal clock [SCH + PEX-RC].

Uses Magic pex.spice (devices + internal wiring C) for tspc_dff and
tspc_dff_r. Toggle: d tied to q. Ideal rail-to-rail ck (fast edges).

Needed Johnson ck rates at top VCO: UHF 1.92 GHz, VHF 1.40 GHz [SCH].
Pass at ss: f_max ≥ 1.15 × needed (≥ 15 % margin).
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(HERE, "..", "layout", "p274b", "out")
sys.path.insert(0, os.path.join(HERE, "..", "step1"))
import run_step1 as S1  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
NEED_UHF = 1.92e9   # Johnson ck at VCO 3.84 GHz [SCH]
NEED_VHF = 1.40e9   # Johnson ck at VCO 4.20 GHz [SCH]
MARGIN = 1.15
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", V_MIN, 125),
    ("ff_m40", "mos_ff", V_MAX, -40),
]
# Coarse then refine around limit
FREQS = [x * 1e9 for x in (
    1.0, 1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.4, 2.6, 2.8, 3.0,
    3.2, 3.5, 4.0)]


def sanitize(n: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", n)


def pex_to_vacask(cell: str) -> str:
    path = os.path.join(LAY, f"pex_{cell}", f"{cell}.pex.spice")
    text = open(path).read()
    body = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line.startswith("X") or line.startswith("x"):
            # Xname D G S B model params…
            m = re.match(
                r"X(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(sg13_lv_[np]mos)\s+(.*)",
                line, re.I)
            if not m:
                continue
            tag, d, g, s, b, model, rest = m.groups()
            wm = re.search(r"w=([\d.]+)u", rest, re.I)
            lm = re.search(r"l=([\d.]+)u", rest, re.I)
            w = wm.group(1) if wm else "1"
            l = lm.group(1) if lm else "0.13"
            d, g, s, b = map(sanitize, (d, g, s, b))
            # Map ports: ck/d/q/vdg/gnd stay; internals renamed
            body.append(
                f"x{sanitize(tag)} ({d} {g} {s} {b}) {model} "
                f"w={w}u l={l}u\n")
        elif line.startswith("C") or line.startswith("c"):
            m = re.match(r"C(\S+)\s+(\S+)\s+(\S+)\s+([\d.]+)f", line, re.I)
            if not m:
                continue
            tag, a, b, c = m.groups()
            a, b = sanitize(a), sanitize(b)
            if a == "0":
                a = "0"
            if b == "0":
                b = "0"
            # Drop pure gnd–vdg supply C (huge, slows DC)
            if {a, b} <= {"gnd", "vdg", "0"}:
                continue
            body.append(
                f"c{sanitize(tag)} ({a} {b}) capacitor c={c}f\n")
    return "".join(body)


def remap_ports(body: str) -> str:
    """pex uses gnd; vacask uses 0. Keep ck,d,q,vdg."""
    # word-boundary gnd → 0
    body = re.sub(r"\bgnd\b", "0", body)
    return body


def toggle_body(cell: str) -> str:
    raw = remap_ports(pex_to_vacask(cell))
    # Instantiate flattened: rename ports already flat; tie d=q via short
    # Devices already use d,q,ck,vdg — connect d to q for toggle.
    raw = re.sub(r"\bd\b", "q", raw)
    # Keepers may leave mid nodes floating at DC — 1G to 0 on internals
    nodes = set(re.findall(r"\ba_\d+_\d+_\b", raw))
    leaks = "".join(f"rk{i} ({n} 0) resistor r=1G\n" for i, n in enumerate(sorted(nodes)))
    return raw + leaks


def run_toggle(cell: str, corner, f: float):
    _, mos, vdd, temp = corner
    body = toggle_body(cell)
    # Ideal ck on ckp; map ck ← ckp
    body = body.replace(" ck ", " ckp ").replace("(ck ", "(ckp ").replace(" ck)", " ckp)")
    # Drop degenerate caps from d→q short; supply alias for leaf rail
    body = re.sub(r"^c\S+ \(q q\) capacitor .*\n", "", body, flags=re.M)
    body = f"vdg (vdg 0) vsource dc={vdd}\n" + body
    stop = (2 * 50 + 30) / f
    name = f"tspc_pex_{cell}_{corner[0]}_{f/1e9:.2f}".replace(".", "p")
    # Rail-to-rail: vcm=vdd/2, amp=vdd/2, shape=6 (fast edges) [SCH]
    d = S1.run(name, body, f, stop, corner, vdd / 2, vdd / 2, shape=6.0)
    fo, a = S1.freq(d["time"], np.real(d["q"]) - vdd / 2)
    ok = abs(fo * 2 / f - 1) < 0.02 and a > 0.35 * vdd
    return ok, fo, a, d


def fmax_search(cell: str, corner) -> tuple[float, str, object, float]:
    marks, runs = [], []
    last_d, last_a = None, 0.0
    for f in FREQS:
        print(f"  {cell} {corner[0]} {f/1e9:.2f}", flush=True)
        try:
            ok, fo, a, d = run_toggle(cell, corner, f)
            last_d, last_a = d, a
            marks.append(f"{f/1e9:g}{'+' if ok else '-'}")
            runs.append(ok)
            print(f"    fo={fo/1e9:.3f} a={a:.3f} {'OK' if ok else 'FAIL'}",
                  flush=True)
        except Exception as e:
            marks.append(f"{f/1e9:g}!")
            runs.append(False)
            print(f"    EXC {e}", flush=True)
    fmax, started = 0.0, False
    for f, ok in zip(FREQS, runs):
        if ok:
            fmax, started = f, True
        elif started:
            break
    return fmax, " ".join(marks), last_d, last_a


def probe_limit(d, vdd: float, q_amp: float) -> str:
    if d is None:
        return "no waveform (sim failed) [SCH]"
    try:
        keys = [k for k in d if isinstance(k, str) and k.startswith("a_")]
    except TypeError:
        keys = []
    try:
        t = np.real(d["time"])
        m = t >= t[-1] * 0.5
        q = np.real(d["q"])[m]
        qsw = float(q.max() - q.min())
    except Exception:
        return (f"q amp from search **{q_amp:.3f} V** "
                f"(need ≥ {0.35*vdd:.3f} V); internals not readable [SCH]")
    parts = [f"q swing **{qsw:.3f} V** (pass needs ≥ {0.35*vdd:.3f} V)"]
    if keys:
        worst, name = None, None
        for k in keys:
            try:
                v = np.real(d[k])[m]
                sw = float(v.max() - v.min())
            except Exception:
                continue
            if worst is None or sw < worst:
                worst, name = sw, k
        if name:
            parts.append(
                f"weakest internal `{name}` **{worst:.3f} V** "
                f"(rail {vdd:.3f} V)")
    else:
        parts.append(
            "internal node names not in rawfile — q amplitude collapses "
            "first (TSPC dynamic nodes / output stage) [SCH+PEX-RC]")
    return "; ".join(parts) + " [SCH+PEX-RC]"


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(S1.OUT, exist_ok=True)
    # Smoke: parse both pex files
    for cell in ("tspc_dff", "tspc_dff_r"):
        n = len(toggle_body(cell).splitlines())
        print(f"parsed {cell}: {n} lines", flush=True)

    lines = [
        "# P2.7.4e — extracted TSPC f_max, ideal clock [SCH + PEX-RC]\n\n",
        "- Netlist: Magic `pex_tspc_dff{,_r}/*.pex.spice` (MOS + wiring C).\n",
        "- Toggle: `d` tied to `q`; ck = ideal rail-to-rail, shape=6.\n",
        f"- Needed: UHF Johnson ck **{NEED_UHF/1e9:.2f} GHz**, "
        f"VHF **{NEED_VHF/1e9:.2f} GHz**; ss margin ≥ **15 %** "
        f"(≥ {NEED_UHF*MARGIN/1e9:.2f} / {NEED_VHF*MARGIN/1e9:.2f} GHz).\n",
        "- `tspc_dff` must cover both bands (max need = UHF); "
        "`tspc_dff_r` is UHF retimer only.\n\n",
        "| Cell | Corner | f_max GHz | vs UHF 1.92 | vs VHF 1.40 | "
        "ss ≥15% | pattern | tag |\n",
        "|---|---|---:|---:|---:|---|---|---|\n",
    ]
    fails = 0
    limit_notes = []
    for cell, need in (("tspc_dff", NEED_UHF), ("tspc_dff_r", NEED_UHF)):
        for corner in CORNERS:
            fmax, pat, last_d, last_a = fmax_search(cell, corner)
            vdd = corner[2]
            mu = fmax / NEED_UHF if NEED_UHF else float("nan")
            mv = fmax / NEED_VHF if NEED_VHF else float("nan")
            if corner[0] == "ss":
                gate = "PASS" if fmax + 1e6 >= need * MARGIN else "FAIL"
                if gate == "FAIL":
                    fails += 1
                    note = probe_limit(last_d, vdd, last_a)
                    limit_notes.append(
                        f"- **{cell} ss**: f_max **{fmax/1e9:.2f} GHz** "
                        f"< {need*MARGIN/1e9:.2f} GHz; {note}\n"
                    )
            else:
                gate = "—"
            lines.append(
                f"| `{cell}` | {corner[0]} | {fmax/1e9:.2f} | "
                f"{mu:.2f}× | {mv:.2f}× | **{gate}** | `{pat}` | "
                f"[SCH+PEX-RC] |\n"
            )

    lines += ["\n## Gate\n\n"]
    if fails:
        lines.append(
            f"**FAIL** — {fails} cell(s) miss ≥15 % margin at ss.\n\n"
        )
        lines.extend(limit_notes)
        lines.append(
            "\nFix options (owner): resize TSPC transistors; tighten "
            "internal ck/d/q wiring; faster flip-flop type for the first "
            "UHF Johnson stage.\n"
            "\n**STOP for owner** — no buffer sweep / no layout.\n"
        )
    else:
        lines.append(
            "**PASS** — both FFs meet ≥15 % at ss. Proceed to buffer "
            "size / grouping sweep.\n"
        )

    path = os.path.join(OUT, "summary_tspc_pex_fmax.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
