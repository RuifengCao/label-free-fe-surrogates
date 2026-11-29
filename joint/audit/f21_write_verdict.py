"""The part "Numbers" of the G-F2.1 verdict document, from the returned records (after the run; not under the stamp).

    python -I audit/f21_write_verdict.py RECORDS OUT.md
    python -I audit/f21_write_verdict.py RECORDS --into docs/G-F2.1_verdict.md
    python -I audit/f21_write_verdict.py RECORDS --check docs/G-F2.1_verdict.md

RECORDS is records/G-F2.1, with return/ (the records as returned), TASK.json and audit/ (written by
audit/f21_records.py, audit/f21_redraw_sample.py, audit/f21_readings.py, audit/f21_resolve.py and the two probes
probes/f21_recompute/recompute.py and probes/f21_first_order/first_order.py). --into replaces everything from the
line "## Numbers" to the end of the document; --check ends with the exit code 1 if that part of the document is not
what this script writes.

Standard library only; nothing of the gate's code is imported. The script formats the numbers of the returned
records and of the author's checks. Beyond what the stamped verdict command wrote, it computes from the returned
files only:
  - medians, 90th percentiles and largest values of the row quantities by seed, reading, level and group of
    members, with linear interpolation between the order statistics (numpy's default, the rule of f21/gate.py);
    where verdict.json holds the same statistic, the two are compared and the script stops if they differ by more
    than 1e-12 in relative terms;
  - each member's largest error and the level at which it occurs;
  - sums, medians and means of the epochs' seconds and losses from the runs' records, and the times of the steps
    from the queue's logs and marks and from the runs' own logs of starts and stops.
"""
import datetime
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEEDS = (5, 6, 7)
FIRST, SECOND = "fam128_bending_e400", "fam128_bending_more_ux"
CYCLES = (("first", FIRST), ("second", SECOND))
LEVELS = (0.0625, 0.125, 0.25, 0.375, 0.5, 0.75, 1.0)
JUDGED, EXACT, SIGNED = "abs_curveD_err", "curveD_exact_err", "curveD_err"
OTHER = (("abs_curve_err", "distance from the reference curve at the predicted end rotation"),
         ("abs_M_err", "moment at the same device rotation"),
         ("ThetaD_err", "rotation of the measuring ring at the same device rotation"),
         ("gap", "energy gap"))
PARAMS = (("tp", "Plate thickness, mm", 2), ("e1", "Edge distance 1, mm", 1), ("e2", "Edge distance 2, mm", 1),
          ("fy", "Yield stress, MPa", 1), ("Np", "Preload, kN", 1))
TOL = 1e-12


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def quantile(values, q: float) -> float:
    s = sorted(float(x) for x in values)
    h = (len(s) - 1) * q
    lo = int(math.floor(h))
    hi = min(lo + 1, len(s) - 1)
    t = h - lo
    if (math.isinf(s[lo]) and 1.0 - t > 0) or (math.isinf(s[hi]) and t > 0):
        return math.inf
    return s[lo] + t * (s[hi] - s[lo]) if t > 0 else s[lo]


def stats(values) -> dict:
    x = [abs(float(a)) if (a is not None and not (isinstance(a, float) and math.isnan(a))) else math.inf for a in values]
    return {"median": quantile(x, 0.5), "p90": quantile(x, 0.9), "max": max(x), "n": len(x),
            "not_finite": sum(1 for a in x if not math.isfinite(a))}


def same(here: dict, there: dict, what: str) -> None:
    """Stop if a statistic computed here is not the verdict file's."""
    for k in ("median", "p90", "max"):
        a, b = here[k], there[k]
        if not (a == b or abs(a - b) <= TOL * max(1.0, abs(b))):
            raise SystemExit(f"{what}: {k} is {a!r} here and {b!r} in the verdict file")
    for k in ("n", "not_finite"):
        if k in there and here[k] != there[k]:
            raise SystemExit(f"{what}: {k} is {here[k]} here and {there[k]} in the verdict file")


def pct(x, d: int = 3) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return "infinite" if math.isinf(x) else f"{100 * x:.{d}f}%"


def three(s: dict, d: int = 3) -> str:
    return f"{pct(s['median'], d)}, {pct(s['p90'], d)}, {pct(s['max'], 2)}"


def sci(x) -> str:
    return "0" if x == 0 else f"{x:.1e}"


def when(text: str) -> datetime.datetime:
    t = re.sub(r"(\+00:?00| UTC)$", "", text.strip().replace("T", " "))
    return datetime.datetime.strptime(t, "%Y-%m-%d %H:%M:%S")


def day(t: datetime.datetime) -> str:
    return f"{t.day} Nov {t:%H:%M:%S}"


def hours(seconds: float) -> str:
    return f"{seconds / 3600:.2f}"


def values(ev: dict, key: str, quantity: str, members=None, level=None) -> list:
    rows = ev["rows"][key]["members"]
    out = []
    for m in ev["members"]:
        if members is not None and m not in members:
            continue
        for l, r in enumerate(rows[m]):
            if level is None or l == level:
                out.append(r.get(quantity))
    return out


class Doc:
    def __init__(self):
        self.lines = []

    def __call__(self, text: str = "") -> None:
        self.lines.append(text)

    def table(self, head, rows) -> None:
        self("| " + " | ".join(head) + " |")
        self("|" + "---|" * len(head))
        for r in rows:
            self("| " + " | ".join(str(c) for c in r) + " |")
        self()


def numbers(rec: pathlib.Path) -> str:
    R, A = rec / "return", rec / "audit"
    v = load(R / "records" / "verdict.json")
    cfg = load(R / "records" / "config.json")
    ev = load(R / "runs_gate" / "evaluation_seeds_5_6_7.json")
    dev = load(R / "runs" / SECOND / "evaluation_seeds_5_6_7.json")
    man = load(R / "data_gate" / "manifest.json")
    status = load(R / "status.json")
    task = load(rec / "TASK.json")
    sessions = [json.loads(x) for x in (R / "sessions.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    params = {i["id"]: i["params"] for i in man["instances"]}
    ids = list(ev["members"])
    band = cfg["reported"]["thin_band"]
    thin = [m for m in ids if params[m][band["parameter"]] <= band["at_most"]]
    lines = cfg["judged"]["lines"]
    D = Doc()

    D("## Numbers")
    D()
    D("Generated by `audit/f21_write_verdict.py` from `records/G-F2.1/return/`, `records/G-F2.1/TASK.json` and "
      "`records/G-F2.1/audit/`. The error of a pair (member, level) is $\\lvert M/M^*(\\Theta_D) - 1\\rvert$, to "
      "first order in $\\Theta_D$ as the pre-specification defines it: the judged error. A signed error is "
      "$M/M^*(\\Theta_D) - 1$. The exact value takes $M^*$ from a solve at the predicted $\\Theta_D$ itself. A run "
      f"is a seed. The sample has {len(ids)} members at {len(LEVELS)} levels, {len(ids) * len(LEVELS)} pairs a run. "
      "Medians and 90th percentiles are taken over absolute values, with linear interpolation between the order "
      "statistics. Times are GMT. Where the verdict file of the host holds a statistic of a table, the value "
      "printed here was computed again from the rows and agrees with it to within 1e-12 in relative terms.")
    D()

    # ------------------------------------------------------------------ the criteria
    D(f"### The criteria (condensed reading, {len(ids) * len(LEVELS)} pairs a seed)")
    D()
    per, rows = {}, []
    for s in SEEDS:
        per[s] = stats(values(ev, f"{s}|condensed", JUDGED))
        same(per[s], v["per_seed"][str(s)], f"seed {s}, judged")
        same(per[s], v["reported"][str(s)]["condensed"][JUDGED], f"seed {s}, judged (reported block)")
        rows.append([s, pct(per[s]["median"]), pct(per[s]["p90"]), pct(per[s]["max"], 2), per[s]["not_finite"]])
    across = {k: quantile([per[s][k] for s in SEEDS], 0.5) for k in ("median", "p90")}
    for k in across:
        if across[k] != v["across_seeds"][k]:
            raise SystemExit(f"across seeds, {k}: {across[k]!r} here and {v['across_seeds'][k]!r} in the verdict file")
    rows.append(["Median over the seeds", pct(across["median"]), pct(across["p90"]), "", ""])
    rows.append(["Line", pct(lines["median"], 0), pct(lines["p90"], 0), "", ""])
    D.table(["Seed", "Median", "90th percentile", "Largest", "Pairs with an infinite error"], rows)
    c1, c2 = across["median"] <= lines["median"], across["p90"] <= lines["p90"]
    finished = all(v["runs"][str(s)][c]["status"] == "finished" for s in SEEDS for c in ("first", "second", "sample"))
    word = "PASS" if (c1 and c2 and finished and not v["failed_seeds"]) else "not PASS"
    if word != v["verdict"]:
        raise SystemExit(f"the verdict here is {word}, in the verdict file {v['verdict']}")
    D(f"C1 {'holds' if c1 else 'does not hold'}: {pct(across['median'])} against {pct(lines['median'], 0)}. "
      f"C2 {'holds' if c2 else 'does not hold'}: {pct(across['p90'])} against {pct(lines['p90'], 0)}. "
      f"Each seed finished both cycles and its predictions on the sample: {'yes' if finished else 'no'}. "
      f"The verdict file of the host: {v['verdict']}, complete: {str(v['complete']).lower()}, failed seeds: "
      f"{len(v['failed_seeds'])}, waiting seeds: {len(v['waiting_seeds'])}.")
    D()

    # ------------------------------------------------------------------ the exact value
    D("### The exact value (condensed reading; reported, not judged)")
    D()
    rows, ex = [], {}
    for s in SEEDS:
        ex[s] = stats(values(ev, f"{s}|condensed", EXACT))
        same(ex[s], v["exact"]["per_seed"][str(s)], f"seed {s}, exact")
        a, b = values(ev, f"{s}|condensed", SIGNED), values(ev, f"{s}|condensed", EXACT)
        d = [abs(x - y) for x, y in zip(a, b) if math.isfinite(x) and math.isfinite(y)]
        there = v["reported"][str(s)]["first_order_minus_exact"]
        here = {"median": quantile(d, 0.5), "p90": quantile(d, 0.9), "max": max(d)}
        same(here, there, f"seed {s}, judged minus exact")
        if len(d) != there["pairs"]:
            raise SystemExit(f"seed {s}: {len(d)} pairs with both values here, {there['pairs']} in the verdict file")
        rows.append([s, pct(ex[s]["median"]), pct(ex[s]["p90"]), pct(ex[s]["max"], 2), ex[s]["not_finite"],
                     f"{100 * here['median']:.3f}", f"{100 * here['p90']:.3f}", f"{100 * here['max']:.3f}", len(d)])
    exa = {k: quantile([ex[s][k] for s in SEEDS], 0.5) for k in ("median", "p90")}
    rows.append(["Median over the seeds", pct(exa["median"]), pct(exa["p90"]), "", "", "", "", "", ""])
    D.table(["Seed", "Median", "90th percentile", "Largest", "Pairs with an infinite error",
             "Judged minus exact, median", "90th percentile", "Largest", "Pairs with both values"], rows)
    side = {k: (exa[k] <= lines[k]) == (across[k] <= lines[k]) for k in ("median", "p90")}
    if side != v["exact"]["same_side_of_each_line"]:
        raise SystemExit("the side of the exact value against the lines differs from the verdict file")
    D("The three columns of differences are the absolute difference between the signed judged error and the signed "
      "exact error of a pair, in percentage points. The exact value lies on the same side of each line as the "
      f"judged value: median {'yes' if side['median'] else 'no'}, 90th percentile {'yes' if side['p90'] else 'no'}.")
    D()

    # ------------------------------------------------------------------ the raw reading
    D("### The raw reading (reported, not judged)")
    D()
    rows, raw = [], {}
    for s in SEEDS:
        raw[s] = stats(values(ev, f"{s}|raw", JUDGED))
        same(raw[s], v["reported"][str(s)]["raw"][JUDGED], f"seed {s}, raw")
        rows.append([s, pct(raw[s]["median"]), pct(raw[s]["p90"]), pct(raw[s]["max"], 2), raw[s]["n"], raw[s]["not_finite"]])
    rows.append(["Median over the seeds", pct(quantile([raw[s]["median"] for s in SEEDS], 0.5)),
                 pct(quantile([raw[s]["p90"] for s in SEEDS], 0.5)), "", "", ""])
    D.table(["Seed", "Median", "90th percentile", "Largest", "Pairs", "Pairs with an infinite error"], rows)

    # ------------------------------------------------------------------ thin plates
    D(f"### Members with a plate of at most {band['at_most']} mm (condensed reading; reported)")
    D()
    D(f"{len(thin)} of the {len(ids)} members, with their plate thickness in mm: "
      + ", ".join(f"`{m}` {params[m]['tp']:.2f}" for m in sorted(thin, key=lambda m: params[m]["tp"])) + ".")
    D()
    rows = []
    for s in SEEDS:
        t = stats(values(ev, f"{s}|condensed", JUDGED, members=set(thin)))
        same(t, v["reported"][str(s)]["thin_band"], f"seed {s}, thin band")
        o = stats(values(ev, f"{s}|condensed", JUDGED, members=set(ids) - set(thin)))
        rows.append([s, t["n"], three(t), o["n"], three(o)])
    D.table(["Seed", "Pairs, thin plates", "Median, 90th percentile, largest", "Pairs, the other members",
             "Median, 90th percentile, largest"], rows)

    # ------------------------------------------------------------------ by level
    D(f"### By level (condensed reading, {len(ids)} members a level; reported)")
    D()
    D("The level is the fraction of the member's device range. Each cell: median, 90th percentile, largest.")
    D()
    rows = []
    for l, lam in enumerate(LEVELS):
        cells = []
        for s in SEEDS:
            st = stats(values(ev, f"{s}|condensed", JUDGED, level=l))
            same(st, v["reported"][str(s)]["by_level"][l], f"seed {s}, level {lam}")
            cells.append(f"{pct(st['median'], 2)}, {pct(st['p90'], 2)}, {pct(st['max'], 2)}")
        rows.append([f"{lam:g}"] + cells)
    D.table(["Level"] + [f"Seed {s}" for s in SEEDS], rows)

    # ------------------------------------------------------------------ the five worst members
    D("### The five members with the largest error, for each seed (condensed reading; reported)")
    D()
    rows = []
    for s in SEEDS:
        worst = {}
        for m in ids:
            x = [abs(a) for a in values(ev, f"{s}|condensed", JUDGED, members={m})]
            worst[m] = (max(x), LEVELS[x.index(max(x))])
        top = sorted(ids, key=lambda m: -worst[m][0])[:5]
        there = v["reported"][str(s)]["worst_members"]
        if [m for m, _ in there] != top or any(abs(worst[m][0] - e) > TOL for m, e in there):
            raise SystemExit(f"seed {s}: the five worst members here differ from the verdict file's")
        for m in top:
            rows.append([s, f"`{m}`", pct(worst[m][0], 2), f"{worst[m][1]:g}"]
                        + [f"{params[m][k]:.{d}f}" for k, _, d in PARAMS])
    D.table(["Seed", "Member", "Largest error", "At level"] + [h for _, h, _ in PARAMS], rows)

    # ------------------------------------------------------------------ the other reported quantities
    D("### The other reported quantities (both readings; reported)")
    D()
    D("Each over absolute values and over the 448 pairs of a seed; a cell gives median, 90th percentile and largest. "
      "The energy gap is the field's energy above the reference solution's, relative to it.")
    D()
    rows = []
    for q, name in OTHER:
        for rd in ("condensed", "raw"):
            cells = []
            for s in SEEDS:
                st = stats(values(ev, f"{s}|{rd}", q))
                same(st, v["reported"][str(s)][rd][q], f"seed {s}, {rd}, {q}")
                cells.append(f"{pct(st['median'], 3)}, {pct(st['p90'], 3)}, {pct(st['max'], 2)}")
            rows.append([name, rd] + cells)
    D.table(["Quantity", "Reading"] + [f"Seed {s}" for s in SEEDS], rows)
    nf = sum(stats(values(ev, f"{s}|{rd}", q))["not_finite"] for s in SEEDS for rd in ("condensed", "raw")
             for q in (JUDGED,) + tuple(k for k, _ in OTHER))
    D(f"Values that are not finite among these quantities and the judged one, in both readings and all seeds: {nf}.")
    D()

    # ------------------------------------------------------------------ the development's members
    D(f"### The {len(dev['members'])} members of the development (reported; watched while the recipe was chosen)")
    D()
    rows = []
    for s in SEEDS:
        cells = []
        for rd in ("condensed", "raw"):
            st = stats(values(dev, f"{s}|{rd}", JUDGED))
            same(st, v["development_members"][str(s)][rd], f"seed {s}, development, {rd}")
            w = {m: max(abs(a) for a in values(dev, f"{s}|{rd}", JUDGED, members={m})) for m in dev["members"]}
            top = max(w, key=w.get)
            cells += [st["n"], three(st), f"`{top}`"]
        rows.append([s] + cells)
    D.table(["Seed", "Pairs, condensed", "Median, 90th percentile, largest", "Member of the largest", "Pairs, raw",
             "Median, 90th percentile, largest", "Member of the largest"], rows)

    # ------------------------------------------------------------------ the runs
    D("### The training runs (reported)")
    D()
    rows, events, split = [], [], []
    for s in SEEDS:
        for cyc, preset in CYCLES:
            folder = R / "runs" / preset / f"label_free_s{s}"
            h = load(folder / "history.json")
            att = [x for x in (folder / "attempts.log").read_text(encoding="utf-8").splitlines() if x.strip()]
            sec, loss = h["epoch_seconds"], h["loss"]
            rv = v["runs"][str(s)][cyc]
            if abs(sum(sec) - rv["training_seconds"]) > 0.5 or len(h["cap_events"]) != rv["cap_events"] \
                    or h["resumes"] != rv["resumes"] or abs(h["peak_memory_GiB"] - rv["peak_memory_GiB"]) > 1e-9:
                raise SystemExit(f"seed {s}, {cyc} cycle: the run's record differs from the verdict file's")
            rows.append([s, cyc, len(loss), h["steps"], hours(sum(sec)), f"{quantile(sec, 0.5):.1f}",
                         f"{sum(loss[-10:]) / 10:.4f}", len(h["cap_events"]), len(h["bursts"]),
                         ", ".join(str(r) for r in h["resumes"]) or "none", f"{h['peak_memory_GiB']:.2f}",
                         h["gpu"].replace("NVIDIA ", ""), day(when(att[0].split(" ", 1)[0])),
                         day(when(att[-1].split(" ", 1)[0]))])
            for x in att:
                t, what = x.split(" ", 1)
                events.append((when(t), f"seed {s}, {cyc} cycle: {what}"))
            for r in h["resumes"]:
                split.append([s, cyc, r, f"{quantile(sec[1:r], 0.5):.1f}", f"{sec[r]:.1f}",
                              f"{quantile(sec[r + 1:], 0.5):.1f}"])
    D.table(["Seed", "Cycle", "Epochs", "Steps", "Hours of training", "Median seconds an epoch",
             "Mean loss of the last ten epochs", "Steps on which the cap acted", "Bursts", "Resumed after epoch",
             "Peak memory, GiB", "GPU in the run's record", "First start", "End"], rows)
    D("The hours of training are the sum of the epochs' seconds. The resumes are those of the run's own record. The "
      "GPU in a run's record is the one on which the run started. The first start and the end are those of the "
      "run's own log of starts and stops, which can lie a second after the step's start in the queue's log.")
    D()
    D("The epochs' seconds of the two cycles that were resumed, before and after the resume:")
    D()
    D.table(["Seed", "Cycle", "Resumed after epoch", "Median seconds an epoch, from epoch 2 to the resume",
             "Seconds of the first epoch after it", "Median seconds an epoch after that"], split)
    rows = []
    for s in SEEDS:
        hp = load(R / "runs_gate" / f"label_free_s{s}" / "history.json")
        log = (R / "logs" / f"predict_s{s}.log").read_text(encoding="utf-8")
        t0 = when(re.search(r"^=== (\S+ \S+) session", log, flags=re.M).group(1))
        rows.append([s, day(t0), day(when(hp["written"])), f"{hp['predict_seconds']:.0f}", hp["gpu"].replace("NVIDIA ", ""),
                     hp["status"]])
        events.append((when(hp["written"]), f"seed {s}: predictions on the sample written"))
    D("The predictions on the sample:")
    D()
    D.table(["Seed", "Started", "Record written", "Seconds", "GPU", "Status"], rows)

    # ------------------------------------------------------------------ the sessions and the steps
    D("### The sessions and the steps (the queue's record)")
    D()
    marks = {p.name: when(p.read_text(encoding="utf-8")) for p in sorted((R / "marks").iterdir())}
    for k, t in marks.items():
        events.append((t, f"mark of the step {k}"))
    starts = {}
    for p in sorted((R / "logs").glob("*.log")):
        for t, n in re.findall(r"^=== (\S+ \S+) session (\d+):", p.read_text(encoding="utf-8"), flags=re.M):
            starts.setdefault(p.stem, []).append((when(t), int(n)))
            events.append((when(t), f"start of the step {p.stem}"))
    began = [when(q["time_utc"]) for q in sessions]
    rows = []
    for k, q in enumerate(sessions):
        nxt = began[k + 1] if k + 1 < len(began) else datetime.datetime.max
        last = max(t for t, _ in events if began[k] <= t < nxt)
        rows.append([k + 1, day(began[k]), day(last), f"{(last - began[k]).total_seconds() / 3600:.2f}",
                     q["gpu"].replace("NVIDIA ", ""), f"{q['gpu_memory_GiB']:.1f}", q["cpu"], q["processors"],
                     q["python"], q["torch"], q["numpy"], q["scipy"]])
    D.table(["Session", "Started", "Last record of a step", "Hours between the two", "GPU", "GPU memory, GiB",
             "Processor", "Processors", "Python", "torch", "numpy", "scipy"], rows)
    D(f"The queue's last record: session {status['session']}, outcome `{status['outcome']}`, written at "
      f"{day(when(status['utc']))}; failed steps {len(status['failed_steps'])}, blocked steps "
      f"{len(status['blocked_steps'])}; the session had lasted {status['session_minutes']} minutes by the queue's "
      "own count. The versions of pypardiso and mkl are not in the queue's record of the sessions; the first command "
      "of the task printed them in session 1 and the verdict step recorded them in session 4: "
      f"{v['libraries']['pypardiso']} and {v['libraries']['mkl']}, as the task file installs them.")
    D()
    rows = []
    for st in task["steps"]:
        n = st["name"]
        m = re.fullmatch(r"(first|second)_s(\d)", n)
        if m:
            preset = FIRST if m.group(1) == "first" else SECOND
            att = [x for x in (R / "runs" / preset / f"label_free_s{m.group(2)}" / "attempts.log")
                   .read_text(encoding="utf-8").splitlines() if x.strip()]
            end = when(att[-1].split(" ", 1)[0])
        elif n.startswith("predict_s"):
            end = when(load(R / "runs_gate" / f"label_free_s{n[-1]}" / "history.json")["written"])
        else:
            end = marks[n]
        ss = starts[n]
        rows.append([n, ", ".join(str(k) for _, k in ss), "; ".join(day(t) for t, _ in ss), day(end),
                     hours((end - ss[0][0]).total_seconds()) if len(ss) == 1 else "",
                     "yes" if st.get("gpu") else "no", str(status["steps"][n])])
    D.table(["Step of the task file", "Session", "Started", "Ended", "Hours, if in one session", "Needs the GPU",
             "State in the queue's last record"], rows)
    D("A step's end is the time of its mark; for a training it is the last line of the run's own log of starts and "
      "stops, and for the predictions the time at which their record was written.")
    D()
    logs = {}
    for n in ("evaluate_dev", "evaluate_sample"):
        text = (R / "logs" / f"{n}.log").read_text(encoding="utf-8")
        m = re.findall(r"evaluated, (\d+) of (\d+), (\d+) s", text)
        w = re.search(r"--workers (\d+)", text)
        logs[n] = (m[-1], w.group(1))
    D(f"The evaluation of the development's members printed its last member after {int(logs['evaluate_dev'][0][2]):,} s, "
      f"with {logs['evaluate_dev'][1]} worker processes; that of the sample after "
      f"{int(logs['evaluate_sample'][0][2]):,} s, with {logs['evaluate_sample'][1]}.")
    D()
    hc = load(R / "host_check" / "smoke.json")
    D(f"The host check on the host (`host_check/smoke.json`): {sum(1 for x in hc['checks'].values() if x)} of "
      f"{len(hc['checks'])} checks held; its stages: " + "; ".join(f"{k} {x}" for k, x in hc["stages"].items())
      + f"; `ok` {str(hc['ok']).lower()}; its sample of two was drawn with the day {hc['sample_seed']}.")
    D()

    # ------------------------------------------------------------------ the author's checks
    D("### The author's checks (records in `records/G-F2.1/audit/`)")
    D()
    rc = (A / "recompute.txt").read_text(encoding="utf-8").strip().splitlines()
    D(f"- `probes/f21_recompute/recompute.py` on the returned evaluation, verdict file and manifest (`recompute.txt`): "
      f"its last two lines are \"{rc[-2].strip()}\" and \"{rc[-1].strip()}\".")
    ck = load(A / "records.json")
    D(f"- `audit/f21_records.py` (`records.json`): {len(ck['checks']) - ck['failed']} of {len(ck['checks'])} checks "
      "hold.")
    rd = load(A / "redraw.json")
    D(f"- `audit/f21_redraw_sample.py` (`redraw.json`): {rd['members']} members drawn again with the seed {rd['seed']} "
      f"in {rd['draws']} draws; largest absolute difference of a parameter from the returned manifest "
      f"{sci(rd['largest_abs_difference_from_the_manifest'])}; the hash of the draw equals the one the host recorded "
      f"before it exported the first member: {'yes' if rd['draw_sha256'] == rd['draw_sha256_recorded_on_the_host'] else 'no'}.")
    D("- `probes/f21_first_order/first_order.py estimate` on the returned evaluation and the returned readings of the "
      "labels (`first_order_s<seed>_<reading>.json`): the judged value computed again from each row's three "
      "readings and the labelled path.")
    D()
    rows = []
    for s in SEEDS:
        for rdg in ("condensed", "raw"):
            f = load(A / f"first_order_s{s}_{rdg}.json")
            st = f["relative length of the first-order step |Theta_D - Theta_D'| / Theta_D"]
            cb = f["the cubic beyond the first order, relative to the reference moment"]
            rows.append([s, rdg, f["pairs"], sci(f["largest |recomputed - recorded| of the judged value"]),
                         f"{pct(st['median'], 2)}, {pct(st['p90'], 2)}, {pct(st['max'], 2)}",
                         f"{pct(cb['median'], 4)}, {pct(cb['p90'], 3)}, {pct(cb['max'], 3)}",
                         f["pairs with a rotation beyond the last labelled point"]])
    D.table(["Seed", "Reading", "Pairs", "Largest difference of the judged value from the row's",
             "Length of the first-order step relative to the rotation: median, 90th percentile, largest",
             "What the cubic gives beyond the first order, relative to the reference moment: median, 90th percentile, "
             "largest", "Pairs with a rotation beyond the last labelled point"], rows)
    readings_part(D, A)
    resolve_part(D, A, sessions)
    after_part(D, ev, ids)
    return "\n".join(D.lines).rstrip("\n") + "\n"


def readings_part(D: Doc, A: pathlib.Path) -> None:
    rd = load(A / "readings.json")
    D("- `audit/f21_readings.py` (`readings.json`): the readings of every predicted field of the sample as the "
      "prediction step recorded them in float32 (`runs_gate/label_free_s<seed>/condense.json`), against the rows of "
      "the evaluation, which computed the same quantities from the fields of the prediction files in float64; and "
      "the judged value computed again with the prediction step's moment and rotation of the measuring ring, at "
      "the reference point of the row, which is the evaluation's own.")
    D()
    rows = []
    for k, d in rd["keys"].items():
        big = d["largest_relative_difference"]
        rows.append([k.replace("|", ", "), d["pairs"], d["pairs_with_the_same_end_rotation_to_the_last_bit"],
                     sci(big["M"]), sci(big["ThetaD"]), sci(big["Theta"]), sci(big["Pi"]),
                     sci(d["largest_abs_difference_of_the_judged_value"]), d["pairs_that_disagree"]])
    D.table(["Seed, reading", "Pairs", "Pairs with the same end rotation to the last bit",
             "Moment, largest relative difference", "Rotation of the measuring ring", "Level's rotation", "Energy",
             "Judged value, largest absolute difference", "Pairs that disagree"], rows)
    st, ac, ag = rd["statistics_from_the_prediction_step's_readings"], rd["across_seeds"], rd["agreement_is_read_at"]
    D("The gate's two statistics from the prediction step's readings (condensed reading), with those of the rows "
      "beside them: "
      + "; ".join(f"seed {s} {100 * st[str(s)]['median']:.4f}% and {100 * st[str(s)]['p90']:.4f}% "
                  f"({100 * st[str(s)]['median_of_the_rows']:.4f}% and {100 * st[str(s)]['p90_of_the_rows']:.4f}%)"
                  for s in SEEDS)
      + f"; medians over the seeds {100 * ac['median']:.4f}% and {100 * ac['p90']:.4f}% "
      f"({100 * ac['median_of_the_rows']:.4f}% and {100 * ac['p90_of_the_rows']:.4f}%). A pair disagrees if a "
      f"reading, the level's rotation or the energy differs by more than "
      f"{sci(ag['relative, for the readings, the level' + chr(39) + 's rotation and the energy'])} in relative terms or "
      f"the judged value by more than {sci(ag['absolute, for the judged value'])} in absolute terms; the thresholds "
      "stand for float32 against float64 and were written after the differences had been seen. Every pair agrees: "
      f"{'yes' if rd['every_pair_agrees'] else 'NO'}.")
    D()


def resolve_part(D: Doc, A: pathlib.Path, sessions: list) -> None:
    p = A / "resolve.json"
    if not p.exists():
        D("- `audit/f21_resolve.py`: not made.")
        D()
        return
    rs = load(p)
    e = rs["environment"]
    D(f"- `audit/f21_resolve.py` (`resolve.json`): the reference side solved again for {len(rs['chosen']['members'])} "
      f"members. The rule: {rs['chosen']['rule']}. Drawn: " + ", ".join(f"`{m}`" for m in rs["chosen"]["drawn"])
      + "; largest error: " + ", ".join(f"`{m}`" for m in rs["chosen"]["largest_error"]) + ".")
    D(f"  - The machine: Python {e['python']}, numpy {e['numpy']}, scipy {e['scipy']}, pypardiso {e['pypardiso']}, "
      f"mkl {e['mkl']}, linear solver {e['linear_solver']}, {e['processors']} processors, {rs['data']['workers']} "
      "worker processes with one thread each for linear algebra. The host had Python "
      f"{sessions[0]['python']}, numpy {sessions[0]['numpy']} and scipy {sessions[0]['scipy']}.")
    D(f"  - The exports took {rs['data']['seconds']['exports']:,.0f} s and the labels "
      f"{rs['data']['seconds']['labels']:,.0f} s. The data configuration has the hash of the returned manifest: "
      f"{'yes' if rs['data']['data_sha256'] == rs['data']['data_sha256_of_the_returned_manifest'] else 'no'}.")
    D()
    rows = []
    for m, d in rs["data"]["members"].items():
        rel = d["relative"]
        rows.append([f"`{m}`", "yes" if d["parameters_equal"] and d["nodes_and_unknowns_equal"] else "no",
                     "yes" if d["export_sha256_equal"] else "no", "yes" if d["label_sha256_equal"] else "no",
                     "yes" if d["converged"] and d["preload_converged"] else "no",
                     "yes" if d["iterations_equal"] else "no", sci(d["preload_forces_relative"]),
                     sci(rel["M"]), sci(rel["ThetaD"]), sci(rel["theta"]), sci(rel["Pi"]), sci(rel["bolt_N"])])
    D.table(["Member", "Parameters and sizes equal", "Export equal by SHA-256", "Label equal by SHA-256",
             "Preload and labels converged here", "Iterations of the seven levels equal",
             "Preload forces, largest relative difference", "Moment", "Rotation of the measuring ring",
             "End rotation", "Energy", "Bolt forces"], rows)
    D("The last five columns are the largest relative difference of the labelled readings at the seven levels from "
      "the returned ones.")
    D()
    rows = []
    for k, d in rs["keys"].items():
        big = d["largest_relative_difference"]
        rows.append([k.replace("|", ", "), len(d["members"]), "yes" if d["complete"] else "no", d["pairs"],
                     d["pairs_compared"], d["pairs_with_the_exact_value"], len(d["pairs_that_disagree"]),
                     sci(big["M"]), sci(big["M_curve"]), sci(big["ThetaD_curve"]),
                     sci(d["largest_abs_difference_of_the_judged_value"]),
                     sci(d["largest_abs_difference_of_the_exact_value"]), d["iterations_of_the_solve_differ_in"],
                     d["solves_of_the_search_differ_in"], hours(d["curve_seconds"] + d["exact_seconds"])])
    D.table(["Seed, reading", "Members", "All the chosen members", "Pairs", "Pairs with the judged value compared",
             "Pairs with the exact value compared", "Pairs that disagree",
             "Predicted moment from the row's end rotation, largest relative difference",
             "Reference moment at the end rotation", "Reference ring rotation at the end rotation",
             "Judged value, largest absolute difference", "Exact value, largest absolute difference",
             "Pairs whose solve took another number of iterations", "Pairs whose search took another number of solves",
             "Hours of the solves"], rows)
    ag = rs["agreement_is_read_at"]
    D("An absolute difference of an error is in units of the error: 1e-2 is one percentage point. A pair disagrees "
      "if a value is finite here and not in the row or the other way round, or if it differs by more than "
      f"{sci(ag['absolute, for the judged and the exact error'])} in absolute terms (the two errors) or "
      f"{sci(ag['relative, for the predicted moment and the reference solve'])} in relative terms (the three other "
      "quantities); these thresholds were written after the first pairs had been seen to agree to about 1e-13. "
      f"Every key holds all the chosen members and no pair disagrees: "
      f"{'yes' if rs['every_key_complete_and_every_pair_agrees'] else 'NO'}. The hours are the sum of the seconds "
      "of the solves as each process measured them, beside other work on the machine's two processors.")
    D()


def after_part(D: Doc, ev: dict, ids: list) -> None:
    p = ROOT / "probes" / "f21_after" / "records" / "after.json"
    D("### Seen after the run (exploratory; `probes/f21_after/`)")
    D()
    D("None of this is among the reported values of the pre-specification, and none of it was fixed in advance. It "
      "was computed from the returned rows after the verdict was known, on a sample that is spent, and it tests "
      "nothing. The numbers are those of `probes/f21_after/records/after.json`; the two tables of counts and of signed "
      "errors are made here from the rows.")
    D()
    x = load(p)
    n = len(ids) * len(LEVELS)
    above = []
    for s in SEEDS:
        a = [abs(q) for q in values(ev, f"{s}|condensed", JUDGED)]
        above.append([s] + [sum(1 for q in a if q > t) for t in (0.02, 0.03, 0.05, 0.10)])
        c = x["counts"][str(s)]
        if above[-1][1:] != [c["pairs_above_2"], c["pairs_above_3"], c["pairs_above_5"], c["pairs_above_10"]]:
            raise SystemExit(f"seed {s}: the counts of pairs above round values differ from the probe's record")
    D(f"**Pairs above round values** (condensed reading, of the {n} of each seed):")
    D()
    D.table(["Seed", "Above 2%", "Above 3%", "Above 5%", "Above 10%"], above)
    rows = [[f"`{m}`"] + [", ".join(f"{100 * a:+.1f}" for a in values(ev, f"{s}|condensed", SIGNED, members={m}))
                          for s in SEEDS] for m in top_two_in_every_seed(ev, ids)]
    D("**The signed error in per cent at the seven levels**, in their order, of the members that are among the two "
      "with the largest error in every seed:")
    D()
    D.table(["Member"] + [f"Seed {s}" for s in SEEDS], rows)
    sg, dr = x["sign"], x["same_device_rotation"]
    last = dr["by_level"][-1]
    D("**The sign.** The signed judged error is positive, the surrogate's moment above the reference at the same "
      "rotation of the measuring ring, in "
      + ", ".join(f"{100 * sg[str(s)]['positive_share']:.1f}%" for s in SEEDS) + " of the pairs of the three seeds, "
      "and at the top level in " + ", ".join(f"{100 * sg[str(s)]['positive_share_by_level'][-1]:.0f}%" for s in SEEDS)
      + ". At the same device rotation, over the pairs of the three seeds together, the rotation of the measuring "
      f"ring is low by {-100 * dr['ring_rotation_signed_median']:.2f}% in the median (negative in "
      f"{100 * dr['ring_rotation_share_negative']:.0f}% of the pairs) and the moment high by "
      f"{100 * dr['moment_signed_median']:.2f}%; at the top level by {-100 * last['ring_rotation_signed_median']:.2f}% "
      f"and {100 * last['moment_signed_median']:.2f}%.")
    D()
    ag = x["seed_agreement"]
    D("**The three seeds err in the same places.** Spearman's rank correlation of the errors of two seeds: "
      + ", ".join(f"{v['pairs']:.2f}" for v in ag.values()) + f" over the {n} pairs and "
      + ", ".join(f"{v['member_means']:.2f}" for v in ag.values()) + f" over the {len(ids)} members' means (seeds "
      + ", ".join(k.replace("-", " and ") for k in ag) + "). The mean of the three seeds' signed errors has a median "
      f"of {pct(x['mean_of_the_three_signed_errors']['median'])} and a 90th percentile of "
      f"{pct(x['mean_of_the_three_signed_errors']['p90'])} in absolute value.")
    D()
    sp = x["spread"]
    D("**The spread of the three seeds** (the largest minus the smallest signed error of a pair; not the self-check "
      f"of G-C2.3, and no threshold is tried): median {100 * sp['median']:.2f} percentage points, largest "
      f"{100 * sp['max']:.2f}. Its rank correlation with the error (median over the seeds) is "
      f"{sp['spearman_with_the_error']:+.2f}. The probability that a pair above a value has a larger spread than a pair "
      "at or below it, in the three seeds:")
    D()
    D.table(["Pairs above", "Pairs, seeds 5, 6, 7", "Probability, seeds 5, 6, 7"],
            [[f"{t}%", ", ".join(str(d[str(s)]["pairs"]) for s in SEEDS),
              ", ".join(f"{d[str(s)]['probability']:.3f}" for s in SEEDS)] for t, d in sp["pairs_above"].items()])
    D("The pairs above 5% in a seed and their rank by spread among the " + str(n) + ": "
      + "; ".join(f"`{k.split(' ')[0]}` at level {k.split(' ')[-1]}, rank {r}"
                  for k, r in sorted(sp["rank_of_the_pairs_above_5"].items())) + ".")
    D()
    pr = x["parameters"]
    D("**Against the family's parameters** (Spearman's rank correlation of a member's mean error, median over the "
      f"seeds, with each parameter, {len(ids)} members): "
      + ", ".join(f"{name} {pr[k]['spearman_with_the_member_mean']:+.2f}" for k, name in (
          ("tp", "plate thickness"), ("Np", "preload"), ("fy", "yield stress"), ("e1", "edge distance 1"),
          ("e2", "edge distance 2"))) + ".")
    D()
    D.table(["Plate thickness, mm", "Members", "Median", "90th percentile", "Largest"],
            [[f"{b['from']:g} to {b['to']:g}", b["members"], pct(b["median"]), pct(b["p90"]), pct(b["max"], 2)]
             for b in x["by_plate_thickness"]])
    D("The statistics of this table are over the pairs of the three seeds together.")
    D()
    bs = x["bootstrap_over_members"]
    D(f"**A bootstrap over members** ({bs['resamples']:,} resamples of the {len(ids)} members with replacement, the same "
      "members for the three seeds): the gate's two statistics lie between "
      f"{pct(bs['median_2.5_to_97.5'][0])} and {pct(bs['median_2.5_to_97.5'][1])} and between "
      f"{pct(bs['p90_2.5_to_97.5'][0])} and {pct(bs['p90_2.5_to_97.5'][1])} in 95% of the resamples; the largest 90th "
      f"percentile of any resample is {pct(bs['largest_p90'])}; resamples above a line: "
      f"{bs['resamples_above_a_line']['median']} and {bs['resamples_above_a_line']['p90']}. This describes the "
      "spread over members of this family; the seeds are three and are not resampled.")
    D()
    cd = x["condensation"]
    D("**The amplitudes of the condensed reading**: between "
      f"{min(cd[str(s)]['smallest'] for s in SEEDS):.3f} and {max(cd[str(s)]['largest'] for s in SEEDS):.3f}, at a "
      f"bound in {sum(cd[str(s)]['at_a_bound'] for s in SEEDS)} pairs; the search had not converged within its 12 "
      "energy evaluations in " + ", ".join(str(cd[str(s)]["not_converged"]) for s in SEEDS)
      + " pairs of the three seeds, where it returns the amplitude with the lowest energy that it tried. The judged "
      "error is smaller after the condensation than before in "
      + ", ".join(f"{100 * cd[str(s)]['share_of_pairs_with_a_smaller_error_after_it']:.0f}%" for s in SEEDS)
      + " of the pairs.")
    D()
    dg, en = x["diagnostics"], x["energy"]
    D("**Other readings of the rows** (condensed reading, against the labelled solution at the same device rotation; "
      "median, 90th percentile, largest of each seed). The largest relative error of a bolt force: "
      + "; ".join(three(dg["bolt_err_max"][str(s)], 2) for s in SEEDS) + ". The relative error of the displacements "
      "in the L2 norm: " + "; ".join(three(dg["u_rel_l2"][str(s)], 2) for s in SEEDS) + ". The energy gap is negative "
      f"in {sum(en[str(s)]['pairs_with_a_negative_gap'] for s in SEEDS)} pairs, and the moment error at the same "
      "device rotation is within the certified bound of `f2/evaluate.py` in "
      f"{sum(en[str(s)]['pairs_within_the_bound'] for s in SEEDS):,} of the {len(SEEDS) * n:,} pairs.")
    D()
    dk = x["development_by_kind"]
    D("**The development's members by kind** (condensed reading; median, 90th percentile, largest):")
    D()
    D.table(["Kind", "Members"] + [f"Seed {s}" for s in SEEDS],
            [[k.replace("(", "(`").replace(")", "`)"), d["members"]] + [three(d[str(s)], 2) for s in SEEDS]
             for k, d in dk.items()])


def top_two_in_every_seed(ev: dict, ids: list) -> list:
    """The members that are among the two with the largest judged error in every seed."""
    common = None
    for s in SEEDS:
        worst = {m: max(abs(a) for a in values(ev, f"{s}|condensed", JUDGED, members={m})) for m in ids}
        top = set(sorted(ids, key=lambda m: -worst[m])[:2])
        common = top if common is None else common & top
    return sorted(common)


def main(argv) -> int:
    rec = pathlib.Path(argv[1])
    text = numbers(rec)
    if argv[2] in ("--into", "--check"):
        doc = pathlib.Path(argv[3])
        old = doc.read_text(encoding="utf-8")
        i = old.find("\n## Numbers\n")
        if i < 0:
            raise SystemExit(f"{doc} has no line '## Numbers'")
        new = old[:i + 1] + text
        if argv[2] == "--check":
            print("the part 'Numbers' of the document is what this script writes" if new == old
                  else "THE PART 'Numbers' OF THE DOCUMENT DIFFERS FROM WHAT THIS SCRIPT WRITES")
            return 0 if new == old else 1
        with open(doc, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new)
        print(f"wrote the part 'Numbers' into {doc}: {len(text.splitlines())} lines")
        return 0
    with open(argv[2], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"wrote {argv[2]}: {len(text.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
