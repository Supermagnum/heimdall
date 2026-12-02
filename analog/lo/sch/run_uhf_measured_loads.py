#!/usr/bin/env python3
"""UHF re-check with measured Johnson local-buffer PEX-RC loads [SCH + π-RC].

decisions.md 2026-12-02 — UHF retimer clock branch:
  x_ck_r 103.3, x_ck_f1/f2 22.6, trunk 61.2 fF [PEX-RC] from 8040a44.
Pass: f_max ≥ 4.42 GHz ss; tt/ff/ss divide; MC N=100 ss mean+3σ ≤ 1.5° and
100/100 divide; floor ≤ −151 dBc/Hz; I_LO ≤ 11.5 mA.
On fail: upsize common retimer ckbuf last stage; stop if none fits D7.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402
import ckbuf_split as SP  # noqa: E402
import run_equiv as EQ  # noqa: E402
import run_lo_stage_currents as CUR  # noqa: E402
import run_p274e_split_sch as SPL  # noqa: E402
import run_stage_noise as SN  # noqa: E402
import run_uhf_common_retim as U  # noqa: E402
import run_yload_floor_phase as YF  # noqa: E402

V_MIN, V_MAX = 1.181, 1.208
SS = ("ss", "mos_ss", V_MIN, 125)
TT = ("tt", "mos_tt", 1.20, 27)
FF = ("ff_m40", "mos_ff", V_MAX, -40)
IQ_MAX = 1.5
MC_N = 100
SEED0 = 11
D7_MA = 11.5
UHF_FLOOR = -151.0
NEED_FMAX = 4.42e9
VCO_TYP, PLL_HAND = 3.59e-3, 1.5e-3

# Measured lo_johnson_uhf local-ckbuf PEX-RC [8040a44 / summary_pex_wiring]
MEAS = {
    "x_clk": 61.2,
    "x_ck_f1": 22.6,
    "x_ck_f2": 22.6,
    "x_ck_r": 103.3,
}

# Accepted sch first; then larger common-retimer last stages [SCH]
BUF_OPTS = [
    ("buf6_12", (3.0, 6.0, 6.0, 12.0)),
    ("buf9_18", (4.5, 9.0, 9.0, 18.0)),
    ("buf12_24", (6.0, 12.0, 12.0, 24.0)),
]


def measured_split() -> dict:
    S = SP.split_band("uhf", uhf_common_retimer=True, vhf_resized=True)
    S["trunk"] = dict(S["trunk"])
    S["trunk"]["c_trunk"] = MEAS["x_clk"]
    locs = []
    for loc in S["local"]:
        L = dict(loc)
        if L["net"] in MEAS:
            L["c_ff"] = MEAS[L["net"]]
            L["note"] = (L.get("note") or "") + " [PEX-RC measured 8040a44]"
        locs.append(L)
    S["local"] = locs
    S["sum_local"] = sum(x["c_ff"] for x in locs)
    return S


def setup(buf):
    wn1, wp1, wn2, wp2 = buf
    U.setup(wn1, wp1, wn2, wp2)
    C.L2.NAND_W = 2.0
    C.L2.TSPC_SZ_R = 6.0
    C.L2.PQ = 2.0
    C.USE_KEEPERS = False


def one(corner, f, split, tag="", rng=None):
    path, names, ideal, ndiv, duty, v = EQ.build(
        "uhf", f, corner, rng=rng, tag=f"_ml{tag}")
    L = {"phase_c_ff": {n: 10.0 for _, n in names},
         "r_series_ohm": {n: 8.0 for _, n in names}}
    SPL.inject_split(path, L, split, trunk_scale=1.0, local_scale=1.0)
    d = EQ.run(path)
    r = EQ.analyse(d, names, ideal, ndiv, duty, v, f)
    ib = CUR.mean_flow(d, "vbufs")
    ic = CUR.mean_flow(d, "vdvs")
    iv = CUR.mean_flow(d, "vcvs")
    ig = CUR.mean_flow(d, "vdgs")
    idd = CUR.mean_flow(d, "vdds")
    chain = sum(x for x in (ib, ic, iv, ig, idd) if not math.isnan(x))
    r["ilo"] = chain + VCO_TYP + PLL_HAND
    r["max_phase"] = r["max_phase_err"]
    base = os.path.splitext(path)[0]
    for p in (base + ".tr.raw", path, base + ".log"):
        try:
            os.remove(p)
        except OSError:
            pass
    return r


def mean3sig(vals, lim):
    if not vals:
        return float("nan"), float("nan"), False
    a = np.asarray(vals, dtype=float)
    mu = float(np.mean(a))
    sg = float(np.std(a, ddof=1)) if len(a) > 1 else 0.0
    m3 = mu + 3.0 * sg
    return mu, m3, m3 <= lim + 1e-9


def floor_db():
    cy = SP.CK_TSPC_R_SZ * 1e-15
    SN.C_CK = cy
    rows = []
    for fn in (YF.PEX.stage_buffer_pex, YF.PEX.stage_cml_pex):
        m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    for fn in (SN.stage_converter, SN.stage_logic):
        m = fn("uhf", SN.F_VCO_UHF, SN.CORNER)
        m["stage"] = fn.__name__
        if m.get("ok"):
            rows.append(m)
    return SN.sum_to_lo(rows, SN.F_VCO_UHF / 8)


def verify(name, buf, split, lines) -> dict:
    setup(buf)
    lines.append(f"\n## Buffer `{name}` last-stage {buf[2]:g}/{buf[3]:g} µm\n\n")
    lines.append(
        "| Corner | f | divide | max\\|φ\\| | I_LO | gate |\n"
        "|---|---:|---|---:|---:|---|\n"
    )
    worst_ilo = 0.0
    cfail = []
    for corner, cname in ((TT, "tt"), (SS, "ss"), (FF, "ff_m40")):
        for f in (3.20e9, 3.84e9):
            print(f"uhf meas {name} {cname} {f/1e9:.2f}", flush=True)
            try:
                r = one(corner, f, split, tag=f"_{name}_{cname}_{f/1e9:.2f}")
                worst_ilo = max(worst_ilo, r["ilo"])
                ok = bool(r["ok"]) and r["max_phase"] <= IQ_MAX + 0.05
                if not ok:
                    cfail.append(f"{cname}@{f/1e9:.2f}")
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | "
                    f"{'OK' if r['ok'] else 'FAIL'} | {r['max_phase']:.3f} | "
                    f"{r['ilo']*1e3:.2f} | {'PASS' if ok else 'FAIL'} |\n"
                )
            except Exception as e:
                cfail.append(f"{cname}@{f/1e9:.2f}")
                lines.append(
                    f"| {cname} | {f/1e9:.2f} | FAIL | — | — | FAIL |\n"
                )
                print(f"  EXC {e}", flush=True)

    fmax_ok_f = None
    for f in (3.84e9, 4.00e9, 4.20e9, 4.42e9, 4.50e9):
        print(f"uhf meas {name} fmax {f/1e9:.2f}", flush=True)
        try:
            r = one(SS, f, split, tag=f"_{name}_fm{f/1e9:.2f}")
            ok = bool(r["ok"])
            if ok:
                fmax_ok_f = f
                worst_ilo = max(worst_ilo, r["ilo"])
            else:
                break
        except Exception as e:
            print(f"  EXC {e}", flush=True)
            break
    fmax_pass = fmax_ok_f is not None and fmax_ok_f >= NEED_FMAX - 1e6
    lines.append(
        f"\n- f_max ss last OK **{(fmax_ok_f or 0)/1e9:.2f}** GHz vs ≥ "
        f"{NEED_FMAX/1e9:.2f} → **{'PASS' if fmax_pass else 'FAIL'}** [SCH]\n"
    )

    try:
        L_sum, _ = floor_db()
    except Exception as e:
        L_sum = float("nan")
        print(f"  FLOOR EXC {e}", flush=True)
    fl_ok = L_sum == L_sum and L_sum <= UHF_FLOOR
    lines.append(
        f"- Floor **{L_sum:.1f}** vs ≤ {UHF_FLOOR:.0f} → "
        f"**{'PASS' if fl_ok else 'FAIL'}** [SCH]\n"
    )

    print(f"uhf meas {name} MC N={MC_N}", flush=True)
    rng = np.random.default_rng(SEED0)
    mc_fail, mc_ph = [], []
    ilo_mc = 0.0
    for i in range(MC_N):
        seed = int(rng.integers(0, 2**31 - 1))
        print(f"MC {i+1}/{MC_N} seed={seed}", flush=True)
        try:
            r = one(SS, 3.84e9, split, tag=f"_{name}_mc{i}",
                    rng=np.random.default_rng(seed))
            ilo_mc = max(ilo_mc, r["ilo"])
            if not r["ok"]:
                mc_fail.append((i, seed))
            else:
                mc_ph.append(r["max_phase"])
        except Exception as e:
            mc_fail.append((i, seed))
            print(f"  EXC {e}", flush=True)
    mu, m3, ph_ok = mean3sig(mc_ph, IQ_MAX)
    ilo = max(worst_ilo, ilo_mc)
    d7_ok = ilo * 1e3 <= D7_MA + 0.05
    mc_ok = len(mc_fail) == 0
    lines.append(
        f"\n### MC N={MC_N} ss / 3.84 GHz\n\n"
        f"- Divide **{MC_N - len(mc_fail)}/{MC_N}**\n"
        f"- mean\\|φ\\| **{mu:.3f}°**, mean+3σ **{m3:.3f}°** "
        f"vs ≤ {IQ_MAX} → **{'PASS' if ph_ok else 'FAIL'}** [SCH]\n"
        f"- I_LO **{ilo*1e3:.2f}** mA vs ≤ {D7_MA} → "
        f"**{'PASS' if d7_ok else 'FAIL'}** [SCH+HAND]\n"
    )
    overall = (mc_ok and ph_ok and d7_ok and fl_ok and fmax_pass
               and not cfail)
    lines.append(
        f"- Corner fails: {cfail or 'none'}\n"
        f"- Gate this size: **{'PASS' if overall else 'FAIL'}**\n"
    )
    return dict(
        name=name, buf=buf, pass_=overall, ilo=ilo, m3=m3, mu=mu,
        fmax=fmax_ok_f or 0.0, floor=L_sum, mc_div=len(mc_fail),
        d7=d7_ok, cfail=cfail,
    )


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    split = measured_split()
    lines = [
        "# UHF measured local-buffer loads re-check [SCH + π-RC + PEX-RC]\n\n",
        "- decisions.md **2026-12-02 — UHF retimer clock branch**.\n",
        "- Measured [PEX-RC] `8040a44`: "
        f"trunk **{MEAS['x_clk']:.1f}**, "
        f"x_ck_f1/f2 **{MEAS['x_ck_f1']:.1f}**, "
        f"x_ck_r **{MEAS['x_ck_r']:.1f}** fF.\n",
        f"- Injected sum local **{split['sum_local']:.1f}** fF; "
        f"common retimer kept [SCH].\n",
        f"- Need f_max ≥ **{NEED_FMAX/1e9:.2f} GHz**, I/Q mean+3σ ≤ "
        f"**{IQ_MAX}°** (N={MC_N}), floor ≤ {UHF_FLOOR:.0f}, "
        f"I_LO ≤ **{D7_MA:.1f} mA**.\n",
    ]
    pick = None
    for name, buf in BUF_OPTS:
        res = verify(name, buf, split, lines)
        if res["pass_"]:
            pick = res
            break
        if not res["d7"]:
            lines.append(
                f"\nD7 exceeded at `{name}` ({res['ilo']*1e3:.2f} mA); "
                "stop upsizing.\n"
            )
            break

    if pick:
        lines.append(
            f"\n## Gate\n\n**PASS** — accept measured loads as UHF layout "
            f"values with buffer `{pick['name']}` "
            f"({pick['buf'][2]:g}/{pick['buf'][3]:g} µm). "
            f"I_LO **{pick['ilo']*1e3:.2f}** mA, mean+3σ "
            f"**{pick['m3']:.3f}°**, f_max **{pick['fmax']/1e9:.2f}** GHz, "
            f"floor **{pick['floor']:.1f}** [SCH].\n"
        )
        rc = 0
    else:
        lines.append(
            "\n## Gate\n\n**FAIL** — measured loads not accepted with any "
            "tried common-retimer buffer within 11.5 mA. Owner decision: "
            "relax gate, change floorplan, or split retimer clocks.\n"
        )
        rc = 1

    path = os.path.join(OUT, "summary_uhf_measured_loads.txt")
    open(path, "w").write("".join(lines))
    print("WROTE", path, flush=True)
    print("UHF_MEASURED_" + ("PASS" if rc == 0 else "FAIL"), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
