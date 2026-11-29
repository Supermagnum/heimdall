#!/usr/bin/env python3
"""Fine sweep of tspc_dff_r mid-band hole at ss [SCH + PEX-RC].

20 MHz steps, 1.0–2.6 GHz. Classifies each point: ÷2 OK, amp FAIL, or
wrong fo (false zero-cross count).
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_tspc_pex_fmax as T  # noqa: E402

V_MIN = 1.181
CORNER = ("ss", "mos_ss", V_MIN, 125)
F0, F1, DF = 1.00e9, 2.60e9, 20e6


def classify(f, fo, a, vdd):
    amp_ok = a > 0.35 * vdd
    div_ok = abs(fo * 2 / f - 1) < 0.02
    if amp_ok and div_ok:
        return "PASS"
    if not amp_ok and div_ok:
        return "AMP"
    if amp_ok and not div_ok:
        # fo≈f → stuck / not dividing; fo≈0 → no edges
        ratio = fo / f if f else 0
        if 0.9 < ratio < 1.1:
            return "NODIV"   # follows ck, not ÷2
        if ratio < 0.1:
            return "NOEDGE"
        return "FO"         # wrong fo (TB / harmonic)
    return "BOTH"           # amp + fo bad


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(T.S1.OUT, exist_ok=True)
    vdd = V_MIN
    freqs = np.arange(F0, F1 + DF / 2, DF)
    rows = []
    print(f"Fine sweep tspc_dff_r ss {F0/1e9:.2f}–{F1/1e9:.2f} "
          f"step {DF/1e6:.0f} MHz", flush=True)
    for f in freqs:
        try:
            ok, fo, a, _ = T.run_toggle("tspc_dff_r", CORNER, float(f))
            kind = classify(float(f), fo, a, vdd)
            if ok:
                kind = "PASS"
        except Exception as e:
            fo, a, kind = 0.0, 0.0, "EXC"
            print(f"  {f/1e9:.3f} EXC {e}", flush=True)
        rows.append((float(f), fo, a, kind))
        print(f"  {f/1e9:.3f} fo={fo/1e9:.3f} a={a:.3f} {kind}", flush=True)

    # Hole = contiguous FAIL between PASS regions
    kinds = [r[3] for r in rows]
    holes = []
    i = 0
    while i < len(kinds):
        if kinds[i] != "PASS":
            j = i
            while j < len(kinds) and kinds[j] != "PASS":
                j += 1
            # hole only if PASS exists before and after
            before = any(k == "PASS" for k in kinds[:i])
            after = any(k == "PASS" for k in kinds[j:])
            if before and after and j > i:
                holes.append((rows[i][0], rows[j - 1][0],
                              set(kinds[i:j])))
            i = j
        else:
            i += 1

    lines = [
        "# tspc_dff_r mid-band hole — fine sweep ss / 125 / V_min "
        "[SCH + PEX-RC]\n\n",
        f"- Steps: **{DF/1e6:.0f} MHz**, {F0/1e9:.2f}–{F1/1e9:.2f} GHz.\n",
        "- PASS = ÷2 within 2 % and q amp > 0.35·VDD.\n",
        "- NODIV = fo≈f (not dividing); FO = wrong fo; AMP = amp only; "
        "BOTH = amp+fo.\n\n",
        "| f GHz | fo GHz | amp V | class | tag |\n",
        "|---:|---:|---:|---|---|\n",
    ]
    for f, fo, a, kind in rows:
        lines.append(
            f"| {f/1e9:.3f} | {fo/1e9:.3f} | {a:.3f} | **{kind}** | "
            f"[SCH+PEX-RC] |\n"
        )

    lines += ["\n## Conclusion\n\n"]
    if not holes:
        # Check: first unbroken then fail forever?
        if "PASS" in kinds and kinds[-1] != "PASS":
            lines.append(
                "No mid-band hole: first unbroken PASS run then permanent "
                "fail (amplitude / divide). Prior 'hole' was coarse-grid "
                "artifact or non-monotonic FO classing [SCH+PEX-RC].\n"
            )
        elif all(k == "PASS" for k in kinds):
            lines.append("All points PASS — no hole [SCH+PEX-RC].\n")
        else:
            lines.append(
                "No PASS-bracketed hole; see class column "
                f"(PASS count {kinds.count('PASS')}/{len(kinds)}) "
                "[SCH+PEX-RC].\n"
            )
    else:
        for lo, hi, classes in holes:
            lines.append(
                f"- **Hole {lo/1e9:.3f}–{hi/1e9:.3f} GHz**, classes "
                f"{sorted(classes)} [SCH+PEX-RC].\n"
            )
        # Cause from dominant class in holes
        all_c = set()
        for _, _, c in holes:
            all_c |= c
        if all_c <= {"FO", "NODIV", "NOEDGE"} and "AMP" not in all_c:
            lines.append(
                "\nCause: **frequency-count / edge artifact** (amp still "
                "OK) — not a real dead band of the flip-flop "
                "[SCH+PEX-RC].\n"
            )
        elif "AMP" in all_c or "BOTH" in all_c:
            lines.append(
                "\nCause: **q amplitude collapses** in-band (real speed "
                "limit / metastable band); FO miscounts may accompany it "
                "[SCH+PEX-RC].\n"
            )
        else:
            lines.append(
                f"\nCause uncertain; classes seen: {sorted(all_c)} "
                "[SCH+PEX-RC].\n"
            )

    path = os.path.join(OUT, "summary_tspc_r_hole.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("".join(lines), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
