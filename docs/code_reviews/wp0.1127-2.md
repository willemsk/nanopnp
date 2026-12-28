# Code review wp0.1127-2: Migration as a term with a switch, and the trial, part 1 of 5

2026-12-28 · PR #1129, base `7e80bd7a`, head `94ae8150` · scope: `git diff 7e80bd7a...94ae8150`, items 1 to 6 of the
plan [`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against PHY-04, PHY-21, PHY-22, NUM-14, NUM-26, NUM-27, §5.2, §5.3.1, §5.3.2, IF-03, VER-47, VER-62, VER-80 and
VER-133 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's twelve leads · status: completed. The plan's
review is [`wp0.1127.md`](wp0.1127.md).

Checks run: the diff of the code, the clauses, the guide, the plan and the tests, read against D11 and D12 and the
delegated choices Q1 to Q12. The case identifiers swept over the shipped cases and the recorded answers of the
workbench were read by their pattern and not one by one. The new tests were run on the reviewed head's code and failed
there, but for the half of the slope's test with migration on and the assertion of finding 7, which guard what is
right already. Three solves of the pore of `tests/tier2/physics/test_without_migration.py` between unequal reservoirs
with the flow, and three without it, decided finding 6. Tests run, all passing with the fixes: `tests/tier1/api/`,
`pipeline/`, `sweep/` and `post/`; `tests/tier1/physics/test_migration_term.py`, `test_qoi.py`, `test_switches.py` and
`test_composition.py`; `tests/tier1/mesh/test_case_schema.py`; `tests/tier1/gui/` `test_gui_physics_side.py`,
`test_gui_library_side.py`, `test_gui_route.py`, `test_gui_study_side.py` and `test_gui_analysis_side.py`;
`tests/tier2/physics/test_without_migration.py` and `tests/tier2/api/test_reversal_potential.py`;
`tests/tier1/architecture/`; and the `records` tests. The walks of VER-62 and VER-80 were not run again: no fix
touches a form, a coefficient or a solve. No gate, no benchmark, no sweep, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 12 are the hunt's leads, 13 to 15 the reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project/transfer.py:243`; specification axis (§5.3.1's NOTE on `physics.migration`; VER-133 (d)) | Confirmed. The import split the case's text as written and put its layers under today's identifiers, so an earlier list of terms lost its upgrade and the import failed | Fixed: the text is upgraded before it is split. New test of VER-133 (d) |
| 2 | Important | `src/nanopnp/api/project/models.py:1114`; specification axis (as 1) | Confirmed. A fork of an earlier fork copied its list as written into a file under v0.10, and every study of it was refused | Fixed: the source's file is read as its upgrade. Same test |
| 3 | Important | `src/nanopnp/api/project/models.py:1179`, `:1192`, `:721`; specification axis (as 1) | Confirmed. Values sent back carried the earlier list into a source under v0.10, and the preview compared a list as written with an upgraded one | Fixed: both files, and each fork that a preview reads, are read as their upgrades. Same test |
| 4 | Important | `src/nanopnp/api/project/library.py:363`; specification axis (VER-119 (h)) | Confirmed. The values that a model records of its source were not upgraded with the file that holds them, so an update was shown that no one made | Fixed in `io/models.py` `upgraded_model`, which upgrades them with the file. Upgrading them where the origin is read, as the lead proposed, would fail once an edit has moved the file's identifier. New test, which makes that edit |
| 5 | Important | `src/nanopnp/api/project/runs.py:734`; specification axis (VER-126 (i); §5.3.1) | Confirmed. The case's hash covers the identifier, so the route said of every study with an earlier finished run that it was never run | Fixed: where the recorded hash differs, a case recorded under an earlier identifier is compared by its hash as this version reads it. The reading is kept while the run's files stand. New test, which also holds that an edited study stands at no such run |
| 6 | Minor | `src/nanopnp/post/reversal.py:125`; physics axis (NUM-27) | Confirmed, with one correction: with the flow on, the current does move with the bias, through the body force on the charge that diffusion separates. Between 0.15 M and 0.3 M, 300 mV moved the total by 1.5 × 10⁻⁵ of itself, and by round-off without the flow. No bias in reach is a zero either way | Fixed: a case with migration off and nothing else that drives an ion is refused where it asks for `reversal_potential` or `reversal_crossing`, before any solve. PHY-23's pair and a registered term are still admitted. NUM-27's NOTE says so. New test |
| 7 | Minor | `src/nanopnp/physics/terms.py:102`; standards axis | Confirmed: nothing read `Term.part`. The plan places the field in item 1 for parts 2 and 4, so it stays | Fixed: the test of the equations as written holds it for the three models |
| 8 | Minor | `docs/design/kernel.md:80`; standards axis (living design documents) | Confirmed for `kernel.md`. The line in `CLAUDE.md` is with the author | Fixed in `kernel.md`: the term's row and the switch's row. `CLAUDE.md` is left, as told |
| 9 | Minor | `src/nanopnp/post/reversal.py:254`; physics axis (NUM-27) | Confirmed. Beside a chord conductance that is null for want of a resolved total, the slope was the difference of two such totals | Fixed: null between equal reservoirs without migration where either side's total is under the floor. NUM-27's NOTE says so. New test, with migration on as its control |
| 10 | Minor | `src/nanopnp/post/qoi.py:664`; physics axis (NUM-27) | Confirmed. `rectification` divided two round-offs | Fixed: it refuses a side whose total nothing drives, or is under the floor, as the sweep does. NUM-27's NOTE says so. New test |
| 11 | Minor | `src/nanopnp/gui/workbench/suites/physics.py:1454`; physics axis (PHY-21) | Confirmed. The chip's reason said that `poisson` keeps migration on | Fixed by its words and not by leaving it out, because VER-129 (a) gives every switch one chip: "poisson has no Nernst–Planck equation, so this switch changes nothing." Asserted in the test of a model of one field |
| 12 | Minor | `docs/guide/case-files.md:106`; standards axis (user documentation) | Confirmed | Fixed: the bullet names the two exceptions, and one more names the refusal of finding 6 |
| 13 | Important | `src/nanopnp/api/project/models.py:389`, `:918`, `src/nanopnp/api/project/studies.py:287`, `:356`; specification axis (as 1) | Confirmed, by the same cause as 1 to 3. `choose_physics` returned an earlier file's list as written, and setting it back, which is its undo, wrote it into the file now under v0.10, whose studies were then refused. An edit that set a list without Migration in an earlier file had Migration put in without a word, and not the refusal that §5.3.1 asks for | Fixed: each edit starts from the file as its upgrade. The undo is in the test of 1 to 3 |
| 14 | Minor | `specification/07-verification/02-tier-1.md:111`; specification axis | VER-133 (d) and (h) did not say what the fixes of 1 to 6, 9 and 10 add | Fixed: both say it, and §5.3.1's NOTE says which writes upgrade a list and how an earlier run is told |
| 15 | Trivial | the plan, last line; standards axis | The file ended without a line break | Fixed |

## Left to the author

- **`CLAUDE.md:123` names `nanopnp/case/v0.8`** (confirmed; the rest of finding 8). It has been put to the author.
  *Recommendation:* write `v0.10`.
- **The kernel page's table of switches lacks `density_continuity`** (confirmed, minor; older text:
  `docs/design/kernel.md`, *Switches as data and PHY-08's rule*). `io/switches.py` has had the switch since WP7.09.
  *Recommendation:* a review item, or the next edit of that page.

## Checked and found true

- **The split (PHY-04; VER-133 (a)).** The drift keeps its sign and its place in the sum. *Migration* follows
  *Nernst–Planck*, the bracket is negated once as before, and the test's oracle is one term that holds both parts. The
  manufactured solutions leave the drift out under the same switch.
- **Keys and stored states (VER-133 (b), (g)).** The solve's key leaves the switch and the term's name out while it is
  on, a composed list's key is held as a digest of the tree before, and a record without the switch is read with it on
  before either gate. A record against a case with migration off is refused by its key and by the switch alone.
- **No drift (NUM-14).** The wind is a zero of the gradient's own shape, and no `1/r` form or integration order changes.
- **When currents are round-off (NUM-26).** The library's driving terms are Migration and PHY-23's pair, read from the
  terms in force and not from the switches, and a registered term counts as driving. The check can be left out only
  between equal reservoirs.
- **The electrostatic models.** They admit the switch on alone, and a case that never sets it reads.
- **The test scope (§8.2.13 N1).** No test is dropped: each new one is of VER-133, or of a gate on a number, and names
  the failure it catches.
- **The trial and Q10 to Q12.** Each rule stands in the plan beside its outcome, and the outcomes follow from the numbers
  given. The solves are not in the repository and were not repeated.
- **Layering and guards (QR-13, CON-07, CON-10, CON-12).** `physics/` holds the one new weak contribution, the checks read
  its names, and no dependency is added.
