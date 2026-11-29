# Gate G-F2.1: verdict

**Verdict: PASS.** C1 and C2 hold. In the median over the three seeds, the median error of the sample is 0.837% against a line of 5%, and its 90th percentile is 1.922% against a line of 10%. Each of the three seeds finished both cycles and has finite predictions on the sample. The exact value, which is reported and not judged, lies on the same side of both lines: 0.873% and 1.970%.

**What was pre-specified**
- `docs/PRESPEC_G-F2.1.md`, configuration SHA-256 `c600a0b2406a5990c67c7893884ac1d985d11439f9285c7a8dde1aa6328f6848`.
- The stamp is commit `d2272fd`, dated 17:31:47 GMT on 25 November 2026 in the repository's history. The tag `prereg-f21`, made at 17:32:18 GMT the same day, points to it. The code is pinned file by file in `docs/G-F2.1_code.sha256` (48 files: 45 of the code and the three coupon curves).
- The seed of the sample is 20261125. The stamp's commit carries the same day, 25 November 2026, in UTC.
- The commands are those of `RUNBOOK_F21.md`. They were run by the queue of the host, a notebook outside the stamp, from the task file `records/G-F2.1/TASK.json` and from a code archive of the stamp's commit (SHA-256 `975ef10787d5a1171f726fb4e09ef8966300a114fee4cce791c685da4da20e7c`, which the task file and the queue's record name).

**Where the numbers come from**
- **The returned records**: the 80 files, 8,641,613 bytes, that the queue copied to the task's folder in the shared store. The operator fetched them on 28 November 2026, after the last session had ended, and listed their SHA-256 then (the operator's statement). `records/G-F2.1/return_files.sha256` is that list with the leading `./` of each path removed, and `records/G-F2.1/return/` holds the files byte for byte.
- **The verdict and every metric** come from `records/verdict.json` (SHA-256 `8d9193a42157ab039c785485c4244d446739310830023df92e0b701120e0bf81`) and `runs_gate/evaluation_seeds_5_6_7.json` (SHA-256 `0ee80ed5e709d9508410dccc53f340765250a0af0fb716e71b47c11318a6212e`) of the returned records, which the stamped commands `verdict` and `evaluate` wrote on the host.
- **Not in the repository**: the state files, the prediction files and the archives of the three data folders. They stay in the shared store, as section 8 of the runbook provides; the records hold their SHA-256.
- **The author's checks** (`audit/f21_records.py`, `audit/f21_redraw_sample.py`, `audit/f21_resolve.py` and `audit/f21_readings.py`, not under the stamp, and the two probes of the stamp's commit, `probes/f21_recompute/recompute.py` and `probes/f21_first_order/first_order.py`). The four audit scripts were written on 28 and 29 November 2026, after the run had ended and its verdict was known, the last of them on a point of the independent audit (the author's statement; no record dates them). Their outputs are in `records/G-F2.1/audit/`. What they cover is stated under "The recomputation" below.
- **The tables** at the end are generated from those records by `audit/f21_write_verdict.py`, written after the run.

**Independent audit.** A separate agent that wrote none of the code, the records or this document audited the returned files as received and the proposed commit before the push, in two rounds on 28 and 29 November 2026. With code of its own it computed the verdict from the returned rows and found it equal to the verdict file in the 384 values that it compared. It solved the reference side of 30 pairs again, on nine members of which seven are not among the author's ten, from exports and labels made with its own driver on the stamped library, and found the judged value within 5e-14 of the rows. It checked the run against the pre-specification and the runbook, this document with its tables, the author's checks and the kept copy. It found that the verdict holds, and it found no wrong number among the 438 table cells and the numbers of the text that it derived again. The nine errors of its first round and its list of what was missing concerned statements of this document and of the README, and the author's script for the second solve, whose last step could not have reported a disagreement. One of its points led to a check that the author had not made, of the readings that the prediction step recorded (`audit/f21_readings.py`). Its second round read the corrected state, with that check added and the author's second solve finished. It derived the records of both again with code of its own, and found the corrections right but for one sentence, on the list of the hashes, and two smaller points. It found five errors of wording or marking: that sentence, three in the two new items of "The recomputation", and one in the author's instructions for the round. They were corrected. The auditor has not seen what was changed after that round; the header of the file of its reports lists it. Its reports are in `docs/reviews/audit_report_G-F2.1_2026-11-29.md`, each followed by the author's notes on what was done, and its scripts in `audit/independent/G-F2.1/`.

## Run record

Times are GMT. The tables of the sessions, the steps and the training runs are in the part "Numbers".

**Host** (`sessions.jsonl`, `logs/check_stamp.log`)
- A hosted notebook runtime with one GPU, in four sessions that a helper started.
- Sessions 1, 2 and 4: the runtime of the development, an NVIDIA RTX PRO 6000 with 95 GiB and 48 processors, of which the queue gave 24 to worker processes.
- Session 3: an NVIDIA A100 with 80 GB and 12 processors, of which the queue gave ten to worker processes. The task accepts this model, as the pre-specification provides ("Host and budget").
- In every session: Python 3.13.16, torch 2.14.1 with CUDA 13.0, numpy 2.4.6 and scipy 1.16.3, the versions of the development. The task's first command printed pypardiso 0.4.7 and mkl 2026.2.1 in session 1, and the verdict step recorded the same two versions in session 4; the queue's record of the sessions does not hold them (difference 7 below). Every label and both evaluations record PARDISO as the linear solver.

**Before the first session** (section 0 of the runbook; the operator's record, which is not in the repository)
- The operator read the stamp's commit back from the repository on 25 November 2026, after the owner had pushed it. On an export of the commit the 48 pinned files matched their hashes, and `write-config` printed the configuration hash of the pre-specification.
- The day of the commit in UTC, 20261125, and the seed were reported to the owner before the first session.
- The code archive was made from the commit with `git archive`, restricted to the folders that section 0c of the runbook lists: 148 files, 1,413,120 bytes.
- These steps were made by one script, prepared before the push, which ended with the archive and the task file; the store dates the task file two and a half minutes after the commit.
- The task file lists the 17 steps of sections 1 to 7, the three seeds trained one after another, and the three accepted GPU models. For the RTX PRO 6000 and the H100 no timing of three runs together existed, and the A100 had not met the rule; the trainings were therefore one after another on every model.

**Session 1** (25 November 18:28:08, to 26 November 14:13:56)
- The first command, at 18:28:17, found the code to be the stamped code: it printed `stamped code: yes`, the configuration hash, the 48 hashes of the stamped list and `linear solver: pardiso`.
- The host check ran from 18:28:17 to 18:37:49 on a reduced configuration with a sample of two drawn with the day 20260102: 19 of 19 checks held, and its three stages ended with the exit code 0.
- The members of the development were exported, labelled and checked from 18:37:49 to 18:48:12, and the 32 further training members were exported by 18:49:39.
- **The sample was drawn at 18:49:39**, 78 minutes after the stamp's commit and before any training: `data_gate/sample.json` was written then, before the first member was exported, with the seed, the configuration hash and a hash of the 64 drawn members. The members were labelled from 18:51:36 and their labels checked by 19:01:32. Every preload was on target and every label converged at the seven levels.
- Seed 5 was trained through both cycles, from 19:01:32 to 04:36:25 and from 04:36:26 to 09:25:08 on 26 November.
- The first cycle of seed 6 started at 09:25:08 and was paused after epoch 200 at 14:13:56, when the session's time was used.

**Session 2** (26 November 17:44:51, to 27 November 13:30:13)
- The first cycle of seed 6 was started again at 17:45:44, resumed after epoch 200, and ended at 22:34:11. Its second cycle ran from 22:34:13 to 03:24:01 on 27 November.
- The first cycle of seed 7 ran from 03:24:02 to 13:01:46. Its second cycle started at 13:01:47 and was paused after epoch 15 at 13:30:13, when the session's time was used.

**Session 3** (27 November 14:19:28, to 28 November 03:12:28), on the A100 runtime
- The second cycle of seed 7 was started again at 14:22:20, resumed after epoch 15, and ended at 00:02:38 on 28 November. Every training of the gate had then ended.
- The three seeds predicted the sample from 00:02:42 to 00:22:30 (397 s, 403 s and 374 s).
- The 31 members of the development were evaluated from 00:22:31 to 03:12:28 with ten worker processes.
- The evaluation of the sample was not started in this session. The queue starts it only in a session that has eight hours left, because it does not resume, and about seven hours were left of the session's twenty.

**Session 4** (28 November 09:26:59 to 10:46:18)
- The sample was evaluated once, from 09:28:32 to 10:46:17, with 24 worker processes.
- The verdict was written at 10:46:18: PASS, complete, no failed and no waiting seed.

**The training runs**
- Each of the six cycles ended with the status `finished`: 400 epochs and 51,200 steps in a first cycle, 160 epochs and 25,600 steps in a second. No run stopped on a non-finite value.
- The hours of training, as the sum of the epochs' seconds: 9.48 and 4.74 for seed 5, 9.52 and 4.76 for seed 6, 9.53 and 9.97 for seed 7; 48.0 hours in all.
- Two cycles were paused by the end of a session and resumed in the next: the first cycle of seed 6 after epoch 200, on the same GPU model, and the second cycle of seed 7 after epoch 15, on the other. Seed 7's second cycle took 107.0 s an epoch in the median on the RTX PRO 6000 and 234.8 s on the A100.
- The cap on the encoder's gradient acted on 1,807, 1,123 and 1,377 steps of the three first cycles and on 1,528, 565 and 820 steps of the three second cycles.
- The peak memory of the process that ended a run was 6.20 GiB in a first cycle and 7.42 to 7.47 GiB in a second.

**The queue**: its last record gives the outcome `complete`, the 17 steps of the task file done, and no failed or blocked step. The logs hold 19 starts for the 17 steps: the two cycles that the end of a session paused were started twice, and every other step once. No step was started again after an error. No stop of the runbook occurred, and no stop condition of the pre-specification applied.

## Differences from the runbook

None of them changes a line, a criterion, a reading, a level, a seed or a setting of the recipe.

1. **Four sessions on two runtimes, where the estimate was about 47 hours in three sessions on the development's runtime.** The four sessions lasted 19.76, 19.76, 12.88 and 1.32 hours from their start to their last record, 53.7 hours together. The third session ran on the A100 runtime, which is 2.2 times slower in training and has a quarter of the processors. The pre-specification allows the sessions of a task to differ in the GPU model and rests no claim on it. What followed from it:
   - The second cycle of seed 7 was trained on two GPU models, 15 epochs on the RTX PRO 6000 and 145 on the A100. The run's own record and the verdict file name the GPU on which the run started and not the second one. The queue's record of the sessions and the epochs' seconds are the account.
   - The predictions on the sample of all three seeds were made on the A100.
   - The evaluation of the development's members took 2.83 hours with ten worker processes. The runbook estimates half an hour on the development's runtime and about two and a half times as long on a runtime of this kind, which is about 1.25 hours; the factor was taken from the number of worker processes alone, without a timing, as the pre-specification says.
   - The evaluation of the sample therefore waited for a fourth session, where it took 1.30 hours against an estimate of two to three.
2. **Silences in the log of one step that were not reported.** The runbook has the operator report when the log of a running step shows no new line for half an hour; the session is then ended by hand. The log of the evaluation of the development's members shows three such silences: 40.9 minutes before the line of its first member, and 30.8 and 30.5 minutes between the lines of its tenth and eleventh and of its twentieth and twenty-first members. The evaluation prints a line when a member is finished, it ran with ten worker processes, and the first ten members took 41 to 55 minutes each on this runtime. By the operator's own account, which no record in the repository holds, the operator read that log once while the step ran, at about 02:20 on 28 November, when its last line was a quarter of an hour old, and again after the step had ended; nothing was reported and the session was not ended. The step ended with the exit code 0 and all 31 members. In the evaluation of the sample the longest silence was 23.0 minutes.
3. **An output and a time that differ from the runbook's comments.** The runbook's comment says that a training prints a line every half minute or so. The logs hold one line an epoch: about 85 s apart in a first cycle and about 107 s in a second on the RTX PRO 6000, about 235 s on the A100, and up to 402 s for the first epoch after a start. The lines hold what the comment names, and they are the output of the development's training command, which the gate calls. The runbook's rule is to report an output that differs from a comment; the operator did not report this one during the run. Nor was it reported that the host check took 9.5 minutes, where the runbook says that it should take a few; 6.9 of them were its evaluations.
4. **The task file was not copied into the task's folder**, although section 8 of the runbook lists it among the returned files. The queue reads it from the folder that holds its notebook. `records/G-F2.1/TASK.json` is that file as the operator fetched it on 28 November 2026 (SHA-256 `8302e70e47c22d32709f5a9000555242728850a0bbf2a9118cc7641cf141f479`). The store dates it 17:34:23 GMT on 25 November 2026, before the first session; this is the operator's record, and nothing in the repository dates the file. The returned records agree with it: the queue's last record names its code archive and lists its 17 steps in their order, and every start of a step in the logs is its command for that step.
5. **The command of the host check** in the task file is `smoke --out host_check --workers 24`, without the `--device cuda` of the runbook's line. `cuda` is the default of that option, and the host check's record names the device `cuda`.
6. **The files of the predictions.** Section 8 of the runbook names five files "of each run and of each seed's predictions on the sample". A folder of predictions holds two of them, `history.json` and `condense.json`; the other three are written by a training only. No file that a command wrote is missing.
7. **The queue's record of each session.** Section 8 of the runbook lists it with the machine, the library versions, the times and the state of every step. `sessions.jsonl` holds a line for each session with the machine, the versions of Python, torch, numpy and scipy, and the start. It holds no end of a session, and not the versions of pypardiso and mkl: those are on record for session 1, whose first command printed them, and for session 4, in which the verdict step recorded them. For sessions 2 and 3 no record holds them: the task file names both by version for the queue to install, and the evaluation of the development's members, which solved in session 3, records PARDISO as its solver. The state of every step is in `status.json`, which each session overwrites: the returned one is the last session's. The logs name the session of every start of a step, and the ends of the sessions in this document are the last records of a step in each.
8. **What the operator read during the run.** The pre-specification names the progress files and the snapshots, which hold what the networks give on the members of the development. Everything else in this item is the operator's own account, which no record in the repository holds. At intervals of some hours the operator also read the queue's two records, the logs of the first five steps, the returned configuration, the record of the host check, the sample's record (its seed, its number of members and its hash, with no parameter), each finished cycle's record and its log of starts and stops, and the log of the evaluation of the development's members, and reported them to the owner. No decision was taken on any of it. Nothing of the predictions on the sample, of its evaluation or of the verdict was read before the verdict step had ended, and the sample's manifest and labels were not opened before then.

The records show no other departure (`records/G-F2.1/audit/records.json`).

**The records as kept.** `records/G-F2.1/return/` holds the 80 files as received, each with the bytes it had in the store; none was changed, left out or added. The author searched them for the names of the store, of its accounts and of the people who use it and for paths of the host outside the working folder, and found none. One file names the product of the hosted runtime: each of the four lines of `sessions.jsonl` holds it in the name and in the value of the field that gives the release of the runtime's image, and holds the output line of the GPU vendor's tool. The session record of the development, which the stamp's commit holds (`records/f2_dev/host/sessions.jsonl`), has the same fields. The file is kept as received.

## Verdict

**PASS, judged as pre-specified.**
- Judged: the three networks, seeds 5, 6 and 7, each trained through both cycles of the recipe without any reference solution, read after the amplitude condensation on the 64 members of the sample at seven levels, 448 pairs a seed.
- **C1** holds: the median error is 0.837%, 0.800% and 0.934% in the three seeds, and their median is 0.837%, against a line of 5%.
- **C2** holds: the 90th percentile is 1.922%, 1.632% and 1.969%, and their median is 1.922%, against a line of 10%.
- Each seed finished both cycles and has finite predictions on the sample. No pair has an infinite error, in either reading.
- No seed's own median or 90th percentile lies above its line. The largest error of a pair is 5.87%, 6.90% and 6.99% in the three seeds: no pair of the judged reading is above 10%.
- **The exact value** (reported, not judged): 0.873% and 1.970% as the medians over the seeds (seeds: 0.873%, 0.830%, 0.963% and 1.970%, 1.651%, 2.008%). Both lie on the same side of their lines as the judged values. A pair's judged and exact errors differ by 0.012 to 0.013 percentage points in the median and by at most 0.30.

**The recomputation**
- The author made the following checks on another machine, from the returned records: Linux, Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pypardiso 0.4.7 with mkl 2026.2.1, two processors. The host had Python 3.13.16, numpy 2.4.6 and scipy 1.16.3. The pre-specification gives the first of them to the author and the runbook to the operator.
  - **The verdict's statistics from the returned rows**, with `probes/f21_recompute/recompute.py`, which uses the standard library alone and shares no code with `f21/gate.py`: 47 of 47 values agree with the verdict file to within 1e-12 in relative terms, and the verdict is the same. The script was written before the stamp.
  - **Every statistic of the tables below that the verdict file also holds**, with the quantile of `audit/f21_write_verdict.py`: the same to within 1e-12.
  - **The judged value from each row's three readings and the labelled path**, with `probes/f21_first_order/first_order.py`: for all 2,688 rows of the three seeds and both readings the value computed again equals the row's exactly. This checks the first-order step and the slope of the cubic. It takes the reference solve at the predicted end rotation from the row.
  - **The sample drawn again from its seed**, with the stamped `f2/family.py`: the 320 parameters equal the returned manifest's exactly, and the hash of the draw is the one that the host recorded before it exported the first member.
  - **The records** (`audit/f21_records.py`, 48 checks, all of which hold). The files of `return/` have the hashes of `return_files.sha256`; the script does not see the files as they were received. The host's first command found the code to be the stamped code and printed the 48 hashes of the stamped list, and the verdict step recorded the same 48. Each training cycle recorded the hashes of 14 files of the code that it runs; they are those of the stamped list or of the configuration's pins. The returned configuration file has the stamped hash. The verdict read the two returned evaluation files, and these read the returned manifests and ledgers and the prediction files that each seed's record names. Each seed's predictions come from the final state of its second cycle, which started from the final state of its first. The sample was drawn after the stamp's commit and before the first training, every training had ended before the first prediction on the sample started, and the sample was evaluated once.
  - **The readings of the predicted fields, from two records** (`audit/f21_readings.py`). The prediction step computed, in float32, the end rotation, the moment, the rotation of the measuring ring and the energy of every field of the sample before it saved the field, and wrote them into `condense.json`, a file that its record names by its hash. The evaluation computed the same quantities from the fields of the prediction files, with the reference code and in float64. For all 2,688 pairs of the three seeds and both readings the end rotation is the same to the last bit, as is expected of one stored number of the field; the moment and the rotation of the measuring ring agree to within 2e-7 in relative terms, and the energy, which depends on the whole field, to within 3e-7. The judged value computed from the prediction step's moment and rotation of the measuring ring, with the reference point of the row, differs from the row's by at most 3e-7 in absolute terms (here and in the next item an error is a fraction, so that 1e-2 is one percentage point), and the gate's two statistics computed from those values are 0.837% and 1.922%, as judged. This ties the numbers through which a field enters the judged value to the fields that the prediction step wrote. It does not show that those fields are what the networks give. Both records were written on the host by the gate's own code, so that the check stays inside the host's computation. And the judged value computed here takes its reference point from the evaluation's own solve, so that it tests the readings and not that solve.
  - **The reference side of the judged value, solved again** (`audit/f21_resolve.py`) for ten members of the sample: eight drawn by a rule that was written before any of them was solved (the author's statement; only the script's own text says so), and the two with the largest error. Their exports and labels were made again on the author's machine with the stamped code. The files are not the host's byte for byte, which is expected of another machine; the labelled readings at the seven levels agree with the returned ones to within 9e-13 in relative terms, and nine of the ten members took the host's numbers of iterations at every level. For the 210 pairs of these members in the three seeds, in the judged reading: the predicted moment computed from the row's end rotation is the row's exactly; the reference solve at that end rotation gives the row's moment and rotation of the measuring ring to within 7e-14 in relative terms; the judged value agrees to within 6e-14 in absolute terms and the exact value to within 7e-14; every solve took the host's number of iterations, and every search the host's number of solves. The script uses the stamped reference code, as the gate did: it checks the host's computation of these pairs, on another machine and under other versions of numpy and scipy, and not that code.
- **Not recomputed from the fields**: anything that needs the prediction files or the state files, which stay in the shared store and which the author has not read. The end rotation, the moment, the rotation of the measuring ring and the energy of a predicted field are on record twice and agree (above); that the fields are what the networks give is not checked by anything here. The other readings of a field, which the prediction step did not record, rest on the evaluation alone: the bolt forces, the displacements and the contact and plastic zones.
- **Not solved again**: the reference side of the pairs of the other 54 members, of the raw reading, and of the development's members.
- The trainings were not repeated.

## What this means

**As fixed in advance (PASS).** On 64 splices of the family drawn after the stamp, the surrogate, trained three times without any reference solution, gave the reference model's moment at the same rotation of the measuring ring within 0.84% in the median and 1.92% at the 90th percentile, each as the median over the three training runs.
- **Each run's own values**: 0.84%, 0.80% and 0.93% in the median, and 1.92%, 1.63% and 1.97% at the 90th percentile. No run missed a line.
- **The comparison is with the finite element model and not with tests**: the reference model of `docs/F2_preparation_note.md`, with a frictionless splice plane.
- **The family and its mesh**: bolted flange-plate splices of circular hollow sections with five parameters drawn uniformly, the plate thickness (10 to 25 mm), the two edge distances of the bolts (55 to 75 mm each), the plate's yield stress (345 to 460 MPa) and the bolt preload (60 to 130 kN), on the family's mesh (called coarse in the code; 8,413 to 8,851 nodes a member), under bending raised once to the top of the member's device range.
- **The points are read after the amplitude condensation.** Read raw, the same three networks give 0.97%, 0.90% and 1.08% in the median and 2.54%, 2.14% and 2.54% at the 90th percentile; the medians over the runs are 0.97% and 2.54%. Their largest errors are 8.5%, 12.6% and 12.0%.
- **The largest error** is 6.99%, in seed 7, for `gate_0003` at the top level; the same pair has 5.87% and 6.90% in seeds 5 and 6. `gate_0003` has the thinnest plate of the sample, 10.13 mm.
- **Thin plates**: the seven members with a plate of at most 12.5 mm have 1.30%, 1.18% and 1.68% in the median and 3.30%, 3.31% and 4.07% at the 90th percentile, against 0.80%, 0.78% and 0.87% and 1.81%, 1.51% and 1.76% for the other 57.
- **No pair had an infinite error.**
- **The training members and the recipe are those of the development, and the recipe was chosen on 31 members that were seen.**

**The margin.** Both statistics lie far below their lines, by factors of 6.0 and 5.2. The pre-specification said before the run that the lines are loose at this level and that a PASS says "within 5% and 10%" and no more. The numbers to quote are the reported ones above.

**Against the expectation stated before the run**
- A PASS was expected, with a chance put at about six in seven, a median near 1% and a 90th percentile near 3%: the median is 0.84% and the 90th percentile 1.92%, lower than expected.
- A sample drawn at random was expected to hold fewer extreme members than the 31 of the development. On those 31 the same three networks give 0.99%, 0.88% and 1.15% in the median and 2.55%, 2.14% and 2.79% at the 90th percentile, close to the 1.07% and 2.99% of the development's one run and above the sample's values.
- The main risk named was a run that does not train. None occurred: no loss was non-finite, and the three runs ended each cycle at nearly the same loss (12.53 to 12.57 and 13.33 to 13.36 as the mean of the last ten epochs).
- On the smaller mesh three seeds had differed by about a fifth around their median. Here the medians lie 4% below and 12% above the middle one, and the 90th percentiles 15% below and 2% above.
- Members with thin plates were expected to carry the largest errors, and about one sixth of a sample to have a plate of at most 12.5 mm. Seven of 64 have one, about one ninth, and in every seed four or five of the five members with the largest error are among them.

**The other reported readings**
- **By level**: the error is largest at the top of the device range. The median over the 64 members is 0.5% to 0.7% at the lowest level and 1.3% to 1.7% at the top level, where the 90th percentile is 2.6% to 3.2%. Between the two it does not rise at every level.
- **The two readings at the same device rotation**: the moment is within 0.12% to 0.15% in the median, and the rotation of the measuring ring within 0.9% to 1.2%. The judged quantity sets the moment against the reference at the predicted rotation of the ring, so that the error of that rotation enters it.
- **The energy gap** is 0.08% to 0.12% in the median.

**Seen after the run (exploratory).** The last section of the part "Numbers" lists what the author read from the returned rows after the verdict was known. None of it was fixed in advance and none of it is a test. In short:
- The error is mostly of one sign. The judged error is positive in 84% to 86% of the pairs and in every pair at the top level, where the surrogate is too stiff: the rotation of the measuring ring is low by 3.0% in the median there.
- The three runs err in the same places (rank correlations of 0.85 to 0.88 over the pairs). The mean of the three runs' signed errors is about as large as one run's error: 0.86% in the median, against 0.80% to 0.93% for the runs. A spread between runs cannot see an error that the runs share. The two pairs above 5%, which are the same two in every seed, are seventh and tenth of 448 by spread; two pairs show little.
- The error tends to be larger for thin plates and for low preloads: the rank correlation of a member's mean error with the plate thickness is -0.34 and with the preload -0.38. These are two of ten such looks made after the fact, five parameters and two statistics, without a correction.
- The bolt forces are read less well than the moment: the largest relative error of a bolt force of a pair is 1.4% to 1.8% in the median, 6.9% to 8.1% at the 90th percentile and up to 21%.

**What it does not show**

The list of the pre-specification ("What the gate does not show"), item by item:
- Nothing about laboratory tests. Every error is against the reference model. Gate G-F1, which compared that model's two splice bounds with the tests, failed one of its three criteria, and the frictionless model used here is below the measured moments of B-13 and B-19 by 3% to 8%.
- Nothing outside the family and its ranges, on another mesh, under another loading than bending raised once to the top of the member's device range (a rotation of the measuring ring of about 0.011 rad), or under another theory than deformation theory.
- Nothing about other recipes, budgets or networks, and nothing about fewer or more training members. It does not show that the recipe is a good choice among those tried: that choice was made on members seen.
- Nothing about the cost of the surrogate against the cost of the reference solve.
- Nothing about a member's error without a reference solution: no self-check is tested here.
- The training members are those of the development: the 128 and the 32 with thin plates. The gate did not test a new draw of them.

And beyond that list:
- Nothing about the bolt forces, the fields or the contact and plastic zones as results: the judged quantity is the moment at a rotation.
- Nothing that rests on the prediction files or the state files has been checked outside the host ("The recomputation").

## Consequences

- The verdict is the one that the stamped code returned on the host: PASS.
- The sample is spent. No later gate is judged on these 64 members, and anything computed on them from now on is exploratory.
- Outside this repository a statement of the result carries what the pre-specification asks of any wording: the reported values and not the lines; each run's own values; that the comparison is with the finite element model and not with tests; the family and its mesh; that the points are read after the amplitude condensation, with the raw values beside them; the largest error, its member and the values for thin plates; that no pair had an infinite error; and that the training members and the recipe are those of the development, whose recipe was chosen on 31 members seen.
- The state files of the six cycles, the prediction files and the archives of the three data folders stay in the shared store. They are not deposited elsewhere; whether and where they are is the owner's decision.
- Two points of the run are noted for the next run on a hosted runtime: that the queue copy the task file into the task's folder, and that the rule for a silent log be stated in terms of the time that one member takes on the runtime in use.

## Numbers

Generated by `audit/f21_write_verdict.py` from `records/G-F2.1/return/`, `records/G-F2.1/TASK.json` and `records/G-F2.1/audit/`. The error of a pair (member, level) is $\lvert M/M^*(\Theta_D) - 1\rvert$, to first order in $\Theta_D$ as the pre-specification defines it: the judged error. A signed error is $M/M^*(\Theta_D) - 1$. The exact value takes $M^*$ from a solve at the predicted $\Theta_D$ itself. A run is a seed. The sample has 64 members at 7 levels, 448 pairs a run. Medians and 90th percentiles are taken over absolute values, with linear interpolation between the order statistics. Times are GMT. Where the verdict file of the host holds a statistic of a table, the value printed here was computed again from the rows and agrees with it to within 1e-12 in relative terms.

### The criteria (condensed reading, 448 pairs a seed)

| Seed | Median | 90th percentile | Largest | Pairs with an infinite error |
|---|---|---|---|---|
| 5 | 0.837% | 1.922% | 5.87% | 0 |
| 6 | 0.800% | 1.632% | 6.90% | 0 |
| 7 | 0.934% | 1.969% | 6.99% | 0 |
| Median over the seeds | 0.837% | 1.922% |  |  |
| Line | 5% | 10% |  |  |

C1 holds: 0.837% against 5%. C2 holds: 1.922% against 10%. Each seed finished both cycles and its predictions on the sample: yes. The verdict file of the host: PASS, complete: true, failed seeds: 0, waiting seeds: 0.

### The exact value (condensed reading; reported, not judged)

| Seed | Median | 90th percentile | Largest | Pairs with an infinite error | Judged minus exact, median | 90th percentile | Largest | Pairs with both values |
|---|---|---|---|---|---|---|---|---|
| 5 | 0.873% | 1.970% | 6.10% | 0 | 0.012 | 0.147 | 0.293 | 448 |
| 6 | 0.830% | 1.651% | 7.19% | 0 | 0.012 | 0.116 | 0.284 | 448 |
| 7 | 0.963% | 2.008% | 7.24% | 0 | 0.013 | 0.131 | 0.301 | 448 |
| Median over the seeds | 0.873% | 1.970% |  |  |  |  |  |  |

The three columns of differences are the absolute difference between the signed judged error and the signed exact error of a pair, in percentage points. The exact value lies on the same side of each line as the judged value: median yes, 90th percentile yes.

### The raw reading (reported, not judged)

| Seed | Median | 90th percentile | Largest | Pairs | Pairs with an infinite error |
|---|---|---|---|---|---|
| 5 | 0.966% | 2.536% | 8.48% | 448 | 0 |
| 6 | 0.904% | 2.137% | 12.61% | 448 | 0 |
| 7 | 1.083% | 2.541% | 12.02% | 448 | 0 |
| Median over the seeds | 0.966% | 2.536% |  |  |  |

### Members with a plate of at most 12.5 mm (condensed reading; reported)

7 of the 64 members, with their plate thickness in mm: `gate_0003` 10.13, `gate_0001` 10.18, `gate_0002` 10.39, `gate_0044` 10.84, `gate_0051` 11.46, `gate_0021` 12.07, `gate_0024` 12.44.

| Seed | Pairs, thin plates | Median, 90th percentile, largest | Pairs, the other members | Median, 90th percentile, largest |
|---|---|---|---|---|
| 5 | 49 | 1.300%, 3.298%, 5.87% | 399 | 0.796%, 1.812%, 3.53% |
| 6 | 49 | 1.184%, 3.309%, 6.90% | 399 | 0.779%, 1.508%, 3.02% |
| 7 | 49 | 1.681%, 4.074%, 6.99% | 399 | 0.867%, 1.765%, 3.43% |

### By level (condensed reading, 64 members a level; reported)

The level is the fraction of the member's device range. Each cell: median, 90th percentile, largest.

| Level | Seed 5 | Seed 6 | Seed 7 |
|---|---|---|---|
| 0.0625 | 0.58%, 1.45%, 2.09% | 0.71%, 1.55%, 2.10% | 0.52%, 1.42%, 2.95% |
| 0.125 | 0.58%, 1.50%, 2.31% | 0.49%, 1.28%, 1.64% | 0.63%, 1.88%, 2.94% |
| 0.25 | 0.69%, 1.79%, 2.55% | 0.72%, 1.40%, 1.94% | 0.94%, 1.98%, 3.02% |
| 0.375 | 0.79%, 1.32%, 1.93% | 0.73%, 1.21%, 1.71% | 0.90%, 1.62%, 2.11% |
| 0.5 | 0.88%, 1.94%, 3.53% | 0.70%, 1.70%, 2.90% | 0.78%, 1.61%, 2.82% |
| 0.75 | 1.02%, 2.01%, 4.69% | 1.00%, 1.61%, 4.34% | 1.10%, 1.89%, 4.90% |
| 1 | 1.56%, 2.88%, 5.87% | 1.33%, 2.60%, 6.90% | 1.66%, 3.17%, 6.99% |

### The five members with the largest error, for each seed (condensed reading; reported)

| Seed | Member | Largest error | At level | Plate thickness, mm | Edge distance 1, mm | Edge distance 2, mm | Yield stress, MPa | Preload, kN |
|---|---|---|---|---|---|---|---|---|
| 5 | `gate_0003` | 5.87% | 1 | 10.13 | 70.2 | 57.2 | 350.4 | 83.2 |
| 5 | `gate_0002` | 5.11% | 1 | 10.39 | 70.8 | 70.7 | 354.2 | 99.2 |
| 5 | `gate_0051` | 3.71% | 1 | 11.46 | 57.5 | 71.2 | 354.9 | 72.5 |
| 5 | `gate_0059` | 3.53% | 0.5 | 23.61 | 62.6 | 57.1 | 438.8 | 121.9 |
| 5 | `gate_0021` | 3.20% | 1 | 12.07 | 74.1 | 66.3 | 356.8 | 63.2 |
| 6 | `gate_0003` | 6.90% | 1 | 10.13 | 70.2 | 57.2 | 350.4 | 83.2 |
| 6 | `gate_0002` | 6.31% | 1 | 10.39 | 70.8 | 70.7 | 354.2 | 99.2 |
| 6 | `gate_0021` | 3.40% | 1 | 12.07 | 74.1 | 66.3 | 356.8 | 63.2 |
| 6 | `gate_0051` | 3.29% | 1 | 11.46 | 57.5 | 71.2 | 354.9 | 72.5 |
| 6 | `gate_0044` | 3.18% | 1 | 10.84 | 66.4 | 55.4 | 385.8 | 85.8 |
| 7 | `gate_0003` | 6.99% | 1 | 10.13 | 70.2 | 57.2 | 350.4 | 83.2 |
| 7 | `gate_0002` | 6.37% | 1 | 10.39 | 70.8 | 70.7 | 354.2 | 99.2 |
| 7 | `gate_0051` | 4.23% | 1 | 11.46 | 57.5 | 71.2 | 354.9 | 72.5 |
| 7 | `gate_0021` | 4.05% | 1 | 12.07 | 74.1 | 66.3 | 356.8 | 63.2 |
| 7 | `gate_0044` | 3.72% | 1 | 10.84 | 66.4 | 55.4 | 385.8 | 85.8 |

### The other reported quantities (both readings; reported)

Each over absolute values and over the 448 pairs of a seed; a cell gives median, 90th percentile and largest. The energy gap is the field's energy above the reference solution's, relative to it.

| Quantity | Reading | Seed 5 | Seed 6 | Seed 7 |
|---|---|---|---|---|
| distance from the reference curve at the predicted end rotation | condensed | 0.483%, 1.417%, 5.60% | 0.436%, 1.249%, 6.51% | 0.539%, 1.538%, 6.62% |
| distance from the reference curve at the predicted end rotation | raw | 0.610%, 1.918%, 8.18% | 0.558%, 1.641%, 12.13% | 0.721%, 1.853%, 11.59% |
| moment at the same device rotation | condensed | 0.127%, 0.859%, 4.58% | 0.119%, 0.735%, 5.31% | 0.151%, 0.963%, 5.40% |
| moment at the same device rotation | raw | 0.174%, 0.884%, 6.64% | 0.161%, 0.866%, 9.74% | 0.196%, 1.009%, 9.33% |
| rotation of the measuring ring at the same device rotation | condensed | 1.047%, 3.227%, 6.59% | 0.930%, 2.783%, 7.93% | 1.153%, 3.243%, 7.77% |
| rotation of the measuring ring at the same device rotation | raw | 1.213%, 3.576%, 8.29% | 1.120%, 3.149%, 11.66% | 1.355%, 3.563%, 11.07% |
| energy gap | condensed | 0.096%, 0.309%, 1.42% | 0.083%, 0.297%, 1.52% | 0.118%, 0.341%, 1.65% |
| energy gap | raw | 0.096%, 0.309%, 1.44% | 0.083%, 0.298%, 1.63% | 0.118%, 0.342%, 1.74% |

Values that are not finite among these quantities and the judged one, in both readings and all seeds: 0.

### The 31 members of the development (reported; watched while the recipe was chosen)

| Seed | Pairs, condensed | Median, 90th percentile, largest | Member of the largest | Pairs, raw | Median, 90th percentile, largest | Member of the largest |
|---|---|---|---|---|---|---|
| 5 | 217 | 0.986%, 2.545%, 7.81% | `dev_W1` | 217 | 1.083%, 3.347%, 9.75% | `dev_W1` |
| 6 | 217 | 0.878%, 2.138%, 9.21% | `dev_W1` | 217 | 1.002%, 2.871%, 18.01% | `dev_W1` |
| 7 | 217 | 1.153%, 2.795%, 9.22% | `dev_W1` | 217 | 1.215%, 3.644%, 16.56% | `dev_W1` |

### The training runs (reported)

| Seed | Cycle | Epochs | Steps | Hours of training | Median seconds an epoch | Mean loss of the last ten epochs | Steps on which the cap acted | Bursts | Resumed after epoch | Peak memory, GiB | GPU in the run's record | First start | End |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | first | 400 | 51200 | 9.48 | 85.2 | 12.5350 | 1807 | 323 | none | 6.20 | RTX PRO 6000 Blackwell Server Edition | 25 Nov 19:01:32 | 26 Nov 04:36:25 |
| 5 | second | 160 | 25600 | 4.74 | 106.4 | 13.3315 | 1528 | 274 | none | 7.47 | RTX PRO 6000 Blackwell Server Edition | 26 Nov 04:36:26 | 26 Nov 09:25:08 |
| 6 | first | 400 | 51200 | 9.52 | 85.4 | 12.5691 | 1123 | 132 | 200 | 6.20 | RTX PRO 6000 Blackwell Server Edition | 26 Nov 09:25:09 | 26 Nov 22:34:11 |
| 6 | second | 160 | 25600 | 4.76 | 106.8 | 13.3531 | 565 | 32 | none | 7.47 | RTX PRO 6000 Blackwell Server Edition | 26 Nov 22:34:13 | 27 Nov 03:24:01 |
| 7 | first | 400 | 51200 | 9.53 | 85.7 | 12.5284 | 1377 | 172 | none | 6.20 | RTX PRO 6000 Blackwell Server Edition | 27 Nov 03:24:02 | 27 Nov 13:01:46 |
| 7 | second | 160 | 25600 | 9.97 | 234.7 | 13.3561 | 820 | 94 | 15 | 7.42 | RTX PRO 6000 Blackwell Server Edition | 27 Nov 13:01:47 | 28 Nov 00:02:38 |

The hours of training are the sum of the epochs' seconds. The resumes are those of the run's own record. The GPU in a run's record is the one on which the run started. The first start and the end are those of the run's own log of starts and stops, which can lie a second after the step's start in the queue's log.

The epochs' seconds of the two cycles that were resumed, before and after the resume:

| Seed | Cycle | Resumed after epoch | Median seconds an epoch, from epoch 2 to the resume | Seconds of the first epoch after it | Median seconds an epoch after that |
|---|---|---|---|---|---|
| 6 | first | 200 | 85.3 | 131.9 | 85.6 |
| 7 | second | 15 | 107.0 | 401.5 | 234.8 |

The predictions on the sample:

| Seed | Started | Record written | Seconds | GPU | Status |
|---|---|---|---|---|---|
| 5 | 28 Nov 00:02:42 | 28 Nov 00:09:22 | 397 | A100-SXM4-80GB | finished |
| 6 | 28 Nov 00:09:23 | 28 Nov 00:16:11 | 403 | A100-SXM4-80GB | finished |
| 7 | 28 Nov 00:16:12 | 28 Nov 00:22:30 | 374 | A100-SXM4-80GB | finished |

### The sessions and the steps (the queue's record)

| Session | Started | Last record of a step | Hours between the two | GPU | GPU memory, GiB | Processor | Processors | Python | torch | numpy | scipy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 25 Nov 18:28:08 | 26 Nov 14:13:56 | 19.76 | RTX PRO 6000 Blackwell Server Edition | 95.0 | AMD EPYC 9B45 | 48 | 3.13.16 | 2.14.1+cu130 | 2.4.6 | 1.16.3 |
| 2 | 26 Nov 17:44:51 | 27 Nov 13:30:13 | 19.76 | RTX PRO 6000 Blackwell Server Edition | 95.0 | AMD EPYC 9B45 | 48 | 3.13.16 | 2.14.1+cu130 | 2.4.6 | 1.16.3 |
| 3 | 27 Nov 14:19:28 | 28 Nov 03:12:28 | 12.88 | A100-SXM4-80GB | 79.3 | Intel(R) Xeon(R) CPU @ 2.20GHz | 12 | 3.13.16 | 2.14.1+cu130 | 2.4.6 | 1.16.3 |
| 4 | 28 Nov 09:26:59 | 28 Nov 10:46:18 | 1.32 | RTX PRO 6000 Blackwell Server Edition | 95.0 | AMD EPYC 9B45 | 48 | 3.13.16 | 2.14.1+cu130 | 2.4.6 | 1.16.3 |

The queue's last record: session 4, outcome `complete`, written at 28 Nov 10:46:18; failed steps 0, blocked steps 0; the session had lasted 79.6 minutes by the queue's own count. The versions of pypardiso and mkl are not in the queue's record of the sessions; the first command of the task printed them in session 1 and the verdict step recorded them in session 4: 0.4.7 and 2026.2.1, as the task file installs them.

| Step of the task file | Session | Started | Ended | Hours, if in one session | Needs the GPU | State in the queue's last record |
|---|---|---|---|---|---|---|
| check_stamp | 1 | 25 Nov 18:28:17 | 25 Nov 18:28:17 | 0.00 | no | done in an earlier session |
| host_check | 1 | 25 Nov 18:28:17 | 25 Nov 18:37:49 | 0.16 | yes | done in an earlier session |
| data_train | 1 | 25 Nov 18:37:49 | 25 Nov 18:48:12 | 0.17 | no | done in an earlier session |
| data_thin | 1 | 25 Nov 18:48:12 | 25 Nov 18:49:39 | 0.02 | no | done in an earlier session |
| data_sample | 1 | 25 Nov 18:49:39 | 25 Nov 19:01:32 | 0.20 | no | done in an earlier session |
| first_s5 | 1 | 25 Nov 19:01:32 | 26 Nov 04:36:25 | 9.58 | yes | done in an earlier session |
| second_s5 | 1 | 26 Nov 04:36:26 | 26 Nov 09:25:08 | 4.81 | yes | done in an earlier session |
| first_s6 | 1, 2 | 26 Nov 09:25:08; 26 Nov 17:45:44 | 26 Nov 22:34:11 |  | yes | done in an earlier session |
| second_s6 | 2 | 26 Nov 22:34:12 | 27 Nov 03:24:01 | 4.83 | yes | done in an earlier session |
| first_s7 | 2 | 27 Nov 03:24:02 | 27 Nov 13:01:46 | 9.63 | yes | done in an earlier session |
| second_s7 | 2, 3 | 27 Nov 13:01:47; 27 Nov 14:22:20 | 28 Nov 00:02:38 |  | yes | done in an earlier session |
| predict_s5 | 3 | 28 Nov 00:02:42 | 28 Nov 00:09:22 | 0.11 | yes | done in an earlier session |
| predict_s6 | 3 | 28 Nov 00:09:23 | 28 Nov 00:16:11 | 0.11 | yes | done in an earlier session |
| predict_s7 | 3 | 28 Nov 00:16:12 | 28 Nov 00:22:30 | 0.10 | yes | done in an earlier session |
| evaluate_dev | 3 | 28 Nov 00:22:31 | 28 Nov 03:12:28 | 2.83 | no | done in an earlier session |
| evaluate_sample | 4 | 28 Nov 09:28:32 | 28 Nov 10:46:17 | 1.30 | no | done |
| verdict | 4 | 28 Nov 10:46:17 | 28 Nov 10:46:18 | 0.00 | no | done |

A step's end is the time of its mark; for a training it is the last line of the run's own log of starts and stops, and for the predictions the time at which their record was written.

The evaluation of the development's members printed its last member after 9,926 s, with 10 worker processes; that of the sample after 4,606 s, with 24.

The host check on the host (`host_check/smoke.json`): 19 of 19 checks held; its stages: data ended with exit code 0; train ended with exit code 0; evaluate ended with exit code 0; `ok` true; its sample of two was drawn with the day 20260102.

### The author's checks (records in `records/G-F2.1/audit/`)

- `probes/f21_recompute/recompute.py` on the returned evaluation, verdict file and manifest (`recompute.txt`): its last two lines are "verdict here: PASS; in the verdict file: PASS" and "RECOMPUTATION AGREES (47 of 47 values)".
- `audit/f21_records.py` (`records.json`): 48 of 48 checks hold.
- `audit/f21_redraw_sample.py` (`redraw.json`): 64 members drawn again with the seed 20261125 in 64 draws; largest absolute difference of a parameter from the returned manifest 0; the hash of the draw equals the one the host recorded before it exported the first member: yes.
- `probes/f21_first_order/first_order.py estimate` on the returned evaluation and the returned readings of the labels (`first_order_s<seed>_<reading>.json`): the judged value computed again from each row's three readings and the labelled path.

| Seed | Reading | Pairs | Largest difference of the judged value from the row's | Length of the first-order step relative to the rotation: median, 90th percentile, largest | What the cubic gives beyond the first order, relative to the reference moment: median, 90th percentile, largest | Pairs with a rotation beyond the last labelled point |
|---|---|---|---|---|---|---|
| 5 | condensed | 448 | 0 | 0.61%, 1.54%, 3.97% | 0.0006%, 0.012%, 0.084% | 3 |
| 5 | raw | 448 | 0 | 0.60%, 1.43%, 3.68% | 0.0005%, 0.010%, 0.067% | 4 |
| 6 | condensed | 448 | 0 | 0.54%, 1.31%, 3.31% | 0.0006%, 0.009%, 0.093% | 3 |
| 6 | raw | 448 | 0 | 0.53%, 1.26%, 3.05% | 0.0004%, 0.007%, 0.083% | 4 |
| 7 | condensed | 448 | 0 | 0.66%, 1.53%, 3.36% | 0.0008%, 0.010%, 0.094% | 3 |
| 7 | raw | 448 | 0 | 0.63%, 1.47%, 3.01% | 0.0006%, 0.009%, 0.081% | 4 |

- `audit/f21_readings.py` (`readings.json`): the readings of every predicted field of the sample as the prediction step recorded them in float32 (`runs_gate/label_free_s<seed>/condense.json`), against the rows of the evaluation, which computed the same quantities from the fields of the prediction files in float64; and the judged value computed again with the prediction step's moment and rotation of the measuring ring, at the reference point of the row, which is the evaluation's own.

| Seed, reading | Pairs | Pairs with the same end rotation to the last bit | Moment, largest relative difference | Rotation of the measuring ring | Level's rotation | Energy | Judged value, largest absolute difference | Pairs that disagree |
|---|---|---|---|---|---|---|---|---|
| 5, raw | 448 | 448 | 1.5e-07 | 1.3e-07 | 6.9e-08 | 2.4e-07 | 2.1e-07 | 0 |
| 5, condensed | 448 | 448 | 1.5e-07 | 1.3e-07 | 6.9e-08 | 2.6e-07 | 2.0e-07 | 0 |
| 6, raw | 448 | 448 | 1.5e-07 | 1.4e-07 | 6.9e-08 | 2.2e-07 | 1.9e-07 | 0 |
| 6, condensed | 448 | 448 | 1.6e-07 | 1.4e-07 | 6.9e-08 | 2.1e-07 | 2.3e-07 | 0 |
| 7, raw | 448 | 448 | 1.8e-07 | 1.4e-07 | 6.9e-08 | 2.0e-07 | 1.9e-07 | 0 |
| 7, condensed | 448 | 448 | 1.6e-07 | 1.4e-07 | 6.9e-08 | 2.3e-07 | 2.1e-07 | 0 |

The gate's two statistics from the prediction step's readings (condensed reading), with those of the rows beside them: seed 5 0.8372% and 1.9220% (0.8372% and 1.9220%); seed 6 0.8005% and 1.6321% (0.8005% and 1.6321%); seed 7 0.9344% and 1.9689% (0.9344% and 1.9689%); medians over the seeds 0.8372% and 1.9220% (0.8372% and 1.9220%). A pair disagrees if a reading, the level's rotation or the energy differs by more than 2.0e-06 in relative terms or the judged value by more than 2.0e-06 in absolute terms; the thresholds stand for float32 against float64 and were written after the differences had been seen. Every pair agrees: yes.

- `audit/f21_resolve.py` (`resolve.json`): the reference side solved again for 10 members. The rule: 8 of the 64 members in the order of their names, drawn without replacement with numpy.random.default_rng(20261128), and the 2 members with the largest abs_curveD_err of the condensed reading in any of the seeds [5, 6, 7]. Drawn: `gate_0001`, `gate_0026`, `gate_0040`, `gate_0041`, `gate_0052`, `gate_0059`, `gate_0060`, `gate_0061`; largest error: `gate_0003`, `gate_0002`.
  - The machine: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pypardiso 0.4.7, mkl 2026.2.1, linear solver pardiso, 2 processors, 2 worker processes with one thread each for linear algebra. The host had Python 3.13.16, numpy 2.4.6 and scipy 1.16.3.
  - The exports took 266 s and the labels 1,111 s. The data configuration has the hash of the returned manifest: yes.

| Member | Parameters and sizes equal | Export equal by SHA-256 | Label equal by SHA-256 | Preload and labels converged here | Iterations of the seven levels equal | Preload forces, largest relative difference | Moment | Rotation of the measuring ring | End rotation | Energy | Bolt forces |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `gate_0001` | yes | no | no | yes | yes | 2.2e-16 | 4.4e-16 | 8.9e-16 | 5.6e-16 | 2.2e-16 | 6.7e-16 |
| `gate_0002` | yes | no | no | yes | yes | 1.1e-16 | 5.6e-16 | 8.9e-16 | 6.7e-16 | 4.4e-16 | 4.4e-16 |
| `gate_0003` | yes | no | no | yes | yes | 1.3e-15 | 5.6e-16 | 6.7e-14 | 8.9e-16 | 4.4e-16 | 4.4e-16 |
| `gate_0026` | yes | no | no | yes | yes | 1.1e-16 | 3.3e-16 | 1.3e-15 | 6.7e-16 | 4.4e-16 | 4.4e-16 |
| `gate_0040` | yes | no | no | yes | yes | 2.2e-16 | 2.2e-16 | 1.8e-15 | 4.4e-16 | 3.3e-16 | 4.4e-16 |
| `gate_0041` | yes | no | no | yes | yes | 2.2e-16 | 3.3e-16 | 8.9e-16 | 4.4e-16 | 2.2e-16 | 4.4e-16 |
| `gate_0052` | yes | no | no | yes | yes | 2.2e-16 | 6.4e-14 | 3.0e-13 | 2.5e-13 | 4.4e-16 | 4.5e-14 |
| `gate_0059` | yes | no | no | yes | no | 2.2e-16 | 7.6e-14 | 8.4e-13 | 3.2e-13 | 2.2e-16 | 2.9e-13 |
| `gate_0060` | yes | no | no | yes | yes | 0 | 3.3e-16 | 1.3e-15 | 1.3e-15 | 4.4e-16 | 6.7e-16 |
| `gate_0061` | yes | no | no | yes | yes | 3.3e-16 | 5.6e-16 | 7.3e-15 | 1.3e-15 | 3.3e-16 | 6.7e-16 |

The last five columns are the largest relative difference of the labelled readings at the seven levels from the returned ones.

| Seed, reading | Members | All the chosen members | Pairs | Pairs with the judged value compared | Pairs with the exact value compared | Pairs that disagree | Predicted moment from the row's end rotation, largest relative difference | Reference moment at the end rotation | Reference ring rotation at the end rotation | Judged value, largest absolute difference | Exact value, largest absolute difference | Pairs whose solve took another number of iterations | Pairs whose search took another number of solves | Hours of the solves |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5, condensed | 10 | yes | 70 | 70 | 70 | 0 | 0 | 4.0e-14 | 5.6e-14 | 2.9e-14 | 6.5e-14 | 0 | 0 | 2.04 |
| 6, condensed | 10 | yes | 70 | 70 | 70 | 0 | 0 | 1.9e-14 | 6.6e-14 | 5.5e-14 | 5.8e-14 | 0 | 0 | 1.96 |
| 7, condensed | 10 | yes | 70 | 70 | 70 | 0 | 0 | 2.8e-14 | 6.4e-14 | 5.4e-14 | 6.2e-14 | 0 | 0 | 1.58 |

An absolute difference of an error is in units of the error: 1e-2 is one percentage point. A pair disagrees if a value is finite here and not in the row or the other way round, or if it differs by more than 1.0e-09 in absolute terms (the two errors) or 1.0e-09 in relative terms (the three other quantities); these thresholds were written after the first pairs had been seen to agree to about 1e-13. Every key holds all the chosen members and no pair disagrees: yes. The hours are the sum of the seconds of the solves as each process measured them, beside other work on the machine's two processors.

### Seen after the run (exploratory; `probes/f21_after/`)

None of this is among the reported values of the pre-specification, and none of it was fixed in advance. It was computed from the returned rows after the verdict was known, on a sample that is spent, and it tests nothing. The numbers are those of `probes/f21_after/records/after.json`; the two tables of counts and of signed errors are made here from the rows.

**Pairs above round values** (condensed reading, of the 448 of each seed):

| Seed | Above 2% | Above 3% | Above 5% | Above 10% |
|---|---|---|---|---|
| 5 | 37 | 9 | 2 | 0 |
| 6 | 21 | 8 | 2 | 0 |
| 7 | 42 | 11 | 2 | 0 |

**The signed error in per cent at the seven levels**, in their order, of the members that are among the two with the largest error in every seed:

| Member | Seed 5 | Seed 6 | Seed 7 |
|---|---|---|---|
| `gate_0002` | +1.4, +0.7, +0.2, +0.4, +1.9, +4.0, +5.1 | +1.3, +0.9, +0.4, +0.5, +1.5, +3.8, +6.3 | +2.6, +1.9, +0.9, +0.9, +2.2, +4.2, +6.4 |
| `gate_0003` | +1.7, +1.4, +1.0, +1.2, +2.5, +4.7, +5.9 | +1.7, +1.5, +1.0, +0.9, +1.8, +4.3, +6.9 | +3.0, +2.9, +1.8, +1.7, +2.8, +4.9, +7.0 |

**The sign.** The signed judged error is positive, the surrogate's moment above the reference at the same rotation of the measuring ring, in 83.5%, 86.2%, 85.3% of the pairs of the three seeds, and at the top level in 100%, 100%, 100%. At the same device rotation, over the pairs of the three seeds together, the rotation of the measuring ring is low by 0.95% in the median (negative in 83% of the pairs) and the moment high by 0.13%; at the top level by 2.98% and 0.95%.

**The three seeds err in the same places.** Spearman's rank correlation of the errors of two seeds: 0.85, 0.88, 0.87 over the 448 pairs and 0.90, 0.91, 0.91 over the 64 members' means (seeds 5 and 6, 5 and 7, 6 and 7). The mean of the three seeds' signed errors has a median of 0.864% and a 90th percentile of 1.827% in absolute value.

**The spread of the three seeds** (the largest minus the smallest signed error of a pair; not the self-check of G-C2.3, and no threshold is tried): median 0.39 percentage points, largest 1.57. Its rank correlation with the error (median over the seeds) is +0.24. The probability that a pair above a value has a larger spread than a pair at or below it, in the three seeds:

| Pairs above | Pairs, seeds 5, 6, 7 | Probability, seeds 5, 6, 7 |
|---|---|---|
| 2% | 37, 21, 42 | 0.760, 0.725, 0.772 |
| 3% | 9, 8, 11 | 0.827, 0.809, 0.841 |
| 5% | 2, 2, 2 | 0.984, 0.984, 0.984 |

The pairs above 5% in a seed and their rank by spread among the 448: `gate_0002` at level 1, rank 7; `gate_0003` at level 1, rank 10.

**Against the family's parameters** (Spearman's rank correlation of a member's mean error, median over the seeds, with each parameter, 64 members): plate thickness -0.34, preload -0.38, yield stress +0.23, edge distance 1 -0.05, edge distance 2 -0.06.

| Plate thickness, mm | Members | Median | 90th percentile | Largest |
|---|---|---|---|---|
| 10 to 12.5 | 7 | 1.373% | 3.732% | 6.99% |
| 12.5 to 15 | 13 | 0.841% | 1.723% | 3.26% |
| 15 to 20 | 26 | 0.875% | 1.726% | 3.02% |
| 20 to 25 | 18 | 0.680% | 1.685% | 3.53% |

The statistics of this table are over the pairs of the three seeds together.

**A bootstrap over members** (10,000 resamples of the 64 members with replacement, the same members for the three seeds): the gate's two statistics lie between 0.738% and 0.994% and between 1.742% and 2.048% in 95% of the resamples; the largest 90th percentile of any resample is 2.199%; resamples above a line: 0 and 0. This describes the spread over members of this family; the seeds are three and are not resampled.

**The amplitudes of the condensed reading**: between 0.975 and 1.042, at a bound in 0 pairs; the search had not converged within its 12 energy evaluations in 37, 35, 29 pairs of the three seeds, where it returns the amplitude with the lowest energy that it tried. The judged error is smaller after the condensation than before in 63%, 65%, 67% of the pairs.

**Other readings of the rows** (condensed reading, against the labelled solution at the same device rotation; median, 90th percentile, largest of each seed). The largest relative error of a bolt force: 1.37%, 6.89%, 15.18%; 1.68%, 8.00%, 21.29%; 1.76%, 8.11%, 18.88%. The relative error of the displacements in the L2 norm: 1.31%, 3.21%, 6.62%; 1.31%, 2.78%, 7.91%; 1.42%, 3.26%, 7.90%. The energy gap is negative in 0 pairs, and the moment error at the same device rotation is within the certified bound of `f2/evaluate.py` in 1,344 of the 1,344 pairs.

**The development's members by kind** (condensed reading; median, 90th percentile, largest):

| Kind | Members | Seed 5 | Seed 6 | Seed 7 |
|---|---|---|---|---|
| drawn at random (`eval_`) | 16 | 0.90%, 2.10%, 3.27% | 0.90%, 1.84%, 3.43% | 1.05%, 2.25%, 4.04% |
| picked by hand (`dev_`) | 11 | 1.36%, 3.26%, 7.81% | 1.28%, 3.01%, 9.21% | 1.32%, 3.79%, 9.22% |
| tested splices (`tested_`) | 4 | 0.71%, 1.39%, 1.75% | 0.43%, 1.19%, 1.36% | 0.73%, 1.63%, 1.70% |
