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


def _alias_tok(p: str, *, dig_gnd: bool = False, nw_vdd: bool = False) -> str:
    # Pipe names from extract soft-connect (gnd|gnd_dig|SUB$1 → gnd).
    if "|" in p:
        parts = p.split("|")
        mapped = [_alias_tok(x, dig_gnd=dig_gnd, nw_vdd=nw_vdd) for x in parts]
        if len(set(mapped)) == 1:
            return mapped[0]
        if "gnd" in mapped:
            return "gnd"
        if "vdd" in mapped:
            return "vdd"
        # dig.div_out and pll.div0 are one net in the sch [P2.7.8i].
        if set(mapped) <= {"div0", "div_out"}:
            return "div0"
        return "|".join(dict.fromkeys(mapped))
    if re.fullmatch(r"SUB(?:\$\d+)?", p):
        return "gnd"
    if dig_gnd and p == "gnd_dig":
        return "gnd"
    # moscap_p bulk extracts as NW; nwell taps tie it to vdd [TOOL].
    if nw_vdd and p == "NW":
        return "vdd"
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
    """SUB → gnd, gnd_dig → gnd, NW → vdd, div0|div_out → div0.

    Substrate / nwell tap equates for synth_top [ground domains]. Metal
    nets stay separate in GDS; metal-only gnd↔gnd_dig check must pass.
    """
    return _rewrite_subckts(
        txt, lambda p: _alias_tok(p, dig_gnd=True, nw_vdd=True))
