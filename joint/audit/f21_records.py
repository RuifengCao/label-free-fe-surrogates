"""Gate G-F2.1, after the run: do the returned records hang together, and do they name the stamped code and
configuration? (Not under the stamp.)

Written on 28 November 2026, after the gate's run had ended and its verdict was known: nothing in it was fixed in
advance. No record dates the script: this is the author's statement.

    python -I audit/f21_records.py RECORDS OUT.json

RECORDS is records/G-F2.1 (with return/, return_files.sha256 and TASK.json); OUT.json is
records/G-F2.1/audit/records.json. The stamped list of the code and the pre-specification are read from docs/ beside
this folder. Standard library only; it imports nothing of the gate's code, reads no prediction and changes nothing
but OUT.json. Every check is printed with its outcome, and the exit code is 0 only if none failed.

What the checks are: that the kept copy is the records as received; that the queue ran the task file's steps to
their end; that the host found the code to be the stamped code and the configuration to be the stamped one; that
the verdict read the returned evaluations and these the returned manifests and ledgers; that the sample is the one
of the configured seed, drawn after the stamp's commit and before any training; that each seed's predictions come
from its two finished cycles; that every training had ended before the first prediction on the sample; and that
the sessions had the same library versions.

What they are not: a check of any number of the rows (audit/f21_resolve.py solves a part of them again) or of the
verdict's statistics (probes/f21_recompute/recompute.py).
"""
import datetime
import hashlib
import json
import pathlib
import re
import sys

SEEDS = (5, 6, 7)
FIRST, SECOND = "fam128_bending_e400", "fam128_bending_more_ux"
SAMPLE_SEED, MEMBERS, LEVELS = 20261125, 64, 7
STAMP_COMMIT_UTC = "2026-11-25 17:31:47"        # the committer date of the stamp's commit d2272fd, read from the repository
checks = []


def sha(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def canonical_sha(obj) -> str:
    """The hash that f2/config.py gives a configuration: of its JSON with sorted keys and no spaces."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def when(text: str) -> datetime.datetime:
    """A time of the records, all of them UTC: '2026-11-25 18:28:17', '2026-11-25T18:49:39+0000' or with '+00:00'."""
    t = text.strip().replace("T", " ")
    t = re.sub(r"(\+00:?00| UTC)$", "", t)
    return datetime.datetime.strptime(t, "%Y-%m-%d %H:%M:%S")


def check(name: str, ok, detail: str = "") -> None:
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("ok    " if ok else "FAILED") + "  " + name + (": " + detail if detail else ""))


def hash_list(path) -> dict:
    out = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"([0-9a-f]{64})\s+\*?(\S+)", line.strip())
        if m:
            out[m.group(2)] = m.group(1)
    return out


def main(argv) -> int:
    rec, out = pathlib.Path(argv[1]), argv[2]
    R = rec / "return"
    docs = pathlib.Path(__file__).resolve().parents[1] / "docs"
    v = load(R / "records" / "verdict.json")
    cfg = load(R / "records" / "config.json")
    status = load(R / "status.json")
    task = load(rec / "TASK.json")
    ev = load(R / "runs_gate" / "evaluation_seeds_5_6_7.json")
    dev = load(R / "runs" / SECOND / "evaluation_seeds_5_6_7.json")
    sample = load(R / "data_gate" / "sample.json")
    man = load(R / "data_gate" / "manifest.json")
    gate_sha = v.get("gate_config_sha256")

    # 1. the kept copy
    listed = hash_list(rec / "return_files.sha256")
    have = sorted(str(p.relative_to(R)).replace("\\", "/") for p in R.rglob("*") if p.is_file())
    differ = [f for f in have if listed.get(f) != sha(R / f)]
    check("kept copy: the files of return/ are those of return_files.sha256, each with its hash",
          have == sorted(listed) and not differ, f"{len(have)} files, {len(listed)} listed, {len(differ)} differing")

    # 2. the queue's record and the task file
    steps = status.get("steps", {})
    names = [s["name"] for s in task["steps"]]
    check("queue: outcome complete, no failed or blocked step, no error",
          status.get("outcome") == "complete" and not status.get("failed_steps") and not status.get("blocked_steps")
          and not status.get("error"),
          f"outcome {status.get('outcome')}, failed {status.get('failed_steps')}, error {status.get('error')}")
    # the last session's status writes "done" for its own steps and "done in an earlier session" for the others
    check("queue: the steps of its record are the task file's, in their order, and all are done",
          list(steps) == names and len(names) == 17 and all(str(s).startswith("done") for s in steps.values()),
          f"{len(steps)} steps; states {sorted(set(map(str, steps.values())))}")
    check("queue: the code archive of its record is the task file's",
          status.get("code_sha256") == task["code"]["sha256"], str(status.get("code_sha256")))
    hashes = [a[i + 1] for s in task["steps"] for a in [s["args"]] for i, x in enumerate(a) if x == "--config-sha"]
    chained = [m for s in task["steps"] for x in s["args"] for m in re.findall(r"--config-sha (\S+)", x)]
    check("task file: every command names the stamped configuration hash",
          len(hashes) + len(chained) >= 17 and set(hashes + chained) == {gate_sha},
          f"{len(hashes) + len(chained)} commands with the hash")
    wrong, started = [], 0
    for st in task["steps"]:
        want = re.escape(" ".join(st["args"])).replace(re.escape("{W}"), r"\d+").replace(re.escape("{H}"), r"[\d.]+")
        log = (R / "logs" / f"{st['name']}.log").read_text(encoding="utf-8")
        got = re.findall(r"^=== \S+ \S+ session \d+: (.*)$", log, flags=re.M)
        started += len(got)
        if not got or any(re.fullmatch(want, g) is None for g in got):
            wrong.append(st["name"])
    check("task file: every start of a step in the logs is the task file's command for that step",
          not wrong and started >= 17, f"{started} starts in the logs; steps that differ {wrong}")
    check("task file: the trainings one after another, every training before the first prediction on the sample",
          names.index("second_s7") < names.index("predict_s5") < names.index("evaluate_sample") < names.index("verdict")
          and [n for n in names if n.startswith(("first_", "second_"))]
          == ["first_s5", "second_s5", "first_s6", "second_s6", "first_s7", "second_s7"])
    sessions = [json.loads(line) for line in open(R / "sessions.jsonl", encoding="utf-8") if line.strip()]
    libs = {json.dumps({k: q.get(k) for k in ("python", "torch", "numpy", "scipy")}, sort_keys=True) for q in sessions}
    allowed = [g["match"] for g in task["gpu"]["allowed"]]
    check("sessions: four, with the same library versions, each on a GPU model that the task accepts",
          len(sessions) == 4 and len(libs) == 1 and all(any(a in q["gpu"] for a in allowed) for q in sessions),
          f"{len(sessions)} sessions; versions {sorted(libs)}; GPUs {[q['gpu'] for q in sessions]}")

    # 3. the stamped configuration and code
    text = (docs / "PRESPEC_G-F2.1.md").read_text(encoding="utf-8")
    check("configuration hash of the verdict is the one in the stamped pre-specification", gate_sha in text, gate_sha)
    check("the returned configuration file has that hash", canonical_sha(cfg) == gate_sha, canonical_sha(cfg))
    check("the sample's record names that configuration", sample.get("gate_config_sha256") == gate_sha)
    stamped = hash_list(docs / "G-F2.1_code.sha256")
    ran = v.get("code", {})
    check("code hashes recorded by the verdict step equal the stamped list",
          ran == stamped and len(stamped) == 48, f"{len(ran)} files in the verdict, {len(stamped)} in the stamped list")
    log = (R / "logs" / "check_stamp.log").read_text(encoding="utf-8")
    printed = dict(re.findall(r"^(\S+\.(?:py|csv)) ([0-9a-f]{64})$", log, flags=re.M))
    printed_libs = dict(re.findall(r"^library (\S+) (\S+)$", log, flags=re.M))
    check("first command on the host: stamped code yes, the stamped configuration hash, the 48 hashes of the list",
          "stamped code: yes" in log and f"config sha256 {gate_sha}" in log and printed == stamped,
          f"{len(printed)} hashes printed")
    check("first command on the host: PARDISO, and the library versions that the verdict step recorded",
          "linear solver: pardiso" in log and printed_libs == v.get("libraries"), json.dumps(printed_libs, sort_keys=True))
    pinned = dict(stamped, **cfg["repository_code"])      # the files of the repository's package are pinned in the configuration
    bad, recorded = [], 0
    for s in SEEDS:
        for preset in (FIRST, SECOND):
            h = load(R / "runs" / preset / f"label_free_s{s}" / "history.json")
            recorded += len(h["code"])
            bad += [f"{preset} s{s} {f}" for f, x in h["code"].items() if pinned.get(f) != x]
    check("code hashes recorded by each of the six training cycles equal the stamped list or the configuration's pins",
          not bad and recorded > 0, f"{recorded} hashes recorded, differing {bad}")

    # 4. what the verdict read
    check("verdict read this sample evaluation file (SHA-256)",
          v["sample"]["evaluation_sha256"] == sha(R / "runs_gate" / "evaluation_seeds_5_6_7.json"),
          v["sample"]["evaluation_sha256"])
    check("verdict read this development evaluation file (SHA-256)",
          v["development"]["evaluation_sha256"] == sha(R / "runs" / SECOND / "evaluation_seeds_5_6_7.json"),
          v["development"]["evaluation_sha256"])
    check("sample evaluation read this manifest and this ledger",
          ev["inputs"]["manifest_sha256"] == sha(R / "data_gate" / "manifest.json")
          and ev["inputs"]["ledger_sha256"] == sha(R / "data_gate" / "labels" / "ledger.json"),
          f"manifest {ev['inputs']['manifest_sha256'][:12]}, ledger {ev['inputs']['ledger_sha256'][:12]}")
    check("development evaluation read this manifest and this ledger",
          dev["inputs"]["manifest_sha256"] == sha(R / "data" / "manifest.json")
          and dev["inputs"]["ledger_sha256"] == sha(R / "data" / "labels" / "ledger.json"),
          f"manifest {dev['inputs']['manifest_sha256'][:12]}, ledger {dev['inputs']['ledger_sha256'][:12]}")
    check("verdict's record of the evaluations' inputs equals the evaluations' own",
          v["sample"]["inputs"] == ev["inputs"] and v["development"]["inputs"] == dev["inputs"])
    check("linear solver PARDISO in both evaluations, in the configuration and in every label of both ledgers",
          ev["inputs"]["linear_solver"] == "pardiso" and dev["inputs"]["linear_solver"] == "pardiso"
          and cfg["reference"]["linear_solver"] == "pardiso"
          and all(e["solver"] == "pardiso" for d in ("data", "data_gate") for e in load(R / d / "labels" / "ledger.json")))

    # 5. the sample
    check(f"sample: seed {SAMPLE_SEED}, {MEMBERS} members, drawn under this configuration",
          sample["seed"] == SAMPLE_SEED == cfg["sample"]["seed"] and sample["members"] == MEMBERS == man["n"]
          and sample["data_sha256"] == man["config_sha256"],
          f"seed {sample['seed']}, members {sample['members']}, written {sample.get('written')}")
    ids = [i["id"] for i in man["instances"]]
    led = {e["id"]: e for e in load(R / "data_gate" / "labels" / "ledger.json")}
    check("sample: every preload on target, every label converged at the seven levels",
          all(i["preload_ok"] for i in man["instances"]) and sorted(led) == sorted(ids)
          and all(len(e["levels"]) == LEVELS and all(e["converged"]) for e in led.values()))
    check("sample: the evaluation's members are the manifest's", sorted(ev["members"]) == sorted(ids),
          f"{len(ev['members'])} members")
    keys = [f"{s}|{r}" for s in SEEDS for r in ("raw", "condensed")]
    check("sample: seven levels a member, every row there, no member that the reference code could not take",
          all(len(ev["rows"][k]["members"].get(m, [])) == LEVELS for k in keys for m in ev["members"])
          and all(not ev["rows"][k]["errors"] for k in keys))
    notes = sum(1 for k in keys for m in ev["members"] for r in ev["rows"][k]["members"][m]
                if r.get("curve_note") or r.get("evaluate_failed"))
    check("sample: no row with a note of a failed solve or a failed evaluation, in either reading", notes == 0,
          f"{notes} rows with a note")

    # 6. the order in time
    stamp = when(STAMP_COMMIT_UTC)
    first_start, last_end, ended = [], [], True
    for s in SEEDS:
        for preset in (FIRST, SECOND):
            lines = (R / "runs" / preset / f"label_free_s{s}" / "attempts.log").read_text(encoding="utf-8").splitlines()
            lines = [x for x in lines if x.strip()]
            first_start.append(when(lines[0].split(" ", 1)[0]))
            last_end.append(when(lines[-1].split(" ", 1)[0]))
            ended = ended and lines[-1].endswith("ended: finished")
    drawn = when(sample["written"])
    check("order: the sample was drawn after the stamp's commit and before the first training started",
          stamp < drawn < min(first_start),
          f"commit {STAMP_COMMIT_UTC}, sample {drawn}, first training {min(first_start)}")
    session1 = when(sessions[0]["time_utc"])
    check("order: the first session started after the stamp's commit", stamp < session1, str(session1))
    pred_start = []
    for s in SEEDS:
        m = re.search(r"^=== (\S+ \S+) session", (R / "logs" / f"predict_s{s}.log").read_text(encoding="utf-8"), flags=re.M)
        pred_start.append(when(m.group(1)))
    check("order: every training had ended before the first prediction on the sample started",
          ended and max(last_end) < min(pred_start),
          f"last training ended {max(last_end)}, first prediction {min(pred_start)}")
    ev_start = when(re.search(r"^=== (\S+ \S+) session", (R / "logs" / "evaluate_sample.log").read_text(encoding="utf-8"),
                              flags=re.M).group(1))
    pred_written = [when(load(R / "runs_gate" / f"label_free_s{s}" / "history.json")["written"]) for s in SEEDS]
    check("order: the sample was evaluated once, after the last seed's predictions were written",
          max(pred_written) < ev_start
          and len(re.findall(r"^=== ", (R / "logs" / "evaluate_sample.log").read_text(encoding="utf-8"), flags=re.M)) == 1,
          f"predictions written {max(pred_written)}, evaluation started {ev_start}")

    # 7. the chain from the trainings to the predictions on the sample
    for s in SEEDS:
        h1 = load(R / "runs" / FIRST / f"label_free_s{s}" / "history.json")
        h2 = load(R / "runs" / SECOND / f"label_free_s{s}" / "history.json")
        hp = load(R / "runs_gate" / f"label_free_s{s}" / "history.json")
        t = hp["trained_in"]
        check(f"seed {s}: both cycles finished with this seed and the pinned configurations",
              h1["seed"] == s and h2["seed"] == s and h1["status"] == "finished" and h2["status"] == "finished"
              and h1["preset"] == FIRST and h2["preset"] == SECOND
              and h1["config_sha256"] == cfg["recipe"]["first"]["config_sha256"]
              and h2["config_sha256"] == cfg["recipe"]["second"]["config_sha256"]
              and len(h1["loss"]) == 400 and len(h2["loss"]) == 160,
              f"first {h1['steps']} steps, second {h2['steps']} steps")
        check(f"seed {s}: the second cycle started from the first cycle's final state",
              h2["init_from"]["sha256"] == t["first"]["state_sha256"] == t["second"]["init_from_sha256"]
              and h2["init_from"]["config_sha256"] == h1["config_sha256"], h2["init_from"]["sha256"][:16])
        check(f"seed {s}: the evaluation read the prediction files that the predictions' record names",
              ev["inputs"]["predictions"][str(s)] == hp["prediction_files"] and hp["status"] == "finished"
              and hp["seed"] == s and hp["data_sha256"] == man["config_sha256"])
        check(f"seed {s}: the returned condense.json is the one the predictions' record names",
              sha(R / "runs_gate" / f"label_free_s{s}" / "condense.json") == hp["prediction_files"]["condense.json"])
        check(f"seed {s}: the verdict's run record agrees with the returned histories",
              v["runs"][str(s)]["first"]["resumes"] == h1["resumes"]
              and v["runs"][str(s)]["second"]["resumes"] == h2["resumes"]
              and v["runs"][str(s)]["first"]["cap_events"] == len(h1["cap_events"])
              and v["runs"][str(s)]["second"]["cap_events"] == len(h2["cap_events"])
              and abs(v["runs"][str(s)]["first"]["training_seconds"] - sum(h1["epoch_seconds"])) < 0.5
              and abs(v["runs"][str(s)]["second"]["training_seconds"] - sum(h2["epoch_seconds"])) < 0.5,
              f"resumes {h1['resumes']} and {h2['resumes']}")
        check(f"seed {s}: every loss value finite",
              all(isinstance(x, float) and x == x and abs(x) != float("inf") for x in h1["loss"] + h2["loss"]))

    failed = [c for c in checks if not c["ok"]]
    print(f"\n{len(checks) - len(failed)} of {len(checks)} checks hold")
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="ascii", newline="\n") as fh:
        fh.write(json.dumps({"what": "gate G-F2.1: consistency of the returned records (audit/f21_records.py)",
                             "stamp_commit_utc": STAMP_COMMIT_UTC, "checks": checks, "failed": len(failed)}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
