"""Gate G-F2.1, after the run: the reference side of the judged value solved again on another machine, for a part of
the sample (not under the stamp).

Written on 28 November 2026, after the gate's run had ended and its verdict was known: nothing in it was fixed in
advance. No record dates the script: this is the author's statement.

The judged error of a pair (member, level) is M / M*(Theta_D) - 1 (docs/PRESPEC_G-F2.1.md, "The judged quantity").
It depends on the predicted field through two of its readings only: the end rotation theta and the rotation Theta_D
of the measuring ring. The predicted moment is M = 2 k (Theta - theta), with k the stiffness of the loading device
and Theta the level's rotation; everything else is the reference model: one solve at theta, the slope of the
labelled path there and, for the exact value, a search on Theta_D (f2/evaluate.py, `metrics`). The prediction files
are not in the repository, so theta and Theta_D are taken from the returned rows as they are; what follows from them
is computed again here, from exports and labels made again on this machine:

    python -I audit/f21_resolve.py members RETURN
    python -I audit/f21_resolve.py data RETURN WORK [--workers N]
    python -I audit/f21_resolve.py pairs RETURN WORK [--workers N] [--keys "5|condensed,6|condensed,7|condensed"]
    python -I audit/f21_resolve.py collect RETURN WORK OUT.json

Run it from the joint/ folder, with the packages as stamped (docs/G-F2.1_code.sha256). RETURN is
records/G-F2.1/return, WORK a folder outside the repository for the exports, the labels and the results of the
pairs, OUT.json is records/G-F2.1/audit/resolve.json.

  members  prints the members that the other steps take. The rule is written here and was fixed before any of
           them was solved: eight members drawn without replacement from the 64, in the order of their names, with
           numpy's default_rng(20261128), and the two members with the largest judged error in any seed. The two
           are known from the returned rows; the eight are not chosen by any result.
  data     exports those members and solves their labels, with the development's functions under the sample's
           configuration (f2/data.py `generate` and `label`), and compares them with the returned manifest, the
           returned record of the preload solves, the returned ledger and the returned readings of the labels.
           The bytes of an export or a label are not expected to be the host's: they depend on the machine.
  pairs    for each pair of those members and each KEY ("<seed>|<reading>"): the moment from the row's theta, the
           solve at theta, the first-order value and the search on Theta_D, in the calls of f2/evaluate.py
           `metrics`, compared with the row. The keys are those of the judged reading unless --keys names others;
           the rows of the raw reading hold no exact value, and for them the search is left out. One file a member
           and key in WORK/pairs; a file that exists is not made again, so that the step can be stopped and
           started.
  collect  writes OUT.json from the files of the two steps and ends with the exit code 1 if a key lacks a member
           or a pair disagrees. A pair disagrees if a value is finite here and not in the row or the other way
           round, if the solve at theta did not converge here, or if a value differs by more than the thresholds
           AGREE_ABS (the judged and the exact error, in absolute terms) or AGREE_REL (the predicted moment, the
           reference moment and the reference ring rotation, in relative terms). The thresholds were written
           after the first pairs had been solved and seen to agree to about 1e-13; they are far above rounding
           and far below anything that could move a statistic of the gate.

The sample's configuration is given by f21/config.py to the gate's commands only, while one of them runs; this
script sets the same flag by hand, after checking that the code is the stamped code. The sample was drawn, solved
and judged on the host before this script was written, so nothing is drawn here for the first time.

What this does not check: theta and Theta_D of the predicted fields, which only the prediction files can give; the
reference code itself, which this script uses as the gate did; the pairs of the other 54 members; the raw reading,
unless its keys are named.
"""
import argparse
import json
import os
import pathlib
import sys
import time

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[1]
SEEDS = (5, 6, 7)
READING, QUANTITY, EXACT = "condensed", "abs_curveD_err", "curveD_exact_err"
DRAW_SEED, N_DRAWN, N_WORST = 20261128, 8, 2
AGREE_ABS, AGREE_REL = 1e-9, 1e-9
THREAD_VARIABLES = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")


def _paths() -> None:
    here = pathlib.Path(__file__).resolve().parent
    sys.path[:] = [p for p in sys.path if not p or pathlib.Path(p).resolve() != here]
    sys.path.insert(0, str(ROOT))
    if (ROOT.parent / "src").is_dir():
        sys.path.insert(1, str(ROOT.parent / "src"))


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _write(path, obj) -> None:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    with open(tmp, "w", encoding="ascii", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1))
    os.replace(tmp, path)


def chosen(ret) -> dict:
    import numpy as np

    ev = _load(pathlib.Path(ret) / "runs_gate" / "evaluation_seeds_5_6_7.json")
    ids = sorted(ev["members"])
    rng = np.random.default_rng(DRAW_SEED)
    drawn = sorted(ids[int(i)] for i in rng.choice(len(ids), size=N_DRAWN, replace=False))
    worst = {i: 0.0 for i in ids}
    for s in SEEDS:
        rows = ev["rows"][f"{s}|{READING}"]["members"]
        for i in ids:
            worst[i] = max(worst[i], max(float(r[QUANTITY]) for r in rows[i]))
    top = sorted(ids, key=lambda i: (-worst[i], i))[:N_WORST]
    return {"rule": f"{N_DRAWN} of the {len(ids)} members in the order of their names, drawn without replacement "
                    f"with numpy.random.default_rng({DRAW_SEED}), and the {N_WORST} members with the largest "
                    f"{QUANTITY} of the {READING} reading in any of the seeds {list(SEEDS)}",
            "drawn": drawn, "largest_error": top, "members": sorted(set(drawn) | set(top))}


def sample_cfg() -> dict:
    """The configuration of the gate's sample, as the gate's commands get it: only if the code is the stamped code."""
    import f21.__main__ as cli
    import f21.config as fc

    G = fc.config()
    fc.verify_repository(G)
    why = cli.not_stamped()
    if why is not None:
        raise SystemExit(f"{why}; this script runs on the stamped code only")
    fc._STAMP_VERIFIED = True          # by hand, after the verdict (see the text at the top of this file)
    try:
        return fc.sample_config(G)
    finally:
        fc._STAMP_VERIFIED = False


def environment() -> dict:
    import f21.__main__ as cli
    from f2.data import _solver

    out = dict(cli.library_versions())
    out.update(linear_solver=_solver(), processors=os.cpu_count(),
               threads={k: os.environ.get(k) for k in THREAD_VARIABLES}, system=sys.platform)
    return out


def _rel(a, b) -> float:
    """Largest |a / b - 1| over two arrays of the same shape (b is the returned record)."""
    import numpy as np

    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape:
        return float("inf")
    return float(np.max(np.abs(a / b - 1.0))) if a.size else 0.0


def data_cmd(a) -> dict:
    from f2 import data
    from f2.evaluate import label_summary

    ret, work = pathlib.Path(a.ret), pathlib.Path(a.work)
    pick = chosen(ret)
    ids = pick["members"]
    cfg = sample_cfg()
    d = work / "data"
    t0 = time.perf_counter()
    data.generate(cfg, d, splits=("eval",), workers=a.workers, only=ids)
    t1 = time.perf_counter()
    data.label(cfg, d, ids, workers=a.workers)
    t2 = time.perf_counter()
    here = {"manifest": {r["id"]: r for r in data.manifest(d)["instances"]},
            "preload": {e["id"]: e for e in _load(d / "generate_log.json")},
            "ledger": {e["id"]: e for e in _load(d / "labels" / "ledger.json")},
            "summary": label_summary(d)}
    host = {"manifest": {r["id"]: r for r in _load(ret / "data_gate" / "manifest.json")["instances"]},
            "preload": {e["id"]: e for e in _load(ret / "data_gate" / "generate_log.json")},
            "ledger": {e["id"]: e for e in _load(ret / "data_gate" / "labels" / "ledger.json")},
            "summary": _load(ret / "data_gate" / "labels" / "summary.json")}
    per = {}
    for i in ids:
        m, m0 = here["manifest"][i], host["manifest"][i]
        p, p0 = here["preload"][i]["preload"], host["preload"][i]["preload"]
        e, e0 = here["ledger"][i], host["ledger"][i]
        s, s0 = here["summary"][i], host["summary"][i]
        per[i] = {
            "parameters_equal": m["params"] == m0["params"],
            "nodes_and_unknowns_equal": (m["nodes"], m["unknowns"]) == (m0["nodes"], m0["unknowns"]),
            "Theta_max_relative": _rel(m["Theta_max"], m0["Theta_max"]),
            "export_sha256_equal": m["sha256"] == m0["sha256"],
            "preload_state_sha256_equal": m["pre_sha256"] == m0["pre_sha256"],
            "preload_converged": bool(p["converged"] and p["on_target"]),
            "preload_iterations": [p["iterations"], p0["iterations"]],
            "preload_delta_relative": _rel(p["delta"], p0["delta"]),
            "preload_forces_relative": _rel(p["forces_N"], p0["forces_N"]),
            "label_sha256_equal": e["label_sha256"] == e0["label_sha256"],
            "levels_equal": e["levels"] == e0["levels"],
            "converged": bool(all(e["converged"])),
            "iterations": [e["iterations"], e0["iterations"]],
            "iterations_equal": e["iterations"] == e0["iterations"],
            "solver": [e["solver"], e0["solver"]],
            "seconds": [e["seconds"], e0["seconds"]],
            "relative": {k: _rel(s[k], s0[k]) for k in ("Theta", "Pi", "theta", "M", "ThetaD", "bolt_N")},
        }
    out = {"what": "exports and labels of a part of the sample made again, against the returned records",
           "chosen": pick, "data_sha256": data.data_sha256(cfg),
           "data_sha256_of_the_returned_manifest": _load(ret / "data_gate" / "manifest.json")["config_sha256"],
           "environment": environment(), "workers": a.workers,
           "seconds": {"exports": round(t1 - t0, 1), "labels": round(t2 - t1, 1)}, "members": per}
    _write(work / "data_record.json", out)
    return out


def _member(job):
    work, iid, key, rows, tol, max_it = job
    import numpy as np
    from f2.data import load_export, load_label
    from f2.evaluate import clean, path_slope
    from f2.instance import ExportedProblem

    d = pathlib.Path(work) / "data"
    ex, _ = load_export(d / "inst" / f"{iid}.npz")
    ref = load_label(d, iid)
    P = ExportedProblem(ex)
    slope = path_slope(ref)
    res = []
    for l, r in enumerate(rows):
        th, TD = float(r["theta"]), float(r["ThetaD"])
        Theta = float(ref["Theta"][l])
        M = 2.0 * P.k_th * (Theta - th)
        o = {"lam": float(r["lam"]), "Theta_relative": float(Theta / r["Theta"] - 1),
             "M_relative": float(M / r["M"] - 1)}
        near = int(np.argmin(np.abs(np.asarray(ref["theta"]) - th)))
        t0 = time.perf_counter()
        clean(P)
        c = P.solve_at_theta(th, z0=ref["z"][near], tol=tol, max_it=max_it)
        t1 = time.perf_counter()
        ok = bool(c["converged"] and c["M"] > 0)
        o.update(curve_converged=bool(c["converged"]), curve_seconds=round(t1 - t0, 2))
        if ok and "M_curve" in r:
            first = c["M"] + float(slope(c["ThetaD"])) * (TD - c["ThetaD"])
            o.update(M_curve_relative=float(c["M"] / r["M_curve"] - 1),
                     ThetaD_curve_relative=float(c["ThetaD"] / r["ThetaD_curve"] - 1),
                     curve_iterations=[int(c["iterations"]), int(r["curve_iterations"])],
                     judged=float(M / first - 1), judged_returned=float(r["curveD_err"]))
            if EXACT in r:                       # the rows of the judged reading; the raw reading has no exact value
                clean(P)
                x = P.solve_at_ThetaD(TD, theta0=th * TD / c["ThetaD"], z0=c["z"], tol=tol, max_it=max_it)
                found = bool(x.get("found") and x["M"] > 0)
                o.update(exact=float(M / x["M"] - 1) if found else float("inf"), exact_returned=float(r[EXACT]),
                         exact_solves=[int(x["solves"]), int(r["curveD_exact_solves"])],
                         exact_seconds=round(time.perf_counter() - t1, 2))
        else:
            o.update(note="no finite value here or in the row", judged_returned=float(r["curveD_err"]))
        res.append(o)
    _write(pathlib.Path(work) / "pairs" / f"{iid}__{key.replace('|', '_')}.json",
           {"member": iid, "key": key, "pairs": res})
    return iid, key, len(res)


def pairs_cmd(a) -> dict:
    from f2.evaluate import pool

    ret, work = pathlib.Path(a.ret), pathlib.Path(a.work)
    ids = chosen(ret)["members"]
    cfg = sample_cfg()
    ls = cfg["data"]["label_solver"]
    ev = _load(ret / "runs_gate" / "evaluation_seeds_5_6_7.json")
    keys = a.keys.split(",")
    jobs = [(str(work), i, k, ev["rows"][k]["members"][i], ls["tol"], ls["max_it"]) for k in keys for i in ids
            if not (work / "pairs" / f"{i}__{k.replace('|', '_')}.json").exists()]
    print(f"{len(jobs)} member and key pairs to solve, {len(keys) * len(ids) - len(jobs)} there already", flush=True)
    t0, n = time.perf_counter(), 0
    if a.workers <= 1:
        for j in jobs:
            iid, key, _ = _member(j)
            n += 1
            print(iid, key, f"done, {n} of {len(jobs)}, {time.perf_counter() - t0:.0f} s", flush=True)
    else:
        with pool(a.workers) as p:
            for iid, key, _ in p.imap_unordered(_member, jobs):
                n += 1
                print(iid, key, f"done, {n} of {len(jobs)}, {time.perf_counter() - t0:.0f} s", flush=True)
    return {"solved": n, "wall_seconds": round(time.perf_counter() - t0, 1)}


def collect_cmd(a) -> dict:
    import math

    ret, work = pathlib.Path(a.ret), pathlib.Path(a.work)
    pick = chosen(ret)
    rec = _load(work / "data_record.json")
    files = sorted((work / "pairs").glob("*.json"))
    by_key, rows = {}, {}
    for f in files:
        x = _load(f)
        k = by_key.setdefault(x["key"], {"members": [], "pairs": 0, "pairs_compared": 0,
                                         "pairs_with_the_exact_value": 0, "pairs_infinite_on_both_sides": 0,
                                         "largest_abs_difference_of_the_judged_value": 0.0,
                                         "largest_abs_difference_of_the_exact_value": 0.0,
                                         "largest_relative_difference": {"Theta": 0.0, "M": 0.0, "M_curve": 0.0,
                                                                         "ThetaD_curve": 0.0},
                                         "iterations_of_the_solve_differ_in": 0, "solves_of_the_search_differ_in": 0,
                                         "pairs_that_disagree": [], "curve_seconds": 0.0, "exact_seconds": 0.0})
        k["members"].append(x["member"])
        rows.setdefault(x["key"], {})[x["member"]] = x["pairs"]
        for o in x["pairs"]:
            k["pairs"] += 1
            big, why = k["largest_relative_difference"], []
            big["Theta"] = max(big["Theta"], abs(o["Theta_relative"]))
            big["M"] = max(big["M"], abs(o["M_relative"]))
            k["curve_seconds"] += o["curve_seconds"]
            if max(abs(o["Theta_relative"]), abs(o["M_relative"])) > AGREE_REL:
                why.append("the level's rotation or the predicted moment")
            here, there = "judged" in o and math.isfinite(o["judged"]), math.isfinite(o["judged_returned"])
            if here != there:                          # also a solve that converged on one machine only
                why.append("the judged value is finite on one side only")
            elif not here:
                k["pairs_infinite_on_both_sides"] += 1
            else:
                k["pairs_compared"] += 1
                d = abs(o["judged"] - o["judged_returned"])
                rel = max(abs(o["M_curve_relative"]), abs(o["ThetaD_curve_relative"]))
                big["M_curve"] = max(big["M_curve"], abs(o["M_curve_relative"]))
                big["ThetaD_curve"] = max(big["ThetaD_curve"], abs(o["ThetaD_curve_relative"]))
                k["largest_abs_difference_of_the_judged_value"] = max(k["largest_abs_difference_of_the_judged_value"], d)
                k["iterations_of_the_solve_differ_in"] += int(o["curve_iterations"][0] != o["curve_iterations"][1])
                if d > AGREE_ABS or rel > AGREE_REL:
                    why.append("the judged value or the reference solve at the end rotation")
            if "exact_returned" in o:
                here, there = math.isfinite(o["exact"]), math.isfinite(o["exact_returned"])
                if here != there:
                    why.append("the exact value is finite on one side only")
                elif here:
                    k["pairs_with_the_exact_value"] += 1
                    d = abs(o["exact"] - o["exact_returned"])
                    k["largest_abs_difference_of_the_exact_value"] = max(k["largest_abs_difference_of_the_exact_value"], d)
                    k["solves_of_the_search_differ_in"] += int(o["exact_solves"][0] != o["exact_solves"][1])
                    k["exact_seconds"] += o["exact_seconds"]
                    if d > AGREE_ABS:
                        why.append("the exact value")
            if why:
                k["pairs_that_disagree"].append({"member": x["member"], "level": o["lam"], "why": why})
    for k in by_key.values():
        k["members"] = sorted(k["members"])
        k["complete"] = k["members"] == pick["members"]
        k["curve_seconds"], k["exact_seconds"] = round(k["curve_seconds"], 1), round(k["exact_seconds"], 1)
    ok = bool(by_key) and all(k["complete"] and not k["pairs_that_disagree"] for k in by_key.values())
    out = {"what": "gate G-F2.1: the reference side of the judged value solved again for a part of the sample "
                   "(audit/f21_resolve.py)",
           "chosen": pick, "environment": rec["environment"], "data": {k: rec[k] for k in (
               "data_sha256", "data_sha256_of_the_returned_manifest", "workers", "seconds", "members")},
           "agreement_is_read_at": {"absolute, for the judged and the exact error": AGREE_ABS,
                                    "relative, for the predicted moment and the reference solve": AGREE_REL},
           "every_key_complete_and_every_pair_agrees": ok,
           "keys": {k: by_key[k] for k in sorted(by_key)}, "rows": {k: rows[k] for k in sorted(rows)}}
    _write(a.out, out)
    return {k: v for k, v in out.items() if k != "rows"}


def main(argv=None) -> None:
    _paths()
    for k in THREAD_VARIABLES:                 # one thread for linear algebra in each process, as the gate's commands
        os.environ.setdefault(k, "1")
    ap = argparse.ArgumentParser(prog="f21_resolve")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("members")
    p.add_argument("ret")
    p = sub.add_parser("data")
    p.add_argument("ret"); p.add_argument("work"); p.add_argument("--workers", type=int, default=1)
    p = sub.add_parser("pairs")
    p.add_argument("ret"); p.add_argument("work"); p.add_argument("--workers", type=int, default=1)
    p.add_argument("--keys", default=",".join(f"{s}|{READING}" for s in SEEDS))
    p = sub.add_parser("collect")
    p.add_argument("ret"); p.add_argument("work"); p.add_argument("out")
    a = ap.parse_args(argv)
    out = {"members": lambda b: chosen(b.ret), "data": data_cmd, "pairs": pairs_cmd, "collect": collect_cmd}[a.cmd](a)
    print(json.dumps(out if a.cmd != "data" else {k: v for k, v in out.items() if k != "members"}, indent=1))
    if a.cmd == "collect" and not out["every_key_complete_and_every_pair_agrees"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
