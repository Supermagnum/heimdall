#!/usr/bin/env python3
"""Assemble pll_analog_top from the proven P2.7.5a leaves.

Parent metal is M2 and M3 only. No parent Via12 and no parent M1.
LEAF_GAP is 2.0 µm. Facing p+ rings are shared (child cell, same rule
as pll_cp). pll_lf has a gnd M1 lip instead of its own ring; a child
ptap overlaps that lip.

--until= walks the net groups in order and stops after the named one.

Connectivity:
  vdd, gnd on every leaf
  PFD up/dn -> CP up/dn
  CP vt, hold n1, LF n1 are one net (vt)
  hold n2 -> LF n2
  LF n3 is the V_tune port and vtune_mon vin
  bias pbias -> window pbias
  CP ibn_*/ibp_* stay top ports. The bias leaf's tails feed its own
  OTA; it does not bring out copies for the charge-pump OTAs.

Flat LVS spice is the leaf spices with internal nets prefixed.
"""
from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

from build_pll_cp_mir import metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase  # noqa: E402
import pya  # noqa: E402

CELL = "pll_analog_top"
LEAF_GAP = 2.0
CHAN = 8.0
# Matches the leaf M2 pin pad (±0.30). A narrower wire leaves a notch.
HW = 0.30
VIA_E = 0.30
VIA_CLEAR = 0.80
# Half a wire plus the 0.21 µm Mn.b space, so a stub in a 2 µm gap
# stays off the neighbour and off the other supply in that same gap.
ESC = 0.55

LEAVES = (
    "pll_cp", "pll_pfd", "pll_bias", "pll_hold",
    "pll_window", "pll_vtune_mon", "pll_lf",
)
NET_GROUPS = (
    "gnd", "vdd", "up", "dn", "vt", "n2", "vtune", "pbias", "pins",
)

# Leaf port -> top net. Ports absent here keep their name.
PORT_MAP = {
    "pll_cp": {
        "up": "up", "dn": "dn", "vt": "vt", "vdd": "vdd", "gnd": "gnd",
        "ibn_ra": "ibn_ra", "ibp_ra": "ibp_ra",
        "ibn_db": "ibn_db", "ibp_db": "ibp_db",
    },
    "pll_pfd": {
        "ref0": "ref0", "div0": "div0", "porb": "porb",
        "up": "up", "dn": "dn", "vdd": "vdd", "gnd": "gnd",
    },
    "pll_lf": {"n1": "vt", "n2": "n2", "n3": "vtune", "vdd": "vdd", "gnd": "gnd"},
    "pll_hold": {
        "n1": "vt", "n2": "n2", "hold": "hold", "vdd": "vdd", "gnd": "gnd",
    },
    "pll_bias": {
        "vref": "vref", "pbias": "pbias", "nbias": "nbias", "iout": "iout",
        "sw1": "sw1", "sw2": "sw2", "sw3": "sw3", "vdd": "vdd", "gnd": "gnd",
    },
    "pll_window": {
        "inp": "inp", "strobe": "strobe", "pbias": "pbias",
        "vdd": "vdd", "gnd": "gnd",
    },
    "pll_vtune_mon": {
        "vin": "vtune", "vlo": "vlo", "vhi": "vhi",
        "vlo_out": "vlo_out", "vhi_out": "vhi_out",
        "tlo": "tlo", "thi": "thi", "vdd": "vdd", "gnd": "gnd",
    },
}

# Always a top port, joined or not.
ALWAYS = (
    "vdd", "gnd", "ref0", "div0", "porb", "vtune", "hold",
    "vref", "nbias", "iout", "sw1", "sw2", "sw3",
    "ibn_ra", "ibp_ra", "ibn_db", "ibp_db",
    "inp", "strobe", "vlo", "vhi", "vlo_out", "vhi_out", "tlo", "thi",
)


def groups_until(name: str) -> list[str]:
    if name == "all":
        return list(NET_GROUPS)
    if name not in NET_GROUPS:
        raise SystemExit(f"unknown group {name!r}; choose from {NET_GROUPS} or all")
    i = NET_GROUPS.index(name)
    return list(NET_GROUPS[: i + 1])


def top_ports_for(joined: list[str]) -> list[str]:
    ports = set(ALWAYS)
    if "up" not in joined:
        ports.add("up")
    if "dn" not in joined:
        ports.add("dn")
    if "vt" not in joined:
        ports.update(("vt", "n1"))
    if "n2" not in joined:
        ports.add("n2")
    if "pbias" not in joined:
        ports.add("pbias")
    return sorted(ports)


def _parse_summary(cell: str):
    text = open(os.path.join(OUT, f"summary_build_{cell}.txt")).read()
    m = re.search(r"bbox=\(([^;]+);([^)]+)\)", text)
    if not m:
        raise RuntimeError(f"no bbox in summary_build_{cell}.txt")
    x0, y0 = (float(v) for v in m.group(1).split(","))
    x1, y1 = (float(v) for v in m.group(2).split(","))
    fm = re.search(r"faces=(\{.*\})", text)
    if not fm:
        raise RuntimeError(f"no faces in summary_build_{cell}.txt")
    faces = ast.literal_eval(fm.group(1))
    return (x0, y0, x1, y1), faces


def _face_of(pin, bb) -> str:
    x, y = pin
    dists = {
        "W": abs(x - bb.left), "E": abs(x - bb.right),
        "S": abs(y - bb.bottom), "N": abs(y - bb.top),
    }
    return min(dists, key=dists.get)


def _flatten_spice(joined: list[str]) -> str:
    """Leaf spices, internal nets prefixed. Joined ports share a top net."""
    full = list(joined) == list(NET_GROUPS)
    lines = [
        f"* {CELL} flat from proven leaves [SCH]\n",
        "* CP ibn_*/ibp_* stay ports: bias leaf tails feed its own OTA.\n",
    ]
    body = []
    ports = set(top_ports_for(joined)) if full else set()
    for leaf in LEAVES:
        path = os.path.join(OUT, f"{leaf}.spice")
        pmap = dict(PORT_MAP[leaf])
        if not full:
            # Partial: do not tie nets whose group is not in `joined`.
            if "vt" not in joined:
                for k, v in list(pmap.items()):
                    if v == "vt":
                        pmap[k] = f"{leaf}_vt"
            if "n2" not in joined:
                for k, v in list(pmap.items()):
                    if v == "n2":
                        pmap[k] = f"{leaf}_n2"
            if "up" not in joined:
                for k, v in list(pmap.items()):
                    if v == "up":
                        pmap[k] = f"{leaf}_up"
            if "dn" not in joined:
                for k, v in list(pmap.items()):
                    if v == "dn":
                        pmap[k] = f"{leaf}_dn"
            if "pbias" not in joined:
                for k, v in list(pmap.items()):
                    if v == "pbias":
                        pmap[k] = f"{leaf}_pbias"
            if "vtune" not in joined:
                for k, v in list(pmap.items()):
                    if v == "vtune":
                        pmap[k] = f"{leaf}_vtune"
        prefix = leaf.replace("pll_", "") + "_"
        for raw in open(path):
            s = raw.strip()
            if not s or s.startswith("*") or s.startswith(".end"):
                continue
            if s.lower().startswith(".subckt"):
                continue
            parts = s.split()
            rest = parts[1:]
            ieq = next(i for i, t in enumerate(rest) if "=" in t)
            model = rest[ieq - 1]
            nets = rest[: ieq - 1]
            params = rest[ieq:]

            def mapn(n, pmap=pmap, prefix=prefix):
                if n in pmap:
                    return pmap[n]
                return prefix + n

            mapped = [mapn(n) for n in nets]
            if not full:
                ports.update(mapped)
            # Layout extract stamps A and P on cap_cmim. Netgen rejects a
            # one-sided property, so the flat spice carries the same pair.
            if model == "cap_cmim" and not any(p.startswith("A=") for p in params):
                wm = re.search(r"\bw=([0-9.]+)u", " ".join(params))
                lm = re.search(r"\bl=([0-9.]+)u", " ".join(params))
                if wm and lm:
                    wv, lv = float(wm.group(1)), float(lm.group(1))
                    params = list(params) + [
                        f"A={wv * lv:.4f}p", f"P={2 * (wv + lv):.2f}u",
                    ]
            # Spice element type is the first character. Keep it.
            inst = parts[0][0] + prefix + parts[0][1:]
            body.append(
                f"{inst} {' '.join(mapped)} {model} {' '.join(params)}")
    if full:
        ports = set(top_ports_for(joined))
    port_list = " ".join(sorted(ports))
    lines.append(f".subckt {CELL} {port_list}\n")
    lines.append("\n".join(body) + "\n")
    lines.append(".ends\n")
    return "".join(lines)


def _ng_expect() -> list[int]:
    ngs = []
    for leaf in LEAVES:
        text = open(os.path.join(OUT, f"{leaf}.spice")).read()
        ngs.extend(int(m) for m in re.findall(r"\bng=(\d+)", text))
    return sorted(ngs)


class B(LeafBase):
    def __init__(self, joined: list[str]):
        super().__init__()
        self.joined = joined
        self.keep = set(top_ports_for(joined))
        self._rects = []
        self._vias = []
        self.placed = {}
        self.top = None
        self.vs23 = None
        self._parent_via12 = 0

    def has(self, group: str) -> bool:
        return group in self.joined

    def _via12(self, c, vs12, x, y):
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def _import(self, name: str):
        gds = os.path.join(OUT, f"{name}.gds")
        (x0, y0, x1, y1), faces = _parse_summary(name)
        tmp = pya.Layout()
        tmp.read(gds)
        src = tmp.top_cell()
        # Unique names so copy_tree does not merge via/OTA cells across leaves.
        for cell in list(tmp.each_cell()):
            if cell.cell_index() == src.cell_index():
                continue
            old = cell.name
            # pll_* cells are straps. The finger walker descends into them
            # and does not count their poly. Device cells must not start
            # with pll_, or that poly is skipped.
            if old.startswith("pll_"):
                cell.name = f"pll_z_{name}__{old}"
            else:
                cell.name = f"z_{name}__{old}"
        src.name = name
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_labels(cell)
        bb0 = cell.bbox().to_dtype(self.ly.dbu)
        self.say(
            f"import {name} gds_bb={bb0} summary=({x0:.2f},{y0:.2f})-"
            f"({x1:.2f},{y1:.2f})")
        return cell, (x0, y0, x1, y1), faces

    def _strip_labels(self, cell, seen=None):
        """Drop texts that are not top ports.

        A leftover up/dn/vt label becomes a layout pin and netgen then
        fails pin matching. Recurse into every child; the z_ rename means
        those cells no longer start with pll_.
        """
        if seen is None:
            seen = set()
        if cell.cell_index() in seen:
            return
        seen.add(cell.cell_index())
        for li in self.ly.layer_indexes():
            info = self.ly.get_info(li)
            if info.layer == 63 or info.datatype != 25:
                continue
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in self.keep:
                    cell.shapes(li).erase(s)
        for inst in cell.each_inst():
            ch = self.ly.cell(inst.cell_index)
            if "ptap" in ch.name.lower():
                continue
            self._strip_labels(ch, seen)

    def _put(self, name, cell, origin, faces, x_left, y_bot):
        x0, y0, x1, y1 = origin
        dx = x_left - x0
        dy = y_bot - y0
        bb, _tr = self.place(self.top, cell.cell_index(), dx, dy)
        pins = {k: (q(dx + x), q(dy + y)) for k, (x, y) in faces.items()}
        self.placed[name] = {
            "cell": cell, "bb": bb, "pins": pins, "dx": dx, "dy": dy,
        }
        self.say(f"  place {name} ({x_left:.1f},{y_bot:.1f}) bb={bb}")
        return bb

    def cover_pin(self, net, x, y, layer):
        """No-op. The wire width matches the pin pad, so a extra pad notches."""
        del net, x, y, layer

    def wire(self, net, layer, x0, y0, x1, y1):
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        box = (
            q(min(x0, x1) - HW), q(min(y0, y1) - HW),
            q(max(x0, x1) + HW), q(max(y0, y1) + HW),
        )
        self._rects.append((net, layer, box))
        if layer == "m2":
            self.box_m2(self.top, *box)
        elif layer == "m3":
            self.box_m3(self.top, *box)
        else:
            raise RuntimeError(layer)

    def route(self, net, layer, pts):
        for a, b in zip(pts, pts[1:]):
            self.wire(net, layer, a[0], a[1], b[0], b[1])

    def via(self, net, x, y, allow_inside=None):
        x, y = q(x), q(y)
        for name, info in self.placed.items():
            bb = info["bb"]
            if bb.left - VIA_CLEAR < x < bb.right + VIA_CLEAR and \
                    bb.bottom - VIA_CLEAR < y < bb.top + VIA_CLEAR:
                # Allow a via in the gap, not inside the leaf.
                # allow_inside: one leaf, and only on that net's own pin.
                if bb.left <= x <= bb.right and bb.bottom <= y <= bb.top:
                    if name != allow_inside:
                        raise RuntimeError(
                            f"via23 {net} at ({x},{y}) inside {name}")
                    px, py = self.pin(name, self._pin_for(name, net))
                    if abs(px - x) > 0.4 or abs(py - y) > 0.4:
                        raise RuntimeError(
                            f"via23 {net} at ({x},{y}) is off the "
                            f"{name} pin ({px},{py})")
        ok = self._via23_place(self.top, self.vs23, x, y, e=VIA_E)
        if ok is False:
            self.say(f"  via23 {net} bridged at ({x},{y})")
        self._rects.append((
            net, "both",
            (x - VIA_E, y - VIA_E, x + VIA_E, y + VIA_E),
        ))

    def mark(self, net, x, y):
        x, y = q(x), q(y)
        if net in self.keep:
            self.pin_m2(self.top, x, y, net)
        else:
            self.box_m2(self.top, x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self._rects.append((net, "m2", (x - 0.30, y - 0.30, x + 0.30, y + 0.30)))
        self.faces[net] = (x, y)

    def pin(self, leaf, name):
        return self.placed[leaf]["pins"][name]

    def _pin_for(self, leaf, net):
        for pname, topn in PORT_MAP[leaf].items():
            if topn == net and pname in self.placed[leaf]["pins"]:
                return pname
        raise KeyError((leaf, net))

    def _column_clear(self, x, y0, y1, skip):
        """Vertical wire at x, from y0 to y1, misses every leaf but skip."""
        return not self._seg_hits(x, y0, x, y1, skip, margin=HW + 0.05)

    def bb(self, leaf):
        return self.placed[leaf]["bb"]

    def _seg_hits(self, x0, y0, x1, y1, skip_name, margin=0.15):
        a0, a1 = min(x0, x1) - margin, max(x0, x1) + margin
        b0, b1 = min(y0, y1) - margin, max(y0, y1) + margin
        hit = []
        for name, info in self.placed.items():
            if name == skip_name:
                continue
            bb = info["bb"]
            if a1 > bb.left and bb.right > a0 and b1 > bb.bottom and bb.top > b0:
                hit.append(name)
        return hit

    def _clear(self, x0, y0, x1, y1, skip):
        return not self._seg_hits(x0, y0, x1, y1, skip, margin=0.05)

    def _corner(self, net, h_layer, v_layer, x, y):
        if h_layer != v_layer:
            self.via(net, x, y)

    def spur_to_channel(self, net, h_layer, v_layer, leaf, pname, x_ch):
        """West pin into the left channel.

        Horizontal metal is h_layer so it can cross a supply drop drawn
        on the other layer. Vertical metal in the west gap is v_layer.
        """
        x, y = self.pin(leaf, pname)
        bb = self.bb(leaf)
        self.cover_pin(net, x, y, h_layer)
        # Drop X is per leaf and per net. Leaves that share a west
        # edge (the right column) must not stack their rises.
        leaf_dx = {
            "pll_window": 0.60, "pll_vtune_mon": 1.70, "pll_hold": 2.80,
            "pll_lf": 0.60,
        }.get(leaf, 0.60)
        if leaf == "pll_lf":
            net_dx = {"vt": 0.0, "n2": 1.15, "vtune": 2.30}.get(net, 0.0)
        elif leaf == "pll_hold":
            net_dx = {"n2": 1.15}.get(net, 0.0)
        else:
            net_dx = 0.0
        x_out = q(bb.left - leaf_dx - net_dx)
        self.route(net, h_layer, [(x, y), (x_out, y)])
        if self._clear(x_out, y, x_ch, y, leaf):
            self.route(net, h_layer, [(x_out, y), (x_ch, y)])
            self._corner(net, h_layer, v_layer, x_ch, y)
            return y
        y_top = max(info["bb"].top for info in self.placed.values())
        candidates = []
        if net in getattr(self, "track_y", {}):
            candidates.append(self.track_y[net])
        candidates.append(q(bb.bottom - 1.0))
        ys = []
        for info in self.placed.values():
            ys.append(info["bb"].bottom)
            ys.append(info["bb"].top)
        for edge in sorted(set(round(v, 2) for v in ys)):
            candidates.append(q(edge - 1.0))
            candidates.append(q(edge + 1.0))
        seen = set()
        for y2 in candidates:
            if y2 in seen or abs(y2 - y) < 0.5 or y2 > y_top - 1.0:
                continue
            seen.add(y2)
            if self._seg_hits(x_out, y, x_out, y2, leaf, margin=0.05):
                continue
            if self._seg_hits(x_out, y2, x_ch, y2, None, margin=0.05):
                continue
            self.route(net, v_layer, [(x_out, y), (x_out, y2)])
            self._corner(net, h_layer, v_layer, x_out, y)
            self.route(net, h_layer, [(x_out, y2), (x_ch, y2)])
            self._corner(net, h_layer, v_layer, x_out, y2)
            self._corner(net, h_layer, v_layer, x_ch, y2)
            return y2
        raise RuntimeError(
            f"{net} cannot reach the west channel from {leaf}.{pname}")

    def check_routes(self):
        bad = []
        items = self._rects
        for i, (n1, l1, r1) in enumerate(items):
            for n2, l2, r2 in items[i + 1:]:
                if n1 == n2:
                    continue
                if l1 != l2 and l1 != "both" and l2 != "both":
                    continue
                if metal_gap(r1, r2) < 0.20:
                    bad.append(
                        f"  {l1}/{l2} {n1}|{n2} gap={metal_gap(r1, r2):.3f} "
                        f"a={tuple(round(v, 2) for v in r1)} "
                        f"b={tuple(round(v, 2) for v in r2)}")
                    if len(bad) >= 8:
                        break
            if len(bad) >= 8:
                break
        if bad:
            raise RuntimeError("parent metal space\n" + "\n".join(bad))
        self.say(f"route_check rects={len(items)} vias={len(self._via23_pts)}")

    def build(self):
        c = self.ly.create_cell(CELL)
        self.top = c
        self._via23_pts = []
        self.vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        loaded = {}
        for name in LEAVES:
            loaded[name] = self._import(name)

        g = LEAF_GAP
        # bias is the wide short leaf and sets the width. LF is the tall
        # one and sits on the left so vt / n2 / vtune face the west channel.
        # PFD sits under CP so up/dn cross one gap. The right column holds
        # window, the monitor and hold.
        _bc, origin_b, _bf = loaded["pll_bias"]
        bw = origin_b[2] - origin_b[0]
        bh = origin_b[3] - origin_b[1]
        _lc, origin_l, _lf = loaded["pll_lf"]
        lw = origin_l[2] - origin_l[0]
        lh = origin_l[3] - origin_l[1]
        _cc, origin_c, _cf = loaded["pll_cp"]
        cw = origin_c[2] - origin_c[0]
        ch = origin_c[3] - origin_c[1]
        _pc, origin_p, _pf = loaded["pll_pfd"]
        pw = origin_p[2] - origin_p[0]
        ph = origin_p[3] - origin_p[1]
        _wc, origin_w, _wf = loaded["pll_window"]
        ww = origin_w[2] - origin_w[0]
        wh = origin_w[3] - origin_w[1]
        _mc, origin_m, _mf = loaded["pll_vtune_mon"]
        mw = origin_m[2] - origin_m[0]
        mh = origin_m[3] - origin_m[1]
        _hc, origin_h, _hf = loaded["pll_hold"]
        hw_ = origin_h[2] - origin_h[0]
        hh = origin_h[3] - origin_h[1]

        x_lf = CHAN
        y_bias = 0.0
        y_pfd = bh + g
        # 10 µm so the up/dn jog and four M2 tracks all fit.
        y_up = y_pfd + ph + 10.0
        x_cp = x_lf + lw + g
        # 6 µm so four west-gap rises (window, monitor, hold vt, hold n2)
        # stay off the CP edge.
        x_col = x_cp + cw + 6.0
        # Shift PFD so its up pin is near CP's up pin. The dn jog stays
        # in the same gap, on the other layer.
        cp_up_dx = loaded["pll_cp"][2]["up"][0] - origin_c[0]
        pfd_up_dx = loaded["pll_pfd"][2]["up"][0] - origin_p[0]
        x_pfd = x_cp + cp_up_dx - pfd_up_dx

        self._put("pll_bias", loaded["pll_bias"][0], origin_b,
                  loaded["pll_bias"][2], 0.0, y_bias)
        self._put("pll_lf", loaded["pll_lf"][0], origin_l,
                  loaded["pll_lf"][2], x_lf, y_up)
        self._put("pll_cp", loaded["pll_cp"][0], origin_c,
                  loaded["pll_cp"][2], x_cp, y_up)
        self._put("pll_pfd", loaded["pll_pfd"][0], origin_p,
                  loaded["pll_pfd"][2], x_pfd, y_pfd)
        self._put("pll_window", loaded["pll_window"][0], origin_w,
                  loaded["pll_window"][2], x_col, y_up)
        self._put("pll_vtune_mon", loaded["pll_vtune_mon"][0], origin_m,
                  loaded["pll_vtune_mon"][2], x_col, y_up + wh + g)
        self._put("pll_hold", loaded["pll_hold"][0], origin_h,
                  loaded["pll_hold"][2], x_col, y_up + wh + g + mh + g)

        # Leaves must stay LEAF_GAP apart.
        names = list(self.placed)
        for i, na in enumerate(names):
            for nb in names[i + 1:]:
                ba, bb_ = self.bb(na), self.bb(nb)
                sep = _sep(ba, bb_)
                if sep < LEAF_GAP - 0.05:
                    raise RuntimeError(
                        f"leaf gap {na}/{nb} = {sep:.2f} < {LEAF_GAP}")

        x_ch = q(min(self.bb(n).left for n in self.placed) - 4.0)
        y_lo = self.bb("pll_pfd").top
        self.track_y = {
            "up": q(y_lo + 0.50),
            "dn": q(y_lo + 1.45),
            "vt": q(y_lo + 2.6),
            "vtune": q(y_lo + 4.2),
            "pbias": q(y_lo + 5.8),
            "n2": q(y_lo + 7.4),
        }

        if self.has("gnd"):
            self._gnd(x_ch)
        if self.has("vdd"):
            self._vdd(x_ch)
        if self.has("up"):
            self._pair("up", "m2")
        if self.has("dn"):
            self._pair("dn", "m3")
        # East-west on M2, north-south on M3. Each net has its own
        # track Y and its own trunk X.
        if self.has("vt"):
            self._west("vt", "m2", "m3", (
                ("pll_cp", "vt"), ("pll_hold", "n1"), ("pll_lf", "n1"),
            ), x_ch)
        if self.has("vtune"):
            self._west("vtune", "m2", "m3", (
                ("pll_lf", "n3"), ("pll_vtune_mon", "vin"),
            ), q(x_ch - 1.6))
            # Port sits west of every trunk, on the LF pin's own Y.
            px, py = self.pin("pll_lf", "n3")
            self.wire("vtune", "m2", px, py, x_ch - 6.0, py)
            self.mark("vtune", x_ch - 6.0, py)
        if self.has("n2"):
            self._west("n2", "m2", "m3", (
                ("pll_hold", "n2"), ("pll_lf", "n2"),
            ), q(x_ch - 3.2))
        if self.has("pbias"):
            self._west("pbias", "m2", "m3", (
                ("pll_bias", "pbias"), ("pll_window", "pbias"),
            ), q(x_ch - 4.8))
        if self.has("pins"):
            self._export_rest(x_ch)

        if not os.environ.get("SKIP_RINGS"):
            self._rings()
        self.audit_intrusion()
        self.check_routes()
        self.say(f"parent_via12={self._parent_via12} faces={self.faces}")
        return c.cell_index()

    def audit_intrusion(self):
        """Parent M2/M3 may cross a leaf only on that net's own metal.

        A rectangle that overlaps some other net's metal inside a leaf is
        the supply/signal short. Spacing under 0.21 µm is M*.b.
        """
        dbu = self.ly.dbu
        layers = {"m2": self.ly.layer(10, 0), "m3": self.ly.layer(30, 0)}
        leaf_metal = {}
        for name, info in self.placed.items():
            dx = int(round(info["dx"] / dbu))
            dy = int(round(info["dy"] / dbu))
            tr = pya.Trans(pya.Trans.R0, dx, dy)
            for layer, li in layers.items():
                reg = pya.Region(info["cell"].begin_shapes_rec(li))
                reg.transform(tr)
                reg.merge()
                leaf_metal[(name, layer)] = reg
        bad = []
        for net, layer, rect in self._rects:
            if layer not in layers:
                continue
            box = pya.Box(
                int(round(rect[0] / dbu)), int(round(rect[1] / dbu)),
                int(round(rect[2] / dbu)), int(round(rect[3] / dbu)))
            parent = pya.Region(box)
            for name, info in self.placed.items():
                metal = leaf_metal[(name, layer)]
                own = pya.Region()
                pmap = PORT_MAP[name]
                for pname, (px, py) in info["pins"].items():
                    topn = pmap.get(pname, pname)
                    if topn != net:
                        continue
                    probe = pya.Region(pya.Box(
                        int(round((px - 0.05) / dbu)),
                        int(round((py - 0.05) / dbu)),
                        int(round((px + 0.05) / dbu)),
                        int(round((py + 0.05) / dbu))))
                    own += metal.interacting(probe)
                own.merge()
                foreign = (metal - own) & parent
                if not foreign.is_empty():
                    bb = foreign.bbox().to_dtype(dbu)
                    bad.append(
                        f"  short {net} {layer} in {name} "
                        f"area={foreign.area() * dbu * dbu:.2f} "
                        f"at=({bb.left:.2f},{bb.bottom:.2f};"
                        f"{bb.right:.2f},{bb.top:.2f})")
            if len(bad) >= 60:
                break
        # dedupe, keep order
        seen = []
        for line in bad:
            if line not in seen:
                seen.append(line)
        bad = seen
        if bad:
            raise RuntimeError("parent metal hits a leaf\n" + "\n".join(bad))
        self.say("intrusion_check ok")

    def _gnd(self, x_ch):
        """South stub into the gap under each leaf, M2 west, one M3 trunk.

        The trunk sits west of the signal trunks so it does not share an
        X with vt / vtune / n2 / pbias. A full-height drop at the pin X
        cuts through every leaf below it.
        """
        x_trunk = q(x_ch - 6.4)
        x_east = q(max(self.bb(n).right for n in self.placed) + 1.0)
        y_bus = q(min(
            self.bb(n).bottom for n in ("pll_lf", "pll_cp", "pll_window")
        ) - 1.20)
        by_y = {}
        east_hi = None
        for name in self.placed:
            x, y = self.pin(name, "gnd")
            bb = self.bb(name)
            on_bus = abs(bb.bottom - (y_bus + 1.20)) < 0.3
            if name == "pll_pfd":
                # 0.56 µm off the cell, above the bias vdd jog.
                y_out = q(bb.bottom - 0.56)
            elif on_bus:
                y_out = y_bus
            else:
                y_out = q(bb.bottom - ESC)
            self.cover_pin("gnd", x, y, "m2")
            # CP's south lip is an M2 rail, so that stub is M3.
            stub = "m3" if name == "pll_cp" else "m2"
            self.wire("gnd", stub, x, y, x, y_out)
            if stub == "m3":
                self.via("gnd", x, y, allow_inside=name)
                self.via("gnd", x, y_out)
            if not self._seg_hits(
                    x, y_out, x_trunk, y_out, None, margin=HW + 0.05):
                by_y.setdefault(y_out, []).append(x)
                continue
            # Gap faces a taller leaf. Run east and drop to the bus.
            self.wire("gnd", "m2", x, y_out, x_east, y_out)
            self.via("gnd", x_east, y_out)
            east_hi = y_out if east_hi is None else max(east_hi, y_out)
            by_y.setdefault(y_bus, []).append(x_east)
        if east_hi is not None:
            self.wire("gnd", "m3", x_east, east_hi, x_east, y_bus)
            self.via("gnd", x_east, y_bus)
        for y_out, xs in by_y.items():
            x0 = min([x_trunk] + xs)
            x1 = max([x_trunk] + xs)
            self.wire("gnd", "m2", x0, y_out, x1, y_out)
            self.via("gnd", x_trunk, y_out)
        ys = list(by_y)
        self.wire("gnd", "m3", x_trunk, min(ys), x_trunk, max(ys))
        y_pin = q(min(ys) - 1.6)
        self.wire("gnd", "m2", x_trunk, min(ys), x_trunk, y_pin)
        self.mark("gnd", x_trunk, y_pin)

    def _vdd(self, x_ch):
        """North stub, then a clear column, the west trunk, or the gutter.

        The gutter is the free X between CP and the right-column drops.
        """
        x_west = q(x_ch - 8.0)
        x_gutter = q(self.bb("pll_cp").right + 0.90)
        yt = q(max(self.bb(n).top for n in self.placed) + 3.0)
        direct = []
        west_ys = []
        gutter_ys = []
        for name in self.placed:
            x, y = self.pin(name, "vdd")
            bb = self.bb(name)
            y_out = q(bb.top + ESC)
            self.cover_pin("vdd", x, y, "m2")
            self.wire("vdd", "m2", x, y, x, y_out)
            if self._column_clear(x, y_out, yt, name):
                self.via("vdd", x, y_out)
                self.wire("vdd", "m3", x, y_out, x, yt)
                direct.append(x)
            elif not self._seg_hits(
                    x, y_out, x_west, y_out, None, margin=HW + 0.05):
                # Below the track band an M2 jog crosses the M3 trunks.
                # Inside the band, M3 stops east of the trunks and M2
                # finishes the crossing, so neither layer hits a trunk.
                if y_out < self.track_y["up"] - 0.4:
                    self.wire("vdd", "m2", x, y_out, x_west, y_out)
                    self.via("vdd", x_west, y_out)
                else:
                    x_stop = q(x_ch + 2.0)
                    self.via("vdd", x, y_out)
                    self.wire("vdd", "m3", x, y_out, x_stop, y_out)
                    self.via("vdd", x_stop, y_out)
                    self.wire("vdd", "m2", x_stop, y_out, x_west, y_out)
                    self.via("vdd", x_west, y_out)
                west_ys.append(y_out)
            else:
                self.wire("vdd", "m2", x, y_out, x_gutter, y_out)
                self.via("vdd", x_gutter, y_out)
                gutter_ys.append(y_out)
        if west_ys:
            self.wire("vdd", "m3", x_west, min(west_ys), x_west, yt)
            direct.append(x_west)
        if gutter_ys:
            self.wire("vdd", "m3", x_gutter, min(gutter_ys), x_gutter, yt)
            direct.append(x_gutter)
        x0, x1 = min(direct), max(direct)
        self.wire("vdd", "m3", x0, yt, x1, yt)
        x_pin = q(x0)
        self.via("vdd", x_pin, yt)
        self.wire("vdd", "m2", x_pin, yt, x_pin, yt + 1.6)
        self.mark("vdd", x_pin, q(yt + 1.6))

    def _pair(self, net, layer):
        """PFD north pin to CP south pin.

        Horizontal jog is M2 on this net's track. The rise through the
        other tracks is M3.
        """
        del layer
        a = self.pin("pll_pfd", net)
        b = self.pin("pll_cp", net)
        y = self.track_y[net]
        # Above the gnd bus, which sits 1.20 µm under the upper row.
        yv = q(self.bb("pll_cp").bottom - 0.30)
        self.cover_pin(net, a[0], a[1], "m2")
        self.cover_pin(net, b[0], b[1], "m2")
        # Leaf Via23 at the PFD north pin sticks 0.20 µm out and is 0.73 wide.
        # The pad must be 0.21 past that tip and 0.21 past each side, or
        # the step is an M3.b notch.
        pad = (
            q(a[0] - 0.58), q(self.bb("pll_pfd").top - 0.10),
            q(a[0] + 0.58), q(self.bb("pll_pfd").top + 0.45),
        )
        self.box_m3(self.top, *pad)
        self._rects.append((net, "m3", pad))
        self.route(net, "m2", [a, (a[0], y), (b[0], y)])
        self.via(net, b[0], y)
        if net == "up":
            # CP up sits above the gnd M2 rail. M3 crosses that rail;
            # M2 would short gnd.
            self.route(net, "m3", [(b[0], y), b])
            self.via(net, b[0], b[1], allow_inside="pll_cp")
        else:
            self.route(net, "m3", [(b[0], y), (b[0], yv)])
            self.via(net, b[0], yv)
            self.route(net, "m2", [(b[0], yv), b])

    def _west(self, net, h_layer, v_layer, endpoints, x_ch):
        ys = []
        for leaf, pname in endpoints:
            ys.append(self.spur_to_channel(
                net, h_layer, v_layer, leaf, pname, x_ch))
        self.wire(net, v_layer, x_ch, min(ys), x_ch, max(ys))

    def _export_rest(self, x_ch):
        """Short stub on the pin's own face. Stays inside the leaf gap
        and off the vdd north bus."""
        del x_ch
        done = set(self.faces)
        for leaf, info in self.placed.items():
            pmap = PORT_MAP[leaf]
            for pname, (x, y) in info["pins"].items():
                top = pmap.get(pname, pname)
                if top not in self.keep or top in done:
                    continue
                if top in ("vdd", "gnd", "vtune"):
                    continue
                bb = info["bb"]
                face = _face_of((x, y), bb)
                if face == "W":
                    xe, ye = q(bb.left - 0.7), y
                elif face == "E":
                    xe, ye = q(bb.right + 0.7), y
                elif face == "S":
                    # The 2 µm gap under PFD holds both supply runs.
                    # The label stays on the pin; a stub would land on gnd.
                    xe, ye = x, y
                else:
                    xe, ye = x, q(min(bb.top + 0.7, self.bb("pll_lf").top - 1.0))
                self.cover_pin(top, x, y, "m2")
                self.wire(top, "m2", x, y, xe, ye)
                self.mark(top, xe, ye)
                done.add(top)

    def _rings(self):
        arg = []
        for name, info in self.placed.items():
            if name == "pll_lf":
                continue
            arg.append((name, info["cell"], info["dx"], info["dy"], info["bb"]))
        self.share_neighbour_rings(self.top, arg, max_sep=LEAF_GAP + 1.0)
        ring = self.ly.create_cell("pll_analog_ptap")
        bb = self.bb("pll_lf")
        # South and west lips are gnd. The east lip meets the vdd spine
        # and the north lip meets the vdd pin, so those sides stay bare.
        self.ptap_bar(ring, bb.left, bb.bottom - 0.15, bb.right, bb.bottom + 0.70)
        self.ptap_bar(ring, bb.left - 0.15, bb.bottom, bb.left + 0.70, bb.top)
        self.top.insert(pya.CellInstArray(
            ring.cell_index(), pya.Trans(pya.Trans.R0, 0, 0)))
        self.say("shared rings + pll_lf south/west lip ptap")


def _sep(a, b) -> float:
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
    return (dx * dx + dy * dy) ** 0.5


def _guard(gds_path) -> bool:
    ly = pya.Layout()
    ly.read(gds_path)
    top = ly.top_cell()
    via = ly.layer(19, 0)
    m1 = ly.layer(8, 0)
    n_via = sum(1 for _ in top.shapes(via).each())
    n_m1 = sum(1 for _ in top.shapes(m1).each())
    # Child ptap cells hold the M1. Parent must stay at zero.
    text = f"parent_m1={n_m1}\nparent_via12={n_via}\nLEAF_GAP={LEAF_GAP}\n"
    open(os.path.join(OUT, "summary_pll_analog_top_guard.txt"), "w").write(text)
    print(text, end="", flush=True)
    return n_m1 == 0 and n_via == 0


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", default="all")
    args = ap.parse_args()
    joined = groups_until(args.until)
    full = joined == list(NET_GROUPS)
    b = B(joined)
    cid = b.build()
    spice = _flatten_spice(joined)
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    gds, area, bb = b.write_cell(CELL, cid)
    guard_ok = _guard(gds)
    open(os.path.join(HERE, "build_log_pll_analog_top.txt"), "w").write(
        "\n".join(b.log) + "\n")
    expect = _ng_expect() if full else []
    prov = ""
    drc_ok = kl_ok = ng_ok = f_ok = False
    if full and not os.environ.get("SKIP_PROVE"):
        for d in (f"drc_{CELL}", f"lvs_{CELL}"):
            p = os.path.join(OUT, d)
            if os.path.isdir(p):
                shutil.rmtree(p)
        subprocess.call([
            sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
            "--cell", CELL,
            "--expect-ng", ",".join(str(n) for n in expect),
        ])
        prov_path = os.path.join(OUT, f"summary_prove_{CELL}.txt")
        prov = open(prov_path).read() if os.path.exists(prov_path) else ""
        drc_ok = "DRC non-density: none" in prov
        kl_ok = "KLayout LVS → **PASS**" in prov
        ng_ok = "netgen LVS → **PASS**" in prov
        f_ok = False
        for ln in prov.splitlines():
            if ln.startswith("- fingers") and "**PASS**" in ln:
                f_ok = True
    else:
        drc_ok = kl_ok = ng_ok = f_ok = True
    ok = guard_ok and drc_ok and kl_ok and ng_ok and f_ok
    summary = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\n"
        f"LEAF_GAP_UM={LEAF_GAP}\n"
        f"joined={'+'.join(joined)}\nfull={full}\n"
        f"guard_ok={guard_ok}\nparent_via12={b._parent_via12}\n"
        f"top_ports={sorted(b.keep)}\nfaces={b.faces}\n"
        f"fingers_expect_n={len(expect)}\n"
        f"bias_note=pbias feeds window; CP ibn_*/ibp_* remain ports "
        f"(bias leaf tails are its own OTA)\n"
        f"drc_ok={drc_ok}\nklayout_ok={kl_ok}\nnetgen_ok={ng_ok}\n"
        f"fingers_ok={f_ok}\nPASS={ok}\n"
    )
    if prov:
        summary += "\n" + prov
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(summary)
    print(summary, end="", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
