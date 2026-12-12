#!/usr/bin/env python3
"""Shared SUB → gnd LVS alias for KLayout and netgen [decisions 2026-12-10].

IHP moscap_n bulk extracts as SUB via TEXT-63 soft-connect
(cap_connections.lvs). Where the layout ties that substrate to gnd metal
with p+ taps (moscap SUB bars / guard rings / NMOS region taps), both
LVS tools map SUB → gnd identically. Do not use this alias to hide a
floating bulk.
"""
from __future__ import annotations

import re


def _alias_tok(p: str) -> str:
    return "gnd" if re.fullmatch(r"SUB(?:\$\d+)?", p) else p


def alias_sub_to_gnd(txt: str) -> str:
    """Rewrite net/port name SUB / SUB$N to gnd; drop duplicate gnd ports.

    Handles multi-line `.SUBCKT` with `+` continuations so a SUB on the
    header and a gnd on a later `+` line do not both survive as pins
    (netgen: "Duplicate pin gnd") [P2.7.8f / TOOL].
    """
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
            # Flatten ports across header + continuations, dedupe after alias
            flat_parts = []
            for bl in block:
                flat_parts.extend(bl.replace("\t", " ").split())
            # flat_parts: ['.SUBCKT'|'.subckt', name, port...] with '+' noise
            head = []
            ports = []
            for p in flat_parts:
                if p == "+":
                    continue
                if len(head) < 2:
                    head.append(p)
                    continue
                p2 = _alias_tok(p)
                if p2 not in ports:
                    ports.append(p2)
            # Re-wrap roughly like the extract (≈12 tokens / line)
            all_toks = head + ports
            wrapped = [" ".join(all_toks[:14])]
            rest = all_toks[14:]
            while rest:
                wrapped.append("+ " + " ".join(rest[:12]))
                rest = rest[12:]
            out.extend(wrapped)
            continue
        out.append(re.sub(r"(?<![\w.])SUB(?:\$\d+)?(?![\w])", "gnd", ln))
        i += 1
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")
