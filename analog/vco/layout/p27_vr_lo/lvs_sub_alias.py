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


def alias_sub_to_gnd(txt: str) -> str:
    """Rewrite net/port name SUB / SUB$N to gnd; drop duplicate gnd ports."""
    out = []
    for ln in txt.splitlines():
        s = ln.lstrip()
        if s.upper().startswith(".SUBCKT"):
            parts = ln.split()
            head = parts[:2]
            ports = []
            for p in parts[2:]:
                p2 = "gnd" if re.fullmatch(r"SUB(?:\$\d+)?", p) else p
                if p2 not in ports:
                    ports.append(p2)
            ln = " ".join(head + ports)
        else:
            ln = re.sub(r"(?<![\w.])SUB(?:\$\d+)?(?![\w])", "gnd", ln)
        out.append(ln)
    return "\n".join(out) + ("\n" if txt.endswith("\n") else "")
