#!/usr/bin/env python3
"""Assemble VR_LO from proven M2-face leaves [join rule / pin plan].

Join rule [decisions 2026-12-10]: parent M2/M3 only, no Via12, no parent M1;
leaves gapped (LEAF_GAP_UM), not abutted. Net groups in order:
gnd → vin → enables → nref0/vref → mid/vg/ncg → pass/feedback → caps/cout.
"""
from __future__ import annotations

import gzip
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

LEAF_GAP_UM = 10.0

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

# Top-level ports only — strip leaf-internal pin texts for netgen [TOOL].
_TOP_PORTS = frozenset({"vin", "vout", "nref0", "en_bp", "en_bpb", "gnd"})


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self._parent_via12 = 0
        self._placed = {}  # name -> (bb, faces_abs)

    def _via12(self, c, vs12, x, y):
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def _strip_non_top_labels(self, cell):
        pin_layers = []
        for li in self.ly.layer_indices():
            info = self.ly.get_info(li)
            if info.datatype == 25 or info.layer == 63:
                # keep TEXT-63 SUB on cout; strip only metal pin texts
                if info.layer == 63:
                    continue
                pin_layers.append(li)
        for li in pin_layers:
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in _TOP_PORTS:
                    cell.shapes(li).erase(s)

    def _import(self, name, builder_cls, build_meth):
        lb = builder_cls()
        cid_tmp = getattr(lb, build_meth)()
        src = lb.ly.cell(cid_tmp)
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_non_top_labels(cell)
        return cell, dict(lb.faces)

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

    def _via23_at(self, c, vs23, x, y):
        self._via23_place(c, vs23, x, y)

    def build_vr_lo(self):
        c = self.ly.create_cell("vr_lo")
        gap = LEAF_GAP_UM
        self._via23_pts = []
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.say(f"LEAF_GAP_UM={gap}")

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

        # ---- Placement (pin plan) [HAND] ----
        # Amp as the large centre block.
        x_amp, y_amp = 80.0 - abb.left, 120.0 - abb.bottom
        bb_amp, _ = self.place(c, amp_c.cell_index(), x_amp, y_amp)
        ap = {k: face(af, k, x_amp, y_amp) for k in af}

        # Pass north of amp: align pass.vg (S) under amp.vg corridor via jog
        # Place pass so its south clears amp top by gap; X so vin west aligns.
        x_pass = ap["vin"][0] - pf["vin"][0]
        y_pass = (bb_amp.top + gap) - pbb.bottom
        bb_pass, _ = self.place(c, pass_c.cell_index(), x_pass, y_pass)
        pp = {k: face(pf, k, x_pass, y_pass) for k in pf}

        # Cout north of pass: gnd S near pass top / vout N as top pin
        x_cout = bb_pass.left - obb.left
        y_cout = (bb_pass.top + gap) - obb.bottom
        bb_cout, _ = self.place(c, cout_c.cell_index(), x_cout, y_cout)
        cp = {k: face(cof, k, x_cout, y_cout) for k in cof}

        # Rf east of amp: mid E ← amp mid E
        x_rf = (bb_amp.right + gap) - fbb.left
        y_rf = ap["mid"][1] - rff["mid"][1]
        bb_rf, _ = self.place(c, rf_c.cell_index(), x_rf, y_rf)
        rp = {k: face(rff, k, x_rf, y_rf) for k in rff}

        # Caps south of rf / east of amp: ncg N ← amp ncg; mid N ← mid
        x_caps = (bb_amp.right + gap) - cbb.left
        y_caps = (min(bb_rf.bottom, bb_amp.bottom) - gap) - cbb.top
        # Prefer ncg alignment
        y_caps = ap["ncg"][1] - cf["ncg"][1] - (cf["ncg"][1] - cbb.bottom) * 0
        # Place so caps north faces sit just below amp/rf with gap
        y_caps = (min(bb_amp.bottom, bb_rf.bottom) - gap) - cbb.top
        bb_caps, _ = self.place(c, caps_c.cell_index(), x_caps, y_caps)
        kp = {k: face(cf, k, x_caps, y_caps) for k in cf}

        # Ref west of amp: vref E → amp vref
        x_ref = (bb_amp.left - gap) - rbb.right
        y_ref = ap["vref"][1] - rf_["vref"][1]
        bb_ref, _ = self.place(c, ref_c.cell_index(), x_ref, y_ref)
        ep = {k: face(rf_, k, x_ref, y_ref) for k in rf_}

        # Tg south of ref: nref0/vref N → ref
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

        # Guard: no bbox overlap
        names = list(self._placed.items())
        for i, (na, (ba, _)) in enumerate(names):
            for nb, (bb, _) in names[i + 1:]:
                hit = not (ba.right < bb.left or ba.left > bb.right
                           or ba.top < bb.bottom or ba.bottom > bb.top)
                assert not hit, f"overlap {na}/{nb}: {ba} vs {bb}"

        # ---- Net group joins (M2/M3 only) ----
        # 1) gnd: M3 south rail — Via23 at each leaf gnd M2 face
        gnds = [pp["gnd"], ap["gnd"], rp["gnd"], kp["gnd"], ep["gnd"],
                tp["gnd"], cp["gnd"]]
        y_gnd = min(p[1] for p in gnds) - 4.0
        for gx, gy in gnds:
            self._via23_at(c, vs23, gx, gy)
            self._m3_v(c, gx, gy, y_gnd)
        x_g0 = min(p[0] for p in gnds) - 2.0
        x_g1 = max(p[0] for p in gnds) + 2.0
        self._m3_h(c, x_g0, x_g1, y_gnd)
        gnd_pin = (0.5 * (x_g0 + x_g1), y_gnd - 3.0)
        self._m3_v(c, gnd_pin[0], y_gnd, gnd_pin[1])
        self._via23_at(c, vs23, gnd_pin[0], gnd_pin[1])
        self.pin_m2(c, gnd_pin[0], gnd_pin[1], "gnd")
        self.faces["gnd"] = gnd_pin

        # 2) vin: M2 west channel — amp + pass
        x_vin = min(ap["vin"][0], pp["vin"][0]) - 6.0
        for pt in (ap["vin"], pp["vin"]):
            self._m2_h(c, pt[0], x_vin, pt[1])
            self._m2_v(c, x_vin, pt[1], 0.5 * (ap["vin"][1] + pp["vin"][1]))
        vin_y = 0.5 * (ap["vin"][1] + pp["vin"][1])
        self.pin_m2(c, x_vin - 2.0, vin_y, "vin")
        self._m2_h(c, x_vin - 2.0, x_vin, vin_y)
        self.faces["vin"] = (x_vin - 2.0, vin_y)

        # 3) enables: tg east faces → top pins
        en_x = max(bb_tg.right, bb_ref.right, bb_amp.left) + 8.0
        for name in ("en_bp", "en_bpb"):
            self._m2_h(c, tp[name][0], en_x, tp[name][1])
            self.pin_m2(c, en_x + 2.0, tp[name][1], name)
            self._m2_h(c, en_x, en_x + 2.0, tp[name][1])
            self.faces[name] = (en_x + 2.0, tp[name][1])

        # 4) nref0: tg N ↔ ref W / top
        self._gap_stub_m2(c, tp["nref0"], ep["nref0"])
        nref_x = min(bb_ref.left, bb_tg.left) - 6.0
        self._m2_h(c, ep["nref0"][0], nref_x, ep["nref0"][1])
        self.pin_m2(c, nref_x - 2.0, ep["nref0"][1], "nref0")
        self._m2_h(c, nref_x - 2.0, nref_x, ep["nref0"][1])
        self.faces["nref0"] = (nref_x - 2.0, ep["nref0"][1])

        # vref: tg N ↔ ref E ↔ amp E (M3 east of amp to clear)
        self._gap_stub_m2(c, tp["vref"], ep["vref"])
        # ref vref to amp vref: jog via M3 corridor north of ref
        self._via23_at(c, vs23, ep["vref"][0], ep["vref"][1])
        self._via23_at(c, vs23, ap["vref"][0], ap["vref"][1])
        y_v = max(ep["vref"][1], ap["vref"][1]) + 4.0
        self._m3_v(c, ep["vref"][0], ep["vref"][1], y_v)
        self._m3_v(c, ap["vref"][0], ap["vref"][1], y_v)
        self._m3_h(c, ep["vref"][0], ap["vref"][0], y_v)

        # 5) mid: amp E ↔ rf E ↔ caps N
        self._gap_stub_m2(c, ap["mid"], rp["mid"])
        # caps mid north to a jog toward rf/amp mid
        mid_meet_x = max(ap["mid"][0], rp["mid"][0]) + 3.0
        self._m2_h(c, ap["mid"][0], mid_meet_x, ap["mid"][1])
        self._m2_v(c, mid_meet_x, ap["mid"][1], kp["mid"][1])
        self._m2_h(c, mid_meet_x, kp["mid"][0], kp["mid"][1])

        # vg: amp E ↔ pass S (Manhattan)
        self._gap_stub_m2(c, ap["vg"], pp["vg"])

        # ncg: amp S ↔ caps N
        self._gap_stub_m2(c, ap["ncg"], kp["ncg"])

        # 6) vout: pass E ↔ rf N ↔ caps N ↔ cout N → top pin
        # Collect on M2 north spine
        y_vout = max(bb_cout.top, bb_pass.top, bb_rf.top) + 6.0
        vouts = [pp["vout"], rp["vout"], kp["vout"], cp["vout"]]
        for vx, vy in vouts:
            self._m2_v(c, vx, vy, y_vout)
        x_v0 = min(p[0] for p in vouts) - 2.0
        x_v1 = max(p[0] for p in vouts) + 2.0
        self._m2_h(c, x_v0, x_v1, y_vout)
        vout_pin = (0.5 * (x_v0 + x_v1), y_vout + 3.0)
        self._m2_v(c, vout_pin[0], y_vout, vout_pin[1])
        self.pin_m2(c, vout_pin[0], vout_pin[1], "vout")
        self.faces["vout"] = vout_pin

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
        # Hierarchical schematic matching leaf schs [SCH]
        text = f"""* P2.7.4 vr_lo assembled from leaves [SCH]
.subckt vr_lo vin vout nref0 en_bp en_bpb gnd
* ref
Rrref nref0 vref gnd rhigh w={RREF_W} l={RREF_L} ps={RREF_PS} b={RREF_BENDS} m=1
Ccref vref gnd cap_cmim w=5.71u l=5.71u m=1
* tg
Mmn_bp nref0 en_bp vref gnd sg13_lv_nmos w=10u l=0.13u m=1
Mmp_bp nref0 en_bpb vref vref sg13_lv_pmos w=10u l=0.13u m=1
* amp
Mmpib nb vref vin vin sg13_lv_pmos w=40u l=1u m=1
Mmb nb nb gnd gnd sg13_lv_nmos w=4u l=2u m=1
Mmt t nb gnd gnd sg13_lv_nmos w=8u l=2u m=1
Mm1 d1 mid t gnd sg13_lv_nmos w=400u l=2u m=1
Mm2 vg vref t gnd sg13_lv_nmos w=400u l=2u m=1
Mm3 d1 d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Mm4 vg d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Rrz vg ncg gnd rhigh w=0.5u l={RZ_L} ps=0u b=0 m=1
* pass
Mmp vout vg vin vin sg13_lv_pmos w=200u l=0.13u m=1
* rf (L synced from extract when proven)
Rrf1 vout mid gnd rhigh w=0.5u l=4.635u ps=0.18u b={RF_BENDS} m=1
Rrf2 mid gnd gnd rhigh w=0.5u l=4.635u ps=0.18u b={RF_BENDS} m=1
* caps
Ccfb vout mid cap_cmim w=8.10u l=8.10u m=1
Ccg ncg gnd cap_cmim w=14.08u l=14.08u m=1
* cout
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


def main():
    b = B()
    cid = b.build_vr_lo()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo", cid)
    open(os.path.join(OUT, "summary_build_vr_lo.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\nassembled_from_leaves=True\n")
    open(os.path.join(HERE, "build_log_assemble.txt"), "w").write(
        "\n".join(b.log) + "\n")
    guard_ok = _assembly_guard(gds)
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo"])
    open(os.path.join(OUT, "summary_vr_lo_layout.txt"), "w").write(
        f"VR_LO assembled from leaves [GDS]\narea_mm2={area:.4f}\n"
        f"bbox={bb}\nfaces={b.faces}\nLEAF_GAP_UM={LEAF_GAP_UM}\n"
        f"guard_ok={guard_ok}\nsee summary_prove_vr_lo.txt\n")
    return 0 if (rc == 0 and guard_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
