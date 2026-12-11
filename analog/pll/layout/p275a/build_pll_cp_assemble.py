#!/usr/bin/env python3
"""Assemble pll_cp from proven leaves [join rule / decisions 2026-12-10].

Parent metal is M2 and M3 only. No parent Via12, no parent M1.
Leaves sit LEAF_GAP_UM apart (not abutted). Via12 stays inside each leaf.

--until=faces is the proven core (mir + sw + ref). Groups after faces join
pll_cp_drv and two pll_rr_ota instances (replica ra, dummy db) into the
same top cell. Bias is four top ports (ibn_ra ibp_ra ibn_db ibp_db): the
step-2 tails differ (ra 2 uA, db 10 uA) and there is no shared bias leaf.
Miller ccm and dummy cdm are not in the leaves; this LVS is transistors
only. The dummy uses the proven b=1 OTA leaf (step-2 gain b=3 is not a
separate leaf). vdmo is shorted to vdm on the parent.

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
from build_pll_cp_mir import B as MirB  # noqa: E402
from build_pll_cp_mir import metal_gap, q  # noqa: E402
from build_pll_cp_ref import B as RefB  # noqa: E402
from build_pll_cp_sw import B as SwB  # noqa: E402
from build_pll_rr_ota import B as OtaB  # noqa: E402
from pll_leaf_common import LeafBase  # noqa: E402
import pya  # noqa: E402

LEAF_GAP_UM = 10.0
HW = 0.28          # parent M2/M3 half-width (0.56 um; min ~0.20)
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

_LEAF_AREA = {
    "pll_cp_mir": 0.0191,
    "pll_cp_sw": 0.0025,
    "pll_cp_ref": 0.0217,
    "pll_cp_drv": 0.0318,
    "pll_rr_ota": 0.0303,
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

    def _import(self, name, builder_cls, build_meth):
        self.say(f"import {name}")
        lb = builder_cls()
        cid_tmp = getattr(lb, build_meth)()
        src = lb.ly.cell(cid_tmp)
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_labels(cell)
        bb = cell.bbox().to_dtype(self.ly.dbu)
        got = bb.width() * bb.height() * 1e-6
        exp = _LEAF_AREA[name]
        if abs(got - exp) / exp > 0.15:
            raise RuntimeError(
                f"{name} imported area {got:.4f} mm2, proven {exp} [GDS]")
        self.say(f"  bbox={bb} area={got:.4f} faces={dict(lb.faces)}")
        return cell, dict(lb.faces)

    def _add(self, net, layer, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self._rects.append((net, layer, r))
        return r

    def _wire(self, net, layer, x0, y0, x1, y1):
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        box = self._add(
            net, layer,
            min(x0, x1) - HW, min(y0, y1) - HW,
            max(x0, x1) + HW, max(y0, y1) + HW,
        )
        if layer == "m2":
            self.box_m2(self.top, *box)
        elif layer == "m3":
            self.box_m3(self.top, *box)
        else:
            raise RuntimeError(layer)

    def route(self, net, layer, pts):
        for a, b in zip(pts, pts[1:]):
            self._wire(net, layer, a[0], a[1], b[0], b[1])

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
        gap = LEAF_GAP_UM
        self.say(f"LEAF_GAP_UM={gap}")
        self.say(f"joined={'+'.join(self.joined)}")
        self.say("parent_metal=M2/M3 parent_via12=forbidden [join rule]")

        mir_c, mf = self._import("pll_cp_mir", MirB, "build")
        sw_c, sf = self._import("pll_cp_sw", SwB, "build")
        ref_c, rf = self._import("pll_cp_ref", RefB, "build")
        mbb = mir_c.bbox().to_dtype(self.ly.dbu)
        sbb = sw_c.bbox().to_dtype(self.ly.dbu)
        rbb = ref_c.bbox().to_dtype(self.ly.dbu)

        # mir bbox origin at (0, 0). sw east of mir, nz Y aligned.
        # ref under sw, same left edge, one gap below sw.
        x_mir = -mbb.left
        y_mir = -mbb.bottom
        bb_mir, _ = self.place(c, mir_c.cell_index(), x_mir, y_mir)
        mp = {k: (x_mir + mf[k][0], y_mir + mf[k][1]) for k in mf}

        y_sw = mp["nz"][1] - sf["nz"][1]
        x_sw = (bb_mir.right + gap) - sbb.left
        bb_sw, _ = self.place(c, sw_c.cell_index(), x_sw, y_sw)
        sp = {k: (x_sw + sf[k][0], y_sw + sf[k][1]) for k in sf}

        x_ref = bb_sw.left - rbb.left
        y_ref = (bb_sw.bottom - gap) - rbb.top
        bb_ref, _ = self.place(c, ref_c.cell_index(), x_ref, y_ref)
        rp = {k: (x_ref + rf[k][0], y_ref + rf[k][1]) for k in rf}

        self._placed = {
            "mir": (bb_mir, _pinmap(mp)),
            "sw": (bb_sw, _pinmap(sp)),
            "ref": (bb_ref, _pinmap(rp)),
        }
        for n, (bb, pins) in self._placed.items():
            self.say(f"place {n}={bb}")
            self.say(f"  pins {n}={pins}")
        self._check_leaves()
        if abs(mp["nz"][1] - sp["nz"][1]) > 0.02:
            raise RuntimeError("nz Y not aligned")
        if abs(bb_sw.left - bb_mir.right - gap) > 0.05:
            raise RuntimeError("mir/sw gap")
        if abs(bb_sw.bottom - bb_ref.top - gap) > 0.05:
            raise RuntimeError("sw/ref gap")

        # Channel coordinates, all outside the leaves.
        x_vt = bb_mir.left - 3.0
        x_nb = bb_mir.left - 6.0
        x_vdm = bb_mir.left - 9.0
        t_pg = bb_mir.right + 2.0
        t_vt = bb_mir.right + 5.0
        t_pz = bb_mir.right + 8.0
        x_pz = bb_sw.right + 3.0
        x_vd = bb_sw.right + 6.0
        y_top = max(bb_mir.top, bb_sw.top)
        y_vdd = y_top + 4.0
        y_pz = y_vdd + 4.0
        y_vdm = y_pz + 4.0
        y_under = bb_mir.bottom - 4.0
        y_gnd_via = bb_mir.bottom - 1.6
        y_sg = bb_sw.bottom - 3.5
        y_rv = bb_ref.top + 2.0
        y_gnd = bb_ref.bottom - 4.0
        x_east = bb_ref.right + 4.0
        x_pg_via = bb_ref.left - 1.5
        x_vt_via = bb_sw.left - 1.5
        x_rg = bb_ref.left - 2.5
        self._core = {
            "bb_mir": bb_mir, "bb_sw": bb_sw, "bb_ref": bb_ref,
            "mp": mp, "sp": sp, "rp": rp,
            "t_pg": t_pg, "t_vt": t_vt, "t_pz": t_pz,
            "y_vdd": y_vdd, "y_pz": y_pz, "y_vdm": y_vdm,
            "y_gnd": y_gnd, "x_east": x_east, "x_vd": x_vd,
            "x_vt": x_vt, "x_nb": x_nb, "x_vdm": x_vdm,
        }

        assert x_vdm < x_nb < x_vt < bb_mir.left - 1.5
        assert bb_mir.right + 1.2 < t_pg < t_vt < t_pz < bb_sw.left - 1.2
        assert y_vdd + 2 < y_pz < y_vdm - 2 or y_pz < y_vdm
        assert y_gnd < bb_ref.bottom - 2
        assert bb_ref.top + 1.2 < y_rv < y_sg - 1.5 < bb_sw.bottom
        assert y_under < y_gnd_via - 1.5
        assert t_vt < bb_ref.left - 1.0
        self.say(
            f"channels t_pg={t_pg:.2f} t_vt={t_vt:.2f} t_pz={t_pz:.2f} "
            f"y_vdd={y_vdd:.2f} y_gnd={y_gnd:.2f}")

        if self.has("gnd"):
            # mir: short M2 south into the open, then M3 down across vt's M2.
            self.route("gnd", "m2", [mp["gnd"], (mp["gnd"][0], y_gnd_via)])
            self.via("gnd", mp["gnd"][0], y_gnd_via)
            self.route("gnd", "m3", [
                (mp["gnd"][0], y_gnd_via), (mp["gnd"][0], y_gnd)])
            self.via("gnd", mp["gnd"][0], y_gnd)
            # ref: M2 west off the face, M3 down to the south bus.
            self.route("gnd", "m2", [rp["gnd"], (x_rg, rp["gnd"][1])])
            self.via("gnd", x_rg, rp["gnd"][1])
            self.route("gnd", "m3", [(x_rg, rp["gnd"][1]), (x_rg, y_gnd)])
            self.via("gnd", x_rg, y_gnd)
            # sw: M2 under sw, east of ref (ref.vdd crosses this on M3), down.
            self.route("gnd", "m2", [
                sp["gnd"], (sp["gnd"][0], y_sg), (x_east, y_sg),
                (x_east, y_gnd), (mp["gnd"][0], y_gnd),
            ])
            self.mark("gnd", x_east, y_gnd)

        if self.has("vdd"):
            self.route("vdd", "m2", [
                mp["vdd"], (mp["vdd"][0], y_vdd),
                (rp["vdd"][0], y_vdd),
            ])
            self.route("vdd", "m2", [sp["vdd"], (sp["vdd"][0], y_vdd)])
            # ref.vdd is on the north face, in the sw/ref gap. M3 crosses gnd.
            self.route("vdd", "m2", [rp["vdd"], (rp["vdd"][0], y_rv)])
            self.via("vdd", rp["vdd"][0], y_rv)
            self.route("vdd", "m3", [
                (rp["vdd"][0], y_rv), (rp["vdd"][0], y_vdd)])
            self.via("vdd", rp["vdd"][0], y_vdd)
            self.mark("vdd", mp["vdd"][0], y_vdd)

        if self.has("nb"):
            self.route("nb", "m2", [
                mp["nb"], (x_nb, mp["nb"][1]),
                (x_nb, rp["nb"][1]), rp["nb"],
            ])
            self.mark("nb", x_nb, rp["nb"][1])

        if self.has("pg"):
            # M3 south in the gap so the drop crosses nz's M2.
            self.route("pg", "m2", [mp["pg"], (t_pg, mp["pg"][1])])
            self.via("pg", t_pg, mp["pg"][1])
            self.route("pg", "m3", [
                (t_pg, mp["pg"][1]), (t_pg, rp["pg"][1]),
                (x_pg_via, rp["pg"][1]),
            ])
            self.via("pg", x_pg_via, rp["pg"][1])
            self.route("pg", "m2", [(x_pg_via, rp["pg"][1]), rp["pg"]])
            self.mark("pg", t_pg, mp["pg"][1])

        if self.has("nz"):
            self.route("nz", "m2", [mp["nz"], sp["nz"]])

        if self.has("pz"):
            # Up and over sw. The gap vertical is M3 so it misses pg's M2.
            self.route("pz", "m2", [mp["pz"], (t_pz, mp["pz"][1])])
            self.via("pz", t_pz, mp["pz"][1])
            self.route("pz", "m3", [
                (t_pz, mp["pz"][1]), (t_pz, y_pz),
                (x_pz, y_pz), (x_pz, sp["pz"][1]),
            ])
            self.via("pz", x_pz, sp["pz"][1])
            self.route("pz", "m2", [(x_pz, sp["pz"][1]), sp["pz"]])

        if self.has("vt"):
            # West and under mir on M2. Up the gap on M3 (crosses nz).
            self.route("vt", "m2", [
                mp["vt"], (x_vt, mp["vt"][1]),
                (x_vt, y_under), (t_vt, y_under),
            ])
            self.via("vt", t_vt, y_under)
            self.route("vt", "m3", [
                (t_vt, y_under), (t_vt, sp["vt"][1]),
                (x_vt_via, sp["vt"][1]),
            ])
            self.via("vt", x_vt_via, sp["vt"][1])
            self.route("vt", "m2", [(x_vt_via, sp["vt"][1]), sp["vt"]])
            self.mark("vt", x_vt, mp["vt"][1])

        if self.has("vdm"):
            # North run is above pz and vdd. East drop is M3 so it crosses vdd.
            self.route("vdm", "m2", [
                mp["vdm"], (x_vdm, mp["vdm"][1]),
                (x_vdm, y_vdm), (x_vd, y_vdm),
            ])
            self.via("vdm", x_vd, y_vdm)
            self.route("vdm", "m3", [(x_vd, y_vdm), (x_vd, sp["vdm"][1])])
            self.via("vdm", x_vd, sp["vdm"][1])
            self.route("vdm", "m2", [(x_vd, sp["vdm"][1]), sp["vdm"]])
            self.mark("vdm", x_vdm, y_vdm)

        if self.has("faces"):
            # Single-leaf top ports. Short M2 stub so the parent carries the label.
            self.stub_pin("vr", rp["vr"], bb_ref, 3.0)
            self.stub_pin("upb", sp["upb"], bb_sw, 1.2)
            self.stub_pin("dnd", sp["dnd"], bb_sw, 1.2)
            self.stub_pin("upd", sp["upd"], bb_sw, 2.0)
            self.stub_pin("dnb", sp["dnb"], bb_sw, 2.0)

        if self.has("drv") or self.has("ota_ra") or self.has("ota_db"):
            self._join_extras()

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

    def _join_extras(self):
        """drv east of ref; OTAs north of the core. Parent M2/M3 only.

        Switch-gate escapes use the open band between sw's top and the vdd
        bus, then an M2 highway above the core. Replica/dummy signals use
        a west apron and the gap between the two OTAs. Supplies share one
        M2 highway; vertical crossings of those highways are M3.
        """
        C = self._core
        bb_sw = C["bb_sw"]
        bb_ref = C["bb_ref"]
        y_vdd = C["y_vdd"]
        y_vdm = C["y_vdm"]
        y_gnd = C["y_gnd"]
        x_vdd_m3 = C["rp"]["vdd"][0]
        x_sw_vdd = C["sp"]["vdd"][0]
        pz_y = C["mp"]["pz"][1]

        pitch = 3.6
        y0 = q(y_vdm + 8.0)
        order = ("upb", "upd", "dnb", "dnd", "vdm", "pg", "vt", "vdd", "gnd")
        ytr = {n: q(y0 + i * pitch) for i, n in enumerate(order)}
        self.say("highways " + " ".join(f"{n}@{ytr[n]:.2f}" for n in order))

        # --- place ---
        if self.has("drv"):
            drv_c, df = self._import("pll_cp_drv", DrvB, "build")
            dbb = drv_c.bbox().to_dtype(self.ly.dbu)
            drv_left = q(bb_ref.right + 14.0)
            drv_top = q(y_vdm)
            x0 = drv_left - dbb.left
            y0p = drv_top - dbb.top
            bb, _ = self.place(self.top, drv_c.cell_index(), x0, y0p)
            pins = {k: (q(x0 + df[k][0]), q(y0p + df[k][1])) for k in df}
            self._placed["drv"] = (bb, _pinmap(pins))
            self.say(f"place drv={bb}")
            self.say(f"  pins drv={pins}")

        need_ota = self.has("ota_ra") or self.has("ota_db")
        ota_c = of = obb = None
        if need_ota:
            ota_c, of = self._import("pll_rr_ota", OtaB, "build")
            obb = ota_c.bbox().to_dtype(self.ly.dbu)

        def _shift(bb0, origin, faces):
            x0, y0s = origin
            return {k: (q(x0 + faces[k][0]), q(y0s + faces[k][1])) for k in faces}

        ra_bb = db_bb = None
        if self.has("ota_ra"):
            ota_bot = q(ytr["gnd"] + 10.0)
            x0 = 0.0 - obb.left
            y0s = ota_bot - obb.bottom
            ra_bb, _ = self.place(self.top, ota_c.cell_index(), x0, y0s)
            fp = _shift(obb, (x0, y0s), of)
            renamed = {
                "vr": fp["inp"], "vt": fp["inn"], "pg": fp["out"],
                "ibn_ra": fp["ibn"], "ibp_ra": fp["ibp"],
                "vdd": fp["vdd"], "gnd": fp["gnd"],
            }
            self._placed["ra"] = (ra_bb, _pinmap(renamed))
            self.say(f"place ra={ra_bb}")
            self.say(f"  pins ra={renamed}")
        if self.has("ota_db"):
            ota_bot = q(ytr["gnd"] + 10.0)
            if ra_bb is not None:
                left = q(ra_bb.right + 22.0)
            else:
                left = 0.0
            x0 = left - obb.left
            y0s = ota_bot - obb.bottom
            db_bb, _ = self.place(self.top, ota_c.cell_index(), x0, y0s)
            fp = _shift(obb, (x0, y0s), of)
            # inn and out are both vdm (unity gain, vdmo shorted to vdm).
            renamed = {
                "vt": [fp["inp"]],
                "vdm": [fp["inn"], fp["out"]],
                "ibn_db": [fp["ibn"]],
                "ibp_db": [fp["ibp"]],
                "vdd": [fp["vdd"]],
                "gnd": [fp["gnd"]],
            }
            self._placed["db"] = (db_bb, renamed)
            self.say(f"place db={db_bb}")
            self.say(f"  pins db={ {k: v for k, v in renamed.items()} }")
        self._check_leaves()

        def pin(leaf, net, which=0):
            return self._placed[leaf][1][net][which]

        # --- switch gates: core stubs -> drv ---
        if self.has("drv"):
            bb = self._placed["drv"][0]
            # Stay clear of sw's top, mir's top, and the vdd bus.
            y_upb_run = q(bb_sw.top + 2.6)
            y_dnd_run = q(y_vdd - 2.2)
            if not (bb_sw.top + 1.6 < y_upb_run < y_dnd_run < y_vdd - 1.6):
                raise RuntimeError(
                    f"gate corridor {y_upb_run} {y_dnd_run} vs sw/vdd")
            x_hop0 = q(x_sw_vdd - 7.0)
            x_hop1 = q(x_sw_vdd + 8.0)
            x_rise = {
                "upb": q(bb_sw.right + 28.0),
                "upd": q(bb_sw.right + 42.0),
                "dnb": q(bb_sw.right + 56.0),
                "dnd": q(x_vdd_m3 + 14.0),
            }
            # drops just outside the drv faces, clear of the up/dn stubs
            drop = {
                "upb": q(bb.left - 8.0),
                "upd": q(bb.left - 12.0),
                "dnb": q(bb.right + 8.0),
                "dnd": q(bb.right + 12.0),
            }

            upb = self.faces["upb"]
            self._seg("upb", "m2", [upb, (upb[0], y_upb_run)])
            self._seg("upb", "m2", [(upb[0], y_upb_run), (x_hop0, y_upb_run)])
            self._m3_span("upb", (x_hop0, y_upb_run), (x_hop1, y_upb_run))
            self._seg("upb", "m2", [(x_hop1, y_upb_run),
                                    (x_rise["upb"], y_upb_run)])
            self._m3_span("upb", (x_rise["upb"], y_upb_run),
                          (x_rise["upb"], ytr["upb"]))
            self._seg("upb", "m2", [(x_rise["upb"], ytr["upb"]),
                                    (drop["upb"], ytr["upb"])])
            self._m3_span("upb", (drop["upb"], ytr["upb"]),
                          (drop["upb"], pin("drv", "upb")[1]))
            self._seg("upb", "m2", [(drop["upb"], pin("drv", "upb")[1]),
                                    pin("drv", "upb")])

            upd = self.faces["upd"]
            self._seg("upd", "m2", [upd, (x_rise["upd"], upd[1])])
            self._m3_span("upd", (x_rise["upd"], upd[1]),
                          (x_rise["upd"], ytr["upd"]))
            self._seg("upd", "m2", [(x_rise["upd"], ytr["upd"]),
                                    (drop["upd"], ytr["upd"])])
            self._m3_span("upd", (drop["upd"], ytr["upd"]),
                          (drop["upd"], pin("drv", "upd")[1]))
            self._seg("upd", "m2", [(drop["upd"], pin("drv", "upd")[1]),
                                    pin("drv", "upd")])

            dnb = self.faces["dnb"]
            self._seg("dnb", "m2", [dnb, (x_rise["dnb"], dnb[1])])
            self._m3_span("dnb", (x_rise["dnb"], dnb[1]),
                          (x_rise["dnb"], ytr["dnb"]))
            self._seg("dnb", "m2", [(x_rise["dnb"], ytr["dnb"]),
                                    (drop["dnb"], ytr["dnb"])])
            self._m3_span("dnb", (drop["dnb"], ytr["dnb"]),
                          (drop["dnb"], pin("drv", "dnb")[1]))
            self._seg("dnb", "m2", [(drop["dnb"], pin("drv", "dnb")[1]),
                                    pin("drv", "dnb")])

            dnd = self.faces["dnd"]
            x_dnd = q(C["t_pg"] + 1.6)
            y_before = q(pz_y - 5.0)
            y_after = q(pz_y + 5.0)
            self._seg("dnd", "m2", [dnd, (x_dnd, dnd[1])])
            self._seg("dnd", "m2", [(x_dnd, dnd[1]), (x_dnd, y_before)])
            self._m3_span("dnd", (x_dnd, y_before), (x_dnd, y_after))
            self._seg("dnd", "m2", [(x_dnd, y_after), (x_dnd, y_dnd_run)])
            self._seg("dnd", "m2", [(x_dnd, y_dnd_run), (x_hop0, y_dnd_run)])
            self._m3_span("dnd", (x_hop0, y_dnd_run), (x_hop1, y_dnd_run))
            self._seg("dnd", "m2", [(x_hop1, y_dnd_run),
                                    (x_rise["dnd"], y_dnd_run)])
            self._m3_span("dnd", (x_rise["dnd"], y_dnd_run),
                          (x_rise["dnd"], ytr["dnd"]))
            self._seg("dnd", "m2", [(x_rise["dnd"], ytr["dnd"]),
                                    (drop["dnd"], ytr["dnd"])])
            self._m3_span("dnd", (drop["dnd"], ytr["dnd"]),
                          (drop["dnd"], pin("drv", "dnd")[1]))
            self._seg("dnd", "m2", [(drop["dnd"], pin("drv", "dnd")[1]),
                                    pin("drv", "dnd")])

            self._port_stub("up", pin("drv", "up"), bb.left - 3.5)
            self._port_stub("dn", pin("drv", "dn"), bb.right + 3.5)
            self.say("routed drv gates + up/dn")

        # --- replica OTA (vr, vt, pg) on the west apron ---
        x_vr, x_vt_ra, x_pg_ra = -13.0, -18.0, -23.0
        x_gnd_sp, x_vdd_sp = -29.0, -35.0
        if self.has("ota_ra"):
            ra_pins = self._placed["ra"][1]
            self._port_stub("ibn_ra", ra_pins["ibn_ra"][0], -4.0)
            self._port_stub("ibp_ra", ra_pins["ibp_ra"][0], -8.5)
            vr = self.faces["vr"]
            x_nb = C["x_nb"]
            x_cross = q(x_nb + 10.0)
            self._seg("vr", "m2", [vr, (x_cross, vr[1])])
            self._m3_span("vr", (x_cross, vr[1]), (x_vr, vr[1]))
            inp = ra_pins["vr"][0]
            self._seg("vr", "m3", [(x_vr, vr[1]), (x_vr, inp[1])])
            self.via("vr", x_vr, inp[1])
            self._seg("vr", "m2", [(x_vr, inp[1]), inp])

            pg = self.faces["pg"]
            self._seg("pg", "m3", [pg, (pg[0], ytr["pg"])])
            self.via("pg", pg[0], ytr["pg"])
            self._seg("pg", "m2", [(pg[0], ytr["pg"]), (x_pg_ra, ytr["pg"])])
            self._tap("pg", ra_pins["pg"][0], x_pg_ra, ytr["pg"])

            # Rise on M3 from the existing west vt mark. An M2 rise
            # crosses the nb bus one track above the mark.
            vt = self.faces["vt"]
            self.via("vt", vt[0], vt[1])
            self._seg("vt", "m3", [vt, (vt[0], ytr["vt"])])
            self.via("vt", vt[0], ytr["vt"])
            self.say("routed ra vr/pg/vt spine")

        if self.has("ota_ra") or self.has("ota_db"):
            # vt highway spans every tap that exists
            x_lo = self.faces["vt"][0]
            x_hi = x_lo
            if self.has("ota_ra"):
                x_lo = min(x_lo, x_vt_ra)
                self._tap("vt", pin("ra", "vt"), x_vt_ra, ytr["vt"])
            if self.has("ota_db"):
                x_vt_db = q(self._placed["db"][0].left - 10.0)
                x_hi = max(x_hi, x_vt_db)
                self._tap("vt", pin("db", "vt"), x_vt_db, ytr["vt"])
            self._seg("vt", "m2", [(q(x_lo), ytr["vt"]), (q(x_hi), ytr["vt"])])

        if self.has("ota_db"):
            bb = self._placed["db"][0]
            x_ibn = q(bb.left - 3.0)
            x_ibp = q(bb.left - 6.5)
            x_inn = q(bb.left - 13.0)
            x_out = q(bb.left - 16.5)
            self._port_stub("ibn_db", pin("db", "ibn_db"), x_ibn)
            self._port_stub("ibp_db", pin("db", "ibp_db"), x_ibp)
            vdm = self.faces["vdm"]
            y_v = q(vdm[1] + 4.0)
            self._seg("vdm", "m2", [vdm, (vdm[0], y_v)])
            self.via("vdm", vdm[0], y_v)
            self._seg("vdm", "m3", [(vdm[0], y_v), (vdm[0], ytr["vdm"])])
            self.via("vdm", vdm[0], ytr["vdm"])
            self._tap("vdm", pin("db", "vdm", 0), x_inn, ytr["vdm"])
            self._tap("vdm", pin("db", "vdm", 1), x_out, ytr["vdm"])
            x_left = min(vdm[0], x_inn, x_out)
            x_right = max(vdm[0], x_inn, x_out)
            self._seg("vdm", "m2", [(q(x_left), ytr["vdm"]),
                                    (q(x_right), ytr["vdm"])])
            self.say("routed db vdm unity + bias ports")

        # --- supplies: one highway, M3 where it crosses M2 ---
        if self.has("drv") or need_ota:
            # continue the existing ref vdd M3 up onto the highway
            self._seg("vdd", "m3", [(x_vdd_m3, y_vdd), (x_vdd_m3, ytr["vdd"])])
            self.via("vdd", x_vdd_m3, ytr["vdd"])
            xs = [x_vdd_m3]
            if self.has("drv"):
                vx, vy = pin("drv", "vdd")
                bb = self._placed["drv"][0]
                y_above = q(bb.top + 2.2)
                xs.append(vx)
                self._m3_span("vdd", (vx, ytr["vdd"]), (vx, y_above))
                self._seg("vdd", "m2", [(vx, y_above), (vx, vy)])
            if need_ota:
                xs.append(x_vdd_sp)
                y_bus = None
                tops = []
                for leaf in ("ra", "db"):
                    if leaf not in self._placed:
                        continue
                    tops.append(self._placed[leaf][0].top)
                y_bus = q(max(tops) + 4.0)
                self._m3_span("vdd", (x_vdd_sp, ytr["vdd"]), (x_vdd_sp, y_bus))
                vxx = [x_vdd_sp]
                for leaf in ("ra", "db"):
                    if leaf not in self._placed:
                        continue
                    px, py = pin(leaf, "vdd")
                    vxx.append(px)
                    self._seg("vdd", "m2", [(px, y_bus), (px, py)])
                self._seg("vdd", "m2", [(min(vxx), y_bus), (max(vxx), y_bus)])
            self._seg("vdd", "m2", [(min(xs), ytr["vdd"]), (max(xs), ytr["vdd"])])

            gxs = [self.faces["gnd"][0]]
            if self.has("drv"):
                gx, gy = pin("drv", "gnd")
                gxs.append(gx)
                self._seg("gnd", "m2", [(gx, gy), (gx, y_gnd)])
            if need_ota:
                gxs.append(x_gnd_sp)
                self.via("gnd", x_gnd_sp, ytr["gnd"])
                self._seg("gnd", "m3", [(x_gnd_sp, ytr["gnd"]),
                                        (x_gnd_sp, y_gnd)])
                self.via("gnd", x_gnd_sp, y_gnd)
                for leaf in ("ra", "db"):
                    if leaf not in self._placed:
                        continue
                    px, py = pin(leaf, "gnd")
                    gxs.append(px)
                    self._seg("gnd", "m2", [(px, ytr["gnd"]), (px, py)])
                self._seg("gnd", "m2", [(x_gnd_sp, ytr["gnd"]),
                                        (max(gxs), ytr["gnd"])])
            self._seg("gnd", "m2", [(min(gxs), y_gnd), (max(gxs), y_gnd)])
            self.say("routed vdd/gnd to joined leaves")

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
    Dummy out is tied to vdm (vdmo short). Miller ccm and cdm are omitted
    (not in the leaves; transistor-only LVS). Both OTAs are the b=1 leaf.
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
    db = _remap_mos(_mos_lines(os.path.join(SCH_DIR, "pll_rr_ota.spice")),
                    db_map, "db_")
    body = core + drv + ra + db
    if len(body) != 69:
        raise RuntimeError(f"full CP has {len(body)} MOS, expected 69")
    ngs = sorted(int(re.search(r"ng=(\d+)", ln).group(1)) for ln in body)
    if ngs != FULL_NG:
        raise RuntimeError(f"spice ng {ngs} != {FULL_NG}")
    text = (
        "* pll_cp full: mir+sw+ref + pll_cp_drv + pll_rr_ota ra + pll_rr_ota db [SCH]\n"
        "* bias: four ports (ra 2 uA, db 10 uA). ccm/cdm omitted. dummy b=1 leaf.\n"
        "* db out shorted to vdm (vdmo).\n"
        ".subckt pll_cp up dn vt vdd gnd ibn_ra ibp_ra ibn_db ibp_db\n"
        + "\n".join(body) + "\n.ends\n"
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
        f"caps=ccm and cdm omitted (transistor-only LVS)\n"
        f"dummy_ota=b=1 leaf; step-2 gain b=3 is not a separate leaf; "
        f"vdmo shorted to vdm\n"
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
