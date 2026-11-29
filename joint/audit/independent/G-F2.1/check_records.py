"""Independent checks of the returned records of gate G-F2.1 against the stamp, the pre-specification and the runbook.
Written by the auditor; it uses none of the author's audit scripts or probes.  The stamped library is imported only
to build the gate's configuration and to draw the sample again (f21.config, f2.data.members, f2.config.canonical).

What it checks:
  - the kept copy: SHA-256 of every received file against the operator's list and the repository's list, the
    repository's copy byte for byte, the task file;
  - the stamp: the 48 files of docs/G-F2.1_code.sha256 against the stamped tree, against what write-config printed
    on the host (logs/check_stamp.log), against verdict.json "code" and against each training record's "code";
    the gate's configuration hash computed here, and the hash of the returned records/config.json;
  - the sample: drawn again with the stamped code; parameters against the returned manifest, the draw's hash
    against sample.json; the time sample.json was written against the stamp's commit time given as an argument
    and against the first training's start;
  - the trainings: configuration hashes and seeds of the six cycles, epochs and steps, the state hash chain into
    the predictions and the evaluation and the verdict, sums and medians of the epochs' seconds, mean loss of the
    last ten epochs, cap actions, resumes, peak memory, the GPU of each epoch range;
  - the order: every training ended before the first prediction; the sample evaluated once; the sessions'
    library versions and GPUs.

Usage: python3 -I -B check_records.py STAMP_EXPORT PROPOSED_EXPORT RECEIVED_FOLDER STAMP_COMMIT_TIME_UTC OUT_JSON
       (STAMP_COMMIT_TIME_UTC as 2026-11-25T17:31:47; it is not in the exports and is taken on trust)
"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import re
import statistics
from pathlib import Path


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canon_sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def t(s):
    s = s.replace("+00:00", "").replace("+0000", "").replace(" UTC", "").replace(" ", "T")
    return dt.datetime.fromisoformat(s)


def main(stamp, prop, recv, commit_time, out):
    stamp, prop, recv = Path(stamp), Path(prop), Path(recv)
    R = recv / "return"
    K = prop / "joint/records/G-F2.1"
    res, bad = {}, []

    def check(name, ok, detail=None):
        res[name] = {"ok": bool(ok), **({"detail": detail} if detail is not None else {})}
        if not ok:
            bad.append(name)

    # the kept copy
    files = sorted(p.relative_to(R).as_posix() for p in R.rglob("*") if p.is_file())
    op = dict(reversed(l.split(None, 1)) for l in (recv / "SHA256SUMS_as_received.txt").read_text().splitlines() if l.strip())
    op = {k.strip().lstrip("*").removeprefix("./").removeprefix("return/"): v for k, v in op.items()}
    repo = dict(reversed(l.split(None, 1)) for l in (K / "return_files.sha256").read_text().splitlines() if l.strip())
    repo = {k.strip().lstrip("*").removeprefix("./").removeprefix("return/"): v for k, v in repo.items()}
    mine = {f: sha(R / f) for f in files}
    check("received_files_80", len(files) == 80, len(files))
    check("received_vs_operator_list", mine == op, sorted(set(mine.items()) ^ set(op.items()))[:6])
    check("received_vs_repository_list", mine == repo, sorted(set(mine.items()) ^ set(repo.items()))[:6])
    kept = sorted(p.relative_to(K / "return").as_posix() for p in (K / "return").rglob("*") if p.is_file())
    check("kept_copy_same_names", kept == files, sorted(set(kept) ^ set(files)))
    check("kept_copy_byte_for_byte", all((K / "return" / f).read_bytes() == (R / f).read_bytes() for f in files))
    check("task_file_byte_for_byte", (K / "TASK.json").read_bytes() == (recv / "TASK.json").read_bytes(),
          sha(recv / "TASK.json"))
    crlf = [f for f in files if b"\r\n" in (R / f).read_bytes()]
    res["received_files_with_crlf"] = crlf

    # the stamp
    lst = {}
    for l in (stamp / "joint/docs/G-F2.1_code.sha256").read_text().splitlines():
        h, f = l.split(None, 1)
        lst[f.strip()] = h
    check("stamp_list_48", len(lst) == 48, len(lst))
    check("stamp_files_match_list", all(sha(stamp / "joint" / f) == h for f, h in lst.items()))
    check("proposed_stamped_files_unchanged", all(sha(prop / "joint" / f) == h for f, h in lst.items()))
    log = (R / "logs/check_stamp.log").read_text()
    printed = dict((m.group(1), m.group(2)) for m in re.finditer(r"^(\S+) ([0-9a-f]{64})$", log, re.M))
    check("host_printed_48_stamped_hashes", printed == lst, sorted(set(printed.items()) ^ set(lst.items()))[:4])
    check("host_printed_stamped_code_yes", "stamped code: yes" in log and "linear solver: pardiso" in log)
    vj = json.loads((R / "records/verdict.json").read_text())
    check("verdict_code_equals_stamp", vj["code"] == lst,
          sorted(set(vj["code"].items()) ^ set(lst.items()))[:4])
    sys.path[:0] = [str(stamp / "joint"), str(stamp / "src")]
    import f21.config as fc
    from f2 import data as fd
    G = fc.config()
    res["gate_config_sha256_here"] = canon_sha(G)
    check("gate_config_hash", canon_sha(G) == "c600a0b2406a5990c67c7893884ac1d985d11439f9285c7a8dde1aa6328f6848")
    cj = json.loads((R / "records/config.json").read_text())
    check("returned_config_json_hash", canon_sha(cj) == canon_sha(G), canon_sha(cj))
    m = re.search(r"config sha256 ([0-9a-f]{64})", log)
    check("host_printed_config_hash", m and m.group(1) == canon_sha(G))

    # the sample
    fc._STAMP_VERIFIED = True                 # the sample is spent; only to build the configuration and draw again
    cfg = fc.sample_config(G)
    fc._STAMP_VERIFIED = False
    from dataclasses import asdict
    drawn = [[iid, asdict(q)] for iid, split, q in fd.members(cfg) if split == "eval"]
    man = json.loads((R / "data_gate/manifest.json").read_text())
    sj = json.loads((R / "data_gate/sample.json").read_text())
    mp = {r["id"]: r["params"] for r in man["instances"]}
    check("redraw_64", len(drawn) == 64)
    check("redraw_params_equal_manifest_exactly", all(mp[i] == p for i, p in drawn) and len(mp) == 64)
    check("redraw_hash_equals_sample_json", canon_sha({"members": drawn}) == sj["draw_sha256"])
    check("sample_json_seed_and_config", sj["seed"] == 20261125 and sj["gate_config_sha256"] == canon_sha(G)
          and sj["data_sha256"] == fd.data_sha256(cfg) == man["config_sha256"])
    tps = sorted(p["tp"] for _, p in drawn)
    res["sample_tp_range"] = [tps[0], tps[-1]]
    res["sample_thin_count"] = sum(1 for x in tps if x <= 12.5)
    res["sample_nodes_range"] = [min(r["nodes"] for r in man["instances"]), max(r["nodes"] for r in man["instances"])]
    written = t(sj["written"])
    commit = t(commit_time)
    res["sample_minutes_after_commit"] = (written - commit).total_seconds() / 60

    # the trainings
    runs = {}
    for s in (5, 6, 7):
        for cyc, pre, pin in (("first", "fam128_bending_e400", "de8f4d173097aec0aec9bffac24efadabb75229acdf9c9f40055845dc4ca6a07"),
                              ("second", "fam128_bending_more_ux", "be9a2235e691cb724e7a83b6a9292e057dfba4d4e1cbf04e2e86e5713459d951")):
            d = R / "runs" / pre / f"label_free_s{s}"
            h = json.loads((d / "history.json").read_text())
            att = [l.split(" ", 1) for l in (d / "attempts.log").read_text().splitlines() if l.strip()]
            es = h["epoch_seconds"]
            v = vj["runs"][str(s)][cyc]
            rec = {"config_ok": h["config_sha256"] == pin == v["config_sha256"], "seed_ok": h["seed"] == s,
                   "epochs": len(h["loss"]), "epochs_cfg": h["epochs"], "steps": h["steps"],
                   "total_steps": h["total_steps"], "status": h["status"],
                   "code_subset_of_stamp": all({**lst, **G["repository_code"]}.get(f) == x for f, x in h["code"].items()), "code_files": len(h["code"]),
                   "sum_epoch_seconds": sum(es), "verdict_training_seconds": v["training_seconds"],
                   "median_epoch_seconds_from_2": statistics.median(es[1:]),
                   "mean_loss_last_10": statistics.fmean(h["loss"][-10:]),
                   "cap_events": len(h["cap_events"]), "bursts": len(h["bursts"]), "resumes": h["resumes"],
                   "peak_GiB": h["peak_memory_GiB"], "gpu": h["gpu"], "start": att[0][0], "end": att[-1][0],
                   "attempts": [a[1] for a in att], "data_sha_ok": h["data_sha256"] == G["recipe"]["data_sha256"]}
            if h["resumes"]:
                r0 = h["resumes"][0]
                rec["median_before_resume_from_2"] = statistics.median(es[1:r0])
                rec["first_after_resume"] = es[r0]
                rec["median_after_that"] = statistics.median(es[r0 + 1:])
            if cyc == "second":
                rec["extra_ok"] = h["extra_data_sha256"] == G["recipe"]["second"]["extra_data_sha256"]
                rec["init_from"] = h["init_from"]["sha256"]
            runs[f"{s}_{cyc}"] = rec
            if not (rec["config_ok"] and rec["seed_ok"] and rec["epochs"] == rec["epochs_cfg"] and rec["status"] == "finished"
                    and rec["steps"] == rec["total_steps"] and rec["code_subset_of_stamp"] and rec["data_sha_ok"]
                    and abs(rec["sum_epoch_seconds"] - rec["verdict_training_seconds"]) < 0.05):
                bad.append(f"run {s} {cyc}")
        g = json.loads((R / f"runs_gate/label_free_s{s}/history.json").read_text())
        ti = g["trained_in"]
        chain = (ti["second"]["init_from_sha256"] == ti["first"]["state_sha256"] == runs[f"{s}_second"]["init_from"]
                 and ti == vj["runs"][str(s)]["sample"]["trained_in"]
                 and g["prediction_files"] == vj["runs"][str(s)]["sample"]["prediction_files"]
                 == json.loads((R / "runs_gate/evaluation_seeds_5_6_7.json").read_text())["inputs"]["predictions"][str(s)]
                 and g["prediction_files"]["condense.json"] == sha(R / f"runs_gate/label_free_s{s}/condense.json")
                 and ti["second"]["step"] == 25600 and ti["first"]["steps"] == 51200 and g["seed"] == s)
        check(f"chain_seed_{s}", chain)
        runs[f"{s}_predict"] = {"written": g["written"], "gpu": g["gpu"], "seconds": g["predict_seconds"]}
    res["runs"] = runs
    ends = max(t(r["end"]) for k, r in runs.items() if k.endswith(("first", "second")))
    starts = min(t(r["start"]) for k, r in runs.items() if k.endswith(("first", "second")))
    heads = {}
    for f in sorted((R / "logs").glob("*.log")):
        heads[f.stem] = re.findall(r"^=== (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) session (\d+): (.*)$", f.read_text(), re.M)
    first_pred = min(t(h[0][0]) for k, h in heads.items() if k.startswith("predict"))
    check("sample_before_first_training", written < starts, [str(written), str(starts)])
    check("all_trainings_before_first_prediction", ends < first_pred, [str(ends), str(first_pred)])
    check("sample_evaluated_once", len(heads["evaluate_sample"]) == 1)
    res["starts_of_steps"] = sum(len(h) for h in heads.values())
    res["log_heads"] = {k: [list(x[:2]) for x in h] for k, h in heads.items()}
    ev = json.loads((R / "runs_gate/evaluation_seeds_5_6_7.json").read_text())
    check("evaluation_inputs", ev["inputs"]["manifest_sha256"] == sha(R / "data_gate/manifest.json")
          and ev["inputs"]["ledger_sha256"] == sha(R / "data_gate/labels/ledger.json")
          and ev["inputs"]["linear_solver"] == "pardiso"
          and vj["sample"]["evaluation_sha256"] == sha(R / "runs_gate/evaluation_seeds_5_6_7.json"))
    evd = json.loads((R / "runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json").read_text())
    check("development_evaluation_inputs",
          evd["inputs"]["manifest_sha256"] == sha(R / "data/manifest.json")
          and evd["inputs"]["ledger_sha256"] == sha(R / "data/labels/ledger.json")
          and vj["development"]["evaluation_sha256"] == sha(R / "runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json")
          and vj["development"]["inputs"] == evd["inputs"])
    # the sessions
    ses = [json.loads(l) for l in (R / "sessions.jsonl").read_text().splitlines() if l.strip()]
    keys = ("python", "torch", "numpy", "scipy")
    check("sessions_same_versions", all(all(x[k] == ses[0][k] for k in keys) for x in ses))
    res["sessions"] = [{k: x.get(k) for k in ("time_utc", "gpu", "processors", "python", "torch", "numpy", "scipy")}
                       for x in ses]
    res["session_keys"] = sorted(set().union(*[set(x) for x in ses]))
    res["failed"] = bad
    Path(out).write_text(json.dumps(res, indent=1, default=str))
    print("failed checks:", bad)
    for k, v in res.items():
        if isinstance(v, dict) and "ok" in v:
            print(k, v["ok"], v.get("detail", "") if not v["ok"] else "")


if __name__ == "__main__":
    main(*sys.argv[1:6])
