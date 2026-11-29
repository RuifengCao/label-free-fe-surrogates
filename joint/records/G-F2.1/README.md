# Records of gate G-F2.1

The verdict document is `docs/G-F2.1_verdict.md`. This folder holds what it rests on.

- **`before_stamp/`**: what was checked before the stamp of 25 November 2026 (its own `README.md`).
- **`return/`**: the records that the queue copied to the task's folder in the shared store, as the operator fetched them on 28 November 2026 after the last session: 80 files, byte for byte as received. `return_files.sha256` is the list of their SHA-256 that the operator wrote then, with the leading `./` of each path removed (`sha256sum -c ../return_files.sha256` from inside `return/`).
- **`TASK.json`**: the task file of the run. The queue did not copy it into the task's folder; the operator took it from the folder that holds the queue's notebook (`docs/G-F2.1_verdict.md`, "Differences from the runbook").
- **`audit/`**: the outputs of the author's checks after the run (below).
- **`.gitignore`**: the returned records hold a folder named `runs/`, which the repository's rules would leave out.

## What `return/` holds

Paths are those of the working folder W of `RUNBOOK_F21.md`.

- `records/config.json`, `records/verdict.json`, `records/verdict.txt`: the gate's configuration as the host wrote it, the verdict with every reported statistic, and the verdict's text.
- `runs_gate/evaluation_seeds_5_6_7.json`: every metric of every pair (member, level) of the sample, for the three seeds and both readings. The keys of `rows` are `<seed>|<reading>`. `runs/fam128_bending_more_ux/evaluation_seeds_5_6_7.json`: the same for the 31 members of the development.
- `runs/<preset>/label_free_s<seed>/`: of each of the six training cycles its record (`history.json`), its last progress file, its snapshots on the development's members, the amplitudes of its condensed reading of those members with the readings and the energy of each field (`condense.json`) and its log of starts and stops (`attempts.log`).
- `runs_gate/label_free_s<seed>/`: of each seed's predictions on the sample their record (`history.json`, with the SHA-256 of the two state files and of the prediction files) and the amplitudes of the condensed reading with the readings and the energy of each field (`condense.json`).
- `data/`, `data_thin/`, `data_gate/`: of each data folder the manifest (parameters, sizes, file hashes) and the record of the preload solves; of the two labelled folders the ledger of the reference solves and the readings of the labelled solutions (`labels/summary.json`); `data_gate/sample.json`, written before the first member of the sample was exported.
- `host_check/smoke.json`: the host check on the host.
- `logs/`, `marks/`: the output of every step and the time at which each step with a mark ended.
- `sessions.jsonl`, `status.json`: the queue's record of the four sessions (the machine, the library versions, the start) and its last record of the state of every step. Each session overwrites `status.json`; the returned one is the last session's.

The state files, the prediction files and the archives of the three data folders are not here. They are too large for the repository and stay in the shared store; their SHA-256 are in the records above (`RUNBOOK_F21.md`, section 8).

`host_check/smoke.json` holds `Infinity` where a value is infinite. Python reads it; a strict JSON reader does not.

## What `audit/` holds, and how it is made again

From the `joint/` folder, with the packages as stamped:

    python -I probes/f21_recompute/recompute.py records/G-F2.1/return/runs_gate/evaluation_seeds_5_6_7.json records/G-F2.1/return/records/verdict.json records/G-F2.1/return/data_gate/manifest.json > records/G-F2.1/audit/recompute.txt
    python -I audit/f21_records.py records/G-F2.1 records/G-F2.1/audit/records.json
    python -I audit/f21_redraw_sample.py records/G-F2.1/return records/G-F2.1/audit/redraw.json
    python -I probes/f21_first_order/first_order.py estimate records/G-F2.1/return/runs_gate/evaluation_seeds_5_6_7.json records/G-F2.1/return/data_gate/labels/summary.json "5|condensed" records/G-F2.1/audit/first_order_s5_condensed.json
    python -I audit/f21_readings.py records/G-F2.1/return records/G-F2.1/audit/readings.json
    python -I audit/f21_resolve.py data records/G-F2.1/return WORK --workers 2
    python -I audit/f21_resolve.py pairs records/G-F2.1/return WORK --workers 2
    python -I audit/f21_resolve.py collect records/G-F2.1/return WORK records/G-F2.1/audit/resolve.json
    python -I audit/f21_write_verdict.py records/G-F2.1 --check docs/G-F2.1_verdict.md

- `recompute.txt`: the output of the script that computes the verdict's statistics again with the standard library and no code of the gate. It was written before the stamp.
- `records.json`: the checks of `audit/f21_records.py` on the records themselves.
- `redraw.json`: the sample drawn again from its seed.
- `first_order_s<seed>_<reading>.json`: six files, one for each seed and reading (the fourth command with the other keys): the judged value computed again from each row's three readings and the labelled path.
- `readings.json`: the readings and the energy of every predicted field of the sample as the prediction step recorded them (`runs_gate/label_free_s<seed>/condense.json`), against the rows of the evaluation, and the judged value and the gate's two statistics computed again from the prediction step's readings.
- `resolve.json`: the reference side of the judged value solved again on the author's machine for ten members of the sample, in the judged reading, from exports and labels made again there. WORK is a folder outside the repository; the solves of the step `pairs` took 5.6 hours there, beside other work on the machine's two processors. The machine restarted once during that step: the two members then in work were solved again from their start, and the hours count the solves of the files that were kept.

The first and the fourth command are probes that the stamp's commit holds. The four scripts in `audit/` and `audit/f21_write_verdict.py`, which writes the part "Numbers" of the verdict document, were written after the run, when its verdict was known.

`probes/f21_after/` holds an exploratory look at the returned rows, made after the verdict.
