#!/usr/bin/env python3
"""UHF I/Q 0.46° origin, IR at 1.215°, digital vs analog options [HAND/SCH].

No host code. No layout. Uses measured MC maxφ from summary_uhf_common_retim.
"""
from __future__ import annotations

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# Measured [SCH] summary_uhf_common_retim.txt — 4/8 common-retimer
PHI_MC_MAX = 1.215  # °
PHI_MC_P95 = 1.138
PHI_CORNER = 0.394  # worst deterministic
I_LO = 10.17e-3
D7 = 11.5e-3
VCO, PLL = 3.59e-3, 1.5e-3
# Gate from P2.4 step 2 systematic [SCH] / run_equiv REF
PHI_GATE = 0.46
# Image target after host cal [PROP] rf-frontend §4
IR_TARGET_DB = 40.0


def irr_phase_only_db(theta_deg: float) -> float:
    """Image rejection ratio for matched amplitude, phase error θ [MODEL].

    IRR = cot²(θ/2) = (1+cosθ)/(1−cosθ). Same phase-only formula as used
    for the P2.4 MC table (raw IR at 3σ) [HAND/MODEL].
    """
    th = math.radians(theta_deg)
    if abs(th) < 1e-12:
        return float("inf")
    c = math.cos(th)
    irr = (1.0 + c) / (1.0 - c)
    return 10.0 * math.log10(irr)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    ir_gate = irr_phase_only_db(PHI_GATE)
    ir_mc = irr_phase_only_db(PHI_MC_MAX)
    ir_p95 = irr_phase_only_db(PHI_MC_P95)

    # Pelgrom: σ ∝ 1/√(WL). To cut φ_max by r, scale area by r² on limiting devices.
    r = PHI_MC_MAX / PHI_GATE
    area_scale = r * r
    # Current of dynamic CMOS path ~W; assume retimer+NAND+Johnson share ≈ 40 % of
    # chain (rest CML/buffer/conv) [HAND from prior stage current splits].
    chain = I_LO - VCO - PLL
    i_logic = 0.40 * chain
    i_logic_fix = i_logic * area_scale
    i_lo_fix = I_LO - i_logic + i_logic_fix
    # Area: tspc_dff_r leaf bbox historically ~0.001–0.002 mm²; 4 retimers + 2 ring
    # + NANDs ≈ 8 FF equiv. Prior Johnson UHF 0.123 mm² [GDS]. Scale logic island.
    john_uhf_mm2 = 0.12315  # [GDS] lo-divider-topology P2.7.4c
    # Only datapath FFs/NANDs need scale; say 70 % of Johnson area [HAND]
    a0 = 0.70 * john_uhf_mm2
    a1 = a0 * area_scale
    da = a1 - a0

    lines = [
        "# UHF I/Q requirement, IR, digital vs analog options "
        "[SCH/HAND/MODEL/PROP]\n\n",

        "## 1. Origin of the 0.46° gate\n\n",
        "- **Source:** P2.4 step-2 systematic UHF phase error at ss / 3.84 GHz "
        "was **0.46°** [`spec/lo-divider-topology.md` §8, `[SCH]`]. "
        "`run_equiv.REF['uhf_phase_max_deg'] = 0.46` carries that number "
        "forward as the UHF I/Q gate.\n",
        "- **Not** a direct derivation from the 40 dB image spec alone: "
        "P2.4 step-3 MC already showed raw IR 35–40 dB at 3σ with larger "
        "σ, and said the **≥ 40 dB image target applies after host I/Q "
        "calibration** [`lo-divider-topology.md` §9; `rf-frontend.md` §4 "
        "`[PROP]`].\n",
        "- **Mode:** TX and RX quadrature mixing on UHF (zero-IF / low-IF "
        "host DSP). Image ≥ 40 dB **after host calibration** "
        "[`rf-frontend.md` §4]. Divider gate 0.46° is a **pre-cal "
        "schematic hygiene** limit from P2.4, reused in P2.7.\n\n",

        "## 2. Image rejection from measured MC phase\n\n",
        "| θ | IRR (phase-only, g=1) | note |\n|---:|---:|---|\n",
        f"| {PHI_GATE:.2f}° (gate) | **{ir_gate:.1f} dB** | [MODEL] |\n",
        f"| {PHI_MC_P95:.3f}° (MC p95) | **{ir_p95:.1f} dB** | [SCH+MODEL] |\n",
        f"| {PHI_MC_MAX:.3f}° (MC max) | **{ir_mc:.1f} dB** | [SCH+MODEL] |\n\n",
        f"So 1.215° gives about **{ir_mc:.0f} dB** raw image rejection "
        f"(phase only, matched amplitude) [MODEL] — about "
        f"**{IR_TARGET_DB - ir_mc:.0f} dB short** of the 40 dB post-cal "
        f"target if left uncorrected, but the product requirement is "
        f"**after host calibration** [PROP].\n\n",

        "## 3. Digital (host) I/Q correction — description only\n\n",
        "Per `decisions.md` 2026-10-18: DC and IQ correction for RX and TX "
        "are done by the **host**, not on-chip registers.\n\n",
        "**Needs:**\n",
        "- A calibration signal: CW tone at a known RF offset (TX loopback "
        "or RX with a test tone), captured as complex baseband I/Q.\n",
        "- Estimate of gain imbalance ε and phase imbalance θ (or "
        "equivalent 2×2 matrix); apply the inverse correction to TX "
        "samples and/or RX samples.\n",
        "- Re-check image (TX) or image/sideband (RX) after correction.\n\n",
        "**Residual after correction [HAND]:** well-run host cal typically "
        "reaches 45–55 dB image if LO leakage and baseband filters are "
        "clean; limited by SNR, nonlinearity, and time-variance — not by "
        "the divider’s static θ alone.\n\n",
        "**Divider phase error the host can tolerate [HAND]:** static θ of "
        "a few degrees is removable; **1.2° is well inside** usual "
        "digital IQ-cal capture range. What the divider must still meet: "
        "reliable divide, duty, and not inject time-varying / "
        "supply-sensitive skew that cal cannot track.\n\n",

        "## 4. Analog fix to MC ≤ 0.46° [SCH + Pelgrom/HAND]\n\n",
        f"- Measured MC maxφ **{PHI_MC_MAX:.3f}°** → gate **{PHI_GATE:.2f}°** "
        f"needs reduction factor **{r:.2f}×** [SCH].\n",
        f"- Pelgrom: device area scale ≈ r² = **{area_scale:.1f}×** on the "
        f"limiting datapath (retimers / NAND / tspc_dff_r), not the whole "
        f"chip [HAND].\n",
        f"- Logic current now ≈ 0.4×chain = **{i_logic*1e3:.2f} mA** [HAND]; "
        f"after ×{area_scale:.1f}: **{i_logic_fix*1e3:.2f} mA** → I_LO ≈ "
        f"**{i_lo_fix*1e3:.2f} mA** vs D7 ≤ {D7*1e3:.1f} → "
        f"**{'PASS' if i_lo_fix <= D7 + 0.05e-3 else 'FAIL'}** [HAND].\n",
        f"- Area: ~70 % of Johnson UHF ({john_uhf_mm2:.3f} mm² [GDS]) → "
        f"**{a0:.3f} → {a1:.3f} mm²** (Δ **+{da:.3f} mm²**) [GDS×HAND].\n",
        "- Clock C: MOS gate C scales ≈ area; local retimer stub load rises "
        f"≈ ×{area_scale:.1f}; may need a larger common retimer buffer "
        "(already 4/8 µm) — further current [HAND].\n",
        "- Uncertainty: Pelgrom scaling assumes the MC tail is "
        "device-mismatch dominated (supported by common-clock result) "
        "and that wiring C does not become the new limit [HAND].\n\n",

        "## 5. Option table\n\n",
        "| Option | Divider MC gate | I_LO | Area | Host | Risk |\n",
        "|---|---|---|---|---|---|\n",
        f"| **A. Digital cal** (keep 4/8 common-retimer) | relax to "
        f"≤ ~1.2° or “divide+duty only” | **{I_LO*1e3:.2f} mA** "
        f"(no change) [SCH] | none | host IQ cal (already decided) | "
        f"cal quality / time-variance |\n",
        f"| **B. Analog Pelgrom scale** | ≤ 0.46° | "
        f"**~{i_lo_fix*1e3:.1f} mA** "
        f"{'(over D7)' if i_lo_fix > D7 else '(under D7)'} [HAND] | "
        f"+{da:.2f} mm² [HAND] | unchanged | large cells; ck C; "
        f"may still need cal |\n",
        f"| **C. Milder analog** (W×2–3 on retimers only) + digital | "
        f"MC maybe ~0.7–0.9° [HAND] | small ΔI [HAND] | small | host cal | "
        f"partial; still needs cal |\n\n",

        "## 6. Recommendation\n\n",
        "**Recommend A — host digital I/Q correction with a relaxed "
        "divider MC phase gate** (e.g. maxφ ≤ 1.5° or report-only), "
        "keeping the common-retimer 4/8 µm tree that already passes "
        "divide / f_max / floor / D7 [SCH]. Reasons: product image "
        "spec is post-cal [PROP]; on-chip IQ cal was removed by "
        "decision; analog path to 0.46° needs ~×"
        f"{area_scale:.0f} datapath area and pushes or breaks D7 "
        "[HAND]; 1.215° is calibratable [HAND].\n\n",
        "Do **not** implement here — owner chooses.\n",
    ]
    path = os.path.join(OUT, "summary_uhf_iq_options.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print(f"IR_at_1.215deg={ir_mc:.1f}_dB", flush=True)
    print("UHF_IQ_OPTIONS_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
