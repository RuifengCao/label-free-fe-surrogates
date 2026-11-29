# Independent audit of the G-F2.1 verdict: reports as delivered

Reports of the independent auditor (a separate agent that wrote none of the code, the records or the draft) to the author: round 1 on 29 November 2026 at about 00:15 GMT, after work that began on the evening of the 28th, and round 2 on 29 November 2026 at about 01:55 GMT. Round 1 audited the returned files as received and the proposed commit as it then stood: the kept records, the verdict document with its tables, the author's audit scripts and probe, and the README. Round 2 audited the commit as corrected after round 1, with the author's check of the readings added and the author's second solve of the reference side finished.

Notes of the author for this folder:
- The proposed commit that round 1 audited is the author's local state with the tree `a3b9b794c306ffb0b2b1755147dfab53b751caf7` (parent `d2272fd`; 2,264 files, 103 changed paths against the stamp). Round 2 audited the state with the tree `deccbf03c2c035d5033ce8ba64869c5451292519` (2,267 files, 106 changed paths against the stamp).
- In round 1 the verdict document carried two marks for text still to come: the paragraph on this audit, and the item on the reference side solved again, whose solves were still running. In round 2 the second was filled and the first was still a mark.
- **What was changed after round 2, and not seen by the auditor.**
  - In this file: the report of round 2, the author's notes on it and this header.
  - In `joint/audit/independent/G-F2.1/`: the auditor's nine scripts, filed as delivered, and the two plans of the pairs that `resolve_pairs.py` reads, `plan.json` and `plan2.json`, as the auditor wrote them in its working folder.
  - In `joint/README.md`: the line on `independent/G-F2.1/`, the entry of this file in the list of the reviews with a sentence on what it holds, and G-F2.1 in the line on the outputs of the independent audit scripts under "Not in this folder".
  - In `joint/docs/G-F2.1_verdict.md`: the paragraph "Independent audit", which was a mark in both rounds; the words "with the leading `./` of each path removed" in "Where the numbers come from"; under "The recomputation", the item on the readings (how each side comes to its numbers, the end rotation as one stored number, that the energy depends on the whole field, the unit of an absolute difference, and the two sentences that end the item) and the words "(the author's statement; only the script's own text says so)" in the item on the second solve; the rotation of about 0.011 rad in the first list of "What it does not show"; and, in the part "Numbers", the sentence above the table of the readings.
  - In `joint/audit/f21_write_verdict.py`: that sentence. In `joint/audit/f21_readings.py`: its header text and no line of its code.
  - In `joint/records/G-F2.1/README.md`: the same words on the list of hashes; `condense.json` described with the readings and the energy that it holds; and one sentence on the restart of the author's machine during the step `pairs`.
  - Each of these is a correction that round 2 proposed, in its words or close to them, but for the paragraph on the audit, the unit, the description of `condense.json` and the two plans, which are the author's. The stored outputs of the author's checks are unchanged. Nothing else was changed.
- `scratch/` is the auditor's working folder on the development machine. It is not kept, but for the two plans named above. `ROUND2.md`, `REPORT_round1.md` and `round2_changes.diff`, which the report of round 2 names, were the author's instructions for that round, the author's copy of the first report and the list of the changes since round 1; they are not filed. The names of sections and the wordings quoted in the reports are those of the audited states.
- The auditor returned each report as a message; the text of each is given here without a change.
- What the author did about each point follows each report under "What was done" and is marked as the author's.

---

**Round 1, as delivered**

# Independent audit of the verdict of gate G-F2.1

Report of the independent auditor to the author, 28 and 29 November 2026, first round.

What I audited:
- the proposed commit: parent `d2272fd`, tag `prereg-f21`, 103 changed paths (102 added, 1 modified), not pushed;
- the 80 returned files and the task file, as the operator fetched them.

I wrote none of the audited code, records or documents. I changed none of them, pushed nothing and sent nothing. My scripts are in `scripts/`, to be filed under `joint/audit/independent/G-F2.1/`. Their outputs are in `scratch/`, which is not kept.

Versions used:
- My numbers: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pypardiso 0.4.7, mkl 2026.2.1, one thread for linear algebra.
- The host: Python 3.13.16, numpy 2.4.6, scipy 1.16.3.

**Conclusion.**
- **The verdict holds.** From the returned rows my own code gives C1, C2 and PASS. It equals `records/verdict.json` in all 384 values that I compared.
- **The re-solves agree.** I solved the reference side of 30 pairs again, on 9 members, 7 of them outside the author's ten, from exports and labels made with my own driver. The judged value agrees with the rows within 4.8e-14 and the exact value within 3.9e-14.
- **The run kept to the pre-specification and the runbook in everything that decides a number.** The departures the document lists are real. It misses or understates a few, none of which touches a number.
- **The document's numbers are accurate.** I re-derived 438 cells of its generated tables and every number of its text that I checked, with no mismatch.
- **It has nine errors of wording, marking and description.** None touches a number of the verdict. The largest: "What it does not show" claims the whole list of the pre-specification and leaves two of its items out.

## Verified

**1. The verdict from the returned rows** (`stats_from_rows.py`)

The script uses its own quantile (linear interpolation, infinite values kept infinite), its own statistics, and its own thin band taken from the returned manifest.

- **Rows.**
  - 2,688 rows, every one present.
  - No member the reference code could not take, no row with a note, no failed evaluation.
  - No infinite value of the judged or the exact quantity.
- **Judged, condensed reading.**

  | | Seed 5 | Seed 6 | Seed 7 | Over the seeds |
  |---|---|---|---|---|
  | Median | 0.83724% | 0.80047% | 0.93437% | 0.83724% |
  | 90th percentile | 1.92198% | 1.63206% | 1.96893% | 1.92198% |
  | Largest | 5.8682% | 6.9024% | 6.9879% | |

  C1 and C2 hold: PASS. Each seed finished both cycles and has finite predictions on the sample.
- **Exact value.**

  | | Seed 5 | Seed 6 | Seed 7 | Over the seeds |
  |---|---|---|---|---|
  | Median | 0.87264% | 0.82959% | 0.96338% | 0.87264% |
  | 90th percentile | 1.96971% | 1.65099% | 2.00811% | 1.96971% |
  | Largest | 6.0966% | 7.1860% | 7.2408% | |

  Both medians over the seeds lie on the same side of their lines as the judged values.

  The absolute difference of the signed judged and exact errors, in percentage points:

  | | Seed 5 | Seed 6 | Seed 7 |
  |---|---|---|---|
  | Median | 0.0122 | 0.0119 | 0.0127 |
  | 90th percentile | 0.147 | 0.116 | 0.131 |
  | Largest | 0.293 | 0.284 | 0.301 |
- **Raw reading.**

  | | Seed 5 | Seed 6 | Seed 7 | Over the seeds |
  |---|---|---|---|---|
  | Median | 0.96599% | 0.90358% | 1.08294% | 0.96599% |
  | 90th percentile | 2.53578% | 2.13672% | 2.54106% | 2.53578% |
  | Largest | 8.484% | 12.613% | 12.024% | |
- **The other reported values.** The thin band, each level, the five worst members, the four other quantities in both readings and the development's 31 members in both readings: all computed here.
- **Against `verdict.json`.** 384 values compared; all are equal.
- **The rows, checked without a solve** (all 2,688). Each of these agrees with the row:
  - The first-order value, from the row's `M`, `ThetaD`, `M_curve` and `ThetaD_curve` and my own PCHIP slope through the origin and the label summary, equals `curveD_err` exactly.
  - `curve_err` is exactly `M/M_curve - 1`.
  - The labelled readings equal `labels/summary.json` exactly.
  - `M_err`, `theta_err` and `ThetaD_err` are exact.
  - The spring stiffness from the labels is constant within 2.4e-16, and `M` = 2k(Theta - theta) within 2.2e-16.
  - The certified bound recomputed from the gap agrees within 3.3e-16.
  - Every `abs_*` value and `within_bound` is consistent with its definition.
- **`condense.json` against the rows.**
  - The float32 readings written by the prediction step agree with the float64 readings of the evaluation within 1.8e-7 relative (the end rotation exactly). The level rotations agree within 6.9e-8.
  - `Pi_raw` and `Pi_condensed` agree with Pi*(1+gap) of the rows within 2.6e-7 (median 4.9e-8).
  - Amplitudes are 0.975 to 1.042, none at a bound.
  - The amplitude search did not converge within its 12 energy evaluations in 37, 35 and 29 pairs.
  - In 2 pairs `Pi_condensed` exceeds `Pi_raw` by 1e-7 with an amplitude of exactly 1.0: float32 rounding.
- **The reference side solved again** (`resolve_pairs.py`: my own driver and first-order formula; the stamped library for the configuration, the draw, the export, the labels and the two solves).

  The rule of the choice, fixed before the solves:
  - (a) every pair above 5%: the top level of `gate_0002` and `gate_0003` in all three seeds;
  - (b) per seed, a pair nearest its median and a pair nearest its 90th percentile, from members that are not among the author's ten (`gate_0042`, `0017`, `0021`, `0025`, `0055`, `0004`);
  - (c) raw pairs: the top level of `gate_0002` and `gate_0003` in all seeds, `gate_0021` and `gate_0051` above 5% in seed 7, and pairs near the raw medians and 90th percentiles;
  - (d) the exact value for every condensed pair of (a) and (b).

  Result: 30 pairs (16 condensed, 14 raw), 15 of them with the exact value.
  - Every solve converged.
  - The largest difference from the rows: first-order value 4.8e-14 absolute; exact value 3.9e-14 absolute; reference moment at the end rotation 4.2e-14 relative; ring rotation there 2.2e-15 relative.
  - The search took the same number of solves as on the host in all 15.
  - The pairs range from 0.23% to 12.6% error.
- **Exports and labels made again.**
  - For all 9 members, the parameters drawn under the sample configuration equal the manifest's.
  - The preloads are on target, and the seven levels converged with the host's iteration counts in all 9.
  - The labelled readings agree with the returned summary within 1.3e-13.
  - My files of `gate_0003` are byte for byte the author's files made on this machine.
  - None of my files has the host's SHA-256, as the pre-specification expects of another machine.

**2. The run against the pre-specification and the runbook** (`check_records.py`)

- **The stamp and the configuration.**
  - The configuration built from the stamped code has the hash `c600a0b2...6848`, and so does the returned `config.json`.
  - The host printed that hash, `stamped code: yes`, `linear solver: pardiso` and the 48 hashes. All equal the stamped list, and the 48 stamped files match it.
  - `verdict.json` records the same 48 hashes.
  - Each training record holds 14 hashes, all equal to the stamp or to the configuration's pins.
  - The sample configuration's hash is `96ff37ce...1ef0`, the hash that the prediction records and the evaluation carry.
  - The commit changes none of the 48 files and no test. The three files of `before_stamp/not_stamped.sha256` keep their hashes.
- **The sample.**
  - Drawn again through `f2.data.members`: the 320 parameters equal the manifest exactly, and the draw's hash equals `sample.json`.
  - Plate thickness 10.13 to 24.87 mm, 7 thin members, 8,413 to 8,851 nodes.
  - Written 77.9 minutes after the commit time given to me (which I took on trust), and 11.9 minutes before the first training.
- **The trainings.**
  - Each of the six cycles has its pinned configuration and data hashes, its seed, 400 or 160 epochs, 51,200 or 25,600 steps, the status `finished` and finite losses.
  - The sum of its epochs' seconds equals the verdict's.
  - The cap actions, bursts, resumes and peak memory are those the document gives.
  - Each seed's hash chain holds: second cycle's `init_from`, then the first cycle's state named in the prediction record, then the prediction files the evaluation read. The returned `condense.json` has the hash the prediction record names.
- **The order.**
  - The last training ended at 00:02:38 and the first prediction started at 00:02:42.
  - The sample was evaluated once.
  - Both evaluations read the returned manifests and ledgers, and the verdict read both returned evaluations.
- **The sessions.**
  - Four sessions with the same Python, torch, numpy and scipy, each on a GPU model the task accepts.
  - 19 starts for 17 steps.
- **Stop conditions.** None applied:
  - every preload on target (64 of 64 in the sample);
  - every label converged with PARDISO;
  - both label checks gave `"ok": true` (the sample's with 64 members);
  - no non-finite loss, every prediction finite, no error.
- **The task file against the runbook, command by command.**
  - Every command is there, in order, with the hash, `{W}` and `{H}`.
  - The only difference is the host check without `--device cuda`. That is the option's default, and the host check recorded `cuda`.
  - The minimum hours are 8 and 2, the reserve a quarter of an hour, and the trainings one after another.
- **The run record.** Every time in "Run record" and in the step table agrees with the logs, the marks, the logs of starts and stops and the prediction records. So do the silences of item 2 and the hours of item 1.

**3. The document against the records** (`doc_tables_check.py`, `exploratory_check.py`)

- **Tables.**
  - The first eleven generated tables: 438 numeric cells re-derived, with no mismatch at the printed precision. This includes the thin-plate list, the members of the worst five and the development's largest, and the start and end of each run.
  - The remaining tables I checked against my outputs: no mismatch.
- **Text.** Every number I checked in these parts agrees:
  - the first paragraph;
  - "Verdict";
  - "As fixed in advance";
  - "The margin" (5.97 and 5.20);
  - "Against the expectation";
  - "The other reported readings";
  - the README's status row.
- **"As fixed in advance"** and the README row carry every element that the pre-specification asks of a PASS wording. Every item of "Reported, not judged" is reported.
- **The exploratory section** is kept apart and marked as exploratory, and its numbers are those of `after.json`. My own code gives the same:
  - signs, counts, Spearman correlations, spreads and ranks;
  - the bands of plate thickness;
  - the improvement by condensation (63%, 65%, 67%);
  - the bolt-force and displacement statistics and the bound counts.

  My bootstrap, with its own random numbers, gives 0.737% to 0.991% and 1.745% to 2.048%.

**4. The author's checks**

- **Rerun on `repo_proposed`.** Each output is byte for byte the stored one:
  - `recompute.py` (47 of 47);
  - `f21_records.py` (48 of 48);
  - `f21_redraw_sample.py`;
  - `first_order.py estimate`, six keys;
  - `after.py`.

  `f21_write_verdict.py --check` holds. `recompute.py` has its hash from before the stamp.
- **`f21_resolve.py members`.**
  - I reproduced the eight members drawn with `default_rng(20261128)` independently: `0001`, `0026`, `0040`, `0041`, `0052`, `0059`, `0060`, `0061`.
  - `gate_0003` and `gate_0002` are the two members with the largest error.
- **The author's data record.**
  - It agrees with the returned labels within 8.4e-13.
  - Iterations are equal in 9 of the 10 members.
  - No export or label is equal by SHA-256.
- **The 11 per-pair files that existed when I looked.**
  - The values they call returned are the rows' exactly.
  - Their re-solved values agree with the rows within 2.9e-14 (judged) and 6.5e-14 (exact).

**5. The kept copy and what is public**

- **The kept copy.**
  - The 80 received files match the operator's list.
  - `return_files.sha256` is that list with the leading `./` removed.
  - `return/` is byte for byte the received files: the same 80 names, 8,641,613 bytes.
  - `TASK.json` is byte for byte the received task file (`8302e70e...f479`).
  - `sha256sum -c` passes.
- **The private strings and other searches** (`privacy_scan.py`, which never prints the strings).
  - None of the five private strings occurs in the 103 paths in any of these forms: plain, lower or upper case, URL-encoded, hexadecimal, UTF-16, reversed, or base64 at three alignments.
  - No e-mail address, no home, temporary or notebook path, and no personal name that I searched for occurs in them.

**6. The commit as a whole**

- LF line ends only.
- No em or en dash and no American spelling that I found in the new documents.
- With the root `runs/` rule and `!return/runs/`, a dry run of `git add` takes all 80 files, among them the 31 under `return/runs/`.
- No test and no stamped file is changed. `tests/test_english_only.py`, whose exemption does not cover `joint/records/`, passes on the proposed tree.

## Errors

1. **"What it does not show" omits two items of the pre-specification while claiming "Everything the pre-specification lists".**
   - Missing: "another theory than deformation theory".
   - Missing: "It does not show that the recipe is a good choice among those tried: that choice was made on members seen."
   - Correction: add both, and optionally the 3% to 8% below the tested splices B-13 and B-19.
   - No number.
2. **Statements that rest on the operator's unseen records are not all marked.**
   - Item 2: "The operator read that log once ... at about 02:20 ... Nothing was reported".
   - Item 8: "(the operator's statement)" stands after the last sentence only.
   - "Where the numbers come from": fetched "after the last session had ended". The received files' times are consistent with this (inferred).
   - Correction: mark each one.
   - No number.
3. **Item 7 understates what the session record lacks.**
   - `sessions.jsonl` has no end times and no pypardiso or mkl versions, although the pre-specification ("Host and budget") and runbook section 8 say these are recorded.
   - The two versions are on record only for session 1 (`check_stamp.log`) and session 4 (`verdict.json`). Session 3, which solved the development's evaluation, rests on the pins alone (inferred).
   - Correction: say so in item 7 and in "Host".
   - No number.
4. **"The records" overstates `f21_records.py`.**
   - It compares `return/` with the repository's own `return_files.sha256`, never with the received files. The claim is still true: I checked against the received files and the operator's list.
   - The training records hold 14 hashes, not "the stamped hashes".
   - The README line "against the hashes as received" has the first fault.
   - Correction: reword both.
   - No number.
5. **README: `f21_resolve.py` re-solves "every pair".**
   - It covers the condensed reading only.
   - `_member` reads `curveD_exact_err` and `curveD_exact_solves`, which raw rows lack, so a raw key would fail with a KeyError (by reading the code; not run).
   - Correction: "every pair of the judged (condensed) reading"; refuse raw keys, or skip the exact value for them.
   - No number.
6. **`f21_resolve collect` cannot show a disagreement of finiteness.**
   - Pairs that are finite on one side only, or do not converge here, are only counted under `not_finite_here_or_returned`.
   - `f21_write_verdict.py` prints neither that count nor `complete`, and there is no threshold, so the item cannot fail.
   - The gap is latent now, since no row is infinite.
   - Correction: count such a pair as a disagreement, print it and `complete`, and state the threshold by which agreement is read.
   - No number.
7. **`sessions.jsonl` names the hosted-notebook product in every line, in the value as well as the field name** (8 occurrences in 4 lines).
   - `nvidia_smi` names a vendor tool.
   - The document says only that each line "names the release of the runtime's image".
   - Editing the file would break the byte-for-byte copy, so the owner should decide whether to publish it as it is. The document should then say plainly that this file names the host's product in each line.
   - GPU and processor model names are hardware identifiers; I see no need to remove them.
   - No number.
8. **Exploratory overstatements.**
   - "The error is one-sided": negative in 16.5%, 13.8% and 14.7% of the pairs.
   - "no smaller than one run's error, 0.86%": below seed 7's 0.934%.
   - "larger for thin plates and for low preloads": rank correlations of -0.34 and -0.38, after the fact, among ten looks without correction. The probe's README says so; the document does not.
   - "The spread still ranks the largest errors high": two pairs, and the 0.984 of the three seeds is the same two pairs each time.
   - Correction: "mostly positive"; "about as large as"; carry the caveat; "the two pairs above 5%".
   - No number of the verdict.
9. **"By level: the error grows towards the top" is not monotone.**
   - Seed 6: 0.71% at the lowest level, then 0.49%.
   - Seed 7: 0.90% at 0.375, then 0.78% at 0.5.
   - Correction: "is largest at the top level".
   - No number.

## Missing

- **"Not recomputed" should say what else the absent prediction files leave unverified.** Besides the end rotation and the ring's rotation, every other reported or exploratory quantity depends on the whole field and cannot be checked here: the gap, the moment and ring rotation at the same device rotation, the bolt forces, the displacements, and the contact and plastic zones.
- **The `condense.json` check is not used.** Its readings, written in float32 on the A100 in session 3, agree with the evaluation's float64 readings within 1.8e-7, and its energies agree with the rows within 2.6e-7. This is the only link between the prediction step and the evaluation that the returned files allow.
- **An unlisted departure.**
  - The host check took 9.5 minutes against the runbook's "should take a few minutes".
  - It was not reported, under the same rule as item 3.
  - It touches nothing.
- **The task file was dated 2 minutes 36 seconds after the commit and 2 minutes 5 seconds after the tag.**
  - In that interval the operator read the commit back, checked the hashes, ran `write-config`, made the archive and wrote the task file.
  - This is possible with a prepared script (inferred), but rests on the operator's record alone. The document could say how it was done.

## Smaller points

- Session 4 is given as 1.32 h (79.3 min) and also as "79.6 minutes" (from `status.json`). The queue's clock started about 17 s earlier (inferred).
- The start of seed 6's first cycle is 09:25:08 in the log and 09:25:09 in `attempts.log`. Both appear in the document.
- "Ten members were solved at a time" is inferred from the workers and the log, not recorded.
- The task file's `needs` are weaker than the runbook's order. This had no effect.
- `f21_redraw_sample.py` hard-codes the seed and the count, and calls `family.sample` directly rather than through the sample configuration.
- The runbook gives the recomputation to the operator; the document says the author made it.
- The table of the other quantities gives the pair count only in its caption.

## Not checked

- **Anything that needs the prediction files or the state files:**
  - the readings of the fields;
  - the condensation's search;
  - the networks;
  - the quantities that depend on the whole field.

  The trainings were not repeated.
- **Facts I could not see:**
  - the dates of the commit and the tag;
  - the store's date of the task file;
  - the operator's actions before the first session, including the 148-file archive;
  - what the operator read during the run;
  - when the operator fetched the files.
- **The development's rows were not re-solved.**
- **The full test suite was not run;** I ran only `test_english_only.py`.
- **`resolve.json`, and the author's last table and paragraph,** do not exist yet.

## The auditor's scripts

- `stats_from_rows.py`: the verdict and every statistic of `verdict.json` from the rows; the rows' internal consistency; `condense.json` against the rows.
- `resolve_pairs.py`: exports, labels and the two solves for chosen pairs, with my own driver and first-order formula; resumable.
- `summarise_resolve.py`: a summary of those solves, and the author's per-pair files checked against the rows.
- `check_records.py`: the kept copy, the stamp, the configuration, the sample drawn again, the trainings and the hash chain, the order in time, the sessions.
- `doc_tables_check.py`: the document's generated tables re-derived cell by cell.
- `exploratory_check.py`: the document's exploratory numbers.
- `privacy_scan.py`: the private strings in many encodings, e-mail addresses, folder paths and names, in the 103 paths of the commit.

---

**What was done after round 1 (the author)**

Errors:
1. Done. "What it does not show" now gives the list of the pre-specification item by item, with the two items that were missing (another theory than deformation theory; that the recipe was chosen on members seen) and the 3% to 8% below the tested splices, and after it what the author adds.
2. Done. The fetching of the files is marked as the operator's statement; in item 2 of "Differences from the runbook" the reading at about 02:20 is given as the operator's own account; item 8 says at its head that everything after its first sentence is the operator's own account.
3. Done. Item 7 now says that `sessions.jsonl` holds no end of a session and not the versions of pypardiso and mkl, where those two versions are on record (sessions 1 and 4), and what stands for sessions 2 and 3 (the task file names both by version, and the evaluation records its solver). "Host" and the part "Numbers" say the same.
4. Done. "The records" now says that the script compares `return/` with `return_files.sha256` and does not see the files as received, that the first command and the verdict step recorded the 48 hashes, and that each training cycle recorded the hashes of 14 files of its code. The README's line reads "against its list of hashes".
5. Done. The README and `records/G-F2.1/README.md` say "every pair of the judged reading". `_member` of `audit/f21_resolve.py` now makes the search only where the row holds an exact value, so that a key of the raw reading no longer fails; the author has not run it with such a key.
6. Done. `collect` now counts as a disagreement a pair whose value is finite on one side only, and a pair that differs by more than a threshold (1e-9, absolute for the two errors and relative for the three other quantities; written after the first pairs had been seen to agree to about 1e-13, which the script and the document say). It writes the pairs that disagree and whether every key is complete, and ends with the exit code 1 otherwise. `audit/f21_write_verdict.py` prints both and the thresholds.
7. Done as far as the author can. "The records as kept" now says plainly that each line of `sessions.jsonl` names the product of the hosted runtime, in the name and in the value of one field, and holds the output line of the GPU vendor's tool, and that the session record of the development in the stamp's commit has the same fields. The file is kept as received. Whether it is published so is the owner's decision, to whom the author has put it.
8. Done. "mostly of one sign"; "about as large as one run's error: 0.86% in the median, against 0.80% to 0.93% for the runs"; the two rank correlations carry "two of ten such looks made after the fact, five parameters and two statistics, without a correction" and "tends to be"; the sentence on the spread says that the two pairs are the same two in every seed and that two pairs show little.
9. Done. "is largest at the top of the device range", with "Between the two it does not rise at every level".

Missing:
- "Not recomputed" is rewritten as "Not recomputed from the fields" and "Not solved again", and names the readings that rest on the evaluation alone (the bolt forces, the displacements, the contact and plastic zones).
- The check of `condense.json` against the rows is now made: a new script, `audit/f21_readings.py`, with its record `records/G-F2.1/audit/readings.json`, a table in the part "Numbers" and an item under "The recomputation". It also computes the judged value and the gate's two statistics again from the prediction step's readings. The author had read `condense.json` for its amplitudes only and had not seen that it holds the three readings of every field of the sample.
- The 9.5 minutes of the host check are added to item 3 of "Differences from the runbook".
- "Before the first session" now says that the steps were made by one script prepared before the push, which is how the task file could be dated two and a half minutes after the commit.

Smaller points:
- The 79.6 minutes are now given as the queue's own count.
- The text gives the start of seed 6's first cycle as the queue's log has it (09:25:08); the table of the training runs says that its times are those of the run's own log, which can lie a second later.
- "ten members were solved at a time" now reads "it ran with ten worker processes".
- The task file's `needs` are left as they are; they had no effect.
- `audit/f21_redraw_sample.py` now compares its seed, number and prefix with the returned configuration file and says that the gate draws through `f2/data.py` `members`, which calls the same function.
- "The recomputation" says that the pre-specification gives the recomputation of the statistics to the author and the runbook to the operator.
- The table of the other quantities is left with the pair count in its caption.

---

**Round 2, as delivered**

# Independent audit of the verdict of gate G-F2.1: round 2

Report of the independent auditor to the author, 29 November 2026.

What I audited:
- the corrected commit `repo_proposed2/` (106 changed paths against the stamp: 105 added, 1 modified);
- the changes since round 1 (`round2_changes.diff`, ten files);
- the author's 30 per-pair files of `audit/f21_resolve.py`;
- the author's notes on round 1.

I changed none of the audited files, pushed nothing and sent nothing. My numbers were made with Python 3.13.18, numpy 2.5.3 and scipy 1.18.1.

## Conclusion

- **The verdict holds.**
- **The corrections.** Twelve of my round 1 points (eight of the nine errors, three of the four points under "Missing", and the smaller points) are corrected as the author's notes say, and the new wording says only what the records support. Three are not quite right: the description of `return_files.sha256` (error 1 below, carried from my errors 2 and 4 of round 1), and two that are flagged under Missing.
- **The readings check.** `audit/f21_readings.py` is right. Its record follows from the returned files; my own code gives the same numbers to the last digit printed. Its central claim is supported. Two sentences about it need a small correction (errors 3 and 4).
- **The re-solve record.** `resolve.json` follows exactly from the author's 30 per-pair files. Its member rule is kept, and its thresholds and its rule for a disagreement are what the script does.
- **The generated part.** It matches its generator, and every author script that I ran reproduces its stored output byte for byte.
- **Nothing that I checked was broken by the corrections.**
- **Five errors**, all of wording or marking. None touches a number of the verdict.

## Verified

**The transcription of round 1.** `REPORT_round1.md` agrees with the report I returned in the parts I compared word for word: the title and heading, the conclusion, Verified items 1 and 2, all nine errors, Missing and Smaller points. I found no differing word, and none of the distinctive numbers I searched for differs.

**The corrections, against `round2_changes.diff`**

Round 1 errors:
1. **"What it does not show"** now gives the pre-specification's list item by item, with deformation theory, the recipe chosen on members seen, and the 3% to 8% below the tested splices. Correct. (The "about 0.011 rad" of the loading is left out; harmless.)
2. **The operator's statements.**
   - The 02:20 reading is now given as the operator's own account.
   - Item 8 now says at its head that everything after its first sentence is the operator's account.
   - The fetching of the files is now marked as the operator's statement.

   All correct. The sentence on the fetching carries a new fault (error 1 below).
3. **Item 7 and "Host"** now say that `sessions.jsonl` has no end of a session and no pypardiso or mkl versions, that those two versions are on record for sessions 1 and 4 only, and what stands for sessions 2 and 3: the task file's pins, and the PARDISO recorded by the development's evaluation. Each statement is true.
4. **"The records".** It now says the script compares `return/` with `return_files.sha256` and does not see the files as received; that the host's first command and the verdict step recorded the 48 hashes; and that each cycle recorded 14 hashes. All true. The README line now reads "against its list of hashes".
5. **The re-solve of raw pairs.**
   - Both READMEs now say "every pair of the judged reading".
   - `_member` now makes the exact search only where the row holds an exact value.
   - The author had not run it with a raw key, so I did: `_member` with the key `5|raw` on `gate_0060`, in a scratch copy of the work folder. It ran without error, wrote seven pairs without exact values, and agreed with the rows within 1.7e-14.
6. **`collect` now counts a disagreement.** It counts a pair that is finite on one side only, a solve that did not converge here, and a difference above 1e-9 (absolute for the two errors, relative for the other quantities). It writes the pairs that disagree and whether each key is complete, and it exits with code 1 otherwise. `f21_write_verdict.py` prints the count, the completeness and the thresholds. I read the code: it does what its text and the document say. The thresholds were set after the differences had been seen, and the document says so.
7. **`sessions.jsonl`.** "The records as kept" now says plainly that each line names the product, in a field name and its value, and holds the output line of the GPU vendor's tool. The development's session record in the stamp does have the same fields. Whether to publish the file is left to the owner, as it should be.
8. **The exploratory wordings.** Each new wording matches `after.json`, and the caveat on the ten looks is now carried:
   - "mostly of one sign";
   - "0.86% ... against 0.80% to 0.93% for the runs";
   - "the same two in every seed; two pairs show little";
   - "tends to be ... two of ten such looks".
9. **By level.** "Is largest at the top of the device range ... does not rise at every level": correct.

Round 1 Missing and smaller points:
- **"Not recomputed"** is now split into "Not recomputed from the fields" and "Not solved again". It names the readings that rest on the evaluation alone; true.
- **The host check's 9.5 minutes** are now in item 3. The "6.9 of them were its evaluations" is right: `smoke.json` gives 415.0 s for its evaluations.
- **"Before the first session"** adds that the steps were made by one script prepared before the push. It stands under the heading that marks the operator's record, which is the right marking.
- **The smaller points:**
  - the queue's own count of 79.6 minutes is now so labelled;
  - seed 6's start is 09:25:08 in the text, with a note under the training table;
  - "it ran with ten worker processes";
  - the recomputation's roles are given;
  - `f21_redraw_sample.py` now compares its seed, count and prefix with the returned configuration (true in `redraw.json`).

**The readings check** (my own `readings_check.py`)

- For all 2,688 pairs I compared the three readings, the level's rotation and the energy in `condense.json` with the rows, and computed the judged value from the prediction step's moment and ring rotation at the row's reference point.
- My largest differences equal those in `readings.json` for every key:
  - end rotation equal in all 448 pairs of each key;
  - moment at most 1.8e-7, ring rotation at most 1.4e-7, level's rotation 6.9e-8, energy at most 2.6e-7 (relative);
  - judged value at most 2.3e-7 (absolute).
- The statistics from those readings are 0.83725% and 1.92198% in the median over the seeds, against 0.83724% and 1.92198% from the rows. Each `condense.json` has the SHA-256 that its prediction record names.
- The stamped `f2/train.py` (`predict`) computes the readings of `condense.json` from the same field arrays that it saves to `preds.npz` and `preds_condensed.npz`. So the claim that the check ties the readings to the fields the prediction step wrote is supported. The energy, which depends on the whole field, also agrees within 2.6e-7.

**The re-solve and `resolve.json`** (my own `check_resolve_json.py`)

- **The member rule.** The ten members follow from the rule: the eight drawn with `default_rng(20261128)`, and `gate_0003` and `gate_0002` as the two with the largest error.
- **Completeness.** Each of the three keys holds the ten members and 70 pairs, all compared, all with the exact value.
- **What I recomputed from the 30 files and the rows,** per key: the largest relative differences of the level's rotation, the predicted moment, and the reference moment and ring rotation; the largest absolute differences of the judged and exact values (taken from the rows, not from the files' copies); the counts of differing iterations and solves; and the hours. Every one equals `resolve.json`.
- **What the files show.** No pair disagrees, and every file's copy of the returned values is the row's.
- **The document's figures** follow from this:
  - "within 7e-14" (largest 6.6e-14);
  - "within 6e-14" (5.5e-14);
  - "within 7e-14" for the exact value (6.5e-14);
  - "9e-13" for the labels (8.4e-13);
  - nine of ten members with the host's iterations;
  - 5.6 hours (2.04 + 1.96 + 1.58).

**The generated part and the author's scripts on `repo_proposed2`**

- `f21_write_verdict.py --check` holds.
- These reproduce their stored outputs byte for byte: `f21_records.py` (48 of 48 checks hold), `f21_redraw_sample.py`, `f21_readings.py`, `f21_resolve.py collect` (run on the 30 per-pair files), `recompute.py`, `first_order.py estimate` for all six keys, and `after.py`.
- My `doc_tables_check.py` on the corrected document re-derives the same 438 cells, with no mismatch.

**What the corrections could have broken**

- Only the ten listed files changed between the exports.
- Line ends are LF only, and there is no em or en dash or American spelling in the changed lines.
- No `__pycache__` folder appears in any export.
- `privacy_scan.py`, rewritten, on the 106 paths:
  - no private string in any of its forms;
  - no e-mail address and no folder path;
  - names only in the places reported in round 1: the product in `sessions.jsonl` (8 occurrences), and GPU and processor vendors in the hardware fields and the tables.
- One mark `[[...]]` is left, as intended. The README and the document agree.

## Errors

1. **`return_files.sha256` is called the operator's list.**
   - Where: "Where the numbers come from" ("`records/G-F2.1/return_files.sha256` is that list") and `records/G-F2.1/README.md` ("is the list of their SHA-256 that the operator wrote then").
   - What the records say: the operator's file has a `./` before each path; `return_files.sha256` has the same hashes and paths without it. The two files differ from the first line on.
   - Correction: "is that list with the leading `./` of each path removed".
   - No number.
2. **The member rule's date is the author's word, unmarked.**
   - Where: "The recomputation", the re-solve item: "eight drawn by a rule that was written before any of them was solved".
   - Only the script's own text says this, and no record dates it.
   - Correction: add "(the author's statement)", as for the dates of the scripts.
   - No number.
3. **"The evaluation read the same numbers from the prediction files."**
   - Where: "The recomputation", the readings item.
   - The evaluation computed the readings from the fields in the prediction files with the reference code, in float64. The prediction step computed its own from the same fields with its own code before saving them.
   - The end rotation being "the same to the last bit" is expected, because it is one stored number of the field, not a second reading.
   - Correction: "computed the same numbers from the fields of the prediction files", and say that the end rotation is the same stored number.
   - No number.
4. **What the readings check still does not show is incomplete.**
   - Where: the same item. It says only that the check "does not show that those fields are what the networks give".
   - It should also say two things. Both records were written on the host by the gate's own code, so the check is internal to the host and needs nothing from outside it. And the judged value "from the prediction step's readings" uses the evaluation's own reference solve, so it tests the readings and not that solve.
   - Correction: add both.
   - No number.
5. **"Nothing was solved twice" (`ROUND2.md`, not the document).**
   - `pairs_1.log` ends with 11 of 30 files. `pairs_2.log` begins "19 ... to solve, 11 there already", and its first two files (`gate_0002` and `gate_0003`, seed 6) finish 1,103 s later.
   - So the work in progress at the restart was lost and solved again from the start. No pair was counted twice, and the document's 5.6 hours count each solve once.
   - If the document ever says this, "nothing was counted twice" is the accurate form.
   - No number.

## Missing

- **The positive side of the readings check.** The document could say that the energies, which depend on the whole field, agree within 2.6e-7, so the check covers more than the three readings. This is optional.
- **The test of a raw key.** The note on point 5 says the author has not run `_member` with a raw key. My run above shows it works; the author may cite it or run it.

## Smaller points

- `readings.json` and `resolve.json`, like the author's other JSON records, end without a newline at the end of the file. This is consistent; mentioned only for completeness.
- The list of the pre-specification in "What it does not show" drops "a rotation of the measuring ring of about 0.011 rad" from the loading item.

## Not checked

- Everything that needs the prediction files or the state files, as in round 1.
- The four new statements that rest on the operator's or the author's word:
  - the steps were made by one script prepared before the push;
  - the operator's reading at 02:20;
  - the dates of the scripts;
  - the member rule's date.
- The full test suite. The commit still changes no test and no stamped file.
- `f21_resolve.py collect` with a raw key in the work folder: I ran only `_member` for one member and one raw key.

## Scripts changed or added in this round

- `privacy_scan.py`, changed:
  - The words that it counts and the folder patterns that it reports are now read from a words file given as an argument, which is not filed. The script holds no name, private string or literal folder path; my scan of all nine scripts finds none.
  - It also searches ROT13, doubled backslashes, forward slashes and JSON escapes, and reports carriage returns and bytes outside ASCII.
  - Its usage now takes five arguments.
- `readings_check.py`, new: the readings of `condense.json` against the rows, and the judged value and the gate's statistics from those readings, compared with `readings.json`.
- `check_resolve_json.py`, new: `resolve.json` recomputed from the author's per-pair files and the rows, and the member rule drawn again.
- The other six scripts are unchanged. The raw-key test driver stays in `scratch/` and is not filed.

---

**What was done after round 2 (the author)**

Errors:
1. Corrected as proposed, in the document ("Where the numbers come from") and in `records/G-F2.1/README.md`: `return_files.sha256` is the operator's list with the leading `./` of each path removed.
2. Corrected as proposed: the item now reads "(the author's statement; only the script's own text says so)".
3. Corrected. The item now says that the prediction step computed its readings before it saved the field, that the evaluation computed the same quantities from the fields of the prediction files with the reference code, and that the end rotation is one stored number of the field. The author read `f2/train.py` (`predict`), `f2/model.py` (`readings`) and `f2/evaluate.py` (`metrics`) for it. The header of `audit/f21_readings.py` and the sentence above the table of the readings in the part "Numbers", which `audit/f21_write_verdict.py` writes, say the same. No line of code of `audit/f21_readings.py` was changed, and it writes the stored `readings.json` byte for byte.
4. Corrected as proposed: the item and the header of the script now say that both records were written on the host by the gate's own code, and that the judged value computed there takes its reference point from the evaluation's own solve.
5. The auditor is right. `ROUND2.md` was the author's note to the auditor for the round and is not filed. The two members in work when the machine restarted were solved again from their start; no file was written twice and no solve is counted twice. `records/G-F2.1/README.md` now says so, and that the hours count the solves of the files that were kept.

Missing:
- The energy: the item now says that it depends on the whole field.
- The raw key: left as it is. The auditor's run, of one member with one key of the raw reading, is the only one. The document and the two READMEs claim the judged reading only.

Smaller points:
- The JSON records are left without a newline at their end.
- The rotation of about 0.011 rad is restored in the first list of "What it does not show".

Beyond the auditor's points:
- `records/G-F2.1/README.md` described the two kinds of `condense.json` as the amplitudes of the condensed reading. They also hold the readings and the energy of each field, which is what `audit/f21_readings.py` reads; the description now says so.
- The item on the readings now gives the unit of an absolute difference of an error, as the part "Numbers" does.
- The author filed the two plans of the pairs that the auditor's `resolve_pairs.py` reads, `plan.json` and `plan2.json`, beside the auditor's scripts, as the auditor wrote them in its working folder, so that the 30 pairs are on record.
