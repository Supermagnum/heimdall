#!/usr/bin/env python3
"""P3.8l — Post-layout LNA S11 / NF / gain / IIP3 [PEX-RC].

Magic RC netlist plus the schematic 8.2 nH stitched from the source
finger mesh to ground. The Ccex plate terminal is ~96 ohm off that mesh,
so the coil is not returned through the MIM plate. Board match from run_p31d.
Corners: tt/27 and ss/85, both bands.
"""
from __future__ import annotations

import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_rx_lna", "rx_lna.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_lna_pex.inc")
OUT = os.path.join(HERE, "out", "summary_p38n_lna_pex.txt")
LS = 8.2e-9

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", 1.08, 85),
]


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def sanitize(n: str) -> str:
    n = n.strip()
    if n in ("gnd", "0", "GND"):
        return "0"
    return re.sub(r"[^A-Za-z0-9_]", "_", n)


def spice_len_to_u(tok: str) -> str:
    """Magic writes MIM size as 0.11547m (mm). Vacask wants microns."""
    m = re.fullmatch(r"([0-9.]+)([a-zA-Z]*)", tok)
    if not m:
        return tok
    val, suf = float(m.group(1)), m.group(2).lower()
    if suf == "m":
        return f"{val * 1000.0:.6g}u"
    if suf in ("u", ""):
        return f"{val:.6g}u" if suf == "u" else tok
    return tok


def _mesh_node(body: list[str], plate: str) -> str:
    """Pick the source-net resistor node nearest the MOS fingers."""
    import heapq
    from collections import defaultdict

    root = plate.rsplit("_t", 1)[0]
    adj: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for ln in body:
        if not ln.startswith("r"):
            continue
        parts = ln.split()
        if len(parts) < 5 or not parts[1].startswith("("):
            continue
        a = parts[1].strip("()")
        b = parts[2].strip("()")
        r = float(parts[-1].split("=", 1)[1])
        adj[a].append((b, r))
        adj[b].append((a, r))
    fingers = [n for n in adj if n.startswith(root + "_t") and n != plate]
    mesh = [n for n in adj if n.startswith(root + "_n")]
    if not fingers or not mesh:
        return plate

    def dist(start: str) -> dict[str, float]:
        pq = [(0.0, start)]
        seen: dict[str, float] = {}
        while pq:
            c, n = heapq.heappop(pq)
            if n in seen:
                continue
            seen[n] = c
            for m, r in adj[n]:
                if m not in seen:
                    heapq.heappush(pq, (c + r, m))
        return seen

    best = plate
    best_cost = None
    for cand in mesh:
        d = dist(cand)
        if any(f not in d for f in fingers):
            continue
        cost = sum(d[f] for f in fingers)
        if best_cost is None or cost < best_cost:
            best, best_cost = cand, cost
    return best


def convert(spice_path: str) -> tuple[str, str]:
    text = open(spice_path).read()
    body = []
    src = None
    n_mos = n_r = n_c = n_dev = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line[0] in "Rr":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = sanitize(parts[1]), sanitize(parts[2])
            body.append(f"r{sanitize(parts[0])} ({a} {b}) resistor r={parts[3]}")
            n_r += 1
            continue
        if line[0] in "Cc":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = sanitize(parts[1]), sanitize(parts[2])
            body.append(
                f"c{sanitize(parts[0])} ({a} {b}) capacitor c={parts[3]}")
            n_c += 1
            continue
        if line[0] not in "Xx":
            continue
        parts = line.split()
        model = ""
        for tok in parts[1:]:
            if tok in ("sg13_lv_nmos", "sg13_lv_pmos", "rhigh", "rppd", "cap_rfcmim"):
                model = tok
                break
        if model in ("sg13_lv_nmos", "sg13_lv_pmos"):
            d, g, s, b = (sanitize(parts[i]) for i in range(1, 5))
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            w = wm.group(1) if wm else "1u"
            ln = lm.group(1) if lm else "0.13u"
            extra = ""
            for key in ("ad", "as", "pd", "ps"):
                m = re.search(rf"\b{key}=([0-9.]+[a-zA-Z]*)", line)
                if m:
                    extra += f" {key}={m.group(1)}"
            body.append(
                f"x{sanitize(parts[0])} ({d} {g} {s} {b}) {model} "
                f"w={w} l={ln}{extra}")
            n_mos += 1
        elif model in ("rhigh", "rppd"):
            a, b, bn = sanitize(parts[1]), sanitize(parts[2]), sanitize(parts[3])
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{sanitize(parts[0])} ({a} {b} {bn}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_dev += 1
        elif model == "cap_rfcmim":
            plus, minus, bn = (sanitize(parts[i]) for i in range(1, 4))
            lm = re.search(r"\bl=([0-9.]+[a-zA-Z]*)", line)
            wm = re.search(r"\bw=([0-9.]+[a-zA-Z]*)", line)
            lu = spice_len_to_u(lm.group(1))
            wu = spice_len_to_u(wm.group(1))
            body.append(
                f"x{sanitize(parts[0])} ({plus} {minus} {bn}) cap_rfcmim "
                f"w={wu} l={lu}")
            n_dev += 1
            # Ccex is the small MIM: minus is the source-side plate terminal.
            if lu.startswith("46.9"):
                src = minus if plus != "0" else plus
                if plus not in ("0",) and "gate" not in parts[1]:
                    # plus is gate, minus is source on the extracted card
                    src = minus
    if not src:
        raise RuntimeError("Ccex source node not found in PEX")
    # The MIM plate terminal sits ~96 ohm off the source finger mesh.
    # The coil returns through the source strap, not through that plate,
    # so stitch Ls on the lowest-R mesh node of the same extracted net.
    src = _mesh_node(body, src)
    body.append(f"ls_stitch ({src} 0) inductor l={LS}")
    # Magic coupling nodes that touch only capacitors float at DC.
    cap_nodes, dc_nodes = set(), set()
    for ln in body:
        m = re.match(r"[rcx]\S* \(([^)]+)\)", ln)
        if not m:
            m = re.match(r"ls_stitch \(([^)]+)\)", ln)
        if not m:
            continue
        nodes = m.group(1).split()
        if ln.startswith("c"):
            cap_nodes.update(nodes)
        else:
            dc_nodes.update(nodes)
    bleeds = sorted(n for n in cap_nodes - dc_nodes if n != "0")
    for i, n in enumerate(bleeds):
        body.append(f"rflood{i} ({n} 0) resistor r=1e12")
    print(f"dc bleeds on cap-only nodes: {len(bleeds)}", flush=True)
    inc = (
        "// rx_lna PEX-RC + schematic Ls stitch [P3.8l]\n"
        "subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)\n"
        + "\n".join("  " + ln for ln in body)
        + "\nends\n"
    )
    os.makedirs(os.path.dirname(INC), exist_ok=True)
    open(INC, "w").write(inc)
    print(
        f"converted mos={n_mos} R={n_r} C={n_c} pdk={n_dev} src={src}",
        flush=True,
    )
    return INC, src


def header(mos_sec: str) -> str:
    return f"""parameters title="P3.8l rx_lna pex"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
ground 0
include "{INC}"
"""


def deck_rf(band, vdd, vcas, mos_sec, temp, freqs) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    return (
        header(mos_sec)
        + L.bias_sources(vdd, vcas, 0.0, 0.0)
        + L.match_block(band)
        + """
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r={L.RMIX + L.RTIA}
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(rf_out) v(rf_in) v(n_tia) i(vdd)
  analysis op1 op
  analysis ac1 ac values=[{fvals}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{fvals}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{fvals}]
endc
"""
    )


def deck_iip3(band, vdd, vcas, mos_sec, temp, f1, f2, amp_v) -> str:
    m = L.MATCH[band]
    f0 = L.BANDS[band]["f0"]
    r1 = L.rg_of(m["L1"], m["Q"], f0)
    r2 = L.rg_of(m["L2"], m["Q"], f0)
    tstep = 1.0 / (f2 * 20.0)
    tstop = 40e-6
    return (
        header(mos_sec)
        + L.bias_sources(vdd, vcas, 0.0, 0.0)
        + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp_v} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp_v} freq={f2:.6e}
rser (n_src n_m0) resistor r={L.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={r1:.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={r2:.6g}
"""
        + ("" if m["C2"] == 0.0 else f"c2 (rf_in 0) capacitor c={m['C2']}\n")
        + """
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
    )


def metrics(band, vdd, mos, temp) -> dict:
    freqs = list(L.BANDS[band]["edges"])
    name = f"p38l_{band}_{mos}_{temp}"
    L.run_vacask(name, deck_rf(band, vdd, 0.95, mos, temp, freqs))
    # run_vacask writes under sch/out using the deck analysis names.
    # Re-read the raw files vacask drops beside the sim.
    sp = L.raw("sp1")
    n1 = L.raw("n1")
    ac = L.raw("ac1")
    op = L.raw("op1")
    fac = __import__("numpy").real(
        __import__("numpy").asarray(sp["frequency"]).ravel())
    idm = abs(L.rval(op, "vdd:flow(br)")) * 1e3
    s11s, avs, nfs = [], [], []
    for f in freqs:
        i = int(__import__("numpy").argmin(__import__("numpy").abs(fac - f)))
        s11s.append(L.db20(L.cval(sp, "s(1,1)", i)))
        avs.append(L.db20(L.cval(ac, "rf_out", i)))
        onoise = float(__import__("numpy").real(
            __import__("numpy").asarray(n1["onoise"]).ravel()[i]))
        gp = float(__import__("numpy").real(
            __import__("numpy").asarray(n1["gain"]).ravel()[i]))
        nfs.append(L.nf_from_noise(onoise, gp, temp + 273.15))
    return dict(id=idm, s11s=s11s, avs=avs, nfs=nfs, freqs=freqs,
                s11_worst=max(s11s), nf_worst=max(nfs), av_ctr=avs[1])


def main() -> int:
    open(OUT, "w").write(
        "# P3.8n post-layout LNA RF\n\n"
        "Magic RC extract. Inductor layer is non-electrical in Magic; "
        "schematic Ls=8.2 nH stitched from the source finger mesh to ground [PEX-RC].\n"
        "Ccex plate terminal is the stitch check node; the coil returns on the source mesh.\n"
        "Board match: run_p31d two-section, Q=35 VHF / 40 UHF.\n\n"
    )
    if not os.path.isfile(PEX):
        say(f"missing PEX {PEX}")
        return 1
    convert(PEX)
    # Decks call L.run_vacask, which writes sch/out/<name>.sim and reads
    # analysis raws named op1/ac1/n1/sp1. Each deck uses those analysis names,
    # so runs must be sequential and raw files renamed by the caller.
    say("| Corner | T | VDD | Band | Id mA | Av ctr | worst S11 | worst NF | Tag |")
    say("|---|---:|---:|---|---:|---:|---:|---:|---|")
    ok = True
    for cname, mos, vdd, temp in CORNERS:
        for band in ("vhf", "uhf"):
            try:
                m = metrics(band, vdd, mos, temp)
            except Exception as e:
                say(f"| {cname} | {temp} | {vdd} | {band} | FAIL | — | — | — | PEX-RC |")
                say(f"  {e}")
                ok = False
                continue
            say(
                f"| {cname} | {temp} | {vdd} | {band} | {m['id']:.3f} | "
                f"{m['av_ctr']:.2f} | {m['s11_worst']:.2f} | {m['nf_worst']:.2f} | "
                f"PEX-RC |"
            )
            for f, s11, av, nf in zip(m["freqs"], m["s11s"], m["avs"], m["nfs"]):
                say(f"  {band} {f/1e6:.1f} MHz S11={s11:.2f} Av={av:.2f} NF={nf:.2f}")
    say("")
    say("| Corner | Band | IIP3 dBm | Tag |")
    say("|---|---|---:|---|")
    for cname, mos, vdd, temp in CORNERS:
        for band, meta in L.BANDS.items():
            f1, f2 = meta["f0"], meta["f0"] + 1e6
            iip3 = None
            err = ""
            for amp in (0.0316, 0.02, 0.01):
                try:
                    L.run_vacask(
                        f"p38l_iip3_{band}_{mos}_{temp}",
                        deck_iip3(band, vdd, 0.95, mos, temp, f1, f2, amp),
                    )
                    iip3 = L.iip3_from_tran(f1, f2, amp)
                    if iip3 is not None:
                        break
                except Exception as e:
                    err = str(e)[-180:]
            if iip3 is None:
                say(f"| {cname}/{temp} | {band} | FAIL | PEX-RC |")
                if err:
                    say(f"  {err}")
                ok = False
            else:
                say(f"| {cname}/{temp} | {band} | {iip3:.1f} | PEX-RC |")
    say("")
    say("Limits [SCH deck]: S11 ≤ −10 dB, NF ≤ 2.5 dB, IIP3 ≥ −20 dBm.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
