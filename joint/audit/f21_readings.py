"""Gate G-F2.1, after the run: the readings of the predicted fields as the prediction step recorded them, against the
rows of the evaluation (not under the stamp).

Written on 29 November 2026, after the gate's run had ended and its verdict was known, on a point of the independent
audit: the returned files hold the readings of every predicted field twice, from two codes. No record dates the
script: this is the author's statement.

    python -I audit/f21_readings.py RETURN OUT.json

Run it from the joint/ folder. RETURN is records/G-F2.1/return, OUT.json is records/G-F2.1/audit/readings.json. Needs
numpy and scipy; imports nothing of the gate's code; reads the returned records only.

The prediction step (the command `predict`, on the GPU, in float32) computed for every member and level of the
sample, before it saved the fields, the end rotation, the moment and the rotation of the measuring ring of the raw
and of the condensed field, and the training energy of both, and wrote them into
`runs_gate/label_free_s<seed>/condense.json`. The predictions' record names that file by its SHA-256. The evaluation
(the reference code, in float64) computed the same three numbers and the energy from the fields of the prediction
files. The end rotation is one stored number of the field, so that it is expected to be the same to the last bit.
This script compares the two for all pairs, and it computes the judged first-order value again from the prediction
step's readings in the place of the evaluation's, with the reference point of the row and the slope of the labelled
path, and the gate's two statistics from those values.

What this shows, if the two agree: that the three numbers through which a field enters the judged value, and its
energy, which depends on the whole field, are those of the fields that the prediction step wrote. What it does not
show: that those fields are what the networks give (that needs the state files); anything about the readings that
depend on the whole field and that the prediction step did not record (the bolt forces, the displacements, the
contact and plastic zones); and anything about the reference solve, since the reference point is the evaluation's
own. Both records were written on the host by the gate's own code, so that the check stays inside the host's
computation.

A pair agrees if each of the three readings, the level's rotation and the energy differs by at most AGREE_REL in
relative terms, and the judged value by at most AGREE_ABS in absolute terms. The thresholds stand for float32
against float64 (about 6e-8 a number) and were written after the differences had been seen.
"""
import json
import pathlib
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

SEEDS = (5, 6, 7)
READINGS = (("raw", "Pi_raw"), ("condensed", "Pi_condensed"))
JUDGED_READING, JUDGED = "condensed", "curveD_err"
AGREE_REL, AGREE_ABS = 2e-6, 2e-6


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv) -> int:
    R, out = pathlib.Path(argv[1]), pathlib.Path(argv[2])
    ev = load(R / "runs_gate" / "evaluation_seeds_5_6_7.json")
    lab = load(R / "data_gate" / "labels" / "summary.json")
    ids = list(ev["members"])
    slope = {m: PchipInterpolator(np.concatenate([[0.0], lab[m]["ThetaD"]]), np.concatenate([[0.0], lab[m]["M"]]),
                                  extrapolate=True).derivative() for m in ids}
    res = {"what": "gate G-F2.1: the readings of the predicted fields in the prediction step's record against the "
                   "evaluation's rows (audit/f21_readings.py)",
           "agreement_is_read_at": {"relative, for the readings, the level's rotation and the energy": AGREE_REL,
                                    "absolute, for the judged value": AGREE_ABS},
           "keys": {}, "statistics_from_the_prediction_step's_readings": {}}
    disagree = 0
    for s in SEEDS:
        hp = load(R / "runs_gate" / f"label_free_s{s}" / "history.json")
        cond = load(R / "runs_gate" / f"label_free_s{s}" / "condense.json")["members"]
        for rd, pi_key in READINGS:
            rows = ev["rows"][f"{s}|{rd}"]["members"]
            big = {"theta": 0.0, "M": 0.0, "ThetaD": 0.0, "Theta": 0.0, "Pi": 0.0, "judged": 0.0}
            exact_theta, n, bad, vals, there = 0, 0, 0, [], []
            for m in ids:
                c = cond[m]
                for l, r in enumerate(rows[m]):
                    n += 1
                    d = {q: abs(c[rd][q][l] / r[q] - 1.0) for q in ("theta", "M", "ThetaD")}
                    d["Theta"] = abs(c["Theta"][l] / r["Theta"] - 1.0)
                    pi_ref = lab[m]["Pi"][l]
                    d["Pi"] = abs(c[pi_key][l] / (pi_ref + r["gap"] * abs(pi_ref)) - 1.0)
                    exact_theta += int(c[rd]["theta"][l] == r["theta"])
                    # the judged value with the prediction step's moment and ring rotation, at the row's reference point
                    first = r["M_curve"] + float(slope[m](r["ThetaD_curve"])) * (c[rd]["ThetaD"][l] - r["ThetaD_curve"])
                    v = c[rd]["M"][l] / first - 1.0
                    d["judged"] = abs(v - r[JUDGED])
                    vals.append(abs(v))
                    there.append(abs(r[JUDGED]))
                    for q in big:
                        big[q] = max(big[q], d[q])
                    if max(d[q] for q in ("theta", "M", "ThetaD", "Theta", "Pi")) > AGREE_REL or d["judged"] > AGREE_ABS:
                        bad += 1
            disagree += bad
            res["keys"][f"{s}|{rd}"] = {
                "pairs": n, "pairs_that_disagree": bad, "pairs_with_the_same_end_rotation_to_the_last_bit": exact_theta,
                "largest_relative_difference": {q: big[q] for q in ("theta", "M", "ThetaD", "Theta", "Pi")},
                "largest_abs_difference_of_the_judged_value": big["judged"],
                "condense_sha256_in_the_predictions_record": hp["prediction_files"]["condense.json"]}
            if rd == JUDGED_READING:
                res["statistics_from_the_prediction_step's_readings"][str(s)] = {
                    "median": float(np.median(vals)), "p90": float(np.quantile(vals, 0.9)), "max": float(np.max(vals)),
                    "median_of_the_rows": float(np.median(there)), "p90_of_the_rows": float(np.quantile(there, 0.9)),
                    "max_of_the_rows": float(np.max(there))}
    st = res["statistics_from_the_prediction_step's_readings"]
    res["across_seeds"] = {k: float(np.median([st[str(s)][k] for s in SEEDS]))
                           for k in ("median", "p90", "median_of_the_rows", "p90_of_the_rows")}
    res["every_pair_agrees"] = disagree == 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="ascii", newline="\n") as fh:
        fh.write(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if disagree == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
