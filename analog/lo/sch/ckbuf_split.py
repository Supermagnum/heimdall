"""P2.7.4e load split: converter trunk vs local ckbuf loads [PEX-RC + HAND].

Layout target: local ckbufs at each Johnson / retimer group. Converter y
drives only buffer inputs plus a short matched trunk. Each buffer output
drives that group's TSPC ck wiring plus a short local stub.

MOS gate C stays in the PDK devices on the schematic and is not added here
(same rule as leaf PEX summaries).
"""
from __future__ import annotations

# TSPC ck wiring C, device C excluded [PEX-RC]
# Baseline extracted; VHF resize uses CK_TSPC_SZ (W×1.5 C×0.75) [PEX-RC×HAND]
CK_TSPC = 11.938   # tspc_dff, summary_pex_wiring_tspc_dff.txt
CK_TSPC_R = 12.393  # tspc_dff_r, summary_pex_wiring_tspc_dff_r.txt
CK_TSPC_SZ = 8.954  # tspc_dff W×1.5 C×0.75 [PEX-RC×HAND summary_tspc_pex_resize]

# Converter y leaf wiring [PEX-RC] summary_pex_wiring_cml_conv.txt
CY_CONV = 21.287

# M2 2 µm C' used on VCO island re-pack [HAND] spec/p27-layout-notes.md
C_PER_UM = 0.10  # fF/µm

# Planned geometry [HAND]: buffer on group W-face; matched M3 spine.
STEM_UM = 20.0          # conv y to spine
SPINE_UHF_UM = 200.0    # 4 buffers, ~tspc pitch
SPINE_VHF_UM = 300.0    # 8 buffers on johnson W-face
STUB_1FF_UM = 20.0      # buffer y to one TSPC ck
STUB_2FF_UM = 40.0      # matched pair
AIN_FF = 1.0            # lo_inv_1_2 a-pin wiring; area-scaled vs tspc ck [HAND]

# Series R [HAND]: M2 ~0.16 ohm/sq, W=2 µm, plus vias.
R_TRUNK = 20.0
R_LOCAL = 8.0

# Johnson shared x_clk today (no buffers) [PEX-RC]
JOHN_UHF_XCLK = 183.677
JOHN_VHF_XCLK = 319.928
TOP_UHF_CY = 219.2426
TOP_VHF_CY = 330.5976


def groups_uhf():
    return [
        ("x_ck_f1", 1, CK_TSPC, STUB_1FF_UM, "f1 tspc_dff"),
        ("x_ck_f2", 1, CK_TSPC, STUB_1FF_UM, "f2 tspc_dff"),
        ("x_ck_r01", 2, CK_TSPC_R, STUB_2FF_UM, "r0,r1 tspc_dff_r"),
        ("x_ck_r23", 2, CK_TSPC_R, STUB_2FF_UM, "r2,r3 tspc_dff_r"),
    ]


def groups_vhf(resized: bool = True, shared: bool = True):
    """VHF local groups. shared=True: one buf per retimer pair [decisions]."""
    ck = CK_TSPC_SZ if resized else CK_TSPC
    g = []
    for k in range(1, 5):
        g.append((f"x_ck_f{k}", 1, ck, STUB_1FF_UM, f"f{k} tspc_dff"))
    for k in range(1, 5):
        if shared:
            g.append((f"x_ck_r{k}", 2, ck, STUB_2FF_UM,
                      f"r{k}a,r{k}b tspc_dff"))
        else:
            g.append((f"x_ck_ra{k}", 1, ck, STUB_1FF_UM, f"r{k}a"))
            g.append((f"x_ck_rb{k}", 1, ck, STUB_1FF_UM, f"r{k}b"))
    return g


def johnson_ck_rescaled(band: str, w_scale: float = 1.5) -> float:
    """Extracted Johnson x_clk C rescaled for W×w_scale [PEX-RC×HAND]."""
    base = JOHN_UHF_XCLK if band == "uhf" else JOHN_VHF_XCLK
    return base * w_scale


def local_c(n_ff: int, ck_each: float, stub_um: float) -> float:
    return n_ff * ck_each + stub_um * C_PER_UM


def trunk(n_buf: int, spine_um: float) -> dict:
    stem = STEM_UM * C_PER_UM
    spine = spine_um * C_PER_UM
    ain = n_buf * AIN_FF
    c = CY_CONV + stem + spine + ain
    return {
        "c_conv_y": CY_CONV,
        "c_stem": stem,
        "c_spine": spine,
        "c_ain": ain,
        "c_trunk": c,
        "r_ohm": R_TRUNK,
        "n_buf": n_buf,
        "spine_um": spine_um,
    }


def split_band(band: str, vhf_resized: bool = True, shared: bool = True) -> dict:
    if band == "uhf":
        groups = groups_uhf()
        tr = trunk(4, SPINE_UHF_UM)
        john, top = JOHN_UHF_XCLK, TOP_UHF_CY
    else:
        groups = groups_vhf(resized=vhf_resized, shared=shared)
        n_buf = 8 if shared else 12
        tr = trunk(n_buf, SPINE_VHF_UM)
        john, top = JOHN_VHF_XCLK, TOP_VHF_CY
    locs = []
    for net, n, ck, stub, note in groups:
        c = local_c(n, ck, stub)
        locs.append({
            "net": net, "n_ff": n, "ck_each": ck, "stub_um": stub,
            "c_ff": c, "r_ohm": R_LOCAL, "note": note,
        })
    return {
        "band": band,
        "trunk": tr,
        "local": locs,
        "john_xclk_ff": john,
        "top_cy_ff": top,
        "sum_local": sum(x["c_ff"] for x in locs),
    }


def table_md() -> str:
    lines = [
        "# P2.7.4e clock load split (layout target) [PEX-RC + HAND]\n\n",
        "MOS gate C is in the schematic devices, not in this table.\n\n",
        "- `tspc_dff` ck **11.938 fF**, `tspc_dff_r` ck **12.393 fF** "
        "[PEX-RC].\n",
        "- Converter y **21.287 fF** [PEX-RC].\n",
        f"- Routing C' **{C_PER_UM:.2f} fF/µm** at 2 µm [HAND].\n",
        "- Buffer cell: inv 1/2 → 2/4 µm on `vdg` (identical, matched) "
        "[SCH].\n",
        "- 9aa3c8e used top Cy **219.24 / 330.60 fF** on `x_clk`; not this "
        "split.\n\n",
    ]
    for band in ("uhf", "vhf"):
        S = split_band(band)
        t = S["trunk"]
        lines += [
            f"## {band.upper()}\n\n",
            f"- Johnson `x_clk` today (no buffers): **{S['john_xclk_ff']:.3f} "
            f"fF** [PEX-RC].\n",
            f"- Band-top Cy today: **{S['top_cy_ff']:.2f} fF** [PEX-RC].\n",
            f"- **Converter / trunk target: {t['c_trunk']:.3f} fF** "
            f"(y {t['c_conv_y']:.3f} + stem {t['c_stem']:.2f} + "
            f"spine {t['c_spine']:.2f} + {t['n_buf']}×ain {t['c_ain']:.2f}) "
            f"[PEX-RC+HAND]; R **{t['r_ohm']:.1f} Ω** [HAND].\n\n",
            "| Net | Group | n FF | leaf ck | stub µm | C fF | tag |\n",
            "|---|---|---:|---:|---:|---:|---|\n",
        ]
        for x in S["local"]:
            lines.append(
                f"| `{x['net']}` | {x['note']} | {x['n_ff']} | "
                f"{x['ck_each']:.3f} | {x['stub_um']:.0f} | "
                f"**{x['c_ff']:.3f}** | [PEX-RC+HAND] |\n"
            )
        lines.append(
            f"| *(sum local)* | | | | | **{S['sum_local']:.3f}** | |\n\n"
        )
    return "".join(lines)
