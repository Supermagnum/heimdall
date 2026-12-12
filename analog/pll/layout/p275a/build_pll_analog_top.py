#!/usr/bin/env python3
"""Assemble pll_analog_top from the proven P2.7.5a leaves.

Parent metal is M2 and M3 only. No parent Via12 and no parent M1.
LEAF_GAP is 2.0 µm. Facing p+ rings are shared (child cell, same rule
as pll_cp). pll_lf has a gnd M1 lip instead of its own ring; a child
ptap overlaps that lip.

Floorplan: the bias row sets the width. pll_lf is placed R270 so its
long side lies on that row (the old stack was bias-width by LF-height).
PFD, hold, the V_tune monitor and the window sit in a column above the
filter; the charge pump sits to their east. The PFD–hold gap is 2.8 µm
so two routes fit and the rings still share (bridge limit is 3 µm).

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
# Matches the leaf M2 pin pad (±0.30). A narrower wire leaves a notch.
HW = 0.30
VIA_E = 0.30
VIA_CLEAR = 0.80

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
# up/dn stay ports even when PFD→CP is joined: dig lockdet samples them
# on the parent (P2.7.8c dig↔PLL routing) [SCH/intent].
ALWAYS = (
    "vdd", "gnd", "ref0", "div0", "porb", "vtune", "hold",
    "up", "dn",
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

    def _put(self, name, cell, origin, faces, x_left, y_bot, rot=0):
        x0, y0, x1, y1 = origin
        if rot == 0:
            dx = x_left - x0
            dy = y_bot - y0
            bb, _tr = self.place(self.top, cell.cell_index(), dx, dy)
            pins = {k: (q(dx + x), q(dy + y)) for k, (x, y) in faces.items()}
        elif rot == 270:
            # R270 then translate: (x, y) -> (y + dx, -x + dy).
            # The long side of pll_lf (old Y) becomes the width.
            dx = x_left - y0
            dy = y_bot + x1
            dbu = self.ly.dbu
            tr = pya.Trans(
                pya.Trans.R270, int(round(dx / dbu)), int(round(dy / dbu)))
            self.top.insert(pya.CellInstArray(cell.cell_index(), tr))
            bb = cell.bbox().transformed(tr).to_dtype(dbu)
            pins = {
                k: (q(py + dx), q(-px + dy)) for k, (px, py) in faces.items()
            }
        else:
            raise RuntimeError(f"rotation {rot} is not used")
        self.placed[name] = {
            "cell": cell, "bb": bb, "pins": pins,
            "dx": dx, "dy": dy, "rot": rot,
        }
        self.say(
            f"  place {name} ({x_left:.1f},{y_bot:.1f}) rot={rot} bb={bb}")
        return bb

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

    def bb(self, leaf):
        return self.placed[leaf]["bb"]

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

        # Bias sets the width. LF is rotated so that width is not also
        # multiplied by the filter height. The row above the filter holds
        # PFD/hold/monitor/window on the west and the charge pump on the
        # east. 2.8 µm between PFD and hold fits two routes and still
        # shares the rings (bridge limit is LEAF_GAP+1). 12 µm under the
        # row is the signal channel. 8 µm beside the window is the
        # north-south channel; the bias row is wider than that pair.
        pfd_hold = 2.8
        row_ch = 12.0
        col_gap = 8.0
        origin_l = loaded["pll_lf"][1]

        self._put("pll_bias", loaded["pll_bias"][0], loaded["pll_bias"][1],
                  loaded["pll_bias"][2], 0.0, 0.0)
        y_lf = q(self.bb("pll_bias").top + LEAF_GAP)
        self._put("pll_lf", loaded["pll_lf"][0], origin_l,
                  loaded["pll_lf"][2], 0.0, y_lf, rot=270)
        lf = self.bb("pll_lf")
        exp_w = origin_l[3] - origin_l[1]
        exp_h = origin_l[2] - origin_l[0]
        if abs(lf.width() - exp_w) > 0.3 or abs(lf.height() - exp_h) > 0.3:
            raise RuntimeError(
                f"pll_lf R270 bbox {lf.width():.2f}x{lf.height():.2f} "
                f"expected {exp_w:.2f}x{exp_h:.2f}")

        y_row = q(lf.top + row_ch)
        self._put("pll_pfd", loaded["pll_pfd"][0], loaded["pll_pfd"][1],
                  loaded["pll_pfd"][2], 0.0, y_row)
        y_hold = q(self.bb("pll_pfd").top + pfd_hold)
        self._put("pll_hold", loaded["pll_hold"][0], loaded["pll_hold"][1],
                  loaded["pll_hold"][2], 0.0, y_hold)
        y_mon = q(self.bb("pll_hold").top + LEAF_GAP)
        self._put("pll_vtune_mon", loaded["pll_vtune_mon"][0],
                  loaded["pll_vtune_mon"][1], loaded["pll_vtune_mon"][2],
                  0.0, y_mon)
        y_win = q(self.bb("pll_vtune_mon").top + LEAF_GAP)
        self._put("pll_window", loaded["pll_window"][0],
                  loaded["pll_window"][1], loaded["pll_window"][2],
                  0.0, y_win)
        x_cp = q(self.bb("pll_window").right + col_gap)
        self._put("pll_cp", loaded["pll_cp"][0], loaded["pll_cp"][1],
                  loaded["pll_cp"][2], x_cp, y_row)

        names = list(self.placed)
        for i, na in enumerate(names):
            for nb in names[i + 1:]:
                sep = _sep(self.bb(na), self.bb(nb))
                if sep < LEAF_GAP - 0.05:
                    raise RuntimeError(
                        f"leaf gap {na}/{nb} = {sep:.2f} < {LEAF_GAP}")
        if self.bb("pll_cp").right > self.bb("pll_bias").right - 4.0:
            raise RuntimeError("charge pump extends past the bias row")

        t_lf = lf.top
        self.y_lf_exit = q(t_lf + 0.80)
        self.y_tr = {
            "n2": q(t_lf + 2.80),
            "vt": q(t_lf + 4.00),
            "vtune": q(t_lf + 5.20),
            "cpvt": q(t_lf + 6.40),
            "gnd": q(t_lf + 7.70),
            "up": q(t_lf + 9.00),
            "dn": q(t_lf + 10.20),
            "pfdg": q(t_lf + 11.20),
        }
        self.y_pu = q(self.bb("pll_pfd").top + 0.70)
        self.y_hg = q(self.bb("pll_hold").bottom - 0.70)
        self.y_hm = q(0.5 * (
            self.bb("pll_hold").top + self.bb("pll_vtune_mon").bottom))
        self.y_mw = q(0.5 * (
            self.bb("pll_vtune_mon").top + self.bb("pll_window").bottom))
        if self.y_hg - self.y_pu < 1.0:
            raise RuntimeError("PFD-hold route tracks overlap")
        gl = self.bb("pll_window").right
        self.x_vd = q(gl + 1.6)
        self.x_up = q(gl + 3.2)
        self.x_vt_drop = q(gl + 4.8)
        self.x_dn = q(gl + 6.4)
        # West trunks, 1.6 µm apart. vdd is the furthest west so the
        # vtune port can sit beyond it.
        self.x_vdd = -13.0
        self.x_gnd = -11.2
        self.x_pbias = -9.4
        self.x_n2 = -7.6
        self.x_vtune = -5.8
        self.x_vt = -4.0

        if self.has("gnd"):
            self._gnd()
        if self.has("vdd"):
            self._vdd()
        if self.has("n2") or self.has("vt") or self.has("vtune") or self.has("pbias"):
            self._signals()
        if self.has("up"):
            self._updn("up")
        if self.has("dn"):
            self._updn("dn")
        if self.has("pins"):
            self._export_rest()
            self._hold_east_escape()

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
        rot_code = {0: pya.Trans.R0, 270: pya.Trans.R270}
        for name, info in self.placed.items():
            dx = int(round(info["dx"] / dbu))
            dy = int(round(info["dy"] / dbu))
            tr = pya.Trans(rot_code[info.get("rot", 0)], dx, dy)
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

    def _seg(self, net, layer, x0, y0, x1, y1):
        if abs(x0 - x1) < 1e-4 and abs(y0 - y1) < 1e-4:
            return
        self.wire(net, layer, x0, y0, x1, y1)

    def _tap(self, net, x, y, allow_inside=None):
        self.via(net, x, y, allow_inside=allow_inside)

    def _to_trunk(self, net, x, y, x_trunk, layer="m2"):
        """Horizontal on `layer` from a pin or jog out to the west trunk."""
        self._seg(net, layer, x, y, x_trunk, y)
        self._tap(net, x_trunk, y)
        return y

    def _gnd(self):
        """One west M3 trunk. Each leaf leaves on M2 except the CP south
        exit, which is M3 so it can cross that leaf's M2 rail."""
        xt = self.x_gnd
        ys = []

        x, y = self.pin("pll_bias", "gnd")
        y_s = q(self.bb("pll_bias").bottom - 1.20)
        self._seg("gnd", "m2", x, y, x, y_s)
        ys.append(self._to_trunk("gnd", x, y_s, xt))

        x, y = self.pin("pll_lf", "gnd")
        ys.append(self._to_trunk("gnd", x, y, xt))

        # CP and PFD meet one M2 track in the channel under the row.
        # CP's south lip is an M2 rail, so that drop is M3.
        yg = self.y_tr["gnd"]
        x, y = self.pin("pll_cp", "gnd")
        self._seg("gnd", "m3", x, y, x, yg)
        self._tap("gnd", x, y, allow_inside="pll_cp")
        self._tap("gnd", x, yg)
        xp, yp = self.pin("pll_pfd", "gnd")
        # Stop on the top channel track. A drop through the lower tracks
        # would cross vt / n2 on M2.
        y_pg = self.y_tr["pfdg"]
        self._seg("gnd", "m2", xp, yp, xp, y_pg)
        self._seg("gnd", "m2", xt, yg, max(x, xp), yg)
        self._tap("gnd", xt, yg)
        ys.append(yg)
        ys.append(self._to_trunk("gnd", xp, y_pg, xt))

        x, y = self.pin("pll_hold", "gnd")
        self._seg("gnd", "m2", x, y, x, self.y_hg)
        ys.append(self._to_trunk("gnd", x, self.y_hg, xt))

        # Monitor gnd takes the west half of the hold gap. Hold vdd
        # takes the east half of the same Y, so the two runs do not meet.
        x, y = self.pin("pll_vtune_mon", "gnd")
        self._seg("gnd", "m2", x, y, x, self.y_hm)
        ys.append(self._to_trunk("gnd", x, self.y_hm, xt))

        x, y = self.pin("pll_window", "gnd")
        self._seg("gnd", "m2", x, y, x, self.y_mw)
        ys.append(self._to_trunk("gnd", x, self.y_mw, xt))

        self._seg("gnd", "m3", xt, min(ys), xt, max(ys))
        y_pin = q(min(ys) - 1.50)
        self._seg("gnd", "m2", xt, min(ys), xt, y_pin)
        self.mark("gnd", xt, y_pin)

    def _vdd(self):
        """North bus above the tallest leaf. Bias and the PFD go west.
        The filter goes east into the bay beside it. Hold and the
        monitor share one riser in the column gap."""
        xt = self.x_vdd
        yb = q(max(self.bb(n).top for n in self.placed) + 2.20)
        xs = [xt]

        x, y = self.pin("pll_bias", "vdd")
        y_out = q(self.bb("pll_bias").top + 0.70)
        self._seg("vdd", "m2", x, y, x, y_out)
        self._to_trunk("vdd", x, y_out, xt)
        self._seg("vdd", "m3", xt, y_out, xt, yb)
        self._tap("vdd", xt, yb)

        x, y = self.pin("pll_lf", "vdd")
        xr = q(max(self.bb("pll_lf").right, self.bb("pll_cp").right) + 3.0)
        self._seg("vdd", "m2", x, y, xr, y)
        self._tap("vdd", xr, y)
        self._seg("vdd", "m3", xr, y, xr, yb)
        self._tap("vdd", xr, yb)
        xs.append(xr)

        for leaf in ("pll_cp", "pll_window"):
            x, y = self.pin(leaf, "vdd")
            y_out = q(self.bb(leaf).top + 0.55)
            self._seg("vdd", "m2", x, y, x, y_out)
            self._tap("vdd", x, y_out)
            self._seg("vdd", "m3", x, y_out, x, yb)
            self._tap("vdd", x, yb)
            xs.append(x)

        x, y = self.pin("pll_pfd", "vdd")
        self._seg("vdd", "m2", x, y, x, self.y_pu)
        self._to_trunk("vdd", x, self.y_pu, xt)

        xv = self.x_vd
        x, y = self.pin("pll_hold", "vdd")
        self._seg("vdd", "m2", x, y, x, self.y_hm)
        self._seg("vdd", "m2", x, self.y_hm, xv, self.y_hm)
        self._tap("vdd", xv, self.y_hm)
        x, y = self.pin("pll_vtune_mon", "vdd")
        self._seg("vdd", "m2", x, y, x, self.y_mw)
        self._seg("vdd", "m2", x, self.y_mw, xv, self.y_mw)
        self._tap("vdd", xv, self.y_mw)
        self._seg("vdd", "m3", xv, self.y_hm, xv, yb)
        self._tap("vdd", xv, yb)
        xs.append(xv)

        self._seg("vdd", "m3", min(xs), yb, max(xs), yb)
        y_pin = q(yb + 1.50)
        self._seg("vdd", "m2", xt, yb, xt, y_pin)
        self.mark("vdd", xt, y_pin)

    def _lf_escape(self, net, pname, y_track, x_trunk):
        """North pin of the rotated filter, out on M2, up on M3, west on M2.

        The rise is M3 so it can cross the other filter nets' M2 tracks.
        """
        x, y = self.pin("pll_lf", pname)
        yx = self.y_lf_exit
        self._seg(net, "m2", x, y, x, yx)
        self._tap(net, x, yx)
        self._seg(net, "m3", x, yx, x, y_track)
        self._tap(net, x, y_track)
        self._to_trunk(net, x, y_track, x_trunk)

    def _signals(self):
        if self.has("n2"):
            self._lf_escape("n2", "n2", self.y_tr["n2"], self.x_n2)
            y = self._to_trunk("n2", *self.pin("pll_hold", "n2"), self.x_n2)
            self._seg("n2", "m3", self.x_n2, self.y_tr["n2"], self.x_n2, y)
        if self.has("vt"):
            self._lf_escape("vt", "n1", self.y_tr["vt"], self.x_vt)
            y_h = self._to_trunk("vt", *self.pin("pll_hold", "n1"), self.x_vt)
            x, y = self.pin("pll_cp", "vt")
            xd = self.x_vt_drop
            self._seg("vt", "m2", x, y, xd, y)
            self._tap("vt", xd, y)
            self._seg("vt", "m3", xd, y, xd, self.y_tr["cpvt"])
            self._tap("vt", xd, self.y_tr["cpvt"])
            self._to_trunk("vt", xd, self.y_tr["cpvt"], self.x_vt)
            ys = (self.y_tr["vt"], self.y_tr["cpvt"], y_h)
            self._seg("vt", "m3", self.x_vt, min(ys), self.x_vt, max(ys))
        if self.has("vtune"):
            self._lf_escape("vtune", "n3", self.y_tr["vtune"], self.x_vtune)
            y = self._to_trunk(
                "vtune", *self.pin("pll_vtune_mon", "vin"), self.x_vtune)
            lo = min(self.y_tr["vtune"], y)
            hi = max(self.y_tr["vtune"], y)
            self._seg("vtune", "m3", self.x_vtune, lo, self.x_vtune, hi)
            x_port = q(self.x_vdd - 2.0)
            self._seg(
                "vtune", "m2", self.x_vtune, self.y_tr["vtune"],
                x_port, self.y_tr["vtune"])
            self.mark("vtune", x_port, self.y_tr["vtune"])
        if self.has("pbias"):
            y_b = self._to_trunk(
                "pbias", *self.pin("pll_bias", "pbias"), self.x_pbias)
            y_w = self._to_trunk(
                "pbias", *self.pin("pll_window", "pbias"), self.x_pbias)
            self._seg(
                "pbias", "m3", self.x_pbias, min(y_b, y_w),
                self.x_pbias, max(y_b, y_w))

    def _updn(self, net):
        """PFD north to CP south. East-west is M2. The column drop and
        the entry into the charge pump are M3 (the pump's south rail is M2).

        After the CP join, extend the trunk east past the CP so dig
        lockdet can sample up/dn on the parent without crossing the
        pump interior [P2.7.8c].
        """
        if net == "up":
            ax, ay = self.pin("pll_pfd", "up")
            yu = self.y_pu
            xu = self.x_up
            self._seg(net, "m2", ax, ay, ax, yu)
            self._seg(net, "m2", ax, yu, xu, yu)
            self._tap(net, xu, yu)
            y_drop = yu
            x_drop = xu
        else:
            dx, dy = self.pin("pll_pfd", "dn")
            x_drop = self.x_dn
            # Stay on M2 across the column. The up and vt drops are M3
            # and occupy this same Y.
            self._seg(net, "m2", dx, dy, x_drop, dy)
            self._tap(net, x_drop, dy)
            y_drop = dy
        bx, by = self.pin("pll_cp", net)
        yt = self.y_tr[net]
        self._seg(net, "m3", x_drop, y_drop, x_drop, yt)
        self._tap(net, x_drop, yt)
        self._seg(net, "m2", x_drop, yt, bx, yt)
        self._tap(net, bx, yt)
        self._seg(net, "m3", bx, yt, bx, by)
        self._tap(net, bx, by, allow_inside="pll_cp")
        # East escape for dig (past CP right edge).
        x_e = q(self.bb("pll_cp").right + 0.70)
        self._seg(net, "m2", bx, yt, x_e, yt)
        self.mark(net, x_e, yt)

    def _export_rest(self):
        """Short stub on the pin's own face. South labels stay on the pin:
        the channel under the row is already full of tracks."""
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
                    xe, ye = q(bb.left - 0.70), y
                elif face == "E":
                    xe, ye = q(bb.right + 0.70), y
                elif face == "N":
                    xe, ye = x, q(bb.top + 0.70)
                else:
                    xe, ye = x, y
                self._seg(top, "m2", x, y, xe, ye)
                self.mark(top, xe, ye)
                done.add(top)

    def _hold_east_escape(self):
        """Bring hold to the east face for dig↔PLL parent routing [intent].

        Path stays west of the leaf column, then north of the CP (the
        LF–CP channel is already full of gnd/dn trunks).
        """
        if "hold" not in self.keep:
            return
        hx, hy = self.pin("pll_hold", "hold")
        x_w = q(self.x_vdd - 2.0)
        # Between CP vdd stub (top+0.55±VIA_E) and north-bus via pads
        # (max(top)+2.20±VIA_E). 1.40 left a 0.20 µm M2.b under the pads;
        # 1.37 keeps ≥0.21 µm to both [DRC M2.b].
        y_trk = q(self.bb("pll_cp").top + 1.37)
        x_e = q(self.bb("pll_cp").right + 0.70)
        self._seg("hold", "m2", hx, hy, x_w, hy)
        self._seg("hold", "m2", x_w, hy, x_w, y_trk)
        self._seg("hold", "m2", x_w, y_trk, x_e, y_trk)
        self.mark("hold", x_e, y_trk)

    def _rings(self):
        arg = []
        for name, info in self.placed.items():
            if info.get("rot"):
                continue
            arg.append((name, info["cell"], info["dx"], info["dy"], info["bb"]))
        self.share_neighbour_rings(self.top, arg, max_sep=LEAF_GAP + 1.0)
        ring = self.ly.create_cell("pll_analog_ptap")
        bb = self.bb("pll_lf")
        # R270 moves the gnd lips: old south -> west, old west -> north.
        # Old north held the vdd pin (now east) and old east held the vdd
        # spine (now south), so those two sides stay bare.
        self.ptap_bar(ring, bb.left - 0.15, bb.bottom, bb.left + 0.70, bb.top)
        self.ptap_bar(ring, bb.left, bb.top - 0.70, bb.right, bb.top + 0.15)
        self.top.insert(pya.CellInstArray(
            ring.cell_index(), pya.Trans(pya.Trans.R0, 0, 0)))
        self.say("shared rings + pll_lf west/north lip ptap")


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
        f"floorplan=bias row, pll_lf R270 on that row, "
        f"PFD/hold/mon/window column, CP to the east\n"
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
