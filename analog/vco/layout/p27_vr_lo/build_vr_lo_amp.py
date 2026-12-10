#!/usr/bin/env python3
"""vr_lo_amp — assemble proven pair + loads + tail + Rz [join rule].

Join rule [decisions 2026-12-10 amp leaves; join rule]:
- leaves expose signal pins on M2 (Via12 inside leaf, clear of ring);
- parent uses M2 / M3 only — no Via12;
- leaves placed with a gap (LEAF_GAP_UM), not abutted.

Vertical stack: loads above pair (d1/vg), pair above tail (t).
Pins: vin W M2; mid/vref/vg E M2; ncg S M2; gnd S M2.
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

# Gap between leaf bboxes [HAND / decisions join rule].
LEAF_GAP_UM = 10.0

sys.path.insert(0, HERE)
from build_vr_lo import B as Base, RZ_L  # noqa: E402
from build_vr_lo_amp_pair import B as PairB  # noqa: E402
from build_vr_lo_amp_loads import B as LoadsB  # noqa: E402
from build_vr_lo_amp_tail import B as TailB  # noqa: E402
import pya  # noqa: E402


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self._parent_via12 = 0
        self._child_rings = []  # list of (name, ox0, oy0, ox1, oy1) approx from bbox

    # Amp top ports only — leaf pin labels on internal nets (d1/t/nb) become
    # extra extracted ports and break netgen pin matching [TOOL].
    _AMP_PORTS = frozenset({"gnd", "mid", "ncg", "vg", "vin", "vref"})

    def _strip_internal_pin_labels(self, cell):
        """Remove pin TEXT for nets that are not amp ports (keep metal).

        Only the leaf top cell — do not touch shared PCells.
        """
        pin_layers = []
        for li in self.ly.layer_indices():
            info = self.ly.get_info(li)
            if info.datatype == 25 or info.layer == 63:
                pin_layers.append(li)
        for li in pin_layers:
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in self._AMP_PORTS:
                    cell.shapes(li).erase(s)

    def _import_leaf(self, name, builder_cls):
        lb = builder_cls()
        cid_tmp = lb.build()
        src = lb.ly.cell(cid_tmp)
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_internal_pin_labels(cell)
        return cell, dict(lb.faces)

    def _gap_stub_m2(self, c, a, b):
        """Manhattan M2 stub between two M2 face pins — no Via12 [join rule].

        Never fill the bounding rectangle: misaligned faces (e.g. pair vg vs
        loads vg) would short every net under that rectangle [TOOL].
        """
        ax, ay = a
        bx, by = b
        hw, hh = 0.30, 0.20
        if abs(ax - bx) < 0.05:
            # vertical
            self.box_m2(c, ax - hw, min(ay, by) - 0.10,
                        ax + hw, max(ay, by) + 0.40)
        elif abs(ay - by) < 0.05:
            # horizontal
            self.box_m2(c, min(ax, bx) - hw, ay - hh,
                        max(ax, bx) + hw, ay + hh + 0.25)
        else:
            # Jog in the gap mid-Y so the horizontal run stays off both leaves
            yj = 0.5 * (ay + by)
            self.box_m2(c, ax - hw, min(ay, yj) - 0.10,
                        ax + hw, max(ay, yj) + 0.40)
            self.box_m2(c, min(ax, bx) - hw, yj - hh,
                        max(ax, bx) + hw, yj + hh + 0.25)
            self.box_m2(c, bx - hw, min(by, yj) - 0.10,
                        bx + hw, max(by, yj) + 0.40)

    def _to_bus_m2(self, c, pt, x_bus):
        self.box_m2(c, min(pt[0], x_bus) - 0.30, pt[1] - 0.20,
                    max(pt[0], x_bus) + 0.30, pt[1] + 0.45)

    def _via12(self, c, vs12, x, y):
        """Parent must not place Via12 [join rule]. Count and refuse."""
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def build_vr_lo_amp(self):
        c = self.ly.create_cell("vr_lo_amp")
        nog = {"guardRingType": "none"}
        gap = LEAF_GAP_UM
        self.say(f"LEAF_GAP_UM={gap}")

        pair_cell, pf = self._import_leaf("vr_lo_amp_pair", PairB)
        loads_cell, lf = self._import_leaf("vr_lo_amp_loads", LoadsB)
        tail_cell, tf = self._import_leaf("vr_lo_amp_tail", TailB)
        pbb = pair_cell.bbox().to_dtype(self.ly.dbu)
        lbb = loads_cell.bbox().to_dtype(self.ly.dbu)
        tbb = tail_cell.bbox().to_dtype(self.ly.dbu)

        def face(faces, key, xo, yo):
            return (xo + faces[key][0], yo + faces[key][1])

        x_pair, y_pair = 40.0 - pbb.left, 100.0 - pbb.bottom
        bb_pair, _ = self.place(c, pair_cell.cell_index(), x_pair, y_pair)
        pp = {k: face(pf, k, x_pair, y_pair) for k in pf}

        # Bbox gap (not face gap): room for M2 stubs clear of both rings
        x_loads = pp["d1"][0] - lf["d1"][0]
        y_loads = (bb_pair.top + gap) - lbb.bottom
        bb_loads, _ = self.place(c, loads_cell.cell_index(), x_loads, y_loads)
        lp = {k: face(lf, k, x_loads, y_loads) for k in lf}

        x_tail = pp["t"][0] - tf["t"][0]
        y_tail = (bb_pair.bottom - gap) - tbb.top
        bb_tail, _ = self.place(c, tail_cell.cell_index(), x_tail, y_tail)
        tp = {k: face(tf, k, x_tail, y_tail) for k in tf}

        # Guard: leaf bboxes must not touch (gap enforced)
        for a, b, na, nb in (
            (bb_pair, bb_loads, "pair", "loads"),
            (bb_pair, bb_tail, "pair", "tail"),
        ):
            # vertical separation
            if a.top < b.bottom:
                sep = b.bottom - a.top
            elif b.top < a.bottom:
                sep = a.bottom - b.top
            else:
                sep = -1.0
            assert sep >= gap - 0.05, f"{na}/{nb} sep={sep} < gap={gap}"

        self.say(f"pair={bb_pair} loads={bb_loads} tail={bb_tail}")
        self.say(f"d1 stub {pp['d1']}->{lp['d1']} "
                 f"sep={abs(pp['d1'][1]-lp['d1'][1]):.2f}")
        self.say(f"t stub {pp['t']}->{tp['t']} "
                 f"sep={abs(pp['t'][1]-tp['t'][1]):.2f}")

        # Face joins on M2 only (signal faces)
        self._gap_stub_m2(c, pp["d1"], lp["d1"])
        self._gap_stub_m2(c, pp["vg"], lp["vg"])
        # Rz east of ALL leaf bboxes — not only loads. Placing east of loads alone
        # left Rz over the wide pair north gnd ring; Rz M1 stub shorted ncg|gnd
        # [TOOL; prove-alone PASS → short in join].
        rz_cell, rz_faces = self._build_rz_leaf()
        self._strip_internal_pin_labels(rz_cell)
        rzbb = rz_cell.bbox().to_dtype(self.ly.dbu)
        x_rz = (max(bb_loads.right, bb_pair.right, bb_tail.right) + gap
                - rzbb.left)
        y_rz = lp["vg"][1] - rz_faces["vg"][1]
        bb_rz, _ = self.place(c, rz_cell.cell_index(), x_rz, y_rz)
        rp = {k: face(rz_faces, k, x_rz, y_rz) for k in rz_faces}
        # Guard: Rz bbox must not overlap pair/loads/tail (ring M1 clear)
        for other, name in (
            (bb_pair, "pair"), (bb_loads, "loads"), (bb_tail, "tail"),
        ):
            overlap = not (bb_rz.right < other.left or bb_rz.left > other.right
                           or bb_rz.top < other.bottom
                           or bb_rz.bottom > other.top)
            assert not overlap, f"rz overlaps {name}: {bb_rz} vs {other}"
        self._gap_stub_m2(c, lp["vg"], rp["vg"])

        # Via23 / M3 for crowded joins (t, mid, ncg) — Via12 still forbidden
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._via23_pts = []

        # t on M3: clears tail vin over-route / rise at M2 [TOOL]
        x_t_jog = max(pp["t"][0], bb_tail.right) + 3.0
        self._via23_place(c, vs23, tp["t"][0], tp["t"][1])
        self._via23_place(c, vs23, pp["t"][0], pp["t"][1])
        self.box_m3(c, min(tp["t"][0], x_t_jog) - 0.30, tp["t"][1] - 0.20,
                    max(tp["t"][0], x_t_jog) + 0.30, tp["t"][1] + 0.45)
        self.box_m3(c, x_t_jog - 0.30, min(tp["t"][1], pp["t"][1]) - 0.10,
                    x_t_jog + 0.30, max(tp["t"][1], pp["t"][1]) + 0.40)
        self.box_m3(c, min(pp["t"][0], x_t_jog) - 0.30, pp["t"][1] - 0.20,
                    max(pp["t"][0], x_t_jog) + 0.30, pp["t"][1] + 0.45)

        x_east = max(bb_pair.right, bb_loads.right, bb_tail.right,
                     bb_rz.right) + 5.0
        x_west = min(bb_pair.left, bb_loads.left, bb_tail.left) - 5.0
        y_bot = min(bb_tail.bottom, bb_pair.bottom, bb_loads.bottom,
                    bb_rz.bottom)
        y_top = max(bb_tail.top, bb_pair.top, bb_loads.top, bb_rz.top)
        y_s1 = y_bot - 3.0
        y_gap_lp = 0.5 * (bb_pair.top + bb_loads.bottom)
        y_gap_pt = 0.5 * (bb_tail.top + bb_pair.bottom)
        east = x_east + 5.0
        y_mid_pin = y_top + 3.0

        # vref east bus (M2)
        for pt in (tp["vref"], pp["vref"]):
            self._to_bus_m2(c, pt, x_east)
        self.box_m2(c, x_east - 0.30,
                    min(tp["vref"][1], pp["vref"][1]) - 0.10,
                    x_east + 0.30,
                    max(tp["vref"][1], pp["vref"][1]) + 0.40)

        # vin: outer west corridor — horizontal at each pin Y to x_vin_outer,
        # vertical only on that outer line (clears mid face) [TOOL].
        x_vin_outer = x_west - 8.0
        y_vin_meet = y_gap_lp
        for pt in (tp["vin"], lp["vin"]):
            self.box_m2(c, min(pt[0], x_vin_outer) - 0.30, pt[1] - 0.20,
                        max(pt[0], x_vin_outer) + 0.30, pt[1] + 0.45)
            self.box_m2(c, x_vin_outer - 0.30, min(pt[1], y_vin_meet) - 0.10,
                        x_vin_outer + 0.30, max(pt[1], y_vin_meet) + 0.40)
        self.pin_m2(c, x_vin_outer, y_vin_meet, "vin")
        self.faces["vin"] = (x_vin_outer, y_vin_meet)

        # gnd on M3: each face drops on its own X to the south rail (no east
        # spine for ncg to cross) [TOOL].
        for gx, gy in (lp["gnd"], pp["gnd"], tp["gnd"]):
            self._via23_place(c, vs23, gx, gy)
            self.box_m3(c, gx - 0.30, min(gy, y_s1) - 0.10,
                        gx + 0.30, max(gy, y_s1) + 0.40)
        x_g0 = min(lp["gnd"][0], pp["gnd"][0], tp["gnd"][0]) - 2.0
        x_g1 = max(lp["gnd"][0], pp["gnd"][0], tp["gnd"][0]) + 2.0
        self.box_m3(c, x_g0, y_s1, x_g1, y_s1 + 0.40)
        gnd_x = 0.5 * (x_g0 + x_g1)
        gnd_y = y_s1 - 2.0
        self.box_m3(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, y_s1 + 0.40)
        self._via23_place(c, vs23, gnd_x, gnd_y)
        self.pin_m2(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        # mid on M3: clears the vin M2 outer corridor [TOOL]
        mx, my = pp["mid"]
        self._via23_place(c, vs23, mx, my)
        self.box_m3(c, mx - 0.30, min(my, y_mid_pin) - 0.10,
                    mx + 0.30, max(my, y_mid_pin) + 0.40)
        self.box_m3(c, min(mx, east) - 0.30, y_mid_pin - 0.20,
                    max(mx, east) + 0.30, y_mid_pin + 0.45)
        self._via23_place(c, vs23, east, y_mid_pin + 0.20)
        self.pin_m2(c, east, y_mid_pin + 0.20, "mid")
        self.faces["mid"] = (east, y_mid_pin + 0.20)

        y_vref_pin = 0.5 * (tp["vref"][1] + pp["vref"][1])
        self.box_m2(c, x_east - 0.30, y_vref_pin - 0.20,
                    east + 0.30, y_vref_pin + 0.45)
        self.pin_m2(c, east, y_vref_pin, "vref")
        self.faces["vref"] = (east, y_vref_pin)

        y_vg_pin = lp["vg"][1]
        self._to_bus_m2(c, lp["vg"], east)
        self.pin_m2(c, east, y_vg_pin, "vg")
        self.faces["vg"] = (east, y_vg_pin)

        ys = sorted([self.faces["mid"][1], self.faces["vref"][1],
                     self.faces["vg"][1]])
        assert ys[1] - ys[0] > 1.5 and ys[2] - ys[1] > 1.5, ys

        # ncg on M2 only: east then south. Via23 on the rz face left an M2 pad
        # that notched (M2.b) against the leaf Via12 enclosure [TOOL].
        ncg_y = y_s1 - 4.0
        x_ncg_east = east + 4.0
        self.box_m2(c, min(rp["ncg"][0], x_ncg_east) - 0.30, rp["ncg"][1] - 0.20,
                    max(rp["ncg"][0], x_ncg_east) + 0.30, rp["ncg"][1] + 0.45)
        self.box_m2(c, x_ncg_east - 0.30, min(rp["ncg"][1], ncg_y) - 0.10,
                    x_ncg_east + 0.30, max(rp["ncg"][1], ncg_y) + 0.40)
        self.pin_m2(c, x_ncg_east, ncg_y, "ncg")
        self.faces["ncg"] = (x_ncg_east, ncg_y)

        assert self._parent_via12 == 0, \
            f"parent placed {self._parent_via12} Via12 [join rule]"

        self.say(f"faces={self.faces}")
        self.say(f"parent_via12={self._parent_via12}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def _build_rz_leaf(self):
        """Tiny leaf: rhigh with M2 face pins; Via12 inside [join rule]."""
        c = self.ly.create_cell("vr_lo_amp_rz")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        rz = self.pcell("rhigh", {
            "w": "0.5u", "l": RZ_L, "b": 0,
            "Calculate": "R", "R": "250", **nog,
        })
        rzloc = self.ly.cell(rz).bbox().to_dtype(self.ly.dbu)
        bb, trz = self.place(c, rz, 2.0 - rzloc.left, 2.0 - rzloc.bottom)
        rza, rzb = self._rhigh_terms(rz, trz)

        def r_ends(a, b):
            ca = 0.5 * (a.bottom + a.top)
            cb = 0.5 * (b.bottom + b.top)
            return (a, b) if ca <= cb else (b, a)

        rz_lo, rz_hi = r_ends(rza, rzb)
        faces = {}
        # Via12 on an M1 stub clear of the rhigh body (Via12 on the terminal
        # shorted ncg to the body/gnd node in amp LVS) [TOOL].
        # M2 stub width matches _via12 enclosure (0.34) so pads merge — a
        # narrower stub left M2.b notches against the via pad [TOOL].
        hw = 0.34
        for term, name, side in (
            (rz_hi, "vg", "north"), (rz_lo, "ncg", "south"),
        ):
            tx = 0.5 * (term.left + term.right)
            ty = 0.5 * (term.bottom + term.top)
            if side == "north":
                vy = term.top + 0.80
                fy = bb.top + 1.5
            else:
                vy = term.bottom - 0.80
                fy = bb.bottom - 1.5
            self.box_m1(c, tx - hw, min(ty, vy) - 0.10,
                        tx + hw, max(ty, vy) + 0.10)
            Base._via12(self, c, vs12, tx, vy)
            self.box_m2(c, tx - hw, min(vy, fy) - 0.10,
                        tx + hw, max(vy, fy) + 0.40)
            self.pin_m2(c, tx, fy, name)
            faces[name] = (tx, fy)
        return c, faces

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
        text = f"""* vr_lo_amp leaf [SCH; ib->mpib; assembled pair/loads/tail]
.subckt vr_lo_amp gnd mid ncg vg vin vref
Mmpib nb vref vin vin sg13_lv_pmos w=40u l=1u m=1
Mmb nb nb gnd gnd sg13_lv_nmos w=4u l=2u m=1
Mmt t nb gnd gnd sg13_lv_nmos w=8u l=2u m=1
Mm1 d1 mid t gnd sg13_lv_nmos w=400u l=2u m=1
Mm2 vg vref t gnd sg13_lv_nmos w=400u l=2u m=1
Mm3 d1 d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Mm4 vg d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Rrz vg ncg gnd rhigh w=0.5u l={RZ_L} ps=0u b=0 m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_amp.spice"), "w").write(text)


def _finger_check():
    gds = os.path.join(OUT, "vr_lo_amp.gds")
    ly = pya.Layout()
    ly.read(gds)
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    nmos_c, pmos_c = [], []

    def walk(cell):
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            name = ch.name.lower()
            xs = set()
            for s in ch.shapes(poly).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(dbu)
                if b.height() < 0.08:
                    continue
                xs.add(round(0.5 * (b.left + b.right), 3))
            if xs:
                if "nmos" in name:
                    nmos_c.append(len(xs))
                elif "pmos" in name:
                    pmos_c.append(len(xs))
            walk(ch)

    walk(ly.top_cell())
    ok = (nmos_c.count(80) >= 2 and nmos_c.count(2) >= 2 and
          pmos_c.count(25) >= 2 and pmos_c.count(4) >= 1)
    open(os.path.join(OUT, "summary_finger_check_vr_lo_amp.txt"), "w").write(
        f"nmos_gate_counts={nmos_c}\npmos_gate_counts={pmos_c}\n"
        f"expect nmos 80,80,2,2 pmos 25,25,4\nPASS={ok}\n")
    print(f"fingers nmos={nmos_c} pmos={pmos_c} PASS={ok}")
    return ok


def _assembly_guard(gds_path):
    """Fail on parent Via12 or parent shape over a child ring [join rule]."""
    ly = pya.Layout()
    ly.read(gds_path)
    top = ly.top_cell()
    via = ly.layer(19, 0)  # Via1 typically; also check via stack cells
    # Count via_stack instances in top (not in children)
    parent_vias = 0
    for inst in top.each_inst():
        ch = ly.cell(inst.cell_index)
        nm = ch.name.lower()
        # Count Via12 stacks only (Metal1→Metal2). Via23 is allowed [join rule].
        if "via" in nm and "stack" in nm:
            # inspect pcell params if present; fallback: Via1 shapes in cell
            has_via1 = any(True for _ in ch.shapes(via).each())
            if has_via1:
                parent_vias += 1
    for s in top.shapes(via).each():
        parent_vias += 1
    # Child rings: look for Cont+Activ in child that is ring-like — approximate
    # by forbidding parent M1 that overlaps child bbox interior except gnd rail
    # (checked loosely: any parent M1 over a child's interior bbox).
    m1 = ly.layer(8, 0)
    parent_m1_over_child = 0
    child_bbs = []
    for inst in top.each_inst():
        ch = ly.cell(inst.cell_index)
        if ch.name.startswith("vr_lo_amp_") and ch.name != "vr_lo_amp":
            bb = ch.bbox().transformed(inst.cplx_trans).to_dtype(ly.dbu)
            child_bbs.append((ch.name, bb))
    for s in top.shapes(m1).each():
        if not s.is_box():
            continue
        b = s.bbox().to_dtype(ly.dbu)
        for name, cb in child_bbs:
            # shrink child bbox slightly to ignore face-edge contact
            inset = 0.5
            if (b.left < cb.right - inset and b.right > cb.left + inset and
                    b.bottom < cb.top - inset and b.top > cb.bottom + inset):
                # allow only near south gnd faces (bottom strip)
                if b.top > cb.bottom + 3.0:
                    parent_m1_over_child += 1
    # Also fail on any parent M1 (parent must be M2/M3 only) [join rule]
    parent_m1 = sum(1 for _ in top.shapes(m1).each())
    report = (
        f"parent_via12_or_via_shapes={parent_vias}\n"
        f"parent_m1_shapes={parent_m1}\n"
        f"parent_m1_over_child_interior={parent_m1_over_child}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\n"
    )
    open(os.path.join(OUT, "summary_amp_assembly_guard.txt"), "w").write(report)
    print(report, end="")
    ok = parent_vias == 0 and parent_m1 == 0 and parent_m1_over_child == 0
    return ok


def main():
    b = B()
    cid = b.build_vr_lo_amp()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_amp", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_amp.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\n")
    open(os.path.join(HERE, "build_log_amp.txt"), "w").write(
        "\n".join(b.log) + "\n")
    guard_ok = _assembly_guard(gds)
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_amp"])
    ok_f = _finger_check()
    open(os.path.join(OUT, "summary_vr_lo_amp_layout.txt"), "w").write(
        f"vr_lo_amp [GDS]\narea_mm2={area:.4f}\n"
        f"bbox={bb}\nfaces={b.faces}\nLEAF_GAP_UM={LEAF_GAP_UM}\n"
        f"see summary_prove_vr_lo_amp.txt\n"
        f"fingers_pass={ok_f}\nguard_ok={guard_ok}\n")
    return 0 if (rc == 0 and ok_f and guard_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
