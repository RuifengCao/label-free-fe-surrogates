"""Gate G-F2.1, after the run: the sample drawn again from its seed, compared with the returned manifest and with the
hash of the draw that the host recorded before it exported the first member (not under the stamp).

Written on 28 November 2026, after the gate's run had ended and its verdict was known. No record dates the script:
this is the author's statement.

    python -I audit/f21_redraw_sample.py RETURN OUT.json

Run it from the joint/ folder. RETURN is records/G-F2.1/return, OUT.json is records/G-F2.1/audit/redraw.json. It
calls f2/family.py `sample` alone, with the seed and the number of members of the pre-specification, which are
written below and compared with the returned configuration file, and no command of the gate. (The gate draws through
f2/data.py `members` under the sample's configuration, which calls the same function.) The sample was drawn on the
host on 25 November 2026 and is spent, so that nothing is drawn here for the first time.
"""
import dataclasses
import hashlib
import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED, N, PREFIX = 20261125, 64, "gate"


def main(argv) -> int:
    ret, out = pathlib.Path(argv[1]), pathlib.Path(argv[2])
    here = pathlib.Path(__file__).resolve().parent
    sys.path[:] = [p for p in sys.path if not p or pathlib.Path(p).resolve() != here]
    sys.path.insert(0, str(ROOT))
    if (ROOT.parent / "src").is_dir():
        sys.path.insert(1, str(ROOT.parent / "src"))
    from f2 import family

    drawn, draws = family.sample(N, SEED)
    man = json.loads((ret / "data_gate" / "manifest.json").read_text(encoding="utf-8"))
    rec = json.loads((ret / "data_gate" / "sample.json").read_text(encoding="utf-8"))
    cfg = json.loads((ret / "records" / "config.json").read_text(encoding="utf-8"))["sample"]
    by_id = {i["id"]: i["params"] for i in man["instances"]}
    members = [[f"{PREFIX}_{k:04d}", dataclasses.asdict(q)] for k, q in enumerate(drawn)]
    worst = 0.0
    for iid, d in members:
        p = by_id[iid]
        if set(d) != set(p):
            worst = float("inf")
            continue
        worst = max(worst, max(abs(d[key] - p[key]) for key in d))
    draw_sha = hashlib.sha256(json.dumps({"members": members}, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    res = {"what": "gate G-F2.1: the sample drawn again from its seed (audit/f21_redraw_sample.py)",
           "seed": SEED, "members": N, "draws": int(draws), "parameters": 5 * N,
           "seed_number_and_prefix_are_the_returned_configuration's": (cfg["seed"], cfg["n"], cfg["prefix"]) == (SEED, N, PREFIX),
           "largest_abs_difference_from_the_manifest": worst,
           "members_of_the_manifest": len(by_id), "names_equal": sorted(by_id) == sorted(i for i, _ in members),
           "draw_sha256": draw_sha, "draw_sha256_recorded_on_the_host": rec["draw_sha256"],
           "family_ranges": {k: list(v) for k, v in family.RANGES.items()},
           "family_code_sha256": hashlib.sha256((ROOT / "f2" / "family.py").read_bytes()).hexdigest()}
    ok = (worst == 0.0 and res["names_equal"] and draw_sha == rec["draw_sha256"]
          and res["seed_number_and_prefix_are_the_returned_configuration's"])
    res["the_manifest_is_the_draw_of_the_seed"] = ok
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="ascii", newline="\n") as fh:
        fh.write(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
