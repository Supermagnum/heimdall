#!/usr/bin/env python3
"""xschem for pll_lf, pll_window, and pll_vtune_mon.

Device lines are copied from the layout LVS spice so W/L/ng/b/ps match
analog/pll/layout/p275a/out/<cell>.spice exactly.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = os.path.abspath(os.path.join(HERE, "..", "layout", "p275a", "out"))
OUT_NL = os.path.join(HERE, "netlists")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "vco", "sch")))
from xsch_lib import Sch, write_sym  # noqa: E402

CELLS = {
    "pll_lf": "P2.7.5a loop filter",
    "pll_window": "P2.7.5a lock window",
    "pll_vtune_mon": "P2.7.5a vtune window comparators",
}


def load_spice(path):
    ports, lines = [], []
    for raw in open(path):
        s = raw.strip()
        if s.startswith(".subckt"):
            ports = s.split()[2:]
        elif s and not s.startswith("*") and not s.startswith("."):
            lines.append(s)
    return ports, lines


def split_line(line):
    toks = line.split()
    for i, t in enumerate(toks):
        if "=" in t:
            kv = dict(x.split("=", 1) for x in toks[i:])
            head = toks[:i]
            return head[0], head[1:-1], head[-1], kv
    raise RuntimeError(f"no params: {line}")


def place(sch, line):
    name, nodes, model, kv = split_line(line)
    inst = name[1:]
    if name.startswith("M"):
        d, g, s, b = nodes
        ng = int(kv["ng"])
        if "nmos" in model:
            sch.nmos(inst, d, g, s, b, kv["w"], kv["l"], ng, model=model)
        elif "pmos" in model:
            sch.pmos(inst, d, g, s, b, kv["w"], kv["l"], ng, model=model)
        else:
            raise RuntimeError(model)
    elif name.startswith("R"):
        a, m, body = nodes
        sch.rhigh(
            inst, a, m, body,
            w=kv["w"], l=kv["l"],
            bends=int(float(kv.get("b", "0"))),
            ps=kv.get("ps"),
        )
    elif name.startswith("C"):
        n0, n1 = nodes
        m = int(float(kv.get("m", "1")))
        if model == "sg13_moscap_n":
            sch.moscap_n(inst, n0, n1, w=kv["w"], l=kv["l"], m=m)
        elif model == "sg13_moscap_p":
            sch.moscap_p(inst, n0, n1, w=kv["w"], l=kv["l"], m=m)
        elif model == "cap_cmim":
            sch.mim(inst, n0, n1, "gnd", kv["w"], kv["l"], kind="cmim")
        else:
            raise RuntimeError(model)
    else:
        raise RuntimeError(name)


def um_of(text):
    text = str(text).strip()
    if text.endswith("u"):
        return float(text[:-1])
    return float(text) * 1e6


def sch_params(path):
    """Instance name -> attribute dict, from the generated .sch."""
    text = open(path).read().splitlines()
    out = {}
    i = 0
    while i < len(text):
        line = text[i]
        if line.startswith("C {sg13g2_pr/"):
            blob = [line]
            i += 1
            while i < len(text) and not text[i].startswith("}"):
                blob.append(text[i])
                i += 1
            rest = "\n".join(blob).split("name=", 1)[1]
            first, *more = rest.split("\n")
            attrs = {"name": first.strip().rstrip("}")}
            for part in more:
                part = part.strip().rstrip("}")
                if "=" in part:
                    k, v = part.split("=", 1)
                    attrs[k.strip()] = v.strip()
            out[attrs["name"]] = attrs
        i += 1
    return out


def check(cell, dev_lines, sch_path):
    got = sch_params(sch_path)
    for line in dev_lines:
        name, _nodes, model, kv = split_line(line)
        inst = name[1:]
        attrs = got[inst]
        for key in ("w", "l"):
            if key not in kv:
                continue
            a = um_of(kv[key])
            b = um_of(attrs[key])
            if abs(a - b) > 1e-6:
                raise RuntimeError(
                    f"{cell} {name} {key} sch={attrs[key]} spice={kv[key]}")
        if name.startswith("M"):
            if int(attrs["ng"]) != int(kv["ng"]):
                raise RuntimeError(f"{cell} {name} ng")
            if attrs["model"] != model:
                raise RuntimeError(f"{cell} {name} model")
        if name.startswith("R"):
            if int(float(attrs["b"])) != int(float(kv["b"])):
                raise RuntimeError(f"{cell} {name} b")
            if "ps" in kv and abs(um_of(attrs["ps"]) - um_of(kv["ps"])) > 1e-6:
                raise RuntimeError(f"{cell} {name} ps")
        if "m" in kv and int(float(attrs.get("m", "1"))) != int(float(kv["m"])):
            raise RuntimeError(f"{cell} {name} m")
    if len(got) != len(dev_lines):
        raise RuntimeError(f"{cell} placed {len(got)} expected {len(dev_lines)}")


def write_cell(cell, title):
    src = os.path.join(LAY, f"{cell}.spice")
    ports, dev_lines = load_spice(src)
    names = [split_line(ln)[0][1:] for ln in dev_lines]
    if len(names) != len(set(names)):
        raise RuntimeError(f"{cell} duplicate instance names")
    sch = Sch(cell, os.path.join(HERE, f"{cell}.sch"))
    for p in ports:
        sch.iopin(p)
    sch.title(title)
    for line in dev_lines:
        place(sch, line)
    sch.write()
    write_sym(os.path.join(HERE, f"{cell}.sym"), cell, ports)
    open(os.path.join(OUT_NL, f"{cell}.spice"), "w").write(
        f"* P2.7.5a {cell} LVS [SCH]\n"
        f".subckt {cell} {' '.join(ports)}\n"
        + "".join(ln + "\n" for ln in dev_lines)
        + ".ends\n"
    )
    check(cell, dev_lines, os.path.join(HERE, f"{cell}.sch"))
    n_m = sum(ln.startswith("M") for ln in dev_lines)
    n_r = sum(ln.startswith("R") for ln in dev_lines)
    n_c = sum(ln.startswith("C") for ln in dev_lines)
    print(f"wrote {cell} ({n_m} MOS, {n_r} R, {n_c} C, {len(ports)} ports)",
          flush=True)
    return n_m, n_r, n_c, len(ports)


def main():
    os.makedirs(OUT_NL, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    lines = ["# P2.7.5a pll_lf / pll_window / pll_vtune_mon xschem\n\n"]
    for cell, title in CELLS.items():
        n_m, n_r, n_c, n_p = write_cell(cell, title)
        lines.append(
            f"- `{cell}`: {n_m} MOS, {n_r} R, {n_c} C, {n_p} ports [SCH]\n")
    open(os.path.join(OUT, "summary_gen_pll_lf_window.txt"), "w").write(
        "".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
