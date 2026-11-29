"""Independent re-solve of the reference side of chosen pairs of gate G-F2.1. Written by the auditor.

For each chosen member of the sample: the gate's sample configuration is built from the stamped code (setting the
stamped flag that only the gate's commands set, since the sample is spent), the member's parameters are drawn
with that configuration and compared with the returned manifest, the member is exported with its preload solve and
labelled at the seven levels with the stamped library functions (f2.data), and the files' SHA-256 and the labelled
readings are compared with the returned manifest, ledger and label summary.  Then, for each chosen pair, the
reference is solved under rotation control at the row's predicted end rotation (warm start: the auditor's own label
nearest in end rotation, as the evaluation does), the first-order value is recomputed with a monotone cubic through
the auditor's own labelled path, and for some pairs the exact value is found by the stamped secant search at the
row's predicted Theta_D.  Nothing of the author's audit scripts or probes is used.

Resumable: one JSON file a member (export and labels) and one a pair, in OUT; what exists is skipped.

Usage:  python3 -I -B resolve_pairs.py STAMP_EXPORT RETURN_FOLDER OUT PLAN_JSON
PLAN_JSON: {"gate_0042": [[seed, reading, level, exact_bool], ...], ...}, members in the order given.
Run with OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1.
"""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import time
from pathlib import Path


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(stamp, ret, out, plan_p):
    stamp, ret, out = Path(stamp), Path(ret), Path(out)
    sys.path[:0] = [str(stamp / "joint"), str(stamp / "src")]
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    import f21.config as fc
    from f2 import data as fd
    from f2.config import sha256 as cfg_hash
    from f2.instance import ExportedProblem

    out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(Path(plan_p).read_text())
    G = fc.config()
    fc._STAMP_VERIFIED = True                  # the sample is spent; this only lets the configuration be built
    cfg = fc.sample_config(G)
    fc._STAMP_VERIFIED = False
    man = json.loads((ret / "data_gate/manifest.json").read_text())
    led = {e["id"]: e for e in json.loads((ret / "data_gate/labels/ledger.json").read_text())}
    summ = json.loads((ret / "data_gate/labels/summary.json").read_text())
    ev = json.loads((ret / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    mrec = {r["id"]: r for r in man["instances"]}
    info = {"gate_config_sha256": cfg_hash(G), "sample_config_sha256": cfg_hash(cfg),
            "sample_data_sha256": fd.data_sha256(cfg), "manifest_config_sha256": man["config_sha256"],
            "evaluation_config_sha256": ev["config_sha256"]}
    drawn = {iid: q for iid, split, q in fd.members(cfg) if split == "eval"}
    (out / "config.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info), flush=True)
    ddir = out / "data"
    for sub in ("inst", "pre", "labels"):
        (ddir / sub).mkdir(parents=True, exist_ok=True)
    for iid, pairs in plan.items():
        mp = out / f"member_{iid}.json"
        q = drawn[iid]
        if not mp.exists():
            from dataclasses import asdict
            t0 = time.perf_counter()
            e = fd._export_one((cfg, str(ddir), iid, q, fd.data_sha256(cfg)))
            t1 = time.perf_counter()
            inst_sha, pre_sha = sha(ddir / "inst" / f"{iid}.npz"), sha(ddir / "pre" / f"{iid}.npz")
            ls = cfg["data"]["label_solver"]
            lrec = fd._label_one((str(ddir), iid, inst_sha, pre_sha, fd.levels(cfg, "eval"), ls["tol"], ls["max_it"]))
            t2 = time.perf_counter()
            lab = fd.load_label(ddir, iid)
            S = summ[iid]
            rel = {k: float(np.max(np.abs(np.asarray(lab[k]) / np.asarray(S[k]) - 1)))
                   for k in ("Theta", "theta", "M", "ThetaD", "Pi")}
            rec = {"id": iid, "params_equal_manifest": asdict(q) == mrec[iid]["params"],
                   "export_seconds": round(t1 - t0, 1), "label_seconds": round(t2 - t1, 1),
                   "inst_sha256_equal_host": inst_sha == mrec[iid]["sha256"],
                   "pre_sha256_equal_host": pre_sha == mrec[iid]["pre_sha256"],
                   "label_sha256_equal_host": lrec["label_sha256"] == led[iid]["label_sha256"],
                   "inst_sha256": inst_sha, "label_sha256": lrec["label_sha256"],
                   "preload_on_target": bool(e["preload"]["on_target"]), "converged": lrec["converged"],
                   "label_vs_summary_max_rel": rel,
                   "iterations_mine": lrec["iterations"], "iterations_host": led[iid]["iterations"]}
            mp.write_text(json.dumps(rec, indent=1))
            print(json.dumps(rec), flush=True)
        ex, _ = fd.load_export(ddir / "inst" / f"{iid}.npz")
        lab = fd.load_label(ddir, iid)
        x = np.concatenate([[0.0], np.asarray(lab["ThetaD"], float)])
        y = np.concatenate([[0.0], np.asarray(lab["M"], float)])
        slope = PchipInterpolator(x, y, extrapolate=True).derivative()
        P = ExportedProblem(ex)
        for seed, reading, l, exact in pairs:
            pp = out / f"pair_{iid}_{seed}_{reading}_{l}.json"
            if pp.exists():
                continue
            r = ev["rows"][f"{seed}|{reading}"]["members"][iid][l]
            th, TD, M = r["theta"], r["ThetaD"], r["M"]
            near = int(np.argmin(np.abs(np.asarray(lab["theta"]) - th)))
            for s_ in P.solids:                  # forget what earlier solves left in the problem
                s_.bub[:] = 0.0
                s_._trial = None
            P.prob.active = None
            P.prob_th.active = None
            t0 = time.perf_counter()
            c = P.solve_at_theta(th, z0=lab["z"][near], tol=1e-12, max_it=80)
            Ms = c["M"] + float(slope(c["ThetaD"])) * (TD - c["ThetaD"])
            e = M / Ms - 1
            res = {"member": iid, "seed": seed, "reading": reading, "level": l, "converged": bool(c["converged"]),
                   "M_curve_mine": float(c["M"]), "M_curve_row": r["M_curve"],
                   "ThetaD_curve_mine": float(c["ThetaD"]), "ThetaD_curve_row": r["ThetaD_curve"],
                   "curveD_err_mine": e, "curveD_err_row": r["curveD_err"],
                   "seconds_solve": round(time.perf_counter() - t0, 1)}
            if exact:
                for s_ in P.solids:
                    s_.bub[:] = 0.0
                    s_._trial = None
                P.prob.active = None
                P.prob_th.active = None
                t0 = time.perf_counter()
                rr = P.solve_at_ThetaD(TD, theta0=th * TD / c["ThetaD"], z0=c["z"], tol=1e-12, max_it=80)
                res.update(exact_found=bool(rr.get("found")), exact_solves=int(rr["solves"]),
                           curveD_exact_err_mine=(M / rr["M"] - 1) if rr.get("found") else None,
                           curveD_exact_err_row=r.get("curveD_exact_err"), curveD_exact_solves_row=r.get(
                               "curveD_exact_solves"), seconds_exact=round(time.perf_counter() - t0, 1))
            pp.write_text(json.dumps(res, indent=1))
            print(json.dumps(res), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
