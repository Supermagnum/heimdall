"""Compact pll_cp floorplan [decisions 2026-12-11].

Minimum leaf gap is LEAF_GAP_UM (2.0). Mn space is 0.21 µm; 2.0 µm holds
one 0.56 µm parent wire with 0.72 µm clearance to each leaf pin. Where a
face carries several signals the leaves are CHAN_UM (8 µm) apart and the
routes sit in that channel, not in the 2 µm gap.

    [ sw at drv's NE corner ]
    [ mir ]  CHAN  [ drv ]
    [ ref ]        [     ]

OTAs stack above that, 2 µm apart, Miller caps inside the leaves on the
east. West apron (M3 spines) carries the long north-south nets. Parent
metal is M2/M3 only.
"""
from __future__ import annotations

from build_pll_cp_drv import B as DrvB
from build_pll_cp_mir import B as MirB
from build_pll_cp_mir import q
from build_pll_cp_ref import B as RefB
from build_pll_cp_sw import B as SwB
from build_pll_rr_ota import Bdb, Bra

# Imported lazily so this module can load before assemble finishes.
def _consts():
    from build_pll_cp_assemble import (
        CHAN_UM, LEAF_GAP_UM, _face_of, _outside, _pinmap,
    )
    return LEAF_GAP_UM, CHAN_UM, _face_of, _outside, _pinmap


def _shared_ptap(b, gap):
    """p+ frame and one wall per 2 um neighbour channel, on pll_cp_ptap.

    The bar overlaps each leaf 0.45 um, onto the 0.55 um gnd M1 lip.
    Nothing is drawn on the top cell, so parent M1 stays 0.
    """
    ring_in = 0.45
    ring_out = 0.75
    boxes = [(name, bb) for name, (bb, _pins) in b._placed.items()]
    left = min(bb.left for _n, bb in boxes)
    bot = min(bb.bottom for _n, bb in boxes)
    right = max(bb.right for _n, bb in boxes)
    top = max(bb.top for _n, bb in boxes)
    cell = b.ly.create_cell("pll_cp_ptap")

    def bar(x0, y0, x1, y1):
        b.ptap_bar(cell, x0, y0, x1, y1)

    bar(left - ring_out, bot - ring_out, right + ring_out, bot + ring_in)
    bar(left - ring_out, top - ring_in, right + ring_out, top + ring_out)
    bar(left - ring_out, bot - ring_out, left + ring_in, top + ring_out)
    bar(right - ring_in, bot - ring_out, right + ring_out, top + ring_out)
    n_wall = 0
    for i, (na, ba) in enumerate(boxes):
        for nb, bb in boxes[i + 1:]:
            if ba.right <= bb.left + 0.01:
                g, lo, hi, vertical = bb.left - ba.right, ba, bb, True
            elif bb.right <= ba.left + 0.01:
                g, lo, hi, vertical = ba.left - bb.right, bb, ba, True
            elif ba.top <= bb.bottom + 0.01:
                g, lo, hi, vertical = bb.bottom - ba.top, ba, bb, False
            elif bb.top <= ba.bottom + 0.01:
                g, lo, hi, vertical = ba.bottom - bb.top, bb, ba, False
            else:
                continue
            if g > gap + 0.25:
                continue
            if vertical:
                y0 = max(lo.bottom, hi.bottom)
                y1 = min(lo.top, hi.top)
                if y1 - y0 < 0.5:
                    continue
                bar(lo.right - ring_in, y0, hi.left + ring_in, y1)
                kind = "vertical"
            else:
                x0 = max(lo.left, hi.left)
                x1 = min(lo.right, hi.right)
                if x1 - x0 < 0.5:
                    continue
                bar(x0, lo.top - ring_in, x1, hi.bottom + ring_in)
                kind = "horizontal"
            n_wall += 1
            b.say(f"shared wall {na}|{nb} {kind} gap={g:.2f}")
    b.place(b.top, cell.cell_index(), 0.0, 0.0)
    b.say(
        f"shared_ring frame=({left:.2f},{bot:.2f})-({right:.2f},{top:.2f}) "
        f"walls={n_wall}")
    return n_wall


def layout_compact(b):
    G, CH, _face_of, _outside, _pinmap = _consts()
    b.say(f"LEAF_GAP_UM={G} CHAN_UM={CH}")
    b.say(
        "gap: Mn space 0.21 um; 2.0 um fits one 0.56 um wire "
        "(0.72 um to each pin). Signal faces use the 8 um channel.")
    b.say(f"joined={'+'.join(b.joined)}")
    b.say("parent_metal=M2/M3 parent_via12=forbidden [join rule]")

    kw = {"ring": False}
    mir_c, mf = b._import("pll_cp_mir", MirB, "build", **kw)
    sw_c, sf = b._import("pll_cp_sw", SwB, "build", **kw)
    ref_c, rf = b._import("pll_cp_ref", RefB, "build", **kw)
    drv_c, df = b._import("pll_cp_drv", DrvB, "build", **kw)
    sbb = sw_c.bbox().to_dtype(b.ly.dbu)
    dbb = drv_c.bbox().to_dtype(b.ly.dbu)
    meta = []

    def put(name, cell, faces, left, bottom):
        bb0 = cell.bbox().to_dtype(b.ly.dbu)
        x0 = left - bb0.left
        y0 = bottom - bb0.bottom
        bb, _ = b.place(b.top, cell.cell_index(), x0, y0)
        pins = {k: (q(x0 + faces[k][0]), q(y0 + faces[k][1])) for k in faces}
        b._placed[name] = (bb, _pinmap(pins))
        meta.append((name, cell, x0, y0, bb))
        b.say(f"place {name}={bb}")
        return bb, pins

    bb_ref, rp = put("ref", ref_c, rf, 0.0, 0.0)
    bb_mir, mp = put("mir", mir_c, mf, bb_ref.left, bb_ref.top + G)
    # East of mir and entirely below it, so mir's east pins are not
    # looking into the driver. A via in that face stays out of drv.
    drv_w = dbb.width()
    drv_h = dbb.height()
    # 3.6 um holds two via columns (centers 1.0 and 2.6 um off mir).
    drv_left = q(bb_mir.right + 3.6)
    drv_bottom = q(bb_mir.bottom - G - drv_h)
    if b.has("drv"):
        bb_drv, dp = put("drv", drv_c, df, drv_left, drv_bottom)
    else:
        bb_drv = None
        dp = None
        # Virtual box so sw still sits on the full-chip right edge.
        class _B:
            pass
        bb_drv = _B()
        bb_drv.left = drv_left
        bb_drv.bottom = drv_bottom
        bb_drv.right = q(drv_left + drv_w)
        bb_drv.top = q(drv_bottom + drv_h)
    bb_sw, sp = put(
        "sw", sw_c, sf,
        q(bb_drv.right - sbb.width()),
        q(bb_drv.top + G))

    bb_db = bb_ra = None
    dbp = rap = None
    if b.has("ota_db") or b.has("ota_ra"):
        db_c, dbf = b._import("pll_rr_ota_db", Bdb, "build", **kw)
        ra_c, raf = b._import("pll_rr_ota_ra", Bra, "build", **kw)
        top_core = max(bb_mir.top, bb_sw.top, bb_ref.top)
        if b.has("drv"):
            top_core = max(top_core, b._placed["drv"][0].top)
        # Band of M2 tracks between the core and the OTAs. 2 µm cannot
        # hold the cross-chip nets; 32 µm fits eight tracks at 3.6 µm.
        if b.has("ota_db"):
            bb_db, raw = put("db", db_c, dbf, bb_ref.left, q(top_core + 20.0))
            dbp = {
                "vt": [raw["inp"]],
                "vdm": [raw["inn"], raw["out"]],
                "ibn_db": [raw["ibn"]],
                "ibp_db": [raw["ibp"]],
                "vdd": [raw["vdd"]],
                "gnd": [raw["gnd"]],
            }
            b._placed["db"] = (bb_db, dbp)
        if b.has("ota_ra"):
            bot = q(bb_db.top + G) if bb_db is not None else q(top_core + 20.0)
            bb_ra, raw = put("ra", ra_c, raf, bb_ref.left, bot)
            rap = {
                "vr": [raw["inp"]],
                "vt": [raw["inn"]],
                "pg": [raw["out"]],
                "ibn_ra": [raw["ibn"]],
                "ibp_ra": [raw["ibp"]],
                "vdd": [raw["vdd"]],
                "gnd": [raw["gnd"]],
            }
            b._placed["ra"] = (bb_ra, rap)
    b._check_leaves()
    # One shared p+ frame plus a wall in each 2 um channel, on a child
    # cell so the top stays free of M1.
    _shared_ptap(b, G)
    _route(b, G, CH)
    b.say(f"faces={b.faces}")


def _route(b, G, CH):
    _, _, _face_of, _outside, _ = _consts()

    def bb(name):
        return b._placed[name][0]

    def pin(name, net, i=0):
        return b._placed[name][1][net][i]

    def has(name):
        return name in b._placed

    R, M, S = bb("ref"), bb("mir"), bb("sw")
    D = bb("drv") if has("drv") else None
    tops = [R.top, M.top, S.top]
    bots = [R.bottom, M.bottom, S.bottom]
    rights = [R.right, M.right, S.right]
    lefts = [R.left, M.left, S.left]
    if D is not None:
        tops.append(D.top)
        bots.append(D.bottom)
        rights.append(D.right)
        lefts.append(D.left)
    if has("db"):
        DB = bb("db")
        tops.append(DB.top)
        bots.append(DB.bottom)
        rights.append(DB.right)
        lefts.append(DB.left)
    else:
        DB = None
    if has("ra"):
        RA = bb("ra")
        tops.append(RA.top)
        bots.append(RA.bottom)
        rights.append(RA.right)
        lefts.append(RA.left)
    else:
        RA = None

    west0 = q(min(lefts) - 4.0)
    x_ge = q(max(rights) + 4.0)
    east0 = q(max(rights) + 8.0)
    y0 = q(max(S.top, M.top) + 3.0)

    def yb(i):
        return q(y0 + i * 1.8)
    # One M3 spine per net. Pitch 3.6 µm (> 0.56 wire + 0.45 check).
    order = ["gnd", "vdd", "nb", "vt", "vdm", "vr", "pg",
             "ibn_db", "ibp_db", "ibn_ra", "ibp_ra"]
    tx = {n: q(west0 - i * 2.0) for i, n in enumerate(order)}
    ex = {n: q(east0 + i * 2.0) for i, n in enumerate(
        ["pz", "upd", "dnb", "dnd", "dn", "vdm_e"])}
    y_south = q(min(bots) - 4.0)
    y_north = q(max(tops) + 4.0)
    x_ch = q(M.right + CH / 2.0)

    spines = {}  # net -> list of (x, y) via sites; M3 joins them per x

    def add_spine(net, x, y):
        spines.setdefault(net, []).append((q(x), q(y)))

    def m2(net, *pts, hw=None):
        b.route(net, "m2", list(pts), hw=hw)

    x_nz = q(M.right + 4.0)
    # pg/pz pins sit above drv, so their risers are in the open bay,
    # not in the 8 µm channel (that channel is for nz and the drv gates).
    x_pg = q(M.right + 10.0)
    x_pz = q(M.right + 14.0)
    x_up = q(M.right + 6.4)
    x_upd = q(M.right + 2.2)
    x_jog = q(min(lefts) - 1.6)
    x_vt = q(S.left - 3.0)
    x_upb = q(S.left - 6.5)
    x_dnd = q(S.left - 10.0)
    x_nzs = q(S.left - 13.5)

    def flush():
        by = {}
        for net, pts in spines.items():
            cols = {}
            for x, y in pts:
                cols.setdefault(x, []).append(y)
            for x, ys in cols.items():
                ys = sorted(set(ys))
                for y in ys:
                    b.via(net, x, y)
                if len(ys) >= 2:
                    b.route(net, "m3", [(x, ys[0]), (x, ys[-1])])
        spines.clear()

    def west_pin(net, p, box):
        """West-facing pin onto its apron spine. Returns the spine point."""
        face = _face_of(p, box)
        if face != "W":
            raise RuntimeError(f"{net} at {p} on {box} is {face}, want W")
        m2(net, p, (tx[net], p[1]))
        add_spine(net, tx[net], p[1])
        return (tx[net], q(p[1]))

    def east_pin(net, p, box, track):
        face = _face_of(p, box)
        if face != "E":
            raise RuntimeError(f"{net} at {p} on {box} is {face}, want E")
        m2(net, p, (track, p[1]))
        add_spine(net, track, p[1])
        return (track, q(p[1]))

    def label(net, x, y):
        if net in b.keep:
            b.mark(net, x, y)

    # ---- supplies and west-face core nets ----
    if b.has("gnd"):
        # ref gnd is on the west face.
        west_pin("gnd", pin("ref", "gnd"), R)
        # mir gnd is south, in the 2 µm gap under mir. M2 to the spine
        # along the gap centre; vdd uses M3 on that same y.
        # 2 µm gap: two thin M2 runs, 0.6 µm off each leaf, so they
        # clear each other and do not land on the other net's via.
        # Full-width M2. vdd uses M3 on this same y (no M2 notch, no
        # M2 space fight in the 2 um gap).
        y_g = q(0.5 * (R.top + M.bottom))
        gp = pin("mir", "gnd")
        m2("gnd", gp, (gp[0], y_g), (tx["gnd"], y_g))
        y_gv = q(y_g - 3.0)
        m2("gnd", (tx["gnd"], y_g), (tx["gnd"], y_gv))
        add_spine("gnd", tx["gnd"], y_gv)
        if has("drv"):
            gp = pin("drv", "gnd")
            m2("gnd", gp, (gp[0], y_south), (tx["gnd"], y_south))
            add_spine("gnd", tx["gnd"], y_south)
        if has("sw"):
            # south pin, 2 µm above drv. Leave south, run west in the gap
            # only as far as the open bay, then the east apron takes it
            # when the bay is blocked by drv. East apron is clear.
            gp = pin("sw", "gnd")
            y_gs = q(S.bottom - 1.0)
            m2("gnd", gp, (gp[0], y_gs), (x_ge, y_gs))
            add_spine("gnd", x_ge, y_gs)
            add_spine("gnd", x_ge, y_south)
            m2("gnd", (x_ge, y_south), (tx["gnd"], y_south))
            add_spine("gnd", tx["gnd"], y_south)
        if DB is not None:
            gp = pin("db", "gnd")
            west_pin("gnd", gp, DB) if _face_of(gp, DB) == "W" else None
            if _face_of(gp, DB) == "S":
                y = q(DB.bottom - 1.0)
                m2("gnd", gp, (gp[0], y), (tx["gnd"], y))
                add_spine("gnd", tx["gnd"], y)
        if RA is not None:
            gp = pin("ra", "gnd")
            if _face_of(gp, RA) == "S":
                # 2 µm under ra. Thin M2, 0.6 µm below ra; db.vdd is 0.6 above db.
                y = q(0.5 * (DB.top + RA.bottom)) if DB is not None else q(RA.bottom - 1.0)
                m2("gnd", gp, (gp[0], y), (tx["gnd"], y))
                y2 = q(y + 3.0)
                m2("gnd", (tx["gnd"], y), (tx["gnd"], y2))
                add_spine("gnd", tx["gnd"], y2)
        label("gnd", tx["gnd"], y_south)

    if b.has("vdd"):
        # ref vdd is north, same gap as mir gnd. Horizontal run is M3 so
        # it can sit on the gap-centre y already used by gnd's M2.
        y_g = q(0.5 * (R.top + M.bottom))
        vp = pin("ref", "vdd")
        # M2 only for the short rise off the pin. The gap run is M3 so
        # it can share y_g with gnd's M2. Full 0.56 um width (no notch).
        y_vb = q(y_south - 3.6)
        m2("vdd", vp, (vp[0], y_g))
        b.via("vdd", vp[0], y_g)
        # No via on y_g at x_jog: gnd's M2 already occupies that y.
        # M3 turns the corner by itself; the via is down at y_vb.
        b.route("vdd", "m3", [(vp[0], y_g), (x_jog, y_g), (x_jog, y_vb)])
        b.via("vdd", x_jog, y_vb)
        m2("vdd", (x_jog, y_vb), (tx["vdd"], y_vb))
        add_spine("vdd", tx["vdd"], y_vb)
        vp = pin("mir", "vdd")
        y = q(M.top + 1.0)
        m2("vdd", vp, (vp[0], y), (tx["vdd"], y))
        add_spine("vdd", tx["vdd"], y)
        if has("sw"):
            vp = pin("sw", "vdd")
            y = q(max(S.top, M.top) + 1.5)
            m2("vdd", vp, (vp[0], y), (tx["vdd"], y))
            add_spine("vdd", tx["vdd"], y)
        if has("drv"):
            # North pin in the 2 µm gap under sw. Climb at the pin x
            # (open bay above drv) to the track band, then west.
            vp = pin("drv", "vdd")
            y = q(0.5 * (D.top + S.bottom))
            m2("vdd", vp, (vp[0], y))
            b.via("vdd", vp[0], y)
            b.via("vdd", vp[0], yb(4))
            b.route("vdd", "m3", [(vp[0], y), (vp[0], yb(4))])
            m2("vdd", (vp[0], yb(4)), (tx["vdd"], yb(4)))
            add_spine("vdd", tx["vdd"], yb(4))
        if DB is not None:
            vp = pin("db", "vdd")
            y = q(DB.top + 1.0)
            # ra sits 2 µm above. This y is the gap centre if RA.bottom = DB.top+G.
            if RA is not None:
                y = q(0.5 * (DB.top + RA.bottom))
                m2("vdd", vp, (vp[0], y))
                b.via("vdd", vp[0], y)
                # gnd M2 owns this y out to the spine. Stay on M3 until yb(4).
                b.route("vdd", "m3", [(vp[0], y), (x_jog, y), (x_jog, yb(4))])
                b.via("vdd", x_jog, yb(4))
                m2("vdd", (x_jog, yb(4)), (tx["vdd"], yb(4)))
                add_spine("vdd", tx["vdd"], yb(4))
            else:
                m2("vdd", vp, (vp[0], y), (tx["vdd"], y))
            add_spine("vdd", tx["vdd"], y)
        if RA is not None:
            vp = pin("ra", "vdd")
            y = q(RA.top + 1.0)
            m2("vdd", vp, (vp[0], y), (tx["vdd"], y))
            add_spine("vdd", tx["vdd"], y)
        label("vdd", tx["vdd"], y_north if RA is None else q(RA.top + 1.0))

    if b.has("nb"):
        west_pin("nb", pin("mir", "nb"), M)
        west_pin("nb", pin("ref", "nb"), R)
        label("nb", tx["nb"], pin("ref", "nb")[1])

    if b.has("vt"):
        west_pin("vt", pin("mir", "vt"), M)
        # sw.vt is on sw's west face (the bay, not the chip edge).
        spv = pin("sw", "vt")
        x_bay = x_vt
        y_over = yb(0)
        m2("vt", spv, (x_bay, spv[1]))
        b.via("vt", x_bay, spv[1])
        b.via("vt", x_bay, y_over)
        b.route("vt", "m3", [(x_bay, spv[1]), (x_bay, y_over)])
        m2("vt", (x_bay, y_over), (tx["vt"], y_over))
        add_spine("vt", tx["vt"], y_over)
        if RA is not None:
            west_pin("vt", pin("ra", "vt"), RA)
        if DB is not None:
            west_pin("vt", pin("db", "vt"), DB)
        label("vt", tx["vt"], pin("mir", "vt")[1])

    if b.has("vdm") or has("db"):
        if b.has("vdm"):
            west_pin("vdm", pin("mir", "vdm"), M)
            # sw.vdm is on the east face.
            sve = pin("sw", "vdm")
            east_pin("vdm", sve, S, ex["vdm_e"])
            # Tie the east spine back to the west spine above the core.
            y_tie = yb(1)
            add_spine("vdm", ex["vdm_e"], y_tie)
            m2("vdm", (ex["vdm_e"], y_tie), (tx["vdm"], y_tie))
            add_spine("vdm", tx["vdm"], y_tie)
            label("vdm", tx["vdm"], pin("mir", "vdm")[1])
        if DB is not None:
            west_pin("vdm", pin("db", "vdm", 0), DB)
            west_pin("vdm", pin("db", "vdm", 1), DB)

    if b.has("pg") or has("ra"):
        if b.has("pg"):
            # ref.pg west.
            west_pin("pg", pin("ref", "pg"), R)
            # mir.pg east, above drv. Climb to the band above sw, cross
            # to the west spine.
            mp_g = pin("mir", "pg")
            y_over = yb(2)
            x_out = x_pg
            m2("pg", mp_g, (x_out, mp_g[1]))
            b.via("pg", x_out, mp_g[1])
            b.via("pg", x_out, y_over)
            b.route("pg", "m3", [(x_out, mp_g[1]), (x_out, y_over)])
            m2("pg", (x_out, y_over), (tx["pg"], y_over))
            add_spine("pg", tx["pg"], y_over)
            label("pg", tx["pg"], pin("ref", "pg")[1])
        if RA is not None:
            west_pin("pg", pin("ra", "pg"), RA)

    if b.has("vr") or has("ra"):
        west_pin("vr", pin("ref", "vr"), R)
        if RA is not None:
            west_pin("vr", pin("ra", "vr"), RA)
        else:
            label("vr", tx["vr"], pin("ref", "vr")[1])

    if b.has("nz"):
        a = pin("mir", "nz")
        c = pin("sw", "nz")
        # mir.nz faces the 8 µm channel. Climb that channel, then cross
        # the bay to sw's west pin.
        m2("nz", a, (x_nz, a[1]))
        y_cross = q(max(a[1], c[1], (D.top + 3.0) if D is not None else a[1]))
        b.via("nz", x_nz, a[1])
        if abs(y_cross - a[1]) > 0.2:
            b.via("nz", x_nz, y_cross)
            b.route("nz", "m3", [(x_nz, a[1]), (x_nz, y_cross)])
        x_sw = x_nzs
        m2("nz", (x_nz, y_cross), (x_sw, y_cross))
        if abs(y_cross - c[1]) > 0.05:
            b.via("nz", x_sw, y_cross)
            b.via("nz", x_sw, c[1])
            b.route("nz", "m3", [(x_sw, y_cross), (x_sw, c[1])])
            m2("nz", (x_sw, c[1]), c)
        else:
            m2("nz", (x_sw, y_cross), c)

    if b.has("pz"):
        a = pin("mir", "pz")
        c = pin("sw", "pz")
        y_over = yb(3)
        x_out = x_pz
        m2("pz", a, (x_out, a[1]))
        b.via("pz", x_out, a[1])
        b.via("pz", x_out, y_over)
        b.route("pz", "m3", [(x_out, a[1]), (x_out, y_over)])
        m2("pz", (x_out, y_over), (ex["pz"], y_over))
        b.via("pz", ex["pz"], y_over)
        b.via("pz", ex["pz"], c[1])
        b.route("pz", "m3", [(ex["pz"], y_over), (ex["pz"], c[1])])
        m2("pz", (ex["pz"], c[1]), c)

    # Switch gates. Core-only (--until faces) labels them; the full join
    # carries them on to drv instead.
    if b.has("faces") and not has("drv"):
        for net, dist in (("upb", 2.0), ("dnd", 3.5), ("upd", 5.0), ("dnb", 6.5)):
            p = pin("sw", net)
            box = S
            end = _outside(p, box, dist)
            # Stagger the stub length so the four east/west pins don't stack.
            m2(net, p, end)
            b.mark(net, end[0], end[1])

    if has("drv") and b.has("drv"):
        # upb: both west. drv in the channel, sw in the bay.
        x_dw1 = q(D.left - 1.0)
        x_dw2 = q(D.left - 2.6)
        _link_west_pair(
            b, "upb", pin("drv", "upb"), D, pin("sw", "upb"), S,
            x_dw2, x_upb, yb(5))
        # upd: sw east, drv west.
        _link_around(
            b, "upd",
            pin("drv", "upd"), D, "W",
            pin("sw", "upd"), S, "E",
            x_dw1, ex["upd"], yb(6))
        # dnd: sw west, drv east.
        _link_around(
            b, "dnd",
            pin("sw", "dnd"), S, "W",
            pin("drv", "dnd"), D, "E",
            x_dnd, ex["dnd"], yb(7))
        # dnb: both east.
        east_pin("dnb", pin("sw", "dnb"), S, ex["dnb"])
        east_pin("dnb", pin("drv", "dnb"), D, ex["dnb"])
        # up / dn ports.
        up = pin("drv", "up")
        m2("up", up, (q(D.left - 3.0), up[1]))
        label("up", q(D.left - 3.0), up[1])
        dn = pin("drv", "dn")
        m2("dn", dn, (ex["dn"], dn[1]))
        label("dn", ex["dn"], dn[1])

    if has("db"):
        west_pin("ibn_db", pin("db", "ibn_db"), DB)
        west_pin("ibp_db", pin("db", "ibp_db"), DB)
        label("ibn_db", tx["ibn_db"], pin("db", "ibn_db")[1])
        label("ibp_db", tx["ibp_db"], pin("db", "ibp_db")[1])
    if has("ra"):
        west_pin("ibn_ra", pin("ra", "ibn_ra"), RA)
        west_pin("ibp_ra", pin("ra", "ibp_ra"), RA)
        label("ibn_ra", tx["ibn_ra"], pin("ra", "ibn_ra")[1])
        label("ibp_ra", tx["ibp_ra"], pin("ra", "ibp_ra")[1])

    flush()


def _link_west_pair(b, net, p_drv, dbox, p_sw, sbox, x_ch, x_sw, y_over):
    """Both pins face west. drv's pin is in the mir/drv channel."""
    b.route(net, "m2", [p_drv, (x_ch, p_drv[1])])
    b.via(net, x_ch, p_drv[1])
    b.via(net, x_ch, y_over)
    b.route(net, "m3", [(x_ch, p_drv[1]), (x_ch, y_over)])
    b.route(net, "m2", [(x_ch, y_over), (x_sw, y_over)])
    b.via(net, x_sw, y_over)
    b.via(net, x_sw, p_sw[1])
    b.route(net, "m3", [(x_sw, y_over), (x_sw, p_sw[1])])
    b.route(net, "m2", [(x_sw, p_sw[1]), p_sw])


def _link_around(b, net, p_a, box_a, face_a, p_b, box_b, face_b,
                 x_a, x_b, y_over):
    """Leave each pin away from its leaf, meet on y_over, drop on x_b / x_a."""
    def leave(p, box, face, x_track):
        if face == "W":
            b.route(net, "m2", [p, (x_track, p[1])])
            return (x_track, q(p[1]))
        if face == "E":
            b.route(net, "m2", [p, (x_track, p[1])])
            return (x_track, q(p[1]))
        raise RuntimeError(face)

    a = leave(p_a, box_a, face_a, x_a)
    b.via(net, a[0], a[1])
    b.via(net, a[0], y_over)
    b.route(net, "m3", [a, (a[0], y_over)])
    c = leave(p_b, box_b, face_b, x_b)
    b.via(net, c[0], c[1])
    b.via(net, c[0], y_over)
    b.route(net, "m3", [c, (c[0], y_over)])
    b.route(net, "m2", [(a[0], y_over), (c[0], y_over)])
