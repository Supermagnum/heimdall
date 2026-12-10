#!/usr/bin/env python3
"""Assemble VR_LO from proven M2-face leaves [join rule / pin plan].

Join rule [decisions 2026-12-10]: parent M2/M3 only, no Via12, no parent M1;
leaves gapped (LEAF_GAP_UM), not abutted.

Net groups (cumulative via --until=NAME):
  gnd → vin → vout → enables → bias → amp → feedback → caps
"""
from __future__ import annotations

import argparse
import gzip
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

LEAF_GAP_UM = 10.0  # gap=6 shorted gnd|nref0 + mid|vg; die margin TIGHT [TOOL]

# Ordered net groups [prompt / pin plan].
NET_GROUPS = (
    "gnd",
    "vin",
    "vout",
    "enables",   # en_bp / en_bpb
    "bias",      # nref0 / vref
    "amp",       # vg, mid, ncg
    "feedback",  # rf mid/vout already partly in amp/vout; rf↔amp mid
    "caps",      # caps mid/ncg/vout + cout (mostly covered; cout gnd/vout)
)

# Labels kept on leaves for nets in joined groups (merge detection).
_GROUP_LABELS = {
    "gnd": frozenset({"gnd"}),
    "vin": frozenset({"vin"}),
    "vout": frozenset({"vout"}),
    "enables": frozenset({"en_bp", "en_bpb"}),
    "bias": frozenset({"nref0", "vref"}),
    "amp": frozenset({"vg", "mid", "ncg"}),
    "feedback": frozenset({"mid", "vout"}),  # rf joins
    "caps": frozenset({"mid", "ncg", "vout", "gnd"}),
}

# Top-level ports only — internal net labels (vref/mid/vg/ncg) become
# extract ports under --top_lvl_pins and break unique LVS vs hierarchical
# sch that only declares these six [TOOL LVS].
_TOP_PORTS = frozenset({"vin", "vout", "nref0", "en_bp", "en_bpb", "gnd"})

sys.path.insert(0, HERE)
from build_vr_lo import B as Base, RZ_L, RREF_W, RREF_L, RREF_PS, RREF_BENDS  # noqa: E402
from build_vr_lo import RF_BENDS, N_COUT, MOS_CAP_WL  # noqa: E402
from build_vr_lo_pass import B as PassB  # noqa: E402
from build_vr_lo_ref import B as RefB  # noqa: E402
from build_vr_lo_tg import B as TgB  # noqa: E402
from build_vr_lo_rf import B as RfB  # noqa: E402
from build_vr_lo_caps import B as CapsB  # noqa: E402
from build_vr_lo_cout import B as CoutB  # noqa: E402
from build_vr_lo_amp import B as AmpB  # noqa: E402
import pya  # noqa: E402


def groups_until(name: str) -> list[str]:
    if name not in NET_GROUPS:
        raise SystemExit(f"unknown group {name!r}; choose from {NET_GROUPS}")
    i = NET_GROUPS.index(name)
    return list(NET_GROUPS[: i + 1])


def keep_labels(joined: list[str]) -> frozenset[str]:
    s = set()
    for g in joined:
        s |= _GROUP_LABELS[g]
    return frozenset(s)


class B(Base):
    def __init__(self, joined: list[str]):
        super().__init__()
        self.joined = joined
        self.keep = keep_labels(joined)
        self.faces = {}
        self._parent_via12 = 0
        self._placed = {}

    def _via12(self, c, vs12, x, y):
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def _strip_labels(self, cell):
        """Keep pin TEXT only for nets in joined groups; keep TEXT-63 SUB.

        Recurse into vr_lo_* children only — never touch PDK PCells.
        """
        for li in self.ly.layer_indices():
            info = self.ly.get_info(li)
            if info.layer == 63:
                continue
            if info.datatype != 25:
                continue
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in self.keep:
                    cell.shapes(li).erase(s)
        for inst in cell.each_inst():
            ch = self.ly.cell(inst.cell_index)
            if ch.name.startswith("vr_lo"):
                self._strip_labels(ch)

    def _import(self, name, builder_cls, build_meth):
        lb = builder_cls()
        cid_tmp = getattr(lb, build_meth)()
        src = lb.ly.cell(cid_tmp)
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_labels(cell)
        return cell, dict(lb.faces)

    def _m3_clear_of_leaves(self, x0, y0, x1, y1, margin=0.8):
        """True if the axis-aligned segment stays outside every leaf bbox."""
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        for bb, _ in self._placed.values():
            if xb < bb.left - margin or xa > bb.right + margin:
                continue
            if yb < bb.bottom - margin or ya > bb.top + margin:
                continue
            # Degenerate: segment only allowed over a leaf at a face stub
            # shorter than margin into the ring — reject otherwise.
            return False
        return True

    def _gap_stub_m2(self, c, a, b):
        ax, ay = a
        bx, by = b
        hw, hh = 0.30, 0.20
        if abs(ax - bx) < 0.05:
            self.box_m2(c, ax - hw, min(ay, by) - 0.10,
                        ax + hw, max(ay, by) + 0.40)
        elif abs(ay - by) < 0.05:
            self.box_m2(c, min(ax, bx) - hw, ay - hh,
                        max(ax, bx) + hw, ay + hh + 0.25)
        else:
            yj = 0.5 * (ay + by)
            self.box_m2(c, ax - hw, min(ay, yj) - 0.10,
                        ax + hw, max(ay, yj) + 0.40)
            self.box_m2(c, min(ax, bx) - hw, yj - hh,
                        max(ax, bx) + hw, yj + hh + 0.25)
            self.box_m2(c, bx - hw, min(by, yj) - 0.10,
                        bx + hw, max(by, yj) + 0.40)

    def _m2_h(self, c, x0, x1, y):
        self.box_m2(c, min(x0, x1) - 0.30, y - 0.20,
                    max(x0, x1) + 0.30, y + 0.45)

    def _m2_v(self, c, x, y0, y1):
        self.box_m2(c, x - 0.30, min(y0, y1) - 0.10,
                    x + 0.30, max(y0, y1) + 0.40)

    def _m3_h(self, c, x0, x1, y):
        self.box_m3(c, min(x0, x1) - 0.30, y - 0.20,
                    max(x0, x1) + 0.30, y + 0.45)

    def _m3_v(self, c, x, y0, y1):
        self.box_m3(c, x - 0.30, min(y0, y1) - 0.10,
                    x + 0.30, max(y0, y1) + 0.40)

    def _m4_h(self, c, x0, x1, y):
        self.box_m4(c, min(x0, x1) - 0.40, y - 0.25,
                    max(x0, x1) + 0.40, y + 0.50)

    def _m4_v(self, c, x, y0, y1):
        self.box_m4(c, x - 0.40, min(y0, y1) - 0.10,
                    x + 0.40, max(y0, y1) + 0.40)

    def _via23_at(self, c, vs23, x, y):
        self._via23_place(c, vs23, x, y)

    def _via24_at(self, c, vs24, x, y):
        self._via24_place(c, vs24, x, y)

    def has(self, group: str) -> bool:
        return group in self.joined

    def build_vr_lo(self):
        c = self.ly.create_cell("vr_lo")
        gap = LEAF_GAP_UM
        self._via23_pts = []
        self._via24_pts = []
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.say(f"LEAF_GAP_UM={gap}")
        self.say(f"joined={'+'.join(self.joined)}")
        self.say("parent_gnd_layer=M4 [decisions 2026-12-10]")

        amp_c, af = self._import("vr_lo_amp", AmpB, "build_vr_lo_amp")
        pass_c, pf = self._import("vr_lo_pass", PassB, "build_vr_lo_pass")
        ref_c, rf_ = self._import("vr_lo_ref", RefB, "build_vr_lo_ref")
        tg_c, tf = self._import("vr_lo_tg", TgB, "build_vr_lo_tg")
        rf_c, rff = self._import("vr_lo_rf", RfB, "build_vr_lo_rf")
        caps_c, cf = self._import("vr_lo_caps", CapsB, "build_vr_lo_caps")
        cout_c, cof = self._import("vr_lo_cout", CoutB, "build_vr_lo_cout")

        abb = amp_c.bbox().to_dtype(self.ly.dbu)
        pbb = pass_c.bbox().to_dtype(self.ly.dbu)
        rbb = ref_c.bbox().to_dtype(self.ly.dbu)
        tbb = tg_c.bbox().to_dtype(self.ly.dbu)
        fbb = rf_c.bbox().to_dtype(self.ly.dbu)
        cbb = caps_c.bbox().to_dtype(self.ly.dbu)
        obb = cout_c.bbox().to_dtype(self.ly.dbu)

        def face(faces, key, xo, yo):
            return (xo + faces[key][0], yo + faces[key][1])

        # ---- Placement (fixed; independent of join set) [HAND] ----
        x_amp, y_amp = 80.0 - abb.left, 120.0 - abb.bottom
        bb_amp, _ = self.place(c, amp_c.cell_index(), x_amp, y_amp)
        ap = {k: face(af, k, x_amp, y_amp) for k in af}

        x_pass = ap["vin"][0] - pf["vin"][0]
        y_pass = (bb_amp.top + gap) - pbb.bottom
        bb_pass, _ = self.place(c, pass_c.cell_index(), x_pass, y_pass)
        pp = {k: face(pf, k, x_pass, y_pass) for k in pf}

        x_cout = bb_pass.left - obb.left
        y_cout = (bb_pass.top + gap) - obb.bottom
        bb_cout, _ = self.place(c, cout_c.cell_index(), x_cout, y_cout)
        cp = {k: face(cof, k, x_cout, y_cout) for k in cof}

        x_rf = (bb_amp.right + gap) - fbb.left
        y_rf = ap["mid"][1] - rff["mid"][1]
        bb_rf, _ = self.place(c, rf_c.cell_index(), x_rf, y_rf)
        rp = {k: face(rff, k, x_rf, y_rf) for k in rff}

        x_caps = (bb_amp.right + gap) - cbb.left
        y_caps = (min(bb_amp.bottom, bb_rf.bottom) - gap) - cbb.top
        bb_caps, _ = self.place(c, caps_c.cell_index(), x_caps, y_caps)
        kp = {k: face(cf, k, x_caps, y_caps) for k in cf}

        x_ref = (bb_amp.left - gap) - rbb.right
        y_ref = ap["vref"][1] - rf_["vref"][1]
        bb_ref, _ = self.place(c, ref_c.cell_index(), x_ref, y_ref)
        ep = {k: face(rf_, k, x_ref, y_ref) for k in rf_}

        x_tg = ep["nref0"][0] - tf["nref0"][0]
        y_tg = (bb_ref.bottom - gap) - tbb.top
        bb_tg, _ = self.place(c, tg_c.cell_index(), x_tg, y_tg)
        tp = {k: face(tf, k, x_tg, y_tg) for k in tf}

        self._placed = {
            "amp": (bb_amp, ap), "pass": (bb_pass, pp), "cout": (bb_cout, cp),
            "rf": (bb_rf, rp), "caps": (bb_caps, kp), "ref": (bb_ref, ep),
            "tg": (bb_tg, tp),
        }
        for n, (bb, _) in self._placed.items():
            self.say(f"place {n}={bb}")

        names = list(self._placed.items())
        for i, (na, (ba, _)) in enumerate(names):
            for nb, (bb, _) in names[i + 1:]:
                hit = not (ba.right < bb.left or ba.left > bb.right
                           or ba.top < bb.bottom or ba.bottom > bb.top)
                assert not hit, f"overlap {na}/{nb}: {ba} vs {bb}"

        # ---- Joins (cumulative) ----
        if self.has("gnd"):
            # Parent gnd on M4 (not M3): M3 ladder shorted gnd|vref [TOOL].
            # M2 stub face→south gap; Via M2→M4 only in gaps; M4 trunks
            # outside leaves. Leaf M4 is only tiny MIM via pads inside ref/
            # caps — parent M4 stays in gaps [TOOL layer check].
            face_bbs = [
                (pp["gnd"], bb_pass), (ap["gnd"], bb_amp),
                (rp["gnd"], bb_rf), (kp["gnd"], bb_caps),
                (ep["gnd"], bb_ref), (tp["gnd"], bb_tg),
                (cp["gnd"], bb_cout),
            ]
            x_w = min(bb.left for bb, _ in self._placed.values()) - 6.0
            x_e = max(bb.right for bb, _ in self._placed.values()) + 6.0
            y_gnd = min(bb.bottom for bb, _ in self._placed.values()) - 4.0
            y_gnd = min(y_gnd, min(p[1] for p, _ in face_bbs) - 4.0)
            west_ys, east_ys = [], []
            for (gx, gy), bb in face_bbs:
                y_gap = bb.bottom - 0.5 * LEAF_GAP_UM
                y_gap = max(y_gap, y_gnd)
                # M2 only from face into the gap (clear of signal M3)
                self._m2_v(c, gx, gy, y_gap)
                self._via24_at(c, vs24, gx, y_gap)
                trunk = x_e if gx >= 0.5 * (x_w + x_e) else x_w
                self._m4_h(c, gx, trunk, y_gap)
                (east_ys if trunk == x_e else west_ys).append(y_gap)
            if west_ys:
                self._m4_v(c, x_w, max(west_ys), y_gnd)
            if east_ys:
                self._m4_v(c, x_e, max(east_ys), y_gnd)
            self._m4_h(c, x_w, x_e, y_gnd)
            gnd_pin = (0.5 * (x_w + x_e), y_gnd - 3.0)
            self._m4_v(c, gnd_pin[0], y_gnd, gnd_pin[1])
            self._via24_at(c, vs24, gnd_pin[0], gnd_pin[1])
            self.pin_m2(c, gnd_pin[0], gnd_pin[1], "gnd")
            self.faces["gnd"] = gnd_pin
            open(os.path.join(OUT, "summary_gnd_layer.txt"), "w").write(
                "parent_gnd=M4\n"
                "via=Metal2→Metal4 at gnd faces in south gaps only\n"
                "leaf_M4=MIM via pads inside ref/caps only; parent M4 in gaps\n"
                "signals=M2/M3 [decisions 2026-12-10]\n"
            )

        if self.has("vin"):
            # West trunk outside leaves; exit each face west then join.
            x_vin = min(bb.left for bb, _ in self._placed.values()) - 6.0
            for pt, bb in ((ap["vin"], bb_amp), (pp["vin"], bb_pass)):
                self._m2_h(c, pt[0], x_vin, pt[1])
            vin_y = 0.5 * (ap["vin"][1] + pp["vin"][1])
            self._m2_v(c, x_vin, ap["vin"][1], pp["vin"][1])
            self.pin_m2(c, x_vin - 2.0, vin_y, "vin")
            self._m2_h(c, x_vin - 2.0, x_vin, vin_y)
            self.faces["vin"] = (x_vin - 2.0, vin_y)

        if self.has("vout"):
            # North spine above every leaf — no vertical through cells.
            # East leaves go straight up to the spine at face X (no mid-height
            # east jog: that H at caps.top+gap/2 crossed mid's M2 drop →
            # mid|vout) [TOOL net tracer]. West leaves (pass under cout) still
            # stub into the local gap then up at face X.
            y_vout = max(bb.top for bb, _ in self._placed.values()) + 6.0
            x_e = max(bb.right for bb, _ in self._placed.values()) + 6.0
            vouts = [
                (pp["vout"], bb_pass), (rp["vout"], bb_rf),
                (kp["vout"], bb_caps), (cp["vout"], bb_cout),
            ]
            x_amp_mid = 0.5 * (bb_amp.left + bb_amp.right)
            for (vx, vy), bb in vouts:
                if vx >= x_amp_mid:
                    self._m2_v(c, vx, vy, y_vout)
                else:
                    y_gap = min(bb.top + 0.5 * LEAF_GAP_UM, y_vout)
                    self._m2_v(c, vx, vy, y_gap)
                    self._m2_v(c, vx, y_gap, y_vout)
            self._m2_h(c, min(p[0] for p, _ in vouts), x_e, y_vout)
            vout_pin = (0.5 * (min(p[0] for p, _ in vouts) + x_e),
                        y_vout + 3.0)
            self._m2_v(c, vout_pin[0], y_vout, vout_pin[1])
            self.pin_m2(c, vout_pin[0], vout_pin[1], "vout")
            self.faces["vout"] = vout_pin

        if self.has("enables"):
            # East of tg only — stay in the gap west of amp, not through amp.
            en_x = min(bb_amp.left, bb_pass.left) - 4.0
            en_x = max(en_x, max(bb_tg.right, bb_ref.right) + 2.0)
            for name in ("en_bp", "en_bpb"):
                self._m2_h(c, tp[name][0], en_x, tp[name][1])
                self.pin_m2(c, en_x, tp[name][1], name)
                self.faces[name] = (en_x, tp[name][1])

        if self.has("bias"):
            # tg and ref overlap in X; only a Y-gap. Never vertical inside tg
            # X-span or across parent en_bp stub (en_bp|nref0|vref) [TOOL].
            # Exit east past enables pins, jog in the Y-gap, then to ref.
            en_xmax = max(
                self.faces.get("en_bp", (bb_tg.right,))[0],
                self.faces.get("en_bpb", (bb_tg.right,))[0],
                bb_tg.right,
            )
            x_east_tg = en_xmax + 4.0
            # Stay above tg and clear of ref's gnd south-gap stubs
            # (mid-gap Y shorted gnd|nref0 at LEAF_GAP=10) [TOOL].
            y_gap_tr = bb_tg.top + 2.0
            assert y_gap_tr < bb_ref.bottom - 0.5 * LEAF_GAP_UM - 1.0
            x_w = bb_tg.left - 4.0
            # nref0 — horizontal at face Y (below en_bp bus) past en stubs
            self._m2_h(c, tp["nref0"][0], x_east_tg, tp["nref0"][1])
            self._m2_v(c, x_east_tg, tp["nref0"][1], y_gap_tr)
            self._m2_h(c, x_east_tg, ep["nref0"][0], y_gap_tr)
            self._m2_v(c, ep["nref0"][0], y_gap_tr, ep["nref0"][1])
            nref_x = min(bb_ref.left, bb_tg.left) - 6.0
            self._m2_h(c, ep["nref0"][0], nref_x, ep["nref0"][1])
            self.pin_m2(c, nref_x - 2.0, ep["nref0"][1], "nref0")
            self._m2_h(c, nref_x - 2.0, nref_x, ep["nref0"][1])
            self.faces["nref0"] = (nref_x - 2.0, ep["nref0"][1])

            # vref on M3: east past every leaf (and past gnd east trunk) at
            # face Y, then north — never beside the gnd west trunk (that
            # ladder shorted gnd|vref) [TOOL net tracer].
            x_gnd_e = max(bb.right for bb, _ in self._placed.values()) + 6.0
            x_ve = x_gnd_e + 3.0
            y_above = max(bb_ref.top, bb_amp.top) + 4.0
            self._via23_at(c, vs23, tp["vref"][0], tp["vref"][1])
            self._m3_h(c, tp["vref"][0], x_ve, tp["vref"][1])
            self._m3_v(c, x_ve, tp["vref"][1], y_above)
            self._via23_at(c, vs23, ep["vref"][0], ep["vref"][1])
            self._m3_v(c, ep["vref"][0], ep["vref"][1], y_above)
            self._m3_h(c, ep["vref"][0], x_ve, y_above)
            x_ae = bb_amp.right + 4.0
            self._via23_at(c, vs23, ap["vref"][0], ap["vref"][1])
            self._m3_h(c, ap["vref"][0], x_ae, ap["vref"][1])
            self._m3_v(c, x_ae, ap["vref"][1], y_above)
            self._m3_h(c, x_ae, x_ve, y_above)
            open(os.path.join(OUT, "summary_bias_merge_cause.txt"), "w").write(
                "cause=M2 through tg en_bp; M3 beside gnd west trunk; "
                "fix=nref0 east M2 + vref M3 east of gnd trunk then "
                "above [TOOL net tracer]\n"
            )

        if self.has("amp"):
            # East-gap rails + layer split [TOOL net tracer]:
            # vref M3 spine at amp.right+4; mid M3 rail further east.
            x_vref_m3 = bb_amp.right + 4.0
            x_mid_m3 = bb_amp.right + 7.0
            x_vg_rail = bb_rf.left - 2.0
            assert x_mid_m3 - x_vref_m3 >= 2.5
            assert abs(x_vg_rail - x_mid_m3) >= 0.8

            # vg: amp east → vg rail → amp/pass gap *below* pass.gnd via Y.
            y_gnd_pass = bb_pass.bottom - 0.5 * LEAF_GAP_UM
            y_vg_gap = bb_amp.top + 2.0
            assert y_vg_gap < y_gnd_pass - 1.0
            assert y_vg_gap < bb_pass.bottom
            self._m2_h(c, ap["vg"][0], x_vg_rail, ap["vg"][1])
            self._m2_v(c, x_vg_rail, ap["vg"][1], y_vg_gap)
            self._m2_h(c, x_vg_rail, pp["vg"][0], y_vg_gap)
            self._m2_v(c, pp["vg"][0], y_vg_gap, pp["vg"][1])

            # ncg: M3 bridge over caps.vout M2 north column.
            y_ncg = bb_caps.top + 2.0
            self._m2_v(c, ap["ncg"][0], ap["ncg"][1], y_ncg)
            self._via23_at(c, vs23, ap["ncg"][0], y_ncg)
            self._m3_h(c, ap["ncg"][0], kp["ncg"][0], y_ncg)
            self._via23_at(c, vs23, kp["ncg"][0], y_ncg)
            self._m2_v(c, kp["ncg"][0], y_ncg, kp["ncg"][1])

            # mid on M3 under rf (below gnd via Y); rail east of vref spine
            # so via/M3 pad does not clip vref (mid|vref) [TOOL].
            y_gnd_rf = bb_rf.bottom - 0.5 * LEAF_GAP_UM
            y_mid_south = y_gnd_rf - 3.5
            self._m2_h(c, ap["mid"][0], x_mid_m3, ap["mid"][1])
            self._via23_at(c, vs23, x_mid_m3, ap["mid"][1])
            self._m3_v(c, x_mid_m3, ap["mid"][1], y_mid_south)
            self._m3_h(c, x_mid_m3, rp["mid"][0], y_mid_south)
            self._m3_v(c, rp["mid"][0], y_mid_south, rp["mid"][1])
            self._via23_at(c, vs23, rp["mid"][0], rp["mid"][1])
            open(os.path.join(OUT, "summary_amp_merge_cause.txt"), "w").write(
                "cause=vg at pass.gnd Y; mid M2×vg rail; mid M3 via at "
                f"vref spine x={x_vref_m3}\n"
                f"fix=vg Y below gnd; mid M3 at x={x_mid_m3}; ncg M3 "
                "[TOOL net tracer]\n"
            )

        if self.has("feedback"):
            # amp.mid already on M3 rail at amp.right+7 (amp step). Continue
            # that M3 south to the amp/caps gap, bridge over caps.vout M2,
            # drop to caps.mid. Do not add a new M2 vertical (it crossed vg).
            x_mid_m3 = bb_amp.right + 7.0
            y_mid = bb_amp.bottom - 2.0
            assert y_mid > bb_caps.top + 3.0  # clear of ncg M3 at caps.top+2
            self._m3_v(c, x_mid_m3, ap["mid"][1], y_mid)
            self._m3_h(c, x_mid_m3, kp["mid"][0], y_mid)
            self._via23_at(c, vs23, kp["mid"][0], y_mid)
            self._m2_v(c, kp["mid"][0], y_mid, kp["mid"][1])

        if self.has("caps"):
            pass

        assert self._parent_via12 == 0
        bb = c.bbox().to_dtype(self.ly.dbu)
        self.say(f"faces={self.faces}")
        self.say(f"bbox={bb}")
        return c.cell_index()

    def write_cell(self, name, cid):
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice(self):
        text = f"""* P2.7.4 vr_lo assembled from leaves [SCH]
.subckt vr_lo vin vout nref0 en_bp en_bpb gnd
Rrref nref0 vref gnd rhigh w={RREF_W} l=21.595u ps={RREF_PS} b={RREF_BENDS} m=1
Ccref vref gnd cap_cmim w=5.71u l=5.71u m=1
Mmn_bp nref0 en_bp vref gnd sg13_lv_nmos w=10u l=0.13u m=1
Mmp_bp nref0 en_bpb vref vref sg13_lv_pmos w=10u l=0.13u m=1
Mmpib nb vref vin vin sg13_lv_pmos w=40u l=1u m=1
Mmb nb nb gnd gnd sg13_lv_nmos w=4u l=2u m=1
Mmt t nb gnd gnd sg13_lv_nmos w=8u l=2u m=1
Mm1 d1 mid t gnd sg13_lv_nmos w=400u l=2u m=1
Mm2 vg vref t gnd sg13_lv_nmos w=400u l=2u m=1
Mm3 d1 d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Mm4 vg d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Rrz vg ncg gnd rhigh w=0.5u l={RZ_L} ps=0u b=0 m=1
Mmp vout vg vin vin sg13_lv_pmos w=200u l=0.13u m=1
Rrf1 vout mid gnd rhigh w=0.5u l=4.635u ps=0.18u b={RF_BENDS} m=1
Rrf2 mid gnd gnd rhigh w=0.5u l=4.635u ps=0.18u b={RF_BENDS} m=1
Ccfb vout mid cap_cmim w=8.10u l=8.10u m=1
Ccg ncg gnd cap_cmim w=14.08u l=14.08u m=1
"""
        for i in range(N_COUT):
            text += (
                f"Cxout{i} vout gnd sg13_moscap_n "
                f"w={MOS_CAP_WL} l={MOS_CAP_WL} m=1\n"
            )
        text += ".ends\n"
        open(os.path.join(OUT, "vr_lo.spice"), "w").write(text)


def _assembly_guard(gds_path):
    ly = pya.Layout()
    ly.read(gds_path)
    top = ly.top_cell()
    via = ly.layer(19, 0)
    m1 = ly.layer(8, 0)
    parent_vias = 0
    for inst in top.each_inst():
        ch = ly.cell(inst.cell_index)
        nm = ch.name.lower()
        if "via" in nm and "stack" in nm:
            if any(True for _ in ch.shapes(via).each()):
                parent_vias += 1
    for _ in top.shapes(via).each():
        parent_vias += 1
    parent_m1 = sum(1 for _ in top.shapes(m1).each())
    report = (
        f"parent_via12_or_via_shapes={parent_vias}\n"
        f"parent_m1_shapes={parent_m1}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\n"
    )
    open(os.path.join(OUT, "summary_vr_lo_assembly_guard.txt"), "w").write(report)
    print(report, end="")
    return parent_vias == 0 and parent_m1 == 0


def _named_merges(ext_path: str) -> list[str]:
    """Return merged named-net tokens from extract SUBCKT ports (e.g. gnd|vin)."""
    if not os.path.exists(ext_path):
        return ["<no extract>"]
    txt = open(ext_path, errors="ignore").read()
    m = re.search(r"\.SUBCKT\s+\S+(.*?)(?=\n[A-Z*.])", txt, re.S | re.I)
    if not m:
        found = sorted(set(re.findall(
            r"\b([A-Za-z][\w]*(?:\|[A-Za-z][\w]*)+)\b", txt)))
        return [f for f in found if not f.startswith("$")]
    ports = re.findall(r"[A-Za-z0-9_$.|]+", m.group(1))
    return sorted({p for p in ports if "|" in p and not p.startswith("$")})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--until", default="caps",
        help=f"join groups through this one; one of {NET_GROUPS}")
    args = ap.parse_args()
    joined = groups_until(args.until)
    step = args.until

    b = B(joined)
    cid = b.build_vr_lo()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo", cid)
    open(os.path.join(OUT, "summary_build_vr_lo.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\njoined={'+'.join(joined)}\n"
        f"assembled_from_leaves=True\n")
    open(os.path.join(HERE, "build_log_assemble.txt"), "w").write(
        "\n".join(b.log) + "\n")
    guard_ok = _assembly_guard(gds)

    # Merge check first (extract with group labels).
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo"])

    ext = os.path.join(OUT, "lvs_vr_lo", "vr_lo_extracted.cir")
    merges = _named_merges(ext)
    merge_ok = len(merges) == 0

    # Full unique LVS only required when all groups joined. Strip internal
    # net labels so extract ports match the hierarchical sch, then re-prove.
    full = joined == list(NET_GROUPS)
    if full and merge_ok:
        ly = pya.Layout()
        ly.read(gds)
        top = ly.top_cell()

        def _strip_to_top(cell):
            for li in ly.layer_indices():
                info = ly.get_info(li)
                if info.layer == 63 or info.datatype != 25:
                    continue
                for s in list(cell.shapes(li).each()):
                    if s.is_text() and s.text.string not in _TOP_PORTS:
                        cell.shapes(li).erase(s)
            for inst in cell.each_inst():
                ch = ly.cell(inst.cell_index)
                if ch.name.startswith("vr_lo"):
                    _strip_to_top(ch)

        _strip_to_top(top)
        ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        open(os.path.join(OUT, "summary_full_lvs_labels.txt"), "w").write(
            f"stripped_to_top_ports={sorted(_TOP_PORTS)}\n"
            "reason=internal labels became extract ports [TOOL LVS]\n"
        )
        rc = subprocess.call(
            [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
             "--cell", "vr_lo"])

    prov = open(os.path.join(OUT, "summary_prove_vr_lo.txt"), errors="ignore").read()
    drc_ok = "drc_clean=True" in prov
    kl_ok = "klayout=True" in prov
    ng_ok = "netgen=True" in prov
    lvs_ok = (kl_ok and ng_ok) if full else merge_ok

    row = (
        f"step={step}\njoined={'+'.join(joined)}\n"
        f"area_mm2={area:.4f}\n"
        f"drc_clean={drc_ok}\nguard_ok={guard_ok}\n"
        f"named_merges={merges}\nmerge_ok={merge_ok}\n"
        f"klayout={kl_ok} netgen={ng_ok}\n"
        f"full_groups={full}\n"
        f"PASS={drc_ok and guard_ok and lvs_ok}\n"
    )
    open(os.path.join(OUT, f"summary_join_{step}.txt"), "w").write(row)
    open(os.path.join(OUT, "summary_vr_lo_layout.txt"), "w").write(
        f"VR_LO assembled until {step} [GDS]\n{row}")
    print(row, end="")

    # Append to cumulative table
    table = os.path.join(OUT, "summary_join_table.txt")
    with open(table, "a") as fh:
        fh.write(
            f"{step}\t{area:.4f}\t{drc_ok}\t{guard_ok}\t"
            f"{merge_ok}\t{merges}\t{kl_ok}\t{ng_ok}\n"
        )

    return 0 if (drc_ok and guard_ok and lvs_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
