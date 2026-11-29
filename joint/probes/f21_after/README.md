# After the verdict of gate G-F2.1: an exploratory look at the returned rows

Made on 28 November 2026, after the gate's run had ended and its verdict was known (`docs/G-F2.1_verdict.md`). Nothing here was fixed in advance. The sample of the gate is spent: by the pre-specification anything computed on it after the gate is exploratory, and this is. No number of this folder is a criterion or a test, and none enters the verdict.

- `after.py`: reads the returned records in `records/G-F2.1/return/` alone and imports nothing of the gate's code. It needs numpy and scipy.
- `records/after.txt`: its report.
- `records/after.json`: the numbers that the verdict document cites under "Seen after the run".

From the `joint/` folder:

    python -I probes/f21_after/after.py records/G-F2.1/return probes/f21_after/records

What it looks at: the sign of the judged error and of the two readings at the same device rotation; how many pairs lie above round values; whether the three seeds err in the same places; whether the spread of the three seeds points at the pairs with the larger errors; the error against the five parameters of the family; a bootstrap over members; the development's members by kind; the amplitudes of the condensed reading; the other readings of the rows (bolt forces, displacements, contact and plastic zones, the energy gap and its bound); the sizes of the members and the time of their reference solves.

Three cautions for a reader:
- The spread of the three seeds here is the largest minus the smallest signed judged error of a pair. It is not the self-check of gate G-C2.3, whose threshold was fixed in advance on the spread of the predicted force of T-stubs. No threshold is tried here, and the rank statistics say nothing about a check that would have to be fixed before a new sample is drawn.
- The bootstrap resamples the 64 members and not the three seeds. It describes the spread over members of this family and mesh for these three networks.
- The correlations with the parameters are rank correlations over 64 members, read after the fact, for five parameters and two statistics: ten looks without a correction.

The records were made with Python 3.13.18, numpy 2.5.3 and scipy 1.18.1 on the author's machine.
