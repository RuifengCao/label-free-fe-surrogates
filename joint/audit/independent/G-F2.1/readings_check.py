"""Round 2 of the independent audit of gate G-F2.1: the readings that the prediction step wrote into each seed's
runs_gate/label_free_s<seed>/condense.json, against the rows of the evaluation, and the judged value and the gate's
two statistics computed from the prediction step's moment and ring rotation (at the row's reference point, as the
author's audit/f21_readings.py does). Written by the auditor; it imports nothing of the repository and none of the
author's scripts, and compares its numbers with the author's readings.json.

Usage: python3 -I -B readings_check.py RETURN_FOLDER READINGS_JSON OUT_JSON
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator


def quantile(v, q):
    s = sorted(v)
    h = (len(s) - 1) * q
    lo = math.floor(h)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (h - lo)


def main(ret, theirs_p, out):
    ret = Path(ret)
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    lab = json.loads((ret / "data_gate/labels/summary.json").read_text())
    theirs = json.loads(Path(theirs_p).read_text())
    res, diffs = {"keys": {}, "stats": {}}, []
    for s in (5, 6, 7):
        p = ret / f"runs_gate/label_free_s{s}/condense.json"
        hist = json.loads((ret / f"runs_gate/label_free_s{s}/history.json").read_text())
        sha_ok = hashlib.sha256(p.read_bytes()).hexdigest() == hist["prediction_files"]["condense.json"]
        c = json.loads(p.read_text())["members"]
        for rd, pk in (("raw", "Pi_raw"), ("condensed", "Pi_condensed")):
            big = {"theta": 0.0, "M": 0.0, "ThetaD": 0.0, "Theta": 0.0, "Pi": 0.0, "judged": 0.0}
            same_theta, vals = 0, []
            for m in ev["members"]:
                L = lab[m]
                d = PchipInterpolator(np.r_[0.0, L["ThetaD"]], np.r_[0.0, L["M"]], extrapolate=True).derivative()
                for l, r in enumerate(ev["rows"][f"{s}|{rd}"]["members"][m]):
                    for q in ("theta", "M", "ThetaD"):
                        big[q] = max(big[q], abs(c[m][rd][q][l] / r[q] - 1))
                    big["Theta"] = max(big["Theta"], abs(c[m]["Theta"][l] / r["Theta"] - 1))
                    big["Pi"] = max(big["Pi"], abs(c[m][pk][l] / (L["Pi"][l] * (1 + r["gap"])) - 1))
                    same_theta += c[m][rd]["theta"][l] == r["theta"]
                    ms = r["M_curve"] + float(d(r["ThetaD_curve"])) * (c[m][rd]["ThetaD"][l] - r["ThetaD_curve"])
                    v = c[m][rd]["M"][l] / ms - 1
                    big["judged"] = max(big["judged"], abs(v - r["curveD_err"]))
                    vals.append(abs(v))
            key = f"{s}|{rd}"
            res["keys"][key] = {"largest": big, "same_end_rotation": same_theta, "condense_sha_ok": sha_ok}
            t = theirs["keys"][key]
            for q in ("theta", "M", "ThetaD", "Theta", "Pi"):
                if abs(big[q] - t["largest_relative_difference"][q]) > 1e-15:
                    diffs.append([key, q, big[q], t["largest_relative_difference"][q]])
            if abs(big["judged"] - t["largest_abs_difference_of_the_judged_value"]) > 1e-15 \
                    or same_theta != t["pairs_with_the_same_end_rotation_to_the_last_bit"]:
                diffs.append([key, "judged or same end rotation"])
            if rd == "condensed":
                st = {"median": quantile(vals, .5), "p90": quantile(vals, .9), "max": max(vals)}
                res["stats"][str(s)] = st
                for q in st:
                    if abs(st[q] - theirs["statistics_from_the_prediction_step's_readings"][str(s)][q]) > 1e-15:
                        diffs.append([s, q, st[q]])
    res["across"] = {q: quantile([res["stats"][str(s)][q] for s in (5, 6, 7)], .5) for q in ("median", "p90")}
    res["differences_from_readings_json"] = diffs
    Path(out).write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({"across": res["across"], "stats": res["stats"], "differences": diffs,
                      "worst": {k: max(v["largest"].values()) for k, v in res["keys"].items()}}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
