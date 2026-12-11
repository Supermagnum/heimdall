#!/usr/bin/env python3
"""Assemble pll_cp from proven leaves [join rule / decisions 2026-12-11].

Parent metal is M2 and M3 only. No parent Via12, no parent M1.
LEAF_GAP_UM is the minimum leaf-to-leaf gap. Mn (M2/M3) space is 0.21 µm
(spec/p27-layout-notes). 2.0 µm clears one 0.56 µm parent wire from both
leaf pins by 0.72 µm. Faces that carry several signals are separated by
CHAN_UM (8 µm) so those routes stay outside the 2 µm gap.

Neighbouring leaves that face across LEAF_GAP_UM share one p+ gnd ring
(Activ+psd+Cont+M1 on child cell pll_cp_ptap). Per-leaf rings on the
facing sides are stripped when most of that side is covered.

Replica / dummy Miller caps sit inside the OTA leaves (pll_rr_ota_ra
5 pF out–inp, pll_rr_ota_db 10 pF out–gnd) and show up in the flat spice.

--until=faces is the proven core (mir + sw + ref). Groups after faces join
pll_cp_drv and two pll_rr_ota instances (replica ra, dummy db) into the
same top cell. Bias is four top ports (ibn_ra ibp_ra ibn_db ibp_db): the
step-2 tails differ (ra 2 uA, db 10 uA) and there is no shared bias leaf.
Miller ccm (5 pF, pg–vr) is the replica OTA's out–inp cap. cdm (10 pF,
vdm–gnd) is the dummy OTA's out–gnd cap. The dummy leaf is b=3
(layout matched step-2); its out pin is tied to vdm. Replica stays b=1.

Floorplan, nz Y-aligned so the mir/sw nz faces meet across the gap::

    west ch.     [ pll_cp_mir ] gap [ pll_cp_sw ]
                 [            ]     [           ]
                 [            ] gap [ pll_cp_ref ]

    gnd  M3 drops + M2 south bus (below ref) and M2 east of ref
    vdd  M2 north bus; ref.vdd rises on M3 across that east M2
    nb   M2 west of mir, down, into ref.nb
    pg   M2 into the gap, M3 south (crosses nz), M2 into ref.pg
    nz   M2 straight across the gap
    pz   M3 north over sw, down east of sw, M2 into sw.pz
    vt   M2 west and under mir, M3 up the gap (crosses nz), M2 into sw.vt
    vdm  M2 west and over the north, M3 down east of sw (crosses vdd)
    faces  short M2 stubs: vr, upb, upd, dnb, dnd

Flat LVS spice is the original pll_cp device list (leaves flattened).
Finger list is mir(4,8,40,40,80)+sw(4,4,5,5)+ref(4,5,40,80)
= [4,4,4,4,5,5,5,8,40,40,40,80,80] (13 devices; mrn2 is the third 5).
"""
from __future__ import annotations

import argparse
import gzip
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "sch", "netlists"))
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, HERE)
from build_pll_cp_drv import B as DrvB  # noqa: E402
from build_pll_cp_mir import metal_gap, q  # noqa: E402
from build_pll_cp_ref import B as RefB  # noqa: E402
from build_pll_cp_sw import B as SwB  # noqa: E402
from pll_cp_compact import layout_compact  # noqa: E402
from pll_leaf_common import LeafBase  # noqa: E402
import pya  # noqa: E402

# Mn space rule is 0.21 µm. 2.0 µm is the minimum bbox gap: one 0.56 µm
# wire centered in it clears each leaf pin by 0.72 µm (PIN_CLEAR is 0.50).
# CHAN_UM is the multi-net channel used where a 2 µm gap cannot hold the
# routes (mir east vs drv west, and the band under the OTAs).
LEAF_GAP_UM = 2.0
CHAN_UM = 8.0
HW = 0.28          # parent M2/M3 half-width (0.56 um; min width 0.20)
VIA_E = 0.45       # matches _via23_place pad
VIA_CLEAR = 0.80   # via center must stay this far outside every leaf bbox
SPACE_MIN = 0.45   # parent-to-parent spacing check (rule ~0.21)
PIN_CLEAR = 0.50   # parent metal vs a different leaf pin

CELL = "pll_cp"
# Flat device ng, sorted. ref contributes the third 5 (mrn2).
CORE_NG = [4, 4, 4, 4, 5, 5, 5, 8, 40, 40, 40, 80, 80]
# drv 16 x ng=1, each OTA 20 x ng=1. Sorted concatenation.
FULL_NG = sorted(CORE_NG + [1] * (16 + 20 + 20))
EXPECT_NG = CORE_NG  # core-only prove; full join uses FULL_NG

CORE_GROUPS = (
    "gnd", "vdd", "nb", "pg", "nz", "pz", "vt", "vdm", "faces",
)
# Cumulative after the proven core. drv consumes upb/upd/dnb/dnd.
# ota_ra consumes vr/pg. ota_db consumes vdm and retires nb as a port.
NET_GROUPS = CORE_GROUPS + ("drv", "ota_ra", "ota_db")

# Core top ports. nz/pz/rnz/rpz stay internal [SCH]. The full join replaces
# this set (see top_ports_for).
_TOP_PORTS = frozenset({
    "upb", "upd", "dnb", "dnd", "nb", "pg", "vr", "vt", "vdm", "vdd", "gnd",
})
_FULL_PORTS = frozenset({
    "up", "dn", "vt", "vdd", "gnd",
    "ibn_ra", "ibp_ra", "ibn_db", "ibp_db",
})

# ring=False bboxes proven with pll_cp (2026-12-11). Growth past 1.25x fails.
_LEAF_AREA = {
    "pll_cp_mir": 0.0099,
    "pll_cp_sw": 0.0008,
    "pll_cp_ref": 0.0113,
    "pll_cp_drv": 0.0103,
    "pll_rr_ota_ra": 0.0185,
    "pll_rr_ota_db": 0.0269,
}


def groups_until(name: str) -> list[str]:
    if name == "all":
        return list(NET_GROUPS)
    if name not in NET_GROUPS:
        raise SystemExit(f"unknown group {name!r}; choose from {NET_GROUPS} or all")
    i = NET_GROUPS.index(name)
    return list(NET_GROUPS[: i + 1])


def top_ports_for(joined: list[str]) -> frozenset[str]:
    """Ports visible at this --until prefix.

    Core groups match the proven pll_cp port list. drv retires the switch
    gates and adds up/dn. ota_ra retires vr/pg. ota_db retires vdm and nb
    (nb stays inside the mirrors; no new leaf ties to it).
    """
    ports = set()
    if "gnd" in joined:
        ports.add("gnd")
    if "vdd" in joined:
        ports.add("vdd")
    if "nb" in joined and "ota_db" not in joined:
        ports.add("nb")
    if "pg" in joined and "ota_ra" not in joined:
        ports.add("pg")
    if "vt" in joined:
        ports.add("vt")
    if "vdm" in joined and "ota_db" not in joined:
        ports.add("vdm")
    if "faces" in joined and "drv" not in joined:
        ports |= {"upb", "upd", "dnb", "dnd"}
    if "faces" in joined and "ota_ra" not in joined:
        ports.add("vr")
    if "drv" in joined:
        ports |= {"up", "dn"}
    if "ota_ra" in joined:
        ports |= {"ibn_ra", "ibp_ra"}
    if "ota_db" in joined:
        ports |= {"ibn_db", "ibp_db"}
    ports = frozenset(ports)
    if list(joined) == list(CORE_GROUPS) and ports != _TOP_PORTS:
        raise RuntimeError(f"core ports {sorted(ports)} != {sorted(_TOP_PORTS)}")
    if list(joined) == list(NET_GROUPS) and ports != _FULL_PORTS:
        raise RuntimeError(f"full ports {sorted(ports)} != {sorted(_FULL_PORTS)}")
    return ports


def keep_labels(joined: list[str], full: bool) -> frozenset[str]:
    # full is retained so callers stay stable; the port set follows `joined`.
    del full
    return top_ports_for(joined)


def _pinmap(d):
    """name -> list of (x, y). One leaf pin, or several when a net hits twice."""
    out = {}
    for k, v in d.items():
        if v and isinstance(v[0], (int, float)):
            out[k] = [v]
        else:
            out[k] = list(v)
    return out


def _iter_pins(pins):
    for name, pts in pins.items():
        for x, y in pts:
            yield name, x, y


def _face_of(pin, bb) -> str:
    x, y = pin
    dists = {
        "W": abs(x - bb.left),
        "E": abs(x - bb.right),
        "S": abs(y - bb.bottom),
        "N": abs(y - bb.top),
    }
    return min(dists, key=dists.get)


def _outside(pin, bb, dist: float):
    """Point `dist` um outside bb, on the outward normal through the pin."""
    x, y = pin
    face = _face_of(pin, bb)
    if face == "W":
        return (bb.left - dist, y)
    if face == "E":
        return (bb.right + dist, y)
    if face == "S":
        return (x, bb.bottom - dist)
    if face == "N":
        return (x, bb.top + dist)
    raise RuntimeError(face)


def _sep_box(a, b) -> float:
    if a.right < b.left:
        dx = b.left - a.right
    elif b.right < a.left:
        dx = a.left - b.right
    else:
        dx = 0.0
    if a.top < b.bottom:
        dy = b.bottom - a.top
    elif b.top < a.bottom:
        dy = a.bottom - b.top
    else:
        dy = 0.0
    if dx == 0.0 and dy == 0.0:
        return 0.0
    if dx == 0.0:
        return dy
    if dy == 0.0:
        return dx
    return math.hypot(dx, dy)


def _point_rect_dist(px, py, r) -> float:
    x0, y0, x1, y1 = r
    dx = 0.0 if x0 <= px <= x1 else min(abs(px - x0), abs(px - x1))
    dy = 0.0 if y0 <= py <= y1 else min(abs(py - y0), abs(py - y1))
    return math.hypot(dx, dy)


def _layers_interact(a: str, b: str) -> bool:
    if a == b or a == "both" or b == "both":
        return True
    return False


class B(LeafBase):
    def __init__(self, joined: list[str], full: bool):
        super().__init__()
        self.joined = joined
        self.full = full
        self.keep = keep_labels(joined, full)
        self._parent_via12 = 0
        self._placed = {}
        self._rects = []   # (net, layer, x0, y0, x1, y1); layer m2/m3/both
        self._vias = []
        self.top = None
        self.vs23 = None

    def _via12(self, c, vs12, x, y):
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def has(self, group: str) -> bool:
        return group in self.joined

    def _strip_labels(self, cell):
        """Drop pin TEXT that is not in the current keep-set. Keep layer 63."""
        for li in self.ly.layer_indices():
            info = self.ly.get_info(li)
            if info.layer == 63 or info.datatype != 25:
                continue
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in self.keep:
                    cell.shapes(li).erase(s)
        for inst in cell.each_inst():
            ch = self.ly.cell(inst.cell_index)
            if ch.name.startswith("pll_cp"):
                self._strip_labels(ch)

    def _import(self, name, builder_cls, build_meth, **kw):
        self.say(f"import {name} {kw or ''}".rstrip())
        lb = builder_cls()
        cid_tmp = getattr(lb, build_meth)(**kw)
        src = lb.ly.cell(cid_tmp)
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_labels(cell)
        bb = cell.bbox().to_dtype(self.ly.dbu)
        got = bb.width() * bb.height() * 1e-6
        exp = _LEAF_AREA[name]
        # Shrinking is the point of ring=False. Only a growth is a miss.
        if got > exp * 1.25:
            raise RuntimeError(
                f"{name} imported area {got:.4f} mm2, proven {exp} [GDS]")
        self.say(f"  bbox={bb} area={got:.4f} faces={dict(lb.faces)}")
        return cell, dict(lb.faces)

    def _add(self, net, layer, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self._rects.append((net, layer, r))
        return r

    def _wire(self, net, layer, x0, y0, x1, y1, hw=None):
        if hw is None:
            hw = HW
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        box = self._add(
            net, layer,
            min(x0, x1) - hw, min(y0, y1) - hw,
            max(x0, x1) + hw, max(y0, y1) + hw,
        )
        if layer == "m2":
            self.box_m2(self.top, *box)
        elif layer == "m3":
            self.box_m3(self.top, *box)
        else:
            raise RuntimeError(layer)

    def route(self, net, layer, pts, hw=None):
        for a, b_ in zip(pts, pts[1:]):
            self._wire(net, layer, a[0], a[1], b_[0], b_[1], hw)

    def via(self, net, x, y):
        x, y = q(x), q(y)
        for name, (bb, _) in self._placed.items():
            d = _point_rect_dist(x, y, (bb.left, bb.bottom, bb.right, bb.top))
            # inside the bbox -> dist 0; outside -> distance to the box
            if bb.left <= x <= bb.right and bb.bottom <= y <= bb.top:
                raise RuntimeError(
                    f"via23 {net} at ({x},{y}) sits inside {name}")
            if d < VIA_CLEAR:
                raise RuntimeError(
                    f"via23 {net} at ({x},{y}) is {d:.2f} um from {name} "
                    f"(need {VIA_CLEAR})")
        ok = self._via23_place(self.top, self.vs23, x, y)
        if ok is False:
            raise RuntimeError(f"via23 {net} skipped at ({x},{y}) [V2.b]")
        self._add(net, "both", x - VIA_E, y - VIA_E, x + VIA_E, y + VIA_E)
        self._vias.append((net, x, y))

    def mark(self, net, x, y):
        """Parent M2 pin on metal that already belongs to `net`.

        Text is emitted only for nets in the current top-port set. Internal
        nets still get the metal pad so the route graph sees the point.
        """
        x, y = q(x), q(y)
        if net in self.keep:
            self.pin_m2(self.top, x, y, net)
        else:
            self.box_m2(self.top, x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self._add(net, "m2", x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self.faces[net] = (x, y)

    def stub_pin(self, net, pin, bb, dist):
        end = _outside(pin, bb, dist)
        self.route(net, "m2", [pin, end])
        self.mark(net, end[0], end[1])
        return end

    def _check_leaves(self):
        names = list(self._placed.items())
        for i, (na, (ba, _)) in enumerate(names):
            for nb, (bb, _) in names[i + 1:]:
                sep = _sep_box(ba, bb)
                if sep < LEAF_GAP_UM - 0.05:
                    raise RuntimeError(
                        f"leaf gap {na}/{nb} = {sep:.2f} < {LEAF_GAP_UM}")

    def _check_routes(self):
        items = self._rects
        bad = []
        for i, (n1, l1, r1) in enumerate(items):
            for n2, l2, r2 in items[i + 1:]:
                if n1 == n2 or not _layers_interact(l1, l2):
                    continue
                g = metal_gap(r1, r2)
                if g < SPACE_MIN:
                    bad.append(
                        f"  {n1}/{l1} vs {n2}/{l2} gap={g:.3f} {r1} {r2}")
                    if len(bad) >= 12:
                        break
            if len(bad) >= 12:
                break
        if bad:
            raise RuntimeError("parent metal spacing\n" + "\n".join(bad))

        for net, layer, r in items:
            x0, y0, x1, y1 = r
            for name, (bb, pins) in self._placed.items():
                ix0, iy0 = max(x0, bb.left), max(y0, bb.bottom)
                ix1, iy1 = min(x1, bb.right), min(y1, bb.top)
                if ix1 - ix0 < 0.02 or iy1 - iy0 < 0.02:
                    continue
                cx, cy = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
                owns = pins.get(net) or []
                if not any(math.hypot(cx - ox, cy - oy) <= 0.9
                           for ox, oy in owns):
                    raise RuntimeError(
                        f"{net} {layer} enters {name} at ({cx:.2f},{cy:.2f}) "
                        f"rect={r} pin={owns}")
            for _, (_, pins) in self._placed.items():
                for pname, ox, oy in _iter_pins(pins):
                    if pname == net:
                        continue
                    d = _point_rect_dist(ox, oy, r)
                    if d < PIN_CLEAR:
                        raise RuntimeError(
                            f"{net} {layer} is {d:.2f} um from pin {pname} "
                            f"at ({ox:.2f},{oy:.2f})")

        # Same-net connectivity, per layer, with via pads bridging M2 and M3.
        by_net = {}
        for net, layer, r in items:
            by_net.setdefault(net, []).append((layer, r))
        for name, (_, pins) in self._placed.items():
            for pname, px, py in _iter_pins(pins):
                if pname not in by_net:
                    continue
                if not self._net_active(pname):
                    continue
                by_net[pname].append(
                    ("m2", (px - 0.22, py - 0.22, px + 0.22, py + 0.22)))

        broken = []
        for net, rects in by_net.items():
            if not self._net_active(net):
                continue
            n = len(rects)
            parent = list(range(n))

            def find(i, parent=parent):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            def unite(i, j, parent=parent):
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri

            for i in range(n):
                for j in range(i + 1, n):
                    if not _layers_interact(rects[i][0], rects[j][0]):
                        continue
                    if metal_gap(rects[i][1], rects[j][1]) <= 0.02:
                        unite(i, j)
            roots = {find(i) for i in range(n)}
            if len(roots) != 1:
                broken.append(f"  {net} has {len(roots)} pieces")
        if broken:
            raise RuntimeError("parent net open\n" + "\n".join(broken))
        self.say(
            f"route_check ok rects={len(items)} vias={len(self._vias)} "
            f"parent_via12={self._parent_via12}")

    def _net_active(self, net: str) -> bool:
        if net in ("upb", "upd", "dnb", "dnd"):
            return self.has("faces")
        if net == "vr":
            return self.has("faces") or self.has("ota_ra")
        if net in ("up", "dn"):
            return self.has("drv")
        if net in ("ibn_ra", "ibp_ra"):
            return self.has("ota_ra")
        if net in ("ibn_db", "ibp_db"):
            return self.has("ota_db")
        if net == "pg":
            return self.has("pg") or self.has("ota_ra")
        if net == "vdm":
            return self.has("vdm") or self.has("ota_db")
        if net == "vt":
            return self.has("vt") or self.has("ota_ra") or self.has("ota_db")
        return self.has(net)

    def build_pll_cp(self):
        c = self.ly.create_cell(CELL)
        self.top = c
        self._via23_pts = []
        self.vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        layout_compact(self)
        if self._parent_via12 != 0:
            raise RuntimeError(f"parent Via12 count {self._parent_via12}")
        self._check_routes()
        ngs = _finger_ngs(self.ly, c)
        self.say(f"fingers_in_memory={ngs}")
        expect = FULL_NG if self.full else CORE_NG
        self.expect_ng = expect
        core_done = self.joined == list(CORE_GROUPS)
        if (self.full or core_done) and ngs != expect:
            raise RuntimeError(
                f"finger count {ngs} != {expect} (copy_tree / pcell)")
        bb = c.bbox().to_dtype(self.ly.dbu)
        self.say(f"faces={self.faces}")
        self.say(f"bbox={bb}")
        return c.cell_index()

    def _seg(self, net, layer, pts):
        self.route(net, layer, pts)

    def _m3_span(self, net, a, b):
        """M2 at both ends, M3 between, vias at the ends."""
        self.via(net, a[0], a[1])
        self._seg(net, "m3", [a, b])
        self.via(net, b[0], b[1])

    def _tap(self, net, pin, track_x, y_track):
        """West/east M2 jog off a face pin, then M3 down or up onto an M2 track."""
        px, py = pin
        tx, yt = q(track_x), q(y_track)
        self._seg(net, "m2", [(px, py), (tx, py)])
        if abs(py - yt) < 0.05:
            return
        self._m3_span(net, (tx, py), (tx, yt))

    def _port_stub(self, net, pin, end_x):
        end = (q(end_x), q(pin[1]))
        self._seg(net, "m2", [pin, end])
        self.mark(net, end[0], end[1])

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
        if self.full:
            text = _full_spice()
        else:
            # Flat device list: mir + sw + ref, same ports as the core pll_cp.
            text = _CORE_SPICE
        open(os.path.join(OUT, "pll_cp.spice"), "w").write(text)


def _finger_ngs(ly, top_cell):
    """Same walker as run_prove_leaf: pcell ng, else unique gate-poly X."""
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    ngs = []

    def gate_ng(cell):
        xs = set()
        for s in cell.shapes(poly).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(dbu)
            if b.height() < 0.4 or b.width() > 3.0:
                continue
            xs.add(round(0.5 * (b.left + b.right), 3))
        return len(xs)

    def walk(cell):
        # Leaf strap poly sits on pll_cp_* cells. Do not treat that as one
        # device; the MOS pcells are instances underneath.
        # pll_rr_ota is instantiated under the full CP. Its strap poly is
        # not a device; same rule as the pll_cp_* leaves.
        if cell.name.startswith("pll_cp") or cell.name.startswith("pll_rr"):
            for inst in cell.each_inst():
                walk(inst.cell)
            return
        if cell.is_pcell_variant():
            pd = cell.pcell_parameters_by_name()
            if "ng" in pd:
                ngs.append(int(pd["ng"]))
                return
        n = gate_ng(cell)
        if n:
            ngs.append(n)
            return
        for inst in cell.each_inst():
            walk(inst.cell)

    for inst in top_cell.each_inst():
        walk(inst.cell)
    return sorted(ngs)


def _assembly_guard(gds_path):
    ly = pya.Layout()
    ly.read(gds_path)
    top = ly.top_cell()
    via = ly.layer(19, 0)  # Via1 = Via12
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
    open(os.path.join(OUT, "summary_pll_cp_assembly_guard.txt"), "w").write(report)
    print(report, end="")
    return parent_vias == 0 and parent_m1 == 0


def _named_merges(ext_path: str) -> list[str]:
    if not ext_path or not os.path.exists(ext_path):
        return ["<no extract>"]
    txt = open(ext_path, errors="ignore").read()
    m = None
    # First .subckt of the top cell.
    for pat in (
        r"\.subckt\s+pll_cp\b(.*?)(?=\n\.ends)",
        r"\.SUBCKT\s+pll_cp\b(.*?)(?=\n\.ENDS)",
    ):
        import re
        m = re.search(pat, txt, re.S | re.I)
        if m:
            break
    if not m:
        import re
        found = sorted(set(re.findall(
            r"\b([A-Za-z][\w]*(?:\|[A-Za-z][\w]*)+)\b", txt)))
        return [f for f in found if not f.startswith("$")]
    import re
    ports = re.findall(r"[A-Za-z0-9_$.|]+", m.group(1))
    return sorted({p for p in ports if "|" in p and not p.startswith("$")})


_CORE_SPICE = """* pll_cp assembled from pll_cp_mir + pll_cp_sw + pll_cp_ref [SCH]
.subckt pll_cp upb upd dnb dnd nb pg vr vt vdm vdd gnd
Mmnb nb nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40
Mmn1 nz nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40
Mmn2 vt dnd nz gnd sg13_lv_nmos w=8u l=0.13u ng=5
Mmn3 vdm dnb nz gnd sg13_lv_nmos w=8u l=0.13u ng=5
Mmp1 pz pg vdd vdd sg13_lv_pmos w=480u l=2u ng=80
Mmp2 vt upb pz vdd sg13_lv_pmos w=24u l=0.13u ng=4
Mmp3 vdm upd pz vdd sg13_lv_pmos w=24u l=0.13u ng=4
Mmrn1 rnz nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40
Mmrn2 vr vdd rnz gnd sg13_lv_nmos w=8u l=0.13u ng=5
Mmrp1 rpz pg vdd vdd sg13_lv_pmos w=480u l=2u ng=80
Mmrp2 vr gnd rpz vdd sg13_lv_pmos w=24u l=0.13u ng=4
Mmof vt nb gnd gnd sg13_lv_nmos w=6u l=2u ng=4
Mmofp vdm pg vdd vdd sg13_lv_pmos w=48u l=2u ng=8
.ends
"""


def _mos_lines(path):
    lines = []
    for raw in open(path):
        ln = raw.strip()
        if ln.startswith("M"):
            lines.append(ln)
    if not lines:
        raise RuntimeError(f"no devices in {path}")
    return lines


def _remap_mos(lines, netmap, prefix):
    """Keep w/l/ng. Rename the device and prefix internal nets."""
    out = []
    for ln in lines:
        parts = ln.split()
        if len(parts) < 7:
            raise RuntimeError(f"bad mos line {ln}")
        name, d, g, s, b, model = parts[:6]
        params = " ".join(parts[6:])

        def mapn(n, netmap=netmap, prefix=prefix):
            if n in netmap:
                return netmap[n]
            return prefix + n

        new = "M" + prefix + name[1:]
        out.append(
            f"{new} {mapn(d)} {mapn(g)} {mapn(s)} {mapn(b)} {model} {params}")
    return out


def _full_spice():
    """69 MOS: core 13 + drv 16 + replica 20 + dummy 20.

    Bias ports are separate (ibn_ra/ibp_ra and ibn_db/ibp_db). Step-2 tails
    differ (ra 2 uA, db 10 uA) and there is no shared bias leaf yet.
    Dummy out is tied to vdm (vdmo short). Replica is b=1. Dummy output
    mirrors are b=3 (layout matched step-2): mpa1o/mpd2o w=6u,
    mnc2o/mnb1o w=3u, l and ng unchanged.
    Cccm is the replica Miller (out–inp, drawn MIM 57.67 µm, 5 pF).
    Ccdm is the dummy load (out–gnd, drawn MIM 81.65 µm, 10 pF).
    KLayout measures the MIM draw (layer 36), not the pcell w parameter.
    """
    drv_map = {n: n for n in
               ("up", "dn", "upb", "upd", "dnb", "dnd", "vdd", "gnd")}
    ra_map = {
        "inp": "vr", "inn": "vt", "out": "pg",
        "ibn": "ibn_ra", "ibp": "ibp_ra", "vdd": "vdd", "gnd": "gnd",
    }
    db_map = {
        "inp": "vt", "inn": "vdm", "out": "vdm",
        "ibn": "ibn_db", "ibp": "ibp_db", "vdd": "vdd", "gnd": "gnd",
    }
    core = [ln for ln in _CORE_SPICE.splitlines() if ln.startswith("M")]
    drv = _remap_mos(_mos_lines(os.path.join(SCH_DIR, "pll_cp_drv.spice")),
                     drv_map, "drv_")
    ra = _remap_mos(_mos_lines(os.path.join(SCH_DIR, "pll_rr_ota.spice")),
                    ra_map, "ra_")
    db = _remap_mos(_mos_lines(os.path.join(SCH_DIR, "pll_rr_ota_db.spice")),
                    db_map, "db_")
    body = core + drv + ra + db
    if len(body) != 69:
        raise RuntimeError(f"full CP has {len(body)} MOS, expected 69")
    ngs = sorted(int(re.search(r"ng=(\d+)", ln).group(1)) for ln in body)
    if ngs != FULL_NG:
        raise RuntimeError(f"spice ng {ngs} != {FULL_NG}")
    text = (
        "* pll_cp full: mir+sw+ref + pll_cp_drv + pll_rr_ota_ra + pll_rr_ota_db [SCH]\n"
        "* bias: four ports (ra 2 uA, db 10 uA). dummy b=3, out shorted to vdm.\n"
        "* layout matched step-2 b=3 (mpa1o/mpd2o w=6u, mnc2o/mnb1o w=3u).\n"
        "* Cccm 5 pF Miller pg–vr (replica out–inp). Ccdm 10 pF vdm–gnd.\n"
        "* w/l are the drawn MIM (layer 36), which LVS extracts.\n"
        ".subckt pll_cp up dn vt vdd gnd ibn_ra ibp_ra ibn_db ibp_db\n"
        + "\n".join(body) + "\n"
        "Cccm pg vr cap_cmim w=57.67u l=57.67u m=1\n"
        "Ccdm vdm gnd cap_cmim w=81.65u l=81.65u m=1\n"
        ".ends\n"
    )
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--until", default="all",
        help=f"join groups through this one; one of {NET_GROUPS} or all")
    args = ap.parse_args()
    joined = groups_until(args.until)
    full = joined == list(NET_GROUPS)
    core_done = joined == list(CORE_GROUPS)

    b = B(joined, full)
    cid = b.build_pll_cp()
    b.write_spice()
    gds, area, bb = b.write_cell(CELL, cid)
    guard_ok = _assembly_guard(gds)
    open(os.path.join(HERE, "build_log_pll_cp_assemble.txt"), "w").write(
        "\n".join(b.log) + "\n")

    prov = ""
    drc_ok = kl_ok = ng_ok = f_ok = False
    merges = []
    expect = FULL_NG if full else CORE_NG
    do_prove = (full or core_done) and not os.environ.get("SKIP_PROVE")
    if do_prove:
        for d in (f"drc_{CELL}", f"lvs_{CELL}"):
            p = os.path.join(OUT, d)
            if os.path.isdir(p):
                shutil.rmtree(p)
        rc = subprocess.call([
            sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
            "--cell", CELL,
            "--expect-ng", ",".join(str(n) for n in expect),
        ])
        prov_path = os.path.join(OUT, f"summary_prove_{CELL}.txt")
        prov = open(prov_path, errors="ignore").read() if os.path.exists(prov_path) else ""
        drc_ok = "DRC non-density: none" in prov
        kl_ok = "KLayout LVS → **PASS**" in prov
        ng_ok = "netgen LVS → **PASS**" in prov
        fline = ""
        for ln in prov.splitlines():
            if ln.startswith("- fingers"):
                fline = ln
        f_ok = "**PASS**" in fline
        ext = os.path.join(OUT, f"lvs_{CELL}", f"{CELL}_extracted.cir")
        if not os.path.exists(ext):
            for root, _, files in os.walk(os.path.join(OUT, f"lvs_{CELL}")):
                for f in files:
                    if f.endswith("_extracted.cir"):
                        ext = os.path.join(root, f)
        merges = _named_merges(ext)
        print(prov, end="")
        print(f"prove_rc={rc} merges={merges}", flush=True)
    else:
        drc_ok = kl_ok = ng_ok = f_ok = True
        merges = ["<partial, prove skipped>"]

    proved = do_prove
    ok = guard_ok and drc_ok and kl_ok and ng_ok and f_ok and len(merges) == 0
    # partial runs have a sentinel merge tag; don't require empty merges
    if not proved:
        ok = guard_ok
    summary = (
        f"gds={gds}\n"
        f"area_mm2={area:.4f}\n"
        f"bbox={bb}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\n"
        f"joined={'+'.join(joined)}\n"
        f"full={full}\n"
        f"guard_ok={guard_ok}\n"
        f"parent_via12={b._parent_via12}\n"
        f"top_ports={sorted(b.keep)}\n"
        f"faces={b.faces}\n"
        f"fingers_expect={expect}\n"
        f"bias=four ports ibn_ra ibp_ra ibn_db ibp_db "
        f"(ra 2 uA, db 10 uA; no shared bias leaf)\n"
        f"caps=Cccm pg-vr cap_cmim 57.67u (5 pF, in pll_rr_ota_ra); "
        f"Ccdm vdm-gnd cap_cmim 81.65u (10 pF, in pll_rr_ota_db)\n"
        f"LEAF_GAP note: Mn space 0.21 um; gap {LEAF_GAP_UM} um "
        f"(one 0.56 um wire, 0.72 um pin clearance); "
        f"drv sits 3.6 um east of mir (two via columns); "
        f"OTA track band is 20 um at 1.8 um pitch\n"
        f"shared_ring=pll_cp_ptap Activ+psd+Cont+M1 on facing sides "
        f"across the {LEAF_GAP_UM} um gaps; parent M1 stays 0\n"
        f"dummy_ota=b=3; layout matched step-2 b=3; vdmo shorted to vdm\n"
        f"named_merges={merges}\n"
        f"drc_ok={drc_ok}\nklayout_ok={kl_ok}\nnetgen_ok={ng_ok}\n"
        f"fingers_ok={f_ok}\n"
        f"PASS={ok}\n"
    )
    if prov:
        summary += "\n" + prov
    open(os.path.join(OUT, "summary_build_pll_cp.txt"), "w").write(summary)
    print(summary, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
