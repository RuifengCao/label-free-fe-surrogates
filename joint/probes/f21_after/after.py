"""Gate G-F2.1, after the verdict: an exploratory look at the returned rows of the sample.

    python -I probes/f21_after/after.py RETURN OUT_DIR

RETURN is records/G-F2.1/return; OUT_DIR is probes/f21_after/records. Writes OUT_DIR/after.txt (the report) and
OUT_DIR/after.json (the numbers that docs/G-F2.1_verdict.md cites). Needs numpy and scipy; imports nothing of the
gate's code; reads the returned records only.

Everything here is exploratory. It was written on 28 November 2026, after the gate's run had ended and its verdict
was known; nothing in it was fixed in advance; the sample is spent, and nothing here is a test or a criterion. The
reported values of the pre-specification are not made here: audit/f21_write_verdict.py prints those.

Unless a line says signed, a statistic is over absolute values; quantiles are numpy's default (linear
interpolation). The spread of a pair is the largest minus the smallest of the three seeds' signed judged errors in
the condensed reading. It is not the self-check of gate G-C2.3, whose threshold was fixed in advance on the spread of
the predicted force of T-stubs: no threshold is tried here.
"""
import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

SEEDS = (5, 6, 7)
SECOND = "fam128_bending_more_ux"
LEVELS = [0.0625, 0.125, 0.25, 0.375, 0.5, 0.75, 1.0]
PARAMS = ("tp", "e1", "e2", "fy", "Np")
THIN = 12.5
out_lines = []


def P(text: str = "") -> None:
    out_lines.append(text)


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def stats(x) -> dict:
    x = np.asarray(x, dtype=float)
    return {"median": float(np.median(x)), "p90": float(np.quantile(x, 0.9)), "max": float(np.max(x)), "n": int(x.size)}


def pc(x, d: int = 3) -> str:
    return f"{100 * x:.{d}f}"


def table(ev: dict, key: str, quantity: str, members=None, absolute: bool = True):
    """Array (members, levels) of a row quantity, and the members in the evaluation's order."""
    rows = ev["rows"][key]["members"]
    ids = [m for m in ev["members"] if members is None or m in members]
    a = np.array([[float(rows[m][l][quantity]) for l in range(len(LEVELS))] for m in ids])
    return (np.abs(a) if absolute else a), ids


def main(argv) -> int:
    R, out = pathlib.Path(argv[1]), pathlib.Path(argv[2])
    ev = load(R / "runs_gate" / "evaluation_seeds_5_6_7.json")
    dev = load(R / "runs" / SECOND / "evaluation_seeds_5_6_7.json")
    man = load(R / "data_gate" / "manifest.json")
    led = load(R / "data_gate" / "labels" / "ledger.json")
    params = {i["id"]: i["params"] for i in man["instances"]}
    ids = list(ev["members"])
    n_pairs = len(ids) * len(LEVELS)
    res = {"what": "gate G-F2.1: exploratory look at the returned rows after the verdict (probes/f21_after/after.py); "
                   "nothing here was fixed in advance, and nothing is a test"}
    A = {s: table(ev, f"{s}|condensed", "abs_curveD_err")[0] for s in SEEDS}
    S = {s: table(ev, f"{s}|condensed", "curveD_err", absolute=False)[0] for s in SEEDS}
    RAW = {s: table(ev, f"{s}|raw", "abs_curveD_err")[0] for s in SEEDS}
    P("EXPLORATORY: not planned before the stamp; the sample is spent; no test. Per cent unless a line says otherwise.")

    P("\n1. Sign of the judged error (positive: the surrogate's moment is above the reference at the same ring rotation)")
    res["sign"] = {}
    for s in SEEDS:
        x = S[s].ravel()
        by_level = [float(np.mean(S[s][:, l] > 0)) for l in range(len(LEVELS))]
        P(f"  seed {s}: {100 * np.mean(x > 0):.1f}% of the pairs positive; signed median {pc(np.median(x))}, p10 "
          f"{pc(np.quantile(x, 0.1))}, p90 {pc(np.quantile(x, 0.9))}, smallest {pc(x.min(), 2)}, largest {pc(x.max(), 2)}")
        P(f"    share positive by level: " + "  ".join(f"{LEVELS[l]:g}: {100 * by_level[l]:.0f}%" for l in range(len(LEVELS))))
        res["sign"][str(s)] = {"positive_share": float(np.mean(x > 0)), "signed_median": float(np.median(x)),
                               "smallest": float(x.min()), "largest": float(x.max()), "positive_share_by_level": by_level}
    M = np.stack([table(ev, f"{s}|condensed", "M_err", absolute=False)[0] for s in SEEDS])
    T = np.stack([table(ev, f"{s}|condensed", "ThetaD_err", absolute=False)[0] for s in SEEDS])
    P(f"  signed, at the same device rotation, the three seeds pooled: moment error median {100 * np.median(M):+.3f}, share "
      f"positive {100 * np.mean(M > 0):.0f}%; ring rotation error median {100 * np.median(T):+.3f}, share negative "
      f"{100 * np.mean(T < 0):.0f}%")
    res["same_device_rotation"] = {"moment_signed_median": float(np.median(M)), "moment_share_positive": float(np.mean(M > 0)),
                                   "ring_rotation_signed_median": float(np.median(T)),
                                   "ring_rotation_share_negative": float(np.mean(T < 0)), "by_level": []}
    for l, lam in enumerate(LEVELS):
        P(f"    level {lam:g}: ring rotation error median {100 * np.median(T[:, :, l]):+.2f}, share negative "
          f"{100 * np.mean(T[:, :, l] < 0):.0f}%; moment error median {100 * np.median(M[:, :, l]):+.3f}")
        res["same_device_rotation"]["by_level"].append({"level": lam, "ring_rotation_signed_median": float(np.median(T[:, :, l])),
                                                       "ring_rotation_share_negative": float(np.mean(T[:, :, l] < 0)),
                                                       "moment_signed_median": float(np.median(M[:, :, l]))})

    P("\n2. How many pairs and members lie above round values (condensed reading)")
    res["counts"] = {}
    for s in SEEDS:
        x = A[s]
        mx = x.max(axis=1)
        c = {"pairs_above_2": int((x > 0.02).sum()), "pairs_above_3": int((x > 0.03).sum()),
             "pairs_above_5": int((x > 0.05).sum()), "pairs_above_10": int((x > 0.10).sum()),
             "members_whose_largest_is_above_3": int((mx > 0.03).sum()), "members_whose_largest_is_above_5": int((mx > 0.05).sum())}
        P(f"  seed {s}: pairs above 2%: {c['pairs_above_2']}, above 3%: {c['pairs_above_3']}, above 5%: {c['pairs_above_5']}, "
          f"above 10%: {c['pairs_above_10']} of {n_pairs}; members whose largest error is above 3%: "
          f"{c['members_whose_largest_is_above_3']}, above 5%: {c['members_whose_largest_is_above_5']} of {len(ids)}")
        res["counts"][str(s)] = c

    P("\n3. Do the three seeds make their errors in the same places?")
    res["seed_agreement"] = {}
    for a, b in ((5, 6), (5, 7), (6, 7)):
        rp = spearmanr(A[a].ravel(), A[b].ravel()).statistic
        rm = spearmanr(A[a].mean(axis=1), A[b].mean(axis=1)).statistic
        rs = spearmanr(S[a].ravel(), S[b].ravel()).statistic
        P(f"  seeds {a} and {b}: Spearman over {n_pairs} pairs {rp:.2f} (signed values {rs:.2f}); over {len(ids)} member means {rm:.2f}")
        res["seed_agreement"][f"{a}-{b}"] = {"pairs": float(rp), "pairs_signed": float(rs), "member_means": float(rm)}
    St = np.stack([S[s] for s in SEEDS])
    At = np.abs(St)
    med3 = np.median(At, axis=0)
    mean3 = np.abs(St.mean(axis=0))
    P(f"  the per-pair median over the seeds has median {pc(np.median(med3))} and p90 {pc(np.quantile(med3, 0.9))}")
    P(f"  the mean of the three seeds' signed errors (the three readings averaged, to first order): median "
      f"{pc(np.median(mean3))}, p90 {pc(np.quantile(mean3, 0.9))}, largest {pc(mean3.max(), 2)}")
    res["mean_of_the_three_signed_errors"] = stats(mean3)

    P("\n4. The spread of the three seeds as a pointer to the pairs with the larger errors (rank statistics; no threshold)")
    spread2 = St.max(axis=0) - St.min(axis=0)
    spread = spread2.ravel()
    r = spearmanr(spread, med3.ravel())
    P(f"  spread over {n_pairs} pairs, percentage points: median {100 * np.median(spread):.2f}, p90 "
      f"{100 * np.quantile(spread, 0.9):.2f}, largest {100 * spread.max():.2f}")
    P(f"  spread against the error (median over the seeds), {n_pairs} pairs: Spearman {r.statistic:+.2f} (p {r.pvalue:.1e})")
    order = np.argsort(-spread)
    rank = np.empty(n_pairs, int)
    rank[order] = np.arange(1, n_pairs + 1)
    res["spread"] = {"median": float(np.median(spread)), "p90": float(np.quantile(spread, 0.9)), "max": float(spread.max()),
                     "spearman_with_the_error": float(r.statistic), "p_value": float(r.pvalue), "pairs_above": {},
                     "rank_of_the_pairs_above_5": {}}
    for i, s in enumerate(SEEDS):
        for k in np.flatnonzero(At[i].ravel() > 0.05):
            name = f"{ids[k // len(LEVELS)]} at level {LEVELS[k % len(LEVELS)]:g}"
            res["spread"]["rank_of_the_pairs_above_5"][name] = int(rank[k])
    for name, rk in sorted(res["spread"]["rank_of_the_pairs_above_5"].items()):
        P(f"  {name} (above 5% in a seed): rank {rk} of {n_pairs} by spread")
    P("  the ten pairs with the largest spread: " + "; ".join(
        f"{ids[k // len(LEVELS)]} {LEVELS[k % len(LEVELS)]:g}: spread {100 * spread[k]:.2f}, errors "
        + "/".join(f"{100 * At[i].ravel()[k]:.1f}" for i in range(len(SEEDS))) for k in order[:10]))
    for t in (0.02, 0.03, 0.05):
        for i, s in enumerate(SEEDS):
            above = At[i].ravel() > t
            if above.sum() == 0 or (~above).sum() == 0:
                continue
            a, b = spread[above], spread[~above]
            auc = float(np.mean(a[:, None] > b[None, :]) + 0.5 * np.mean(a[:, None] == b[None, :]))
            P(f"  pairs with an error above {100 * t:g}% in seed {s}: {int(above.sum())}; probability that such a pair has a "
              f"larger spread than a pair at or below: {auc:.3f}; their spreads' median {100 * np.median(a):.2f} against "
              f"{100 * np.median(b):.2f}")
            res["spread"]["pairs_above"].setdefault(f"{100 * t:g}", {})[str(s)] = {"pairs": int(above.sum()), "probability": auc}

    P("\n5. Error against the five family parameters (member mean over the levels, median over the seeds; Spearman, "
      f"{len(ids)} members)")
    mm = np.median(np.stack([A[s].mean(axis=1) for s in SEEDS]), axis=0)
    mxm = np.median(np.stack([A[s].max(axis=1) for s in SEEDS]), axis=0)
    res["parameters"] = {}
    for p in PARAMS:
        xv = np.array([params[m][p] for m in ids])
        r1, r2 = spearmanr(xv, mm), spearmanr(xv, mxm)
        P(f"  {p}: with the member mean {r1.statistic:+.2f} (p {r1.pvalue:.1e}); with the member's largest {r2.statistic:+.2f} "
          f"(p {r2.pvalue:.1e}); range in the sample {xv.min():.1f} to {xv.max():.1f}")
        res["parameters"][p] = {"spearman_with_the_member_mean": float(r1.statistic), "p_value": float(r1.pvalue),
                                "spearman_with_the_member_largest": float(r2.statistic), "p_value_largest": float(r2.pvalue),
                                "smallest": float(xv.min()), "largest": float(xv.max())}
    tp = np.array([params[m]["tp"] for m in ids])
    res["by_plate_thickness"] = []
    P("  by plate thickness (the three seeds pooled, pairs):")
    for lo, hi in ((10, 12.5), (12.5, 15), (15, 20), (20, 25)):
        sel = (tp <= hi) if lo == 10 else (tp > lo) & (tp <= hi)       # the first bin holds its lower end
        x = np.concatenate([A[s][sel].ravel() for s in SEEDS])
        P(f"    {lo:g} to {hi:g} mm: {int(sel.sum())} members, median {pc(np.median(x))}, p90 {pc(np.quantile(x, 0.9))}, "
          f"largest {pc(x.max(), 2)}")
        res["by_plate_thickness"].append({"from": lo, "to": hi, "members": int(sel.sum()), **stats(x)})
    thin = tp <= THIN
    P("  thin plates, the three seeds pooled, by level median/largest: " + "  ".join(
        f"{lam:g}: {100 * np.median(At[:, thin, l]):.2f}/{100 * At[:, thin, l].max():.1f}" for l, lam in enumerate(LEVELS)))
    P("  the other plates, the three seeds pooled, by level median/largest: " + "  ".join(
        f"{lam:g}: {100 * np.median(At[:, ~thin, l]):.2f}/{100 * At[:, ~thin, l].max():.1f}" for l, lam in enumerate(LEVELS)))

    P("\n6. The members with the largest errors (member's largest over its levels, median over the seeds), with their parameters")
    P("    member      tp mm   e1 mm   e2 mm   fy MPa   Np kN   largest: s5 / s6 / s7 (level of the largest)   member mean, "
      "median over seeds")
    for k in np.argsort(-mxm)[:10]:
        m, q = ids[k], params[ids[k]]
        cells = " / ".join(f"{pc(A[s][k].max(), 2)} ({LEVELS[int(A[s][k].argmax())]:g})" for s in SEEDS)
        P(f"    {m}   {q['tp']:5.2f}   {q['e1']:5.1f}   {q['e2']:5.1f}   {q['fy']:6.1f}   {q['Np']:5.1f}   {cells}   {pc(mm[k], 2)}")
    worst_two = [ids[k] for k in np.argsort(-mxm)[:2]]
    res["rank_of_the_parameters_of_the_two_worst_members"] = {}
    for m in worst_two:
        q = params[m]
        rk = {p: int(sum(params[x][p] < q[p] for x in ids)) + 1 for p in PARAMS}
        P(f"    {m}: rank of each parameter among the {len(ids)} (1 = smallest): " + ", ".join(f"{p} {rk[p]}" for p in PARAMS))
        res["rank_of_the_parameters_of_the_two_worst_members"][m] = rk

    P("\n7. A bootstrap over members (10,000 resamples of the members with replacement, the same members for the three "
      "seeds; numpy default_rng(0))")
    rng = np.random.default_rng(0)
    B = 10000
    med, p90 = np.empty((B, len(SEEDS))), np.empty((B, len(SEEDS)))
    for b in range(B):
        pick = rng.integers(0, len(ids), len(ids))
        for i, s in enumerate(SEEDS):
            x = A[s][pick].ravel()
            med[b, i], p90[b, i] = np.median(x), np.quantile(x, 0.9)
    am, ap = np.median(med, axis=1), np.median(p90, axis=1)
    P(f"  the gate's two statistics (median over the seeds): median 2.5% to 97.5%: {pc(np.quantile(am, 0.025))} to "
      f"{pc(np.quantile(am, 0.975))}; p90: {pc(np.quantile(ap, 0.025))} to {pc(np.quantile(ap, 0.975))}; largest p90 in any "
      f"resample {pc(ap.max())}")
    P(f"  resamples in which a line is crossed: median {int((am > 0.05).sum())}, p90 {int((ap > 0.10).sum())} of {B}")
    res["bootstrap_over_members"] = {"resamples": B, "median_2.5_to_97.5": [float(np.quantile(am, 0.025)), float(np.quantile(am, 0.975))],
                                     "p90_2.5_to_97.5": [float(np.quantile(ap, 0.025)), float(np.quantile(ap, 0.975))],
                                     "largest_p90": float(ap.max()),
                                     "resamples_above_a_line": {"median": int((am > 0.05).sum()), "p90": int((ap > 0.10).sum())}}

    P("\n8. The development's members by kind, with the gate's three seeds (condensed reading; watched members)")
    kinds = {"drawn at random (eval_)": [m for m in dev["members"] if m.startswith("eval_")],
             "picked by hand (dev_)": [m for m in dev["members"] if m.startswith("dev_")],
             "tested splices (tested_)": [m for m in dev["members"] if m.startswith("tested_")]}
    res["development_by_kind"] = {}
    for kind, mem in kinds.items():
        cells = []
        for s in SEEDS:
            st = stats(table(dev, f"{s}|condensed", "abs_curveD_err", members=set(mem))[0].ravel())
            cells.append(f"s{s} {pc(st['median'], 2)}/{pc(st['p90'], 2)}/{pc(st['max'], 2)}")
            res["development_by_kind"].setdefault(kind, {"members": len(mem)})[str(s)] = st
        P(f"  {len(mem)} {kind}: median/p90/largest  " + "   ".join(cells))

    P("\n9. The amplitude condensation on the sample")
    res["condensation"] = {}
    for s in SEEDS:
        c = load(R / "runs_gate" / f"label_free_s{s}" / "condense.json")["members"]
        a = np.array([c[m]["a"] for m in ids])
        bound = np.array([c[m]["at_bound"] for m in ids])
        conv = np.array([c[m]["converged"] for m in ids])
        better = float((A[s] < RAW[s]).mean())
        P(f"  seed {s}: amplitude smallest {a.min():.3f}, median {np.median(a):.4f}, largest {a.max():.3f}; at a bound in "
          f"{int(bound.sum())} of {n_pairs}; search not converged within its 12 evaluations in {int((~conv).sum())}; the judged "
          f"error is smaller after the condensation in {100 * better:.0f}% of the pairs; largest error raw {pc(RAW[s].max(), 2)}, "
          f"condensed {pc(A[s].max(), 2)}")
        res["condensation"][str(s)] = {"smallest": float(a.min()), "median": float(np.median(a)), "largest": float(a.max()),
                                       "at_a_bound": int(bound.sum()), "not_converged": int((~conv).sum()),
                                       "share_of_pairs_with_a_smaller_error_after_it": better}
        k = np.unravel_index(int(RAW[s].argmax()), RAW[s].shape)
        P(f"    the pair with the largest raw error: {ids[k[0]]} (plate {params[ids[k[0]]]['tp']:.1f} mm) at level "
          f"{LEVELS[k[1]]:g}: raw {100 * RAW[s][k]:.1f}, condensed {100 * A[s][k]:.1f}")

    P("\n10. Other diagnostics of the rows, condensed reading, against the labelled solution at the same device rotation")
    res["diagnostics"] = {}
    for q, label in (("bolt_err_max", "largest |bolt force / reference - 1| over the bolts"),
                     ("u_rel_l2", "relative L2 error of the displacements")):
        P(f"  {label}")
        res["diagnostics"][q] = {}
        for s in SEEDS:
            a = table(ev, f"{s}|condensed", q)[0]
            k = np.unravel_index(int(a.argmax()), a.shape)
            P(f"    seed {s}: {pc(np.median(a), 2)}/{pc(np.quantile(a, 0.9), 2)}/{pc(a.max(), 2)} (median/p90/largest); by level "
              + "  ".join(f"{LEVELS[l]:g}: {100 * np.median(a[:, l]):.2f}/{100 * np.quantile(a[:, l], 0.9):.2f}/{100 * a[:, l].max():.1f}"
                          for l in range(len(LEVELS)))
              + f"; worst pair {ids[k[0]]} (plate {params[ids[k[0]]]['tp']:.1f} mm) at level {LEVELS[k[1]]:g}")
            res["diagnostics"][q][str(s)] = {**stats(a.ravel()), "p90_by_level": [float(np.quantile(a[:, l], 0.9)) for l in range(len(LEVELS))]}
    for q, label in (("iou_contact", "overlap of the contact zone with the reference's (intersection over union)"),
                     ("iou_plastic", "overlap of the plastic zone (1 if both are empty, 0 if only one is)")):
        P(f"  {label}")
        res["diagnostics"][q] = {}
        for s in SEEDS:
            a = table(ev, f"{s}|condensed", q, absolute=False)[0]
            P(f"    seed {s}: median {np.median(a):.3f}, p10 {np.quantile(a, 0.1):.3f}, smallest {a.min():.3f}; pairs with 0: "
              f"{int((a == 0).sum())}, with 1: {int((a == 1).sum())}")
            res["diagnostics"][q][str(s)] = {"median": float(np.median(a)), "p10": float(np.quantile(a, 0.1)), "smallest": float(a.min()),
                                             "pairs_with_0": int((a == 0).sum()), "pairs_with_1": int((a == 1).sum())}
    res["energy"] = {}
    for s in SEEDS:
        g = table(ev, f"{s}|condensed", "gap", absolute=False)[0]
        bd = table(ev, f"{s}|condensed", "bound", absolute=False)[0]
        me = table(ev, f"{s}|condensed", "M_err")[0]
        wb = table(ev, f"{s}|condensed", "within_bound", absolute=False)[0]
        P(f"  seed {s}: energy gap negative in {int((g < 0).sum())} pairs; the moment error at the same device rotation within "
          f"the bound that follows from the gap in {int(wb.sum())} of {n_pairs}; bound median {100 * np.median(bd):.1f}; moment "
          f"error over bound median {np.median(me / bd):.3f}, largest {np.max(me / bd):.3f}")
        res["energy"][str(s)] = {"pairs_with_a_negative_gap": int((g < 0).sum()), "pairs_within_the_bound": int(wb.sum()),
                                 "largest_moment_error_over_bound": float(np.max(me / bd))}

    P("\n11. The sample's members and their reference solutions (from the manifest and the ledger)")
    nodes = np.array([i["nodes"] for i in man["instances"]])
    unk = np.array([i["unknowns"] for i in man["instances"]])
    td = np.array([e["ThetaD_last"] for e in led])
    sec = np.array([e["seconds"] for e in led])
    P(f"  nodes {nodes.min()} to {nodes.max()}, unknowns {unk.min()} to {unk.max()}; rotation of the measuring ring at the last "
      f"level {td.min():.5f} to {td.max():.5f} rad, median {np.median(td):.5f}")
    P(f"  reference solves of the {len(led)} members: sum {sec.sum():.0f} s of one process, median {np.median(sec):.0f} s a "
      f"member; largest unconstrained residual over the labels {max(e['kkt_worst']['max_residual_unconstrained'] for e in led):.2e}")
    res["members"] = {"nodes": [int(nodes.min()), int(nodes.max())], "unknowns": [int(unk.min()), int(unk.max())],
                      "ring_rotation_at_the_last_level_rad": {"smallest": float(td.min()), "median": float(np.median(td)),
                                                              "largest": float(td.max())},
                      "label_seconds_sum": float(sec.sum()), "label_seconds_median": float(np.median(sec))}

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "after.txt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out_lines) + "\n")
    with open(out / "after.json", "w", encoding="ascii", newline="\n") as fh:
        fh.write(json.dumps(res, indent=1))
    print("\n".join(out_lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
