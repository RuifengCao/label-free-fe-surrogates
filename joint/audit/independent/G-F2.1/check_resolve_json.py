"""Round 2 of the independent audit of gate G-F2.1: does the author's resolve.json follow from the author's per-pair
files, and do those files agree with the returned rows? Written by the auditor; it imports nothing of the
repository and none of the author's scripts.

From each per-pair file (one a member and key) and the returned evaluation it computes, per key: the members, the
pairs, the pairs with a finite value on both sides, the largest relative difference of the level's rotation, the
predicted moment, the reference moment and ring rotation at the end rotation, the largest absolute difference of the
judged and the exact value (recomputed here from the row, not from the file's copy of it), the number of pairs whose
solve or search took another number of iterations or solves, and the hours; and compares each with resolve.json.
It also draws the eight members of the author's rule again and finds the two with the largest error.

Usage: python3 -I -B check_resolve_json.py RETURN_FOLDER PAIRS_FOLDER RESOLVE_JSON OUT_JSON
"""
import json
import math
import sys
from pathlib import Path

import numpy as np


def main(ret, pairs, resolve, out):
    ev = json.loads((Path(ret) / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    rs = json.loads(Path(resolve).read_text())
    ids = sorted(ev["members"])
    drawn = sorted(ids[int(i)] for i in np.random.default_rng(20261128).choice(len(ids), 8, replace=False))
    worst = {m: max(abs(r["curveD_err"]) for s in (5, 6, 7) for r in ev["rows"][f"{s}|condensed"]["members"][m])
             for m in ids}
    top = sorted(ids, key=lambda m: (-worst[m], m))[:2]
    res = {"rule_members": sorted(set(drawn) | set(top)), "rule_equals_resolve_json":
           sorted(set(drawn) | set(top)) == rs["chosen"]["members"], "keys": {}, "differences": []}
    keys = {}
    for f in sorted(Path(pairs).glob("*.json")):
        x = json.loads(f.read_text())
        rows = ev["rows"][x["key"]]["members"][x["member"]]
        k = keys.setdefault(x["key"], {"members": [], "pairs": 0, "compared": 0, "exact": 0, "Theta": 0.0, "M": 0.0,
                                       "M_curve": 0.0, "ThetaD_curve": 0.0, "judged": 0.0, "exact_abs": 0.0,
                                       "iterations_differ": 0, "solves_differ": 0, "seconds": 0.0,
                                       "finite_one_side": 0, "copy_differs_from_row": 0})
        k["members"].append(x["member"])
        for o, r in zip(x["pairs"], rows):
            k["pairs"] += 1
            k["seconds"] += o["curve_seconds"] + o.get("exact_seconds", 0.0)
            k["Theta"] = max(k["Theta"], abs(o["Theta_relative"]))
            k["M"] = max(k["M"], abs(o["M_relative"]))
            if o["judged_returned"] != r["curveD_err"] or o.get("exact_returned") != r.get("curveD_exact_err"):
                k["copy_differs_from_row"] += 1
            here = "judged" in o and math.isfinite(o["judged"])
            if here != math.isfinite(r["curveD_err"]):
                k["finite_one_side"] += 1
                continue
            k["compared"] += 1
            k["M_curve"] = max(k["M_curve"], abs(o["M_curve_relative"]))
            k["ThetaD_curve"] = max(k["ThetaD_curve"], abs(o["ThetaD_curve_relative"]))
            k["judged"] = max(k["judged"], abs(o["judged"] - r["curveD_err"]))
            k["iterations_differ"] += o["curve_iterations"][0] != o["curve_iterations"][1]
            if "exact" in o and math.isfinite(o["exact"]) and math.isfinite(r["curveD_exact_err"]):
                k["exact"] += 1
                k["exact_abs"] = max(k["exact_abs"], abs(o["exact"] - r["curveD_exact_err"]))
                k["solves_differ"] += o["exact_solves"][0] != o["exact_solves"][1]
    for key, k in keys.items():
        k["members"] = sorted(k["members"])
        t = rs["keys"][key]
        big = t["largest_relative_difference"]
        pairs_ = [("members", k["members"], t["members"]), ("pairs", k["pairs"], t["pairs"]),
                  ("compared", k["compared"], t["pairs_compared"]), ("exact", k["exact"], t["pairs_with_the_exact_value"]),
                  ("Theta", k["Theta"], big["Theta"]), ("M", k["M"], big["M"]), ("M_curve", k["M_curve"], big["M_curve"]),
                  ("ThetaD_curve", k["ThetaD_curve"], big["ThetaD_curve"]),
                  ("judged", k["judged"], t["largest_abs_difference_of_the_judged_value"]),
                  ("exact_abs", k["exact_abs"], t["largest_abs_difference_of_the_exact_value"]),
                  ("iterations_differ", k["iterations_differ"], t["iterations_of_the_solve_differ_in"]),
                  ("solves_differ", k["solves_differ"], t["solves_of_the_search_differ_in"]),
                  ("disagree", 0, len(t["pairs_that_disagree"])),
                  ("hours", round(k["seconds"] / 3600, 2), round((t["curve_seconds"] + t["exact_seconds"]) / 3600, 2))]
        for name, a, b in pairs_:
            same = a == b if not isinstance(a, float) else abs(a - b) <= 1e-12 * max(1.0, abs(b)) + 1e-18
            if not same:
                res["differences"].append([key, name, a, b])
        res["keys"][key] = k
    res["every_key_complete"] = all(k["members"] == res["rule_members"] for k in keys.values()) and len(keys) == 3
    Path(out).write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({"rule_equals_resolve_json": res["rule_equals_resolve_json"],
                      "every_key_complete": res["every_key_complete"], "differences": res["differences"],
                      "keys": {k: {q: v[q] for q in v if q != "members"} for k, v in res["keys"].items()}}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
