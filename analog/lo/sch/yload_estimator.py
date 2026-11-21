#!/usr/bin/env python3
"""P2.7.4c — recalibrated converter-y / Johnson x_clk load estimator [PEX-RC×HAND].

Split measured Johnson port x_clk wiring C into the same parts as the P2.7.4b
HAND estimate (N × leaf ck, spine) plus a missing-wiring (trunk/via) term.
Do not apply one overall scale factor.

Leaf ck [PEX-RC]: tspc_dff / tspc_dff_r prove summaries.
Spine [HAND]: original bus estimate (horizontal M2 between TSPC ck taps).
Trunk/via [PEX-RC − leaf − spine]: per-tap drop from leaf face to spine +
port feed; fitted once from P2.7.4b Johnson PEX, shared across bands.
"""
from __future__ import annotations

# Leaf ck wiring C [PEX-RC]
CK_TSPC = 12.383e-15       # tspc_dff
CK_TSPC_R = 12.393e-15     # tspc_dff_r

# Original spine HAND (horizontal bus only) — kept, not scaled
SPINE_UHF = 20e-15
SPINE_VHF = 35e-15

# Measured Johnson x_clk [PEX-RC] P2.7.4b
PEX_UHF = 187.663e-15
PEX_VHF = 450.705e-15

# Shared trunk/via per TSPC ck tap [PEX-RC residual / N], see recal summary.
# residual_uhf = 187.663 − 74.338 − 20 = 93.325 → 15.554 fF/tap
# residual_vhf = 450.705 − 148.596 − 35 = 267.109 → 22.259 fF/tap
# Shared mean weighted by N: (93.325+267.109)/(6+12) = 20.024 fF/tap
TRUNK_PER_TAP = 20.024e-15


def leaf_fF(band: str) -> tuple[int, float]:
    if band == "uhf":
        n = 6
        leaf = (2 * CK_TSPC + 4 * CK_TSPC_R) * 1e15
    else:
        n = 12
        leaf = (12 * CK_TSPC) * 1e15
    return n, leaf


def estimate(band: str) -> dict:
    """Corrected HAND: N×leaf + spine + N×trunk_per_tap."""
    n, leaf = leaf_fF(band)
    spine = (SPINE_UHF if band == "uhf" else SPINE_VHF) * 1e15
    trunk = n * TRUNK_PER_TAP * 1e15
    total = leaf + spine + trunk
    return dict(
        n=n,
        leaf_fF=leaf,
        spine_fF=spine,
        trunk_fF=trunk,
        trunk_per_tap_fF=TRUNK_PER_TAP * 1e15,
        total_fF=total,
        total_F=total * 1e-15,
        tag="PEX-RC×HAND",
    )


def pex_split(band: str) -> dict:
    """Decompose measured PEX into leaf / spine / trunk (spine = HAND)."""
    n, leaf = leaf_fF(band)
    spine = (SPINE_UHF if band == "uhf" else SPINE_VHF) * 1e15
    pex = (PEX_UHF if band == "uhf" else PEX_VHF) * 1e15
    trunk = pex - leaf - spine
    return dict(
        n=n, leaf_fF=leaf, spine_fF=spine, trunk_fF=trunk,
        trunk_per_tap_fF=trunk / n, pex_fF=pex,
    )
