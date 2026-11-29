"""Independent recomputation of the exploratory numbers that the verdict document of gate G-F2.1 quotes in
"Seen after the run (exploratory)" and in the last section of "Numbers". Written by the auditor; it imports
nothing of the repository. The bootstrap uses its own random numbers, so its interval is compared only roughly.

Usage: python3 -I -B exploratory_check.py RETURN_FOLDER OUT_JSON
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr


def main(ret, out):
    ret = Path(ret)
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    man = {r["id"]: r["params"] for r in json.loads((ret / "data_gate/manifest.json").read_text())["instances"]}
    ids = sorted(ev["members"])
    S = (5, 6, 7)

    def arr(s, rd, k):
        return np.array([[r[k] for r in ev["rows"][f"{s}|{rd}"]["members"][m]] for m in ids], float)

    e = {s: arr(s, "condensed", "curveD_err") for s in S}
    raw = {s: arr(s, "raw", "curveD_err") for s in S}
    res = {}
    res["positive_share"] = {s: float((e[s] > 0).mean()) for s in S}
    res["positive_share_top"] = {s: float((e[s][:, 6] > 0).mean()) for s in S}
    allTD = np.concatenate([arr(s, "condensed", "ThetaD_err").ravel() for s in S])
    allM = np.concatenate([arr(s, "condensed", "M_err").ravel() for s in S])
    res["ring_signed_median"] = float(np.median(allTD))
    res["ring_negative_share"] = float((allTD < 0).mean())
    res["moment_signed_median"] = float(np.median(allM))
    topTD = np.concatenate([arr(s, "condensed", "ThetaD_err")[:, 6] for s in S])
    topM = np.concatenate([arr(s, "condensed", "M_err")[:, 6] for s in S])
    res["top_ring_signed_median"], res["top_moment_signed_median"] = float(np.median(topTD)), float(np.median(topM))
    res["counts_above"] = {s: {c: int((np.abs(e[s]) > c / 100).sum()) for c in (2, 3, 5, 10)} for s in S}
    res["spearman_pairs"] = {f"{a}-{b}": float(spearmanr(np.abs(e[a]).ravel(), np.abs(e[b]).ravel())[0])
                             for a, b in ((5, 6), (5, 7), (6, 7))}
    res["spearman_member_means"] = {f"{a}-{b}": float(spearmanr(np.abs(e[a]).mean(1), np.abs(e[b]).mean(1))[0])
                                    for a, b in ((5, 6), (5, 7), (6, 7))}
    mean3 = np.abs((e[5] + e[6] + e[7]) / 3).ravel()
    res["mean_of_three"] = {"median": float(np.median(mean3)), "p90": float(np.quantile(mean3, 0.9))}
    stack = np.stack([e[s] for s in S])
    spread = (stack.max(0) - stack.min(0)).ravel()
    res["spread"] = {"median": float(np.median(spread)), "max": float(spread.max())}
    med_err = np.median(np.abs(stack), axis=0).ravel()
    res["spread_spearman_with_median_error"] = float(spearmanr(spread, med_err)[0])
    order = np.argsort(-spread)
    rank = {int(i): int(np.where(order == i)[0][0]) + 1 for i in range(spread.size)}
    big = [(ids[i // 7], i % 7) for s in S for i in np.where(np.abs(e[s]).ravel() > 0.05)[0]]
    res["rank_by_spread_of_pairs_above_5"] = {f"{m} level {l}": rank[ids.index(m) * 7 + l] for m, l in set(big)}
    mm = np.median(np.stack([np.abs(e[s]).mean(1) for s in S]), axis=0)
    res["spearman_member_mean_with"] = {p: float(spearmanr(mm, [man[m][p] for m in ids])[0])
                                        for p in ("tp", "e1", "e2", "fy", "Np")}
    tp = np.array([man[m]["tp"] for m in ids])
    bands = {}
    for lo, hi in ((10, 12.5), (12.5, 15), (15, 20), (20, 25)):
        sel = (tp > lo) & (tp <= hi) if lo > 10 else (tp <= hi)
        v = np.concatenate([np.abs(e[s][sel]).ravel() for s in S])
        bands[f"{lo}-{hi}"] = {"members": int(sel.sum()), "median": float(np.median(v)),
                               "p90": float(np.quantile(v, 0.9)), "max": float(v.max())}
    res["bands"] = bands
    res["condensed_smaller_than_raw_share"] = {s: float((np.abs(e[s]) < np.abs(raw[s])).mean()) for s in S}
    res["bolt_err_max"] = {s: [float(np.median(x)), float(np.quantile(x, 0.9)), float(x.max())]
                           for s in S for x in [np.abs(arr(s, "condensed", "bolt_err_max")).ravel()]}
    res["u_rel_l2"] = {s: [float(np.median(x)), float(np.quantile(x, 0.9)), float(x.max())]
                       for s in S for x in [arr(s, "condensed", "u_rel_l2").ravel()]}
    res["gap_negative"] = int(sum((arr(s, rd, "gap") < 0).sum() for s in S for rd in ("raw", "condensed")))
    res["within_bound"] = int(sum(sum(r["within_bound"] for m in ids for r in ev["rows"][f"{s}|{rd}"]["members"][m])
                                  for s in S for rd in ("raw", "condensed")))
    rng = np.random.default_rng(1)
    med, p90 = [], []
    a = np.stack([np.abs(e[s]) for s in S])
    for _ in range(4000):
        pick = rng.integers(0, len(ids), len(ids))
        b = a[:, pick, :].reshape(3, -1)
        med.append(np.median(np.median(b, 1)))
        p90.append(np.median(np.quantile(b, 0.9, axis=1)))
    res["bootstrap_own_rng"] = {"median": [float(np.quantile(med, .025)), float(np.quantile(med, .975))],
                                "p90": [float(np.quantile(p90, .025)), float(np.quantile(p90, .975))],
                                "largest_p90": float(max(p90))}
    Path(out).write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, default=float))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
