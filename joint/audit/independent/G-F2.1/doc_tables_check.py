"""Re-derive the cells of the generated tables in the part "Numbers" of the verdict document of gate G-F2.1 from the
returned records, with the auditor's own code (it imports nothing of the repository), and compare them with the
document. A printed number is taken to agree when it equals the value computed here to within half a unit of its
last printed digit. Identifier cells (seed, member, reading, GPU names, times) are compared as text where the
expected text is known.

Usage: python3 -I -B doc_tables_check.py RETURN_FOLDER VERDICT_MD OUT_JSON
"""
import datetime as dt
import json
import math
import re
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

NUM = re.compile(r"[-+]?\d[\d,]*\.?\d*")


def q(v, p):
    s = sorted(v)
    h = (len(s) - 1) * p
    lo = math.floor(h)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (h - lo)


def st(v):
    return [100 * q(v, .5), 100 * q(v, .9), 100 * max(v)]


def numbers(text):
    out = []
    for m in NUM.findall(text):
        t = m.replace(",", "")
        if t in ("+", "-") or t.endswith("."):
            t = t.rstrip(".")
        try:
            d = len(t.split(".")[1]) if "." in t else 0
            out.append((float(t), d))
        except ValueError:
            pass
    return out


def agree(printed, value):
    x, d = printed
    return abs(x - value) <= 0.5 * 10 ** (-d) * (1 + 1e-9) + 1e-12


def tables(md):
    """Markdown tables of the document after '## Numbers': list of (line number, cells) per table."""
    lines = md.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("## Numbers"))
    out, cur = [], None
    for i in range(start, len(lines)):
        l = lines[i]
        if l.startswith("|"):
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if cur is None:
                cur = {"line": i + 1, "header": cells, "rows": []}
            elif not set("".join(cells)) <= set("-: "):
                cur["rows"].append(cells)
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def main(ret, md_p, out_p):
    ret = Path(ret)
    md = Path(md_p).read_text()
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    dev = json.loads((ret / "runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json").read_text())
    man = {r["id"]: r["params"] for r in json.loads((ret / "data_gate/manifest.json").read_text())["instances"]}
    lab = json.loads((ret / "data_gate/labels/summary.json").read_text())
    ids = sorted(ev["members"])
    thin = [m for m in ids if man[m]["tp"] <= 12.5]
    S = (5, 6, 7)

    def vals(E, s, rd, k, members=None, level=None):
        v = []
        for m in (members or E["members"]):
            for l, r in enumerate(E["rows"][f"{s}|{rd}"]["members"][m]):
                if level is None or l == level:
                    v.append(abs(r[k]))
        return v

    exp = {}       # table index -> list of expected number lists per row (None: skip the row)
    T = tables(md)
    res = {"tables": len(T), "checked_cells": 0, "mismatches": []}

    def cmp(ti, ri, cells, expected, skip_cells=()):
        got = []
        for ci, c in enumerate(cells):
            if ci in skip_cells:
                continue
            got += numbers(c.replace("`gate_", "`g").replace("gate_", "g"))
        if len(got) != len(expected):
            res["mismatches"].append({"table_line": T[ti]["line"], "row": ri, "why": "count", "got": [g[0] for g in got],
                                      "expected": expected})
            return
        for g, e in zip(got, expected):
            res["checked_cells"] += 1
            if e is not None and not agree(g, e):
                res["mismatches"].append({"table_line": T[ti]["line"], "row": ri, "got": g[0], "expected": e})

    def find(word):
        return next(i for i, t in enumerate(T) if word in " | ".join(t["header"]))

    # criteria
    t = find("Pairs with an infinite error")
    for ri, row in enumerate(T[t]["rows"]):
        if row[0].isdigit():
            s = int(row[0]); v = vals(ev, s, "condensed", "abs_curveD_err")
            cmp(t, ri, row, [s] + st(v) + [0])
        elif row[0].startswith("Median"):
            a = [q([q(vals(ev, s, "condensed", "abs_curveD_err"), p) for s in S], .5) * 100 for p in (.5, .9)]
            cmp(t, ri, row, a)
    # exact
    t = find("Judged minus exact")
    for ri, row in enumerate(T[t]["rows"]):
        if row[0].isdigit():
            s = int(row[0]); v = vals(ev, s, "condensed", "curveD_exact_err")
            d = [100 * abs(r["curveD_err"] - r["curveD_exact_err"]) for m in ids for r in ev["rows"][f"{s}|condensed"]["members"][m]]
            cmp(t, ri, row, [s] + st(v) + [0, q(d, .5), q(d, .9), max(d), 448])
        else:
            cmp(t, ri, row, [q([q(vals(ev, s, "condensed", "curveD_exact_err"), p) for s in S], .5) * 100 for p in (.5, .9)])
    # raw
    t = find("Pairs | Pairs with an infinite")
    for ri, row in enumerate(T[t]["rows"]):
        if row[0].isdigit():
            s = int(row[0]); v = vals(ev, s, "raw", "abs_curveD_err")
            cmp(t, ri, row, [s] + st(v) + [448, 0])
        else:
            cmp(t, ri, row, [q([q(vals(ev, s, "raw", "abs_curveD_err"), p) for s in S], .5) * 100 for p in (.5, .9)])
    # thin
    t = find("Pairs, thin plates")
    other = [m for m in ids if m not in thin]
    for ri, row in enumerate(T[t]["rows"]):
        s = int(row[0])
        cmp(t, ri, row, [s, 49] + st(vals(ev, s, "condensed", "abs_curveD_err", thin)) + [399]
            + st(vals(ev, s, "condensed", "abs_curveD_err", other)))
    m = re.search(r"7 of the 64 members, with their plate thickness in mm: (.*)\.", md)
    listed = re.findall(r"`(gate_\d+)` ([\d.]+)", m.group(1))
    res["thin_list_ok"] = (sorted(x[0] for x in listed) == sorted(thin)
                           and all(abs(float(tp) - man[i]["tp"]) <= 0.005 for i, tp in listed)
                           and [x[0] for x in listed] == sorted(thin, key=lambda i: man[i]["tp"]))
    # by level
    t = find("Level | Seed 5")
    for ri, row in enumerate(T[t]["rows"]):
        l = ri
        e = [None]
        for s in S:
            e += st(vals(ev, s, "condensed", "abs_curveD_err", level=l))
        cmp(t, ri, row, e)
    # worst five
    t = find("At level")
    for ri, row in enumerate(T[t]["rows"]):
        s = int(row[0]); iid = row[1].strip("`")
        rows = ev["rows"][f"{s}|condensed"]["members"][iid]
        e = [abs(r["curveD_err"]) for r in rows]
        l = int(np.argmax(e))
        worst5 = sorted(ids, key=lambda i: -max(vals(ev, s, "condensed", "abs_curveD_err", [i])))[:5]
        p = man[iid]
        ok_member = iid in worst5
        if not ok_member:
            res["mismatches"].append({"table_line": T[t]["line"], "row": ri, "why": f"{iid} not among the worst five"})
        cmp(t, ri, row, [s, 100 * max(e), [0.0625, 0.125, 0.25, 0.375, 0.5, 0.75, 1][l], p["tp"], p["e1"], p["e2"],
                         p["fy"], p["Np"]], skip_cells=(1,))
    # other quantities
    t = find("Quantity | Reading")
    key = {"distance from the reference curve at the predicted end rotation": "abs_curve_err",
           "moment at the same device rotation": "abs_M_err",
           "rotation of the measuring ring at the same device rotation": "ThetaD_err", "energy gap": "gap"}
    for ri, row in enumerate(T[t]["rows"]):
        k, rd = key[row[0]], row[1]
        e = []
        for s in S:
            e += st(vals(ev, s, rd, k))
        cmp(t, ri, row, e, skip_cells=(0, 1))
    # development
    t = find("Pairs, condensed")
    for ri, row in enumerate(T[t]["rows"]):
        s = int(row[0])
        e = [s, 217] + st(vals(dev, s, "condensed", "abs_curveD_err"))
        wm = max(dev["members"], key=lambda i: max(vals(dev, s, "condensed", "abs_curveD_err", [i])))
        wr = max(dev["members"], key=lambda i: max(vals(dev, s, "raw", "abs_curveD_err", [i])))
        e2 = [217] + st(vals(dev, s, "raw", "abs_curveD_err"))
        if row[3].strip("`") != wm or row[6].strip("`") != wr:
            res["mismatches"].append({"table_line": T[t]["line"], "row": ri, "why": "member of the largest"})
        cmp(t, ri, row, e + e2, skip_cells=(3, 6))
    # training runs
    t = find("Hours of training")
    for ri, row in enumerate(T[t]["rows"]):
        s, cyc = int(row[0]), row[1]
        pre = "fam128_bending_e400" if cyc == "first" else "fam128_bending_more_ux"
        h = json.loads((ret / f"runs/{pre}/label_free_s{s}/history.json").read_text())
        es = h["epoch_seconds"]
        e = [s, h["epochs"], h["steps"], sum(es) / 3600, statistics.median(es[1:]), statistics.fmean(h["loss"][-10:]),
             len(h["cap_events"]), len(h["bursts"])]
        e += ([h["resumes"][0]] if h["resumes"] else []) + [h["peak_memory_GiB"]]
        cmp(t, ri, row, e, skip_cells=(1, 11, 12, 13))
        att = (ret / f"runs/{pre}/label_free_s{s}/attempts.log").read_text().split()
        if not row[12].endswith(att[0][11:19]) or not row[13].endswith(att[-3][11:19] if "finished" in att[-1] else ""):
            res["mismatches"].append({"table_line": T[t]["line"], "row": ri, "why": "start or end", "got": row[12:14],
                                      "attempts": [att[0], att[-3]]})
    Path(out_p).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1)[:4000])


if __name__ == "__main__":
    main(*sys.argv[1:4])
