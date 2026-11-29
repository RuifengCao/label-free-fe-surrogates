"""Summarise the auditor's re-solves of gate G-F2.1 (written by resolve_pairs.py) and check the author's per-pair
files of audit/f21_resolve.py against the returned rows. Written by the auditor; it imports nothing of the
repository.

For the auditor's files: per member, whether the drawn parameters equal the manifest, whether the files' SHA-256
equal the host's, the largest relative difference of the labelled readings from the returned label summary; per
pair, the relative differences of the solve at the end rotation and the absolute differences of the first-order and
the exact value from the row.
For the author's files (one a member and key, seven pairs each): that the values the file calls returned are the
row's, and the largest differences of the re-solved values from the row's, as collect would compute them.

Usage: python3 -I -B summarise_resolve.py RESOLVE_OUT RETURN_FOLDER AUTHOR_PAIRS_FOLDER OUT_JSON
"""
import json
import sys
from pathlib import Path


def main(mine, ret, theirs, out):
    mine, ret, theirs = Path(mine), Path(ret), Path(theirs)
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    res = {"members": {}, "pairs": [], "author_files": []}
    for f in sorted(mine.glob("member_*.json")):
        m = json.loads(f.read_text())
        res["members"][m["id"]] = {k: m[k] for k in ("params_equal_manifest", "inst_sha256_equal_host",
                                                     "label_sha256_equal_host", "preload_on_target",
                                                     "label_vs_summary_max_rel", "export_seconds", "label_seconds")}
        res["members"][m["id"]]["iterations_equal_host"] = m["iterations_mine"] == m["iterations_host"]
    worst = {"M_curve_rel": 0.0, "ThetaD_curve_rel": 0.0, "first_order_abs": 0.0, "exact_abs": 0.0}
    for f in sorted(mine.glob("pair_*.json")):
        p = json.loads(f.read_text())
        d = {"pair": f"{p['member']} seed {p['seed']} {p['reading']} level {p['level']}",
             "converged": p["converged"],
             "M_curve_rel": abs(p["M_curve_mine"] / p["M_curve_row"] - 1),
             "ThetaD_curve_rel": abs(p["ThetaD_curve_mine"] / p["ThetaD_curve_row"] - 1),
             "first_order_abs": abs(p["curveD_err_mine"] - p["curveD_err_row"]),
             "error_row_percent": 100 * abs(p["curveD_err_row"])}
        if "curveD_exact_err_mine" in p:
            d["exact_abs"] = abs(p["curveD_exact_err_mine"] - p["curveD_exact_err_row"])
            d["exact_solves_equal"] = p["exact_solves"] == p["curveD_exact_solves_row"]
            d["exact_row_percent"] = 100 * abs(p["curveD_exact_err_row"])
        for k in worst:
            if k in d:
                worst[k] = max(worst[k], d[k])
        res["pairs"].append(d)
    res["worst"] = worst
    res["n_pairs"], res["n_exact"] = len(res["pairs"]), sum("exact_abs" in d for d in res["pairs"])
    aw = {"judged_abs": 0.0, "exact_abs": 0.0, "M_rel": 0.0, "M_curve_rel": 0.0}
    for f in sorted(theirs.glob("*.json")):
        x = json.loads(f.read_text())
        rows = ev["rows"][x["key"]]["members"][x["member"]]
        same = all(o["judged_returned"] == r["curveD_err"] and o.get("exact_returned") == r.get("curveD_exact_err")
                   for o, r in zip(x["pairs"], rows)) and len(x["pairs"]) == len(rows)
        for o in x["pairs"]:
            if "judged" in o:
                aw["judged_abs"] = max(aw["judged_abs"], abs(o["judged"] - o["judged_returned"]))
                aw["exact_abs"] = max(aw["exact_abs"], abs(o["exact"] - o["exact_returned"]))
                aw["M_curve_rel"] = max(aw["M_curve_rel"], abs(o["M_curve_relative"]))
            aw["M_rel"] = max(aw["M_rel"], abs(o["M_relative"]))
        res["author_files"].append({"file": f.name, "returned_values_are_the_rows": same, "pairs": len(x["pairs"])})
    res["author_worst"] = aw
    Path(out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "pairs"}, indent=1))
    for d in res["pairs"]:
        print(json.dumps(d))


if __name__ == "__main__":
    main(*sys.argv[1:5])
