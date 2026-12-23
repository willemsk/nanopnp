# Code review wp8.29-2: the sweep's generators and the cluster script, part 1 of 2

2026-12-23 · PR #1037, base `f031ff57`, head `206ba016` · scope: `git diff f031ff57...206ba016`, items 1 to 9 of the
plan
[`docs/plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md`](../plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md),
against VER-123 (a) to (i), FR-24, FR-25, FR-31, FR-39, CON-07, QR-13, NUM-18, VER-36, VER-46, VER-62, VER-108,
VER-122, RUL-8.29-1 to RUL-8.29-4, RUL-P8.4-12 and §5.3.3 to §5.3.5 · reviewer: `np-reviewer`, Opus 5.6, with the
`/code-review` hunt's five leads · status: completed. The plan's review is [`wp8.29.md`](wp8.29.md).

Checks run: the library, the command line, the tests and the documentation of the diff read against D1 to D8. The new
tests of findings 1 to 4 were run on the reviewed head's code and failed there. A throwaway script, not kept, read 23
kinds of CSV cell through the case's own fields, and planned sweeps over `NaN`, `inf` and `#N/A`. Tests run, all
passing with the fixes: `tests/tier1/sweep/`, `tests/tier1/architecture/` and
`tests/tier1/api/test_project_copies.py`. Not run here: `tests/tier1/api/test_project_preflight.py`,
`tests/tier1/pipeline/test_run_record.py`, `tests/tier1/gui/test_gui_study_side.py` and
`tests/tier2/examples/test_examples_readmes.py`, whose code the fixes do not touch. No gate, no benchmark, no
`--nightly` and no browser file.

## Findings

Line numbers are the reviewed head's. Findings 1 to 3, 6 and 7 are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/sweep/generate.py:268`; physics and specification axes (§5.3.4; VER-123 (d)) | Confirmed. A cell `#N/A` or `#DIV/0!` is a YAML comment, so it read as null, and the optional `electrolyte.trans_concentration_M` took it: the point planned with equal reservoirs. A required field refused it | Fixed: a cell that gives no value and is not written `null` or `~` is refused, naming the file, the row and the column. §5.3.4 says so. New case in the test of the CSV refusals |
| 2 | Important | `src/nanopnp/sweep/cluster.py:131`; specification axis (§5.3.4, "Every array SHALL wait for the one before") | Confirmed by running the submission script against a stand-in `sbatch`. With a cluster named, `--parsable` prints `<job>;<cluster>`, and the next array was given `afterany:1;genius`. That Slurm refuses it was not tested, for want of a Slurm here | Fixed: the script drops the cluster after each submission, the collecting job's too. New test runs the script with a stand-in `sbatch`; it is skipped on Windows, since the script is bash for a cluster |
| 3 | Important | `src/nanopnp/sweep/document.py:373`; specification axis (§5.3.5; VER-123 (i)) | Confirmed. `linked_files` gave nothing for a sweep file that does not load, so an export left the CSV out and an embed left the sweep naming the old path, both without a word | Fixed: the CSVs are read from the file as written, as a sweep's models are. The plan's item 3 said "none where the file does not load"; its sentence is corrected. New test of the listing, the export and the embed |
| 4 | Minor | `src/nanopnp/sweep/plan.py:654`; specification axis (§5.3.4; VER-123 (c)) | Confirmed. The older warning of an axis that no warm start crosses counts that axis's values alone. Crossed with a sample, which is now such an axis too, one plan said that 16 members climb the ladder and that 2 do | Fixed: both lines give the count of members that climb. New test |
| 5 | Minor | `src/nanopnp/sweep/generate.py:224`; specification axis (FR-25) | Doubt. The CSV was read twice, for its rows and for its digest, so a file saved between the two would be recorded under a digest of other points | Fixed: the file is read once. No test, since the gap cannot be reached without patching the read |
| 6 | Important | `src/nanopnp/gui/web/study.py:709`; specification axis (VER-123 (k)) | Confirmed on this head. The kept plan's signature does not hold the linked CSV, so an edited CSV leaves the old plan on the screen | Left to part 2, which holds the fix: the plan gives it to item 11, and `planned` there takes the stamps of the CSVs the sweep names. A second fix here would only conflict with it |
| 7 | Important | `src/nanopnp/gui/web/study.py:506`; specification axis (WB-144; VER-123 (j)) | Confirmed on this head. A linked CSV that is gone or refused shows as a study with no axis | Left to part 2, which holds the fix: `read_sweep` there carries the refusal, and `_plan` returns it. *Recommendation* for 6 and 7: merge the two parts together, or part 2 soon after part 1 |

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped. Each test of the diff is of a claim that VER-123 (a) to (i)
  names, its refusals among them.
- **The generators (D2, D3).** The rounding, the exact negatives, the origin's tie and the order of the ranges follow
  §5.3.4, and the logarithmic forms take two ends of one sign. `NaN` and `inf` in a CSV are refused when the sweep is
  planned, by the case's own checks.
- **A sample's starts (D4; RUL-8.29-1; NUM-18).** Each sampled point is a root in wave 0, and a crossed axis chains
  inside it.
- **The estimate (D7; RUL-8.29-3).** The medians, the fall-back between the two kinds of solve, the waves' times and
  the sentences follow §5.3.4. A build time is carried only within one run folder, so no build counts twice.
- **The scripts (D8; CON-07).** No scheduler library is used, the arrays cover each wave once, and every path in a
  command is quoted.
- **Example 05.** Nothing but dated records names the removed `render_slurm.py`.
