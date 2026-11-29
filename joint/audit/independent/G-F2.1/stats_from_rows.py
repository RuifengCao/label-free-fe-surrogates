"""Independent recomputation of the verdict of gate G-F2.1 from the returned rows, and checks of the rows' internal
consistency that need no solve. Written by the auditor; it imports nothing of the repository.

What it checks:
  1. From runs_gate/evaluation_seeds_5_6_7.json: for each seed and reading, the median, 90th percentile (linear
     interpolation, infinite values kept infinite), largest value, count and number of infinite pairs of
     |curveD_err|; the medians over the seeds; C1, C2 and the verdict; the same for |curveD_exact_err|; the thin band
     (plate thickness at most 12.5 mm, from the returned manifest); each level; the five worst members; the reported
     quantities (abs_curve_err, abs_M_err, |ThetaD_err|, |gap|) in both readings; |curveD_err - curveD_exact_err|;
     the development's 31 members from runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json.  Every numeric leaf
     of records/verdict.json under these headings is compared with the value computed here.
  2. For every row: the first-order value curveD_err recomputed from the row's M, ThetaD, M_curve, ThetaD_curve and
     a monotone cubic (scipy PchipInterpolator) through the origin and the labelled (ThetaD, M) of
     data_gate/labels/summary.json; curve_err = M/M_curve - 1; the labelled readings of the row against the label
     summary; M_err, theta_err, ThetaD_err against the readings they are built from; the loading spring's stiffness
     k from the labels and M = 2 k (Theta - theta); the certified bound from the gap; abs_* against the signed values.
  3. The readings of each seed's condense.json (float32) against the rows of both readings, the amplitudes, the
     energies Pi_raw, Pi_condensed against each other and against the rows' gap.

Usage: python3 -I -B stats_from_rows.py RETURN_FOLDER OUT_JSON
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

INF = float("inf")


def quantile(values, q):
    """Linear interpolation between order statistics (numpy's default); infinite if an infinite order statistic
    enters with a positive weight."""
    s = sorted(values)
    h = (len(s) - 1) * q
    lo = math.floor(h)
    hi = min(lo + 1, len(s) - 1)
    t = h - lo
    a, b = s[lo], s[hi]
    if (math.isinf(a) and (1 - t) > 0) or (math.isinf(b) and t > 0):
        return INF
    if t == 0:
        return a
    return a + (b - a) * t


def stats(v):
    v = list(v)
    return {"median": quantile(v, 0.5), "p90": quantile(v, 0.9), "max": max(v), "n": len(v),
            "not_finite": sum(1 for x in v if math.isinf(x))}


def absval(row, key):
    if row is None or key not in row or row[key] is None:
        return INF
    x = float(row[key])
    return abs(x) if math.isfinite(x) else INF


def values(ev, seed, reading, key, members=None, level=None):
    block = ev["rows"][f"{seed}|{reading}"]
    out = []
    for m in (members or ev["members"]):
        rows = block["members"].get(m)
        if not isinstance(rows, list):          # a member the reference code could not take: seven infinite pairs
            out += [INF] * (1 if level is not None else 7)
            continue
        for l, r in enumerate(rows):
            if level is None or l == level:
                out.append(absval(r, key))
    return out


def compare(mine, theirs, path, diffs, counts):
    if isinstance(theirs, dict):
        for k, v in theirs.items():
            if isinstance(mine, dict) and k in mine:
                compare(mine[k], v, f"{path}/{k}", diffs, counts)
    elif isinstance(theirs, list) and isinstance(mine, list):
        for i, (a, b) in enumerate(zip(mine, theirs)):
            compare(a, b, f"{path}[{i}]", diffs, counts)
    elif isinstance(theirs, (int, float)) and not isinstance(theirs, bool):
        counts[0] += 1
        a, b = float(mine), float(theirs)
        if a == b or (math.isfinite(a) and math.isfinite(b) and abs(a - b) <= 1e-12 * max(abs(a), abs(b))):
            return
        diffs.append([path, a, b])
    elif isinstance(theirs, (str, bool)):
        counts[0] += 1
        if mine != theirs:
            diffs.append([path, mine, theirs])


def main(ret, out):
    ret = Path(ret)
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    vj = json.loads((ret / "records/verdict.json").read_text())
    man = json.loads((ret / "data_gate/manifest.json").read_text())
    lab = json.loads((ret / "data_gate/labels/summary.json").read_text())
    dev = json.loads((ret / "runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json").read_text())
    params = {r["id"]: r["params"] for r in man["instances"]}
    seeds = [5, 6, 7]
    thin = [m for m in ev["members"] if params[m]["tp"] <= 12.5]
    res = {"members": len(ev["members"]), "thin_members": sorted(thin, key=lambda m: params[m]["tp"]),
           "thin_tp": {m: params[m]["tp"] for m in thin}}

    # 1. the verdict and the reported statistics
    per_seed = {str(s): stats(values(ev, s, "condensed", "abs_curveD_err")) for s in seeds}
    across = {k: quantile([per_seed[str(s)][k] for s in seeds], 0.5) for k in ("median", "p90")}
    c1, c2 = across["median"] <= 0.05, across["p90"] <= 0.10
    exact = {str(s): stats(values(ev, s, "condensed", "curveD_exact_err")) for s in seeds}
    exact_across = {k: quantile([exact[str(s)][k] for s in seeds], 0.5) for k in ("median", "p90")}
    reported = {}
    for s in seeds:
        rep = {"thin_band": stats(values(ev, s, "condensed", "abs_curveD_err", members=thin)),
               "by_level": [stats(values(ev, s, "condensed", "abs_curveD_err", level=l)) for l in range(7)]}
        worst = sorted(((m, max(values(ev, s, "condensed", "abs_curveD_err", members=[m]))) for m in ev["members"]),
                       key=lambda kv: -kv[1])[:5]
        rep["worst_members"] = [[m, v] for m, v in worst]
        for reading in ("condensed", "raw"):
            rep[reading] = {k: stats(values(ev, s, reading, k)) for k in
                            ("abs_curveD_err", "abs_curve_err", "abs_M_err", "ThetaD_err", "gap")}
        d = []
        for m in ev["members"]:
            for r in ev["rows"][f"{s}|condensed"]["members"][m]:
                a, b = r.get("curveD_err"), r.get("curveD_exact_err")
                if a is not None and b is not None and math.isfinite(a) and math.isfinite(b):
                    d.append(abs(a - b))
        rep["first_order_minus_exact"] = {"pairs": len(d), "median": quantile(d, 0.5), "p90": quantile(d, 0.9),
                                          "max": max(d)}
        reported[str(s)] = rep
    devm = {}
    for s in seeds:
        devm[str(s)] = {rd: stats(values(dev, s, rd, "abs_curveD_err")) for rd in ("condensed", "raw")}
    verdict = "PASS" if (c1 and c2) else "FAIL"
    mine = {"per_seed": per_seed, "across_seeds": across, "verdict": verdict,
            "exact": {"per_seed": exact, "across_seeds": exact_across,
                      "same_side_of_each_line": {"median": (exact_across["median"] <= 0.05) == c1,
                                                 "p90": (exact_across["p90"] <= 0.10) == c2}},
            "reported": reported, "development_members": devm,
            "sample": {"members": len(ev["members"]), "levels": 7, "pairs": 7 * len(ev["members"]),
                       "thin_members": len(thin), "seed": 20261125}}
    diffs, counts = [], [0]
    for k in mine:
        if k in vj:
            compare(mine[k], vj[k], k, diffs, counts)
    res["verdict_here"] = verdict
    res["C1"], res["C2"] = c1, c2
    res["mine"] = mine
    res["compared_with_verdict_json"] = {"values": counts[0], "differing": diffs}
    res["raw_per_seed"] = {str(s): reported[str(s)]["raw"]["abs_curveD_err"] for s in seeds}
    res["raw_across"] = {k: quantile([reported[str(s)]["raw"]["abs_curveD_err"][k] for s in seeds], 0.5)
                         for k in ("median", "p90")}

    # 2. the rows, one by one
    worst = {k: 0.0 for k in ("curveD_first_order", "curve_err", "M_ref", "ThetaD_ref", "theta_ref", "Theta",
                              "M_err", "theta_err", "ThetaD_err", "k_spread", "M_from_spring", "bound", "abs")}
    n_rows, bad = 0, []
    for s in seeds:
        for reading in ("condensed", "raw"):
            for m in ev["members"]:
                L = lab[m]
                x = np.concatenate([[0.0], np.asarray(L["ThetaD"], float)])
                y = np.concatenate([[0.0], np.asarray(L["M"], float)])
                slope = PchipInterpolator(x, y, extrapolate=True).derivative()
                ks = [L["M"][l] / (2 * (L["Theta"][l] - L["theta"][l])) for l in range(7)]
                k = float(np.mean(ks))
                worst["k_spread"] = max(worst["k_spread"], (max(ks) - min(ks)) / k)
                for l, r in enumerate(ev["rows"][f"{s}|{reading}"]["members"][m]):
                    n_rows += 1
                    Ms = r["M_curve"] + float(slope(r["ThetaD_curve"])) * (r["ThetaD"] - r["ThetaD_curve"])
                    e = r["M"] / Ms - 1
                    worst["curveD_first_order"] = max(worst["curveD_first_order"], abs(e - r["curveD_err"]))
                    worst["curve_err"] = max(worst["curve_err"], abs(r["M"] / r["M_curve"] - 1 - r["curve_err"]))
                    for a, b in (("M_ref", "M"), ("ThetaD_ref", "ThetaD"), ("theta_ref", "theta"), ("Theta", "Theta")):
                        worst[a] = max(worst[a], abs(r[a] / L[b][l] - 1))
                    worst["M_err"] = max(worst["M_err"], abs(r["M"] / r["M_ref"] - 1 - r["M_err"]))
                    worst["theta_err"] = max(worst["theta_err"], abs(r["theta"] / r["theta_ref"] - 1 - r["theta_err"]))
                    worst["ThetaD_err"] = max(worst["ThetaD_err"],
                                              abs(r["ThetaD"] / r["ThetaD_ref"] - 1 - r["ThetaD_err"]))
                    worst["M_from_spring"] = max(worst["M_from_spring"],
                                                 abs(2 * ks[l] * (r["Theta"] - r["theta"]) / r["M"] - 1))
                    bd = 2 * math.sqrt(2 * ks[l] * max(r["gap"] * abs(L["Pi"][l]), 0.0)) / abs(L["M"][l])
                    worst["bound"] = max(worst["bound"], abs(bd / r["bound"] - 1))
                    for a in ("curve_err", "curveD_err", "M_err"):
                        worst["abs"] = max(worst["abs"], abs(abs(r[a]) - r["abs_" + a]))
                    if not r["within_bound"] == (abs(r["M"] - r["M_ref"]) <= r["bound"] * abs(r["M_ref"]) * (1 + 1e-9)
                                                 + 1e-9 * abs(r["M_ref"])):
                        bad.append([s, reading, m, l, "within_bound"])
                    if r["evaluate_failed"] or r.get("curve_note"):
                        bad.append([s, reading, m, l, "failed or note"])
                    if reading == "condensed" and "curveD_exact_err" not in r:
                        bad.append([s, reading, m, l, "no exact value"])
    res["rows_checked"] = n_rows
    res["rows_worst_relative_difference"] = worst
    res["rows_flagged"] = bad

    # 3. condense.json against the rows
    cw = {"theta": 0.0, "M": 0.0, "ThetaD": 0.0, "Theta": 0.0, "Pi_gap": 0.0}
    amp, conv_fail, at_bound, pi_up = [], {}, 0, 0
    pi_vs_gap = []
    for s in seeds:
        cj = json.loads((ret / f"runs_gate/label_free_s{s}/condense.json").read_text())
        conv_fail[str(s)] = 0
        for m in ev["members"]:
            c = cj["members"][m]
            for l in range(7):
                amp.append(c["a"][l])
                at_bound += bool(c["at_bound"][l])
                conv_fail[str(s)] += (not c["converged"][l])
                pi_up += c["Pi_condensed"][l] > c["Pi_raw"][l]
                for reading in ("raw", "condensed"):
                    r = ev["rows"][f"{s}|{reading}"]["members"][m][l]
                    for q in ("theta", "M", "ThetaD"):
                        cw[q] = max(cw[q], abs(c[reading][q][l] / r[q] - 1))
                    cw["Theta"] = max(cw["Theta"], abs(c["Theta"][l] / r["Theta"] - 1))
                    Pi_row = lab[m]["Pi"][l] * (1 + r["gap"])
                    key = "Pi_raw" if reading == "raw" else "Pi_condensed"
                    pi_vs_gap.append(abs(c[key][l] / Pi_row - 1))
    res["condense_vs_rows_worst_relative_difference"] = cw
    res["condense_energy_vs_row_gap"] = {"median": float(np.median(pi_vs_gap)), "max": float(max(pi_vs_gap))}
    res["condense_amplitudes"] = {"min": min(amp), "max": max(amp), "at_bound": at_bound,
                                  "not_converged_per_seed": conv_fail, "Pi_condensed_above_Pi_raw": pi_up}
    Path(out).write_text(json.dumps(res, indent=1, default=float))
    print("verdict here", verdict, "C1", c1, "C2", c2, "across", across, "exact across", exact_across,
          "raw across", res["raw_across"])
    print("compared with verdict.json:", counts[0], "values,", len(diffs), "differ")
    for d in diffs[:20]:
        print("  DIFF", d)
    print("rows", n_rows, "worst", json.dumps(worst))
    print("flagged", len(bad), bad[:5])
    print("condense vs rows", json.dumps(cw), "energy vs gap", res["condense_energy_vs_row_gap"])
    print("amplitudes", res["condense_amplitudes"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
