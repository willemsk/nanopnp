# How the figures' data tables are made

**Status:** the record of the scripts that stay from the first report-out, 26 December 2026.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

The [report](../paper/report.md) and the [deck](../slides/deck.md) draw most of their figures from
the tables in `../data/`. These scripts make the tables from the spikes' result files, and
`../data/manifest.json` names every source with its hash. [figures.md](../figures.md) says what each table has to hold.

## How to rebuild

Every command runs from the repository's root. The scripts read the spikes' files with `git show`,
so their branches have to be fetched first.

```bash
git fetch origin claude/spike-5a-consistent-pair claude/spike-5b-coupled-flux \
    claude/spike-5c-species-buffer-cost claude/spike-3-open-pore-route claude/spike-2-1d-rom \
    claude/spike-2b-mouth-terms claude/spike-1-adjoint claude/spike-4-md-calibration \
    claude/report-out
S=docs/plans/sessions/future-directions/report-out/scripts
uv run --frozen python $S/extract.py  # the tables and their manifest, in under a minute
uv run --frozen python $S/check.py    # each table beside the spike's own numbers
```

## The four animations

Their states were solved anew. Each script runs in a worktree of its spike's commit, after `uv sync
--frozen --all-extras` there, with `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS`
at 1. The head of each script gives its command, and `showcase/logs/` holds the solver's logs and
the hours. Run `extract.py` afterwards, so that the manifest holds the new table's hash.

| Animation | Script | Commit | Frames | Core-hours | Against the spike's own numbers |
|---|---|---|---|---|---|
| A1-1 | `a11.py` | `3dbeea8` | 5 biases at 0.1 M, and one at 1 M | 0.052 | The curves differ by at most 5 × 10⁻⁹ of their median size |
| A2-1 | `a21.py` | `271764f` | 9 wall charges | 0.045 | All nine conductances agree to every digit |
| A5b-1 | `a5b1.py` | `08427d0` | 5 steps without stabilisation, 9 with the streamline term | 0.021 | It stops at the same step, at a Cl⁻ of −7.25171 mol/m³ |
| A5c-1 | `a5c1.py` | `542fe70` | 9 biases of 3 models | 0.061 | The profiles differ by at most 5 × 10⁻⁸ in pH |
