#!/usr/bin/env python3
"""P4.8 re-place of signed synth_top leaves with parent pin routes.

Writes synth_top_p48.gds and synth_top_p48_lvs.gds. Does not overwrite
the signed synth_top GDS. Leaf GDS cells stay unchanged, except the
shared pll_mmd23 pin texts are renamed to instance paths on the parent
copy, and dig supply texts are renamed VR_DIG / gnd_dig.

    python3 build_p48_synth.py
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PLACE = os.path.join(OUT, "p48_place.json")

import klayout.db as db  # noqa: E402

SYNTH_BLOCKS = (
    "vco_top", "lo_vhf_top", "lo_uhf_top", "vr_lo", "pll_analog_top",
    "pll_dig_slow", "pll_mmd23_a", "pll_mmd23_b", "pll_bandcal_rip",
)

GDS = {
    "vco_top": ("analog/vco/layout/p272c/out/vco_top.gds.gz", "vco_top"),
    "vco_top_lvs": ("analog/vco/layout/p272c/out/vco_top_lvs.gds.gz", "vco_top"),
    "lo_vhf_top": ("analog/lo/layout/p274b/out/lo_vhf_top.gds.gz", "lo_vhf_top"),
    "lo_uhf_top": ("analog/lo/layout/p274b/out/lo_uhf_top.gds.gz", "lo_uhf_top"),
    "vr_lo": ("analog/vco/layout/p27_vr_lo/out/vr_lo.gds.gz", "vr_lo"),
    "pll_analog_top": ("analog/pll/layout/p275a/out/pll_analog_top.gds.gz", "pll_analog_top"),
    "pll_dig_slow": ("analog/pll/layout/p275a/out/pll_dig_slow.gds.gz", "pll_dig_slow"),
    "pll_mmd23_a": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_mmd23_b": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_bandcal_rip": ("analog/pll/layout/p275a/out/pll_bandcal_rip.gds.gz", "pll_bandcal_rip"),
}

# Parent joins required by the flat synth_top reference.
# LO domain pins vbuf/vdv/vcv/vdg/vdd join vr_lo.vout, not chip vdd.
NETS = (
    ("tp", (("vco_top", "tp"), ("lo_vhf_top", "tp"), ("lo_uhf_top", "tp"))),
    ("tn", (("vco_top", "tn"), ("lo_vhf_top", "tn"), ("lo_uhf_top", "tn"))),
    ("gnd", (("vco_top", "gnd"), ("lo_vhf_top", "gnd"), ("lo_uhf_top", "gnd"),
             ("vr_lo", "gnd"), ("pll_analog_top", "gnd"),
             ("pll_mmd23_a", "gnd"), ("pll_mmd23_b", "gnd"),
             ("pll_bandcal_rip", "gnd"))),
    ("vdd", (("vco_top", "vdd"), ("pll_analog_top", "vdd"),
             ("pll_mmd23_a", "vdd"), ("pll_mmd23_b", "vdd"),
             ("pll_bandcal_rip", "vdd"))),
    ("vout", (("vr_lo", "vout"),
              ("lo_vhf_top", "vbuf"), ("lo_vhf_top", "vdv"),
              ("lo_vhf_top", "vcv"), ("lo_vhf_top", "vdg"),
              ("lo_vhf_top", "vdd"),
              ("lo_uhf_top", "vbuf"), ("lo_uhf_top", "vdv"),
              ("lo_uhf_top", "vcv"), ("lo_uhf_top", "vdg"),
              ("lo_uhf_top", "vdd"))),
    ("nbias", (("lo_vhf_top", "nbias"), ("lo_uhf_top", "nbias"),
               ("pll_analog_top", "nbias"))),
    ("en_lodiv", (("lo_vhf_top", "en_lodiv"), ("lo_uhf_top", "en_lodiv"))),
    ("vref", (("lo_vhf_top", "vref"), ("pll_analog_top", "vref"))),
    ("hold", (("vco_top", "hold"), ("pll_analog_top", "hold"),
              ("pll_dig_slow", "hold"))),
    ("vtune", (("vco_top", "vt"), ("pll_analog_top", "vtune"))),
    ("up", (("pll_dig_slow", "up"), ("pll_analog_top", "up"))),
    ("dn", (("pll_dig_slow", "dn"), ("pll_analog_top", "dn"))),
    ("div0", (("pll_dig_slow", "div_out"), ("pll_analog_top", "div0"))),
    ("gate", (("pll_dig_slow", "gate"), ("pll_bandcal_rip", "gate"))),
    ("clr", (("pll_dig_slow", "clr"), ("pll_bandcal_rip", "clr"))),
)

# Pin escape uses TopMetal2, which the LO and PLL analog leaves do not draw.
# Outside the leaves, Metal2 runs horizontally and Metal3 runs vertically.
M2 = 10
M3 = 30
VIA2 = 29
TM1 = 126
TM2 = 134
TV2 = 133
M2_W = 0.70
TM2_W = 2.00
STEP = 4.0
HALO = 80.0

MMD_LOCAL = ("fin", "modin", "p", "fo", "modout")


def load_gz(ly, path, hint, cell_name):
    src = db.Layout()
    if path.endswith(".gz"):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as tmp:
            with gzip.open(path, "rb") as fh:
                tmp.write(fh.read())
            name = tmp.name
        src.read(name)
        os.unlink(name)
    else:
        src.read(path)
    src_top = src.cell(hint) or src.top_cell()
    cid = ly.add_cell(cell_name)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = cell_name
    return cid


def box(top, ly, layer, x0, y0, x1, y1):
    top.shapes(ly.layer(layer, 0)).insert(
        db.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def wire_h(top, ly, layer, x0, x1, y, width=M2_W):
    hw = 0.5 * width
    box(top, ly, layer, min(x0, x1) - hw, y - hw, max(x0, x1) + hw, y + hw)


def wire_v(top, ly, layer, x, y0, y1, width=M2_W):
    hw = 0.5 * width
    box(top, ly, layer, x - hw, min(y0, y1) - hw, x + hw, max(y0, y1) + hw)


def via_tm(top, ly, x, y):
    hw = 0.28
    box(top, ly, TV2, x - 0.21, y - 0.21, x + 0.21, y + 0.21)
    box(top, ly, TM1, x - hw, y - hw, x + hw, y + hw)
    box(top, ly, TM2, x - hw, y - hw, x + hw, y + hw)


def via_stack(top, ly, x, y, pin_layer):
    """Drop from the route metals to the pin metal.

    Pads stay small. Several face pins sit 1 um apart, and a wide pad
    shorts the neighbour.
    """
    via_tm(top, ly, x, y)
    layers_down = {
        8: ((19, 10), (29, 30), (49, 50), (66, 67), (125, TM1)),
        10: ((29, 30), (49, 50), (66, 67), (125, TM1)),
        30: ((49, 50), (66, 67), (125, TM1)),
        50: ((66, 67), (125, TM1)),
        67: ((125, TM1),),
        126: (),
        134: (),
    }
    steps = layers_down.get(pin_layer)
    if steps is None:
        steps = layers_down[8]
    pad = 0.16
    if pin_layer not in (126, 134):
        box(top, ly, pin_layer, x - pad, y - pad, x + pad, y + pad)
    for via, metal in steps:
        vhw = 0.21 if via >= 125 else 0.095
        box(top, ly, via, x - vhw, y - vhw, x + vhw, y + vhw)
        box(top, ly, metal, x - pad, y - pad, x + pad, y + pad)


def rename_texts(cell, mapping):
    n = 0
    for li in cell.layout().layer_indices():
        for sh in cell.shapes(li).each():
            if not sh.is_text():
                continue
            new = mapping.get(sh.text.string)
            if new is None:
                continue
            text = sh.text
            text.string = new
            sh.text = text
            n += 1
    return n


def instance_pins(ly, inst, pin):
    """Pin texts of one instance, in parent coordinates."""
    hits = []
    cell = inst.cell
    dbu = ly.dbu
    # Leaf pin texts sit on the leaf top cell. A recursive search would
    # pick the same name on an internal child and miss the face pin.
    for li in ly.layer_indices():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        for sh in cell.shapes(li).each():
            if sh.is_text() and sh.text.string == pin:
                local = db.DPoint(sh.text.x * dbu, sh.text.y * dbu)
                pt = inst.dtrans * local
                hits.append((pt.x, pt.y, info.layer))
    return hits


def inst_bbox(inst, ly):
    bb = inst.bbox().to_dtype(ly.dbu)
    return (bb.left, bb.bottom, bb.right, bb.top)


def choose_pin(hits, bb):
    """Prefer the pin text closest to the instance edge."""
    best = None
    for x, y, layer in hits:
        edge = min(x - bb[0], bb[2] - x, y - bb[1], bb[3] - y)
        if best is None or edge < best[0]:
            best = (edge, x, y, layer)
    return best[1], best[2], best[3], best[0]


def stub_hits_pin(x, y, ex, ey, others, clear):
    """True when the straight escape stub passes another routed pin."""
    xa, xb = min(x, ex) - clear, max(x, ex) + clear
    ya, yb = min(y, ey) - clear, max(y, ey) + clear
    for ox, oy in others:
        if abs(ox - x) < 0.05 and abs(oy - y) < 0.05:
            continue
        if xa <= ox <= xb and ya <= oy <= yb:
            return True
    return False


def side_order(bb, x, y):
    dist = {
        "w": abs(x - bb[0]),
        "e": abs(bb[2] - x),
        "s": abs(y - bb[1]),
        "n": abs(bb[3] - y),
    }
    return sorted(dist, key=dist.get)


def escape_point(bb, x, y, side, gap=3.0):
    if side == "w":
        return (bb[0] - gap, y)
    if side == "e":
        return (bb[2] + gap, y)
    if side == "s":
        return (x, bb[1] - gap)
    return (x, bb[3] + gap)


def stack_to_tm2(top, ly, x, y, pin_layer):
    """Small via column from the pin metal up to TopMetal2."""
    pad = 0.18
    box(top, ly, pin_layer, x - pad, y - pad, x + pad, y + pad)
    order = [8, 10, 30, 50, 67, 126, 134]
    vias = {8: 19, 10: 29, 30: 49, 50: 66, 67: 125, 126: 133}
    if pin_layer not in order:
        pin_layer = 8
    start = order.index(pin_layer)
    for metal in order[start:-1]:
        via = vias[metal]
        vhw = 0.21 if via >= 125 else 0.095
        box(top, ly, via, x - vhw, y - vhw, x + vhw, y + vhw)
        nxt = order[order.index(metal) + 1]
        box(top, ly, nxt, x - pad, y - pad, x + pad, y + pad)


def stack_tm2_to_m2(top, ly, x, y):
    pad = 0.22
    # Keep the TopMetal2 landing small. Face pins sit 1 um apart, and a
    # 2.1 um pad shorts the neighbour.
    box(top, ly, TM2, x - 0.28, y - 0.28, x + 0.28, y + 0.28)
    stack_down = (
        (133, TM1), (125, 67), (66, 50), (49, 30), (29, M2),
    )
    for via, metal in stack_down:
        vhw = 0.21 if via >= 125 else 0.095
        box(top, ly, via, x - vhw, y - vhw, x + vhw, y + vhw)
        box(top, ly, metal, x - pad, y - pad, x + pad, y + pad)
    box(top, ly, TM2, x - 0.28, y - 0.28, x + 0.28, y + 0.28)


def via_m2_m3(top, ly, x, y):
    hw = 0.20
    box(top, ly, VIA2, x - 0.095, y - 0.095, x + 0.095, y + 0.095)
    box(top, ly, M2, x - hw, y - hw, x + hw, y + hw)
    box(top, ly, M3, x - hw, y - hw, x + hw, y + hw)


class ChannelRouter:
    """Two-layer maze outside the leaf rectangles.

    Metal2 is horizontal. Metal3 is vertical. A crossing of two nets
    lands on different metals.
    """

    def __init__(self, boxes):
        self.boxes = boxes
        xs = [b[0] for b in boxes] + [b[2] for b in boxes]
        ys = [b[1] for b in boxes] + [b[3] for b in boxes]
        self.x0 = min(xs) - HALO
        self.y0 = min(ys) - HALO
        self.x1 = max(xs) + HALO
        self.y1 = max(ys) + HALO
        self.nx = int((self.x1 - self.x0) / STEP) + 2
        self.ny = int((self.y1 - self.y0) / STEP) + 2
        self.used_h = {}
        self.used_v = {}
        self.blocked = set()
        for ix in range(self.nx):
            for iy in range(self.ny):
                x, y = self.xy(ix, iy)
                if self.inside_leaf(x, y, 2.0):
                    self.blocked.add((ix, iy))

    def xy(self, ix, iy):
        return (self.x0 + ix * STEP, self.y0 + iy * STEP)

    def snap(self, x, y):
        ix = int(round((x - self.x0) / STEP))
        iy = int(round((y - self.y0) / STEP))
        ix = max(0, min(self.nx - 1, ix))
        iy = max(0, min(self.ny - 1, iy))
        return ix, iy

    def inside_leaf(self, x, y, margin):
        for bb in self.boxes:
            if (bb[0] - margin <= x <= bb[2] + margin
                    and bb[1] - margin <= y <= bb[3] + margin):
                return True
        return False

    def land(self, x, y):
        """Nearest free grid point to an escape coordinate."""
        ix0, iy0 = self.snap(x, y)
        best = None
        for rad in range(0, 12):
            for dx in range(-rad, rad + 1):
                for dy in range(-rad, rad + 1):
                    if max(abs(dx), abs(dy)) != rad:
                        continue
                    ix, iy = ix0 + dx, iy0 + dy
                    if not (0 <= ix < self.nx and 0 <= iy < self.ny):
                        continue
                    if (ix, iy) in self.blocked:
                        continue
                    px, py = self.xy(ix, iy)
                    dist = abs(px - x) + abs(py - y)
                    if best is None or dist < best[0]:
                        best = (dist, ix, iy)
            if best is not None:
                return best[1], best[2]
        return ix0, iy0

    def free_h(self, ix, iy, net):
        owner = self.used_h.get((ix, iy))
        return owner is None or owner == net

    def free_v(self, ix, iy, net):
        owner = self.used_v.get((ix, iy))
        return owner is None or owner == net

    def mark(self, ix, iy, layer, net):
        table = self.used_h if layer == "h" else self.used_v
        table[(ix, iy)] = net
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            key = (ix + dx, iy + dy)
            if table.get(key) is None:
                table[key] = net

    def route(self, starts, net):
        """Connect grid starts. starts are (ix, iy) already landed."""
        if not starts:
            return []
        target = set()
        ix, iy = starts[0]
        target.add((ix, iy, "h"))
        target.add((ix, iy, "v"))
        self.target_xy = {(ix, iy)}
        self.mark(ix, iy, "h", net)
        self.mark(ix, iy, "v", net)
        paths = []
        for start in starts[1:]:
            path = self.bfs(start, target, net)
            if path is None:
                paths.append(None)
                continue
            for ix, iy, layer in path:
                self.mark(ix, iy, layer, net)
                target.add((ix, iy, "h"))
                target.add((ix, iy, "v"))
                self.target_xy.add((ix, iy))
            paths.append(path)
        return paths

    def bfs(self, start, target, net):
        from collections import deque
        q = deque()
        prev = {}
        for layer in ("h", "v"):
            state = (start[0], start[1], layer)
            q.append(state)
            prev[state] = None
        found = None
        while q:
            ix, iy, layer = q.popleft()
            if (ix, iy) in self.target_xy:
                found = (ix, iy, layer)
                break
            moves = []
            if layer == "h":
                moves.extend(((ix - 1, iy, "h"), (ix + 1, iy, "h")))
            else:
                moves.extend(((ix, iy - 1, "v"), (ix, iy + 1, "v")))
            moves.append((ix, iy, "v" if layer == "h" else "h"))
            for nx, ny, nl in moves:
                if not (0 <= nx < self.nx and 0 <= ny < self.ny):
                    continue
                if (nx, ny) in self.blocked and (nx, ny) != start:
                    continue
                if nl == "h" and not self.free_h(nx, ny, net):
                    continue
                if nl == "v" and not self.free_v(nx, ny, net):
                    continue
                state = (nx, ny, nl)
                if state in prev:
                    continue
                prev[state] = (ix, iy, layer)
                q.append(state)
        if found is None:
            return None
        path = []
        cur = found
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path


def draw_path(top, ly, path):
    if not path:
        return
    for (ix, iy, layer), (jx, jy, jlayer) in zip(path, path[1:]):
        x0 = ROUTER.x0 + ix * STEP
        y0 = ROUTER.y0 + iy * STEP
        x1 = ROUTER.x0 + jx * STEP
        y1 = ROUTER.y0 + jy * STEP
        if layer != jlayer:
            via_m2_m3(top, ly, x0, y0)
            continue
        if layer == "h":
            wire_h(top, ly, M2, x0, x1, y0, width=M2_W)
        else:
            wire_v(top, ly, M3, x0, y0, y1, width=M2_W)
        via_m2_m3(top, ly, x1, y1)


def segment_hits(boxes, x0, y0, x1, y1, margin=1.5):
    """True when an orthogonal segment crosses a leaf rectangle."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for bb in boxes:
        if xb < bb[0] - margin or xa > bb[2] + margin:
            continue
        if yb < bb[1] - margin or ya > bb[3] + margin:
            continue
        return True
    return False


def path_clear(boxes, path):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if segment_hits(boxes, x0, y0, x1, y1):
            return False
    return True


def stage_point(side, ex, ey, seq):
    """Unique point further outside the leaf. Pins on one edge share the escape line."""
    step = 16.0 + seq * 4.0
    if side == "s":
        return (ex, ey - step)
    if side == "n":
        return (ex, ey + step)
    if side == "w":
        return (ex - step, ey)
    return (ex + step, ey)


def reach_ring(boxes, x, y, side, col_x, ring_x, ring_y, track_y):
    """Path from a staged point above the leaves, then to the net ring."""
    del side
    # The long horizontal runs on this pin's own track, above the leaves.
    candidates = (
        [(x, y), (x, track_y), (col_x, track_y), (col_x, ring_y), (ring_x, ring_y)],
    )
    for path in candidates:
        if path_clear(boxes, path):
            return path
    return None


def draw_ring_path(top, ly, path):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if abs(y0 - y1) < 1e-6:
            wire_h(top, ly, M2, x0, x1, y0, width=M2_W)
        else:
            wire_v(top, ly, M3, x0, y0, y1, width=M2_W)
        via_m2_m3(top, ly, x1, y1)


def corridor_ys(boxes, y_lo, y_hi):
    """Candidate horizontal lanes in the gaps between leaf edges."""
    edges = sorted({round(bb[1], 3) for bb in boxes} | {round(bb[3], 3) for bb in boxes})
    lanes = []
    prev = y_lo
    for edge in edges:
        if edge - prev >= 3.0:
            lanes.append(0.5 * (prev + edge))
        prev = max(prev, edge)
    if y_hi - prev >= 3.0:
        lanes.append(0.5 * (prev + y_hi))
    return lanes


def overlaps_used(used, orient, a, b0, b1, gap=1.6):
    """True when a new segment shares metal with an earlier segment."""
    lo, hi = min(b0, b1), max(b0, b1)
    for kind, coord, c0, c1 in used:
        if kind != orient:
            continue
        if abs(coord - a) > gap:
            continue
        ulo, uhi = min(c0, c1), max(c0, c1)
        if hi < ulo - gap or lo > uhi + gap:
            continue
        return True
    return False


def path_hits_used(used, path):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if abs(y0 - y1) < 1e-6:
            if overlaps_used(used, "h", y0, x0, x1):
                return True
        elif abs(x0 - x1) < 1e-6:
            if overlaps_used(used, "v", x0, y0, y1):
                return True
        else:
            return True
    return False


def remember(used, path):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if abs(y0 - y1) < 1e-6:
            used.append(("h", y0, x0, x1))
        elif abs(x0 - x1) < 1e-6:
            used.append(("v", x0, y0, y1))


def hits_landing(path, landings, clear=1.0):
    """True when a segment passes another pin escape landing."""
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        xa, xb = min(x0, x1) - clear, max(x0, x1) + clear
        ya, yb = min(y0, y1) - clear, max(y0, y1) + clear
        for lx, ly in landings:
            if abs(lx - x0) < 0.05 and abs(ly - y0) < 0.05:
                continue
            if abs(lx - x1) < 0.05 and abs(ly - y1) < 0.05:
                continue
            if xa <= lx <= xb and ya <= ly <= yb:
                return True
    return False


def path_to_lane(boxes, used, ex, ey, side, lane_y, seq, landings):
    """Leave the shared escape line, then rise on a free column to the lane."""
    del seq
    columns = [ex]
    for dist in range(1, 400):
        columns.append(ex - dist * 2.0)
        columns.append(ex + dist * 2.0)
    if side in ("n", "s"):
        # North and south pins share the escape y. Leave it before any long run.
        sign = 1.0 if side == "n" else -1.0
        leads = []
        for extra in range(0, 24):
            uy = ey + sign * (4.0 + extra * 2.0)
            if not segment_hits(boxes, ex, ey, ex, uy):
                leads.append(uy)
        if not leads:
            # The neighbour is close. Use a free y still inside the gap.
            for extra in range(1, 8):
                uy = ey + sign * (0.8 * extra)
                if not segment_hits(boxes, ex, ey, ex, uy):
                    leads.append(uy)
        for uy in leads:
            lead = [(ex, ey), (ex, uy)]
            if path_hits_used(used, lead):
                continue
            for cx in columns:
                path = lead + [(cx, uy), (cx, lane_y)]
                if (path_clear(boxes, path) and not path_hits_used(used, path)
                        and not hits_landing(path, landings)):
                    return path
        return None
    # East and west pins share the escape x. Leave it on the pin y.
    for cx in columns:
        path = [(ex, ey), (cx, ey), (cx, lane_y)]
        if (path_clear(boxes, path) and not path_hits_used(used, path)
                and not hits_landing(path, landings)):
            return path
    return None


def build(lvs):
    place = json.load(open(PLACE))
    ly = db.Layout()
    ly.dbu = 0.001
    top = ly.create_cell("synth_top")
    insts = {}
    bboxes = {}
    for name in SYNTH_BLOCKS:
        key = "vco_top_lvs" if (lvs and name == "vco_top") else name
        rel, hint = GDS[key]
        cell_name = name
        if name.startswith("pll_mmd23"):
            cell_name = name
        if ly.cell(cell_name) is None:
            load_gz(ly, os.path.join(REPO, rel), hint, cell_name)
        origin = place["origins"][name]["origin_um"]
        rot = place["origins"][name]["rot"]
        cid = ly.cell(cell_name).cell_index()
        inst = top.insert(db.DCellInstArray(
            cid, db.DTrans(rot // 90, False, db.DVector(*origin))))
        insts[name] = inst
        bboxes[name] = inst_bbox(inst, ly)

    rename_texts(ly.cell("pll_dig_slow"), {"VPWR": "VR_DIG", "VGND": "gnd_dig"})
    # Shared MMD cell: clear local names and label each instance path.
    mmd = ly.cell("pll_mmd23_a")
    # Both instances use their own copied cell name, so local texts stay unique
    # once the parent labels carry the instance prefix.
    for prefix, cell_name in (("mmd0", "pll_mmd23_a"), ("mmd1", "pll_mmd23_b")):
        cell = ly.cell(cell_name)
        local = {}
        for li in ly.layer_indices():
            if ly.get_info(li).datatype != 25:
                continue
            erase = []
            for sh in cell.shapes(li).each():
                if sh.is_text() and sh.text.string in MMD_LOCAL:
                    local[sh.text.string] = (
                        sh.text.x * ly.dbu, sh.text.y * ly.dbu)
                    erase.append(sh)
            for sh in erase:
                cell.shapes(li).erase(sh)
        inst = insts["pll_mmd23_a" if prefix == "mmd0" else "pll_mmd23_b"]
        for pin, (lx, ly_) in local.items():
            pt = inst.dtrans * db.DPoint(lx, ly_)
            top.shapes(ly.layer(8, 25)).insert(
                db.DText("%s_%s" % (prefix, pin), db.DTrans(pt.x, pt.y)))

    missing = []
    pending = []
    for net, members in NETS:
        pins = []
        for block, pin in members:
            hits = instance_pins(ly, insts[block], pin)
            if not hits:
                missing.append("%s.%s" % (block, pin))
                continue
            x, y, layer, edge = choose_pin(hits, bboxes[block])
            pins.append({
                "block": block,
                "xy": (x, y),
                "layer": layer,
                "edge": edge,
            })
        pending.append((net, pins))
    boxes = list(bboxes.values())
    cluster_left = min(bb[0] for bb in boxes)
    cluster_top = max(bb[3] for bb in boxes)
    cluster_bot = min(bb[1] for bb in boxes)
    routed = []
    open_nets = []
    pin_seq = 0
    used = []
    landings = []
    all_xy = [pin["xy"] for _net, pins in pending for pin in pins]
    # Reserve every legal escape landing before routing. A later column
    # must not run through an earlier or later pin landing.
    for _net, pins in pending:
        for pin in pins:
            px, py = pin["xy"]
            bb = bboxes[pin["block"]]
            sides = side_order(bb, px, py)
            if pin["edge"] <= 12.0:
                sides = [side for side in sides
                         if ((side == "w" and px - bb[0] <= 16.0)
                             or (side == "e" and bb[2] - px <= 16.0)
                             or (side == "s" and py - bb[1] <= 16.0)
                             or (side == "n" and bb[3] - py <= 16.0))]
                if not sides:
                    sides = side_order(bb, px, py)[:1]
            for side in sides:
                landings.append(escape_point(bb, px, py, side))
    # Each pin rises on its own channel. Each net joins on its own spine.
    # Horizontal runs use Metal2. Vertical runs use Metal3.
    for index, (net, pins) in enumerate(pending):
        spine_x = cluster_left - 360.0 - index * 6.0
        missed = 0
        join_ys = []
        for pin in pins:
            px, py = pin["xy"]
            bb = bboxes[pin["block"]]
            lane_y = 1064.0 + pin_seq * 3.5
            pin_seq += 1
            chosen = None
            near = min((((ox - px) ** 2 + (oy - py) ** 2) ** 0.5
                        for ox, oy in all_xy
                        if abs(ox - px) > 0.05 or abs(oy - py) > 0.05),
                       default=99.0)
            width = 0.40 if near < 6.0 else 0.80
            sides = side_order(bb, px, py)
            # A face pin leaves on a near edge. A stub across the leaf
            # shorts the leaf metal.
            if pin["edge"] <= 12.0:
                sides = [side for side in sides
                         if ((side == "w" and px - bb[0] <= 16.0)
                             or (side == "e" and bb[2] - px <= 16.0)
                             or (side == "s" and py - bb[1] <= 16.0)
                             or (side == "n" and bb[3] - py <= 16.0))]
                if not sides:
                    sides = side_order(bb, px, py)[:1]
            for side in sides:
                ex, ey = escape_point(bb, px, py, side)
                if stub_hits_pin(px, py, ex, ey, all_xy, 0.5 * width + 0.4):
                    continue
                reach = path_to_lane(
                    boxes, used, ex, ey, side, lane_y, pin_seq, landings)
                if reach is None:
                    continue
                # Mid band is clear across the leaves. The lane runs to the net spine.
                path = reach + [(spine_x, lane_y)]
                if path_hits_used(used, path) or hits_landing(path, landings):
                    continue
                chosen = (side, ex, ey, width, path, lane_y)
                break
            if chosen is None:
                missed += 1
                open_nets.append("%s.%s" % (pin["block"], net))
                continue
            side, ex, ey, width, path, lane_y = chosen
            join_ys.append(lane_y)
            remember(used, path)
            if pin["edge"] <= 3.0 and pin["layer"] in (M2, M3):
                if side in ("w", "e"):
                    wire_h(top, ly, pin["layer"], px, ex, py, width=0.40)
                else:
                    wire_v(top, ly, pin["layer"], px, py, ey, width=0.40)
                if pin["layer"] == M3:
                    via_m2_m3(top, ly, ex, ey)
            else:
                stack_to_tm2(top, ly, px, py, pin["layer"])
                if side in ("w", "e"):
                    wire_h(top, ly, TM2, px, ex, py, width=width)
                else:
                    wire_v(top, ly, TM2, px, py, ey, width=width)
                stack_tm2_to_m2(top, ly, ex, ey)
            via_m2_m3(top, ly, ex, ey)
            draw_ring_path(top, ly, path)
        if len(join_ys) >= 2:
            wire_v(top, ly, M3, spine_x, min(join_ys), max(join_ys), width=M2_W)
            remember(used, [(spine_x, min(join_ys)), (spine_x, max(join_ys))])
            for y in join_ys:
                via_m2_m3(top, ly, spine_x, y)
        elif len(join_ys) == 1:
            via_m2_m3(top, ly, spine_x, join_ys[0])
        routed.append((net, len(pins), missed))

    stem = "synth_top_p48_lvs" if lvs else "synth_top_p48"
    gds = os.path.join(OUT, stem + ".gds")
    ly.write(gds)
    with open(gds, "rb") as src, gzip.open(gds + ".gz", "wb") as dst:
        shutil.copyfileobj(src, dst)
    if not lvs:
        os.remove(gds)
    bb = top.bbox().to_dtype(ly.dbu)
    print(stem, "bbox", round(bb.left, 2), round(bb.bottom, 2),
          round(bb.right, 2), round(bb.top, 2))
    print("routed", routed)
    print("open", open_nets if open_nets else "none")
    print("missing", missing if missing else "none")
    return missing


def main():
    os.makedirs(OUT, exist_ok=True)
    miss_a = build(False)
    miss_b = build(True)
    if miss_a or miss_b:
        raise SystemExit("missing pins")


if __name__ == "__main__":
    main()
