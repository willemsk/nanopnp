# Code review wp7.17: the close of Phase 7

2026-12-06 · PR #757, head `d94cea15` (the branch after its land onto `main`) on base `30f05203` (`origin/main`;
`85a127dc` after the rebase) · scope: the package's diff, `git diff 85a127dc...d94cea15` (43 files), against the plan
[`docs/plans/phase-7/wp7.17-the-close.md`](../plans/phase-7/wp7.17-the-close.md), BC8, NUM-24, VER-99, VER-93,
FR-46, QR-07, VER-91, VER-95, RUL-7.16-1, RUL-7.16-2, RUL-P7.1-5, RUL-P7.1-8 and §8.2.13 N1 · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (7 findings) as input · status:
completed.

Tests run: `tests/tier1/test_paper_comparison.py` and `tests/tier2/test_mms.py`, 11 passed in 46 s after the fixes;
`tests/tier1/test_error_base.py -k ver88`, 8 passed. The commit hook ran Tier 1 at each commit: 2,141 passed. The
first try of the fix commit failed VER-88 on a sentence of 27 words, which the commit then shortened. `uv run just
docs` passed. With the fixed reader, `compare` run on the stored sweeps and `bar.json` reproduces the committed
record's `rows`, `rectification` and `mesh_error` exactly. No `gate.sh run`, `--nightly`, benchmark or sweep. Line
numbers are from the reviewed head.

## Findings

1 to 7 are the hunt's findings, in its order; 8 to 10 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/plans/phase-7/wp7.17-the-close.md:301`, `:329`, `:336`; `docs/plans/phase-7/phase-7-library-foundations.md:280`, `:321`; `docs/project/review/REV-7.17-2.md:13`; `knowledge/08-validation-benchmarks/the-first-comparison-with-the-paper.md:89` | Axis 1 (core.md, *Gate and push*, step 7; RUL-P6.19-4). The prose names `fd681b03`, `4e725624`, `3b8ca49a` and `f0d2f7f7`, which the `--onto-main` land rewrote. None of them is an ancestor of the head. RUL-P6.19-4 leaves a commit uncorrected only where `refs/pull/<n>/head` keeps it reachable. That ref was then `d94cea15`'s twin, which holds none of them, so the rule's premise fails for a rewrite before the merge. Confirmed | Fixed (`793ab13c`). Each place names the commit it ran on, with its landed equivalent: `f8339863`, `4291f362`, `6e454f1a` and `bbc6ec16`. `4e725624`, which ran nothing, is replaced outright. The End-of-phase report says that the land brought in PR #753's keying and no solver code. The machine records (`paper-comparison.json`'s `commit` and `machine.nanopnp`, and `ledger.json`'s `commit`) keep the run's sha, as written |
| 2 | Nit | `src/nanopnp/validation/paper.py:57`, `:107`, `:268` | Axis 1 (`.claude/rules/python.md`, in-code prose: no history; identifiers only in test names and commits). A docstring, a comment and a refusal cite "WP7.17's plan, D5", "D1's grounding" and "D8". Confirmed | Fixed (`793ab13c`). The bands' docstring says they were set before any run. The sign comment keeps §6.7's NOTE. The refusal says that the folder holds the paper's data and its frames. `validation/speedup.py:73` has the same pattern from WP7.16, outside this diff |
| 3 | Nit | `tests/tier1/test_paper_comparison.py:57` to `:175` | Axis 1 (§8.2.13 N1; §7.1's NOTE; `CLAUDE.md`, *Testing*). Partly confirmed. The reader's scale and sign, and the record's differences, statuses and rectification, are numbers that could be silently wrong, and VAL-16 starts from them, so they stay. The column refusal is an input refusal and no numerical gate. The band edges are a label printed beside the recorded difference, and they gate nothing (BC8). A wrong relabelling of a frame is not silent: the reference case checks no chain, and the generated case refuses a wrong chain at registration. The Markdown layout is formatting. `bc8` is a ruling, not a requirement identifier, so no test names it | Dropped `test_bc8_a_column_under_another_name_is_refused`, `test_bc8_a_band_holds_its_edge_and_none_lies_beyond_the_last`, `test_bc8_the_relabelled_frame_names_twelve_protomers_and_eleven_are_refused` and the Markdown assertion (`dfba1c2f`, `test: drop tests outside the test scope`). The knowledge concept's `verified` list lost the band test. The two kept tests were renamed without `bc8` (`793ab13c`). The plan's *Verification* row still lists "`band` at each edge", as delivered |
| 4 | Nit | `changelog.d/wp7.17.md:10`; `docs/plans/phase-7/wp7.17-the-close.md:6`; the knowledge concept's `description` | Axis 3 (FR-46). The text read "the mesh's own error 0.009 % of the current". 0.009 % is the bar: three times the estimate, which is the whole move across the ladder. The current moves 0.003 % (245.4049, 245.4081, 245.4123 pA), and the moves grow with refinement, so the verdict is `no-order` and the bar is no measured error. The phase plan and the concept's body already say so. Confirmed | Fixed (`793ab13c`). All three now say that the current moves 0.003 % across three meshes, with its bar 0.009 % and the verdict `no-order` |
| 5 | Nit | `src/nanopnp/validation/paper.py:186` | Axis 3 (physics rules: never return a plausible wrong answer). Partly confirmed. `read_published` returns 21 zero-bias rows with conductance `inf` and a transport number of about 1.001, a ratio of two round-off currents (3.6 × 10⁻¹⁵ A at 5 mM). Refuted that the record is affected: the grid holds no zero bias (NUM-26), `compare` reads only its 27 points, and the committed record contains no `NaN` | Fixed (`793ab13c`). `read_published` skips the rows at zero bias, and its docstring says why. The recomputed record is unchanged |
| 6 | Nit | `src/nanopnp/validation/paper.py:403`, `:789` | Axis 2 (QR-12). `compare` raised a bare `KeyError` for a point the paper's table lacks. `write_cases` reads the frozen case under `parents[3]`, and the `cases` leg had no `--repository` to redirect it. From a wheel that path is under site-packages, so the leg fails with a `FileNotFoundError` naming it. Confirmed | Fixed (`793ab13c`). `compare` refuses with `InvalidValueError` naming the salt and bias. The `cases` leg takes `--repository`, as `table` does. The module stays a script for a checkout (D11), as `speedup.py` is |
| 7 | Nit | `src/nanopnp/validation/mms.py:416` (`assert_in_the_fits_range`) | Axis 3 (physics rules: assert, don't hope). A `radius_nm` or `length_nm` of zero gives a grid along one line. A negative one gives a grid outside the domain. Either can pass while the sources leave the fit's range on the real domain. Confirmed | Fixed (`793ab13c`). A size that is not positive and finite is refused with `InvalidValueError` before any grid is built |
| 8 | Nit | `src/nanopnp/validation/mms.py` (`assert_in_the_fits_range`) | Axis 3 (physics rules and QR-12: a gate's refusal names the gate, the quantity and the location). Each refusal named the driver's range or the condition's minimum, but not where on the domain it occurs. Confirmed | Fixed (`793ab13c`). Each extreme is given with its `r` and `z`, and a NaN is reported at the point where it lies. The VER-99 tests still match |
| 9 | Nit | `src/nanopnp/validation/paper.py:91` | Axis 1 (in-code prose). The comment that describes the atom line sat above `_DIRECTORY`, a pattern for a folder path, instead of above `_ATOM`. Confirmed | Fixed (`793ab13c`): moved above `_ATOM` |
| 10 | Doubt | `docs/plans/phase-7/phase-7-library-foundations.md:278` | Axis 2 (RUL-P7.1-5; the End-of-phase report's "on the close's own tree"). The walks, the ledger and the speed-up ran on `6e454f1a`'s twin before the land. The tree that merges is `6e454f1a`'s, plus the later documentation commits, and it adds `main`'s keying change (`io/keying.py`, `io/artefact.py`, `io/case.py`, `io/resolved.py`, `pipeline/case.py`) and the 2wcd-shell golden. That change moves cache keys and no solve, so the numbers should hold, but nothing ran them on the landed tree | Left to the author. *Recommendation:* the ship's platform run on the head is the check. Its Tier 2 and the nightly walk's drift on the close's head confirm the report's numbers, and the report now names the land (`793ab13c`) |

The drop commit is `dfba1c2f`. The fix commit is `793ab13c` (`fix: close the review gaps in the comparison with the
paper and the range check`). This report is its own commit.

## Checked and found true

- **The comparison (BC8; RUL-7.17-1 to RUL-7.17-3).**
  - The sweep solves ClyA-AS on the shipped reference outline with the 50 frames bundled. The frozen case's
    electrolyte, boundary conditions, physics, numerics and outputs are read, not retyped.
  - All 27 rows are `ok`, with stabilisation `none` and 44,316 elements, both named in the record and the figure.
  - The current, conductance and transport number are set beside the paper's values, in the bands D5 registered.
    The measured column is at the 21 rows from −150 to +150 mV, with both differences. Nothing passes or fails.
  - The summary numbers in the plan, the knowledge concept and the changelog match the record. The largest
    differences are 1.15 % for the current and conductance, 0.00190 for the transport number, 1.14 % for the water
    flow and 1.50 % for the rectification. The measured differences run from 0.1 to 19.1 % (ours) and 0.4 to 19.2 %
    (the paper's).
- **Sign and unit (NUM-24; §6.7's NOTE).** Each column has a factor to SI and a sign of +1. A flipped sign on any
  column would show as a difference of about 200 %, so agreement within 1.2 % at both polarities confirms the signs
  for the current, the water flow and the transport number. A mistaken factor would show as a difference of orders
  of magnitude. Our transport number and the paper's `current_cation / current` are both the cation's share, positive
  at either polarity. The rectification is `|I(+V)| / |I(−V)|` for both, at exactly opposite biases.
- **The bands.** `band` gives an edge value to the tighter band, and a NaN to none. The transport number is banded by
  its absolute difference, everything else by the difference relative to the paper's value, as D5 says.
- **The mesh-error bar (FR-46; D5).** `Session.mesh_error` ran at 0.5 M and +50 mV with `meshes=3` and `ratio=1.25`.
  The record keeps every quantity's line and verdict.
- **REV-7.12-1 (VER-99's NOTE; RUL-7.17-4).**
  - `sources` checks each varying fit's driver and branch conditions on the same 41 × 81 grid of `[0, R] × [0, L]`
    that the test's helper used.
  - A `ManufacturedSolution` with `varying` and no domain is refused.
  - The three fixtures and the log-branch solution pass the domain, and the new tests of the driver and the branch
    are MMS gates, in scope.
  - VER-99's NOTE ends "which the sources check on the domain".
- **REV-7.18-3 (VER-93; RUL-7.17-4).** VER-93 (c) loses its schema words in the same commit that deletes the test.
  VER-47's test stays.
- **Records.** `decisions.py --check` passes. Each `open:` dropped from `holds-now.yaml` names a merged Phase 7
  package. AM2's Phase 12 part and the later owners stay.
- **Constraints.** No form, flux, measure, quadrature or tolerance changes. `validation/paper.py` imports
  Matplotlib inside `figure` and numpy nowhere at module level. The new `SystemExit` is listed in `BUILTIN_RAISES`.
  `validation` → `api` and `post` are existing edges.

## Not assessed

- The comparison's runs themselves, the walks, the ledger and the speed-up legs, which the task excludes. Their
  numbers were read from the record and the logs under `<git dir>/wp7.17/`.
- QR-07's whole solve, the platforms, the fold and `CITATION.cff`, which belong to `/np-ship phase 7`.
