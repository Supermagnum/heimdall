#!/usr/bin/env python3
"""Shared SUB → gnd LVS alias for KLayout and netgen [decisions 2026-12-10].

IHP moscap_n bulk extracts as SUB via TEXT-63 soft-connect
(cap_connections.lvs). Where the layout ties that substrate to gnd metal
with p+ taps (moscap SUB bars / guard rings / NMOS region taps), both
LVS tools map SUB → gnd identically. Do not use this alias to hide a
floating bulk.

synth_top also aliases gnd_dig → gnd for LVS only: both grounds tie to
the shared p-substrate through real taps (no deep nwell). Metal nets and
package pins stay separate; a metal-only connectivity check must pass
before this alias is trusted [decisions 2026-12-12 ground domains].
"""
from __future__ import annotations

import re


def _alias_tok(p: str, *, dig_gnd: bool = False) -> str:
    # Pipe names from extract soft-connect (gnd|gnd_dig|SUB$1 → gnd).
    if "|" in p:
        parts = p.split("|")
        mapped = [_alias_tok(x, dig_gnd=dig_gnd) for x in parts]
        if len(set(mapped)) == 1:
            return mapped[0]
        if "gnd" in mapped:
            return "gnd"
        return "|".join(dict.fromkeys(mapped))
    if re.fullmatch(r"SUB(?:\$\d+)?", p):
        return "gnd"
    if dig_gnd and p == "gnd_dig":
        return "gnd"
    return p


def _rewrite_subckts(txt: str, alias_fn) -> str:
    """Rewrite .SUBCKT ports with alias_fn; dedupe; keep body aliases."""
    lines = txt.splitlines()
    out = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.lstrip()
        if s.upper().startswith(".SUBCKT"):
            block = [ln]
            i += 1
            while i < len(lines) and lines[i].lstrip().startswith("+"):
                block.append(lines[i])
                i += 1
            flat_parts = []
            for bl in block:
                flat_parts.extend(bl.replace("\t", " ").split())
            head = []
            ports = []
            for p in flat_parts:
                if p == "+":
                    continue
                if len(head) < 2:
                    head.append(p)
                    continue
                p2 = alias_fn(p)
                if p2 not in ports:
                    ports.append(p2)
            all_toks = head + ports
            wrapped = [" ".join(all_toks[:14])]
            rest = all_toks[14:]
            while rest:
                wrapped.append("+ " + " ".join(rest[:12]))
                rest = rest[12:]
            out.extend(wrapped)
            continue
        # Body: apply token alias on whitespace-separated names carefully.
        # SUB / gnd_dig / pipes — word-boundary style replace via split.
        parts = re.split(r"(\s+)", ln)
        new_parts = []
        for part in parts:
            if not part or part.isspace():
                new_parts.append(part)
                continue
            # Preserve device names / models: only alias pure net tokens.
            if part.startswith(".") or part.startswith("*"):
                new_parts.append(part)
                continue
            # Spice params key=value — leave alone.
            if "=" in part and not part.startswith("gnd"):
                new_parts.append(part)
                continue
            new_parts.append(alias_fn(part))
        out.append("".join(new_parts))
        i += 1
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")


def alias_sub_to_gnd(txt: str) -> str:
    """Rewrite net/port name SUB / SUB$N to gnd; drop duplicate gnd ports.

    Handles multi-line `.SUBCKT` with `+` continuations so a SUB on the
    header and a gnd on a later `+` line do not both survive as pins
    (netgen: "Duplicate pin gnd") [P2.7.8f / TOOL].
    """
    return _rewrite_subckts(txt, lambda p: _alias_tok(p, dig_gnd=False))


def alias_sub_and_gnd_dig_to_gnd(txt: str) -> str:
    """SUB → gnd and gnd_dig → gnd (substrate equate) [ground domains].

    NW → vdd is NOT applied globally (each nwell is its own island)
    [decisions 2026-12-12 LVS equates]. div0/div_out is one sch net, not
    an equate. Metal-only gnd↔gnd_dig check must pass.
    """
    return _rewrite_subckts(txt, lambda p: _alias_tok(p, dig_gnd=True))


def find_lvsdb(run_dir: str) -> str | None:
    """Newest .lvsdb under run_dir (prefer non-dummy names)."""
    import os
    if not run_dir or not os.path.isdir(run_dir):
        return None
    cands = []
    for root, _, files in os.walk(run_dir):
        for f in files:
            if f.endswith(".lvsdb"):
                p = os.path.join(root, f)
                cands.append((os.path.getmtime(p), p))
    if not cands:
        return None
    cands.sort(reverse=True)
    # Prefer a cell-named db over the layout_netlist dummy when both exist.
    for _, p in cands:
        base = os.path.basename(p).lower()
        if "dummy" not in base:
            return p
    return cands[0][1]


def klayout_pass_from_lvsdb(lvsdb_path: str) -> tuple[bool, str]:
    """KLayout unique-LVS arbiter from the lvsdb [decisions 2026-12-13].

    The PDK run_lvs Status/Outcome table can report PASS while the xref
    still has circuit NoMatch and hard net Mismatch (cumulative logs /
    wrapper bug). Gate on the database: circuit Match and zero net
    Mismatch/NoMatch. MatchWithWarning nets alone do not fail.
    """
    import os
    if not lvsdb_path or not os.path.isfile(lvsdb_path):
        return False, "no lvsdb"
    try:
        import pya
    except ImportError:
        return False, "no pya"
    try:
        db = pya.LayoutVsSchematic()
        db.read(lvsdb_path)
        xref = db.xref()
        if xref is None:
            return False, "no xref"
        cps = list(xref.each_circuit_pair())
        if not cps:
            return False, "no circuit pairs"
        Status = xref.Status
        cp = cps[0]
        cstat = cp.status()
        n_mm = 0
        for npair in xref.each_net_pair(cp):
            st = npair.status()
            if st in (Status.Mismatch, Status.NoMatch):
                n_mm += 1
        ok = cstat == Status.Match and n_mm == 0
        return ok, f"circuit={cstat} net_mismatch={n_mm}"
    except Exception as e:
        return False, f"lvsdb read error: {e}"


def klayout_pass_from_run_dir(run_dir: str) -> tuple[bool, str]:
    """Arbiter helper: newest lvsdb under run_dir [P2.7.9]."""
    import os
    path = find_lvsdb(run_dir)
    if not path:
        return False, f"no lvsdb in {run_dir}"
    ok, detail = klayout_pass_from_lvsdb(path)
    return ok, f"{os.path.basename(path)}: {detail}"
