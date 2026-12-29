# Code review wp0.1151: Tidy the code base before the next phases, the plan's review

2026-12-28 · PR #1151, head `449521e` · scope: the plan
[`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md) and its amendments
(VER-134, its line in Appendix A, §8.1, §8.3, and the ruling record with its sidecar), against `SPECIFICATION.md`,
RUL-0.1151-1 to RUL-0.1151-6, the code at that head and `np-plan/wp.md` · reviewer: the main session of `/np-carry`,
`code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.6 ·
status: completed.

Checks run by the fixer: each finding read against the code it names; the import graph, the layering rows and the top-level
statements of the 31 modules listed from the syntax trees, by scripts outside the repository. No solve, and no test of the
repository but the `records` tests.

## Findings

All thirteen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed, two with a correction
to one of their statements (4 and 7). None changes a ruling of the author's. The author was away, so two choices were taken
by the session under the author's instruction to run autonomously. The ruling record's NOTE gives both, and neither is a
ruling.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Plan, line 387; item 9 | The shipped models' project file declares `nanopnp/project/v0.9`, and no item named it. Confirmed: `first.py` and `library.py:_opened` read it through `open_folder` | Fixed: item 9 rewrites it to `v0.10`. It is the only project file tracked. A test takes a shipped model after a refusal of the user's library |
| 2 | Important | Line 98; D5 | The user's own library is a project under `v0.9`, and would be refused with no way forward. Confirmed. The refusal comes before a save writes anything, and the Library suite already shows the rest beside a library it refuses | Fixed, a choice of the session's: no conversion, which RUL-0.1151-5 excludes, and a refusal that names the lines to edit. D5, the In brief, the guide's page on the library and VER-109's row say so |
| 3 | Important | Line 386; item 8 | The importers of the conversions and three test files were missing. Confirmed, with `library.py`, `models.py`, `runs.py`, `studies.py` and `transfer.py` the whole list | Fixed: item 8 names them. `runs.py:_hash_as_read_now` moves from item 9 to it, since it imports `EARLIER_SCHEMAS` |
| 4 | Important | Line 387; item 9 | Files that use the item kind `comparison` were missing. Confirmed for `folder.py`, `transfer.py` and `follow.py`. Not so for the other two: `cli/reading.py:comparison` compares two runs, and `suites/analysis.py` uses the data node of the results file | Fixed: item 9 names the three, and *Grounding* says which uses stay |
| 5 | Important | Line 98; item 9 | VER-112 (a) still asked for a comparison file to move. Confirmed, and (b) for one named `shown`; VER-115 (d) also has a read take one in, which the finding did not name | Fixed: item 9 amends the three, with rows of their own. The renaming of an entry `shown` of the results file stays, because that file's schema does not change |
| 6 | Important | Line 387; item 9 | "nanopnp 0.9.0 opens it" is wrong for a project of a later build. Confirmed: v0.9.0 refuses `case/v0.10` | Fixed: *The refusals* gives each message by what to edit, and names no release |
| 7 | Important | Line 393; D6 | The moved lines would leave the checks that walk `src/nanopnp`. Confirmed, with other identifiers: VER-61's cycles, VER-70, VER-72, VER-88 and the run record's guard. VER-64 reads the registered stages, none of which moves, and VER-65 the library's use of the backend | Fixed: D6 keeps the five over both folders, and *The tools under the checks* says how. The layering record and the backend's list stay the installed library's, and the seven rows the first loses are in *Grounding* |
| 8 | Nit | Line 286; item 6 | Module-level statements went uncompared and unplaced. Confirmed. The table also put `CHARGE_FORMS` above the document that reads it, a circle | Fixed: `--moved` compares every top-level statement, the part **forms** holds the registrations, and `CHARGE_FORMS` goes down to **document** |
| 9 | Nit | Line 27 | *Your call* left out three development tools and 14 test files over the limit. Confirmed, by count | Fixed: the check covers `src/nanopnp_dev/` too, with the three on its list, and *Your call* and *Out of scope* name both groups |
| 10 | Nit | Line 446; item 42 | No assertion that the list holds no Python file. Confirmed | Fixed: item 42 adds one for `src/nanopnp/`, and VER-134 (a) says the same |
| 11 | Nit | Line 394 | The physics rules would not load for the moved files. Confirmed | Fixed: item 13 adds the path, and corrects the address of `write_dx` in the Python rules |
| 12 | Nit | Line 96; D3 | Items that shrink or move a listed file did not name the size test. Confirmed | Fixed: said once above the items, and named in items 8, 9, 19, 25, 28, 29, 30 and 36 |
| 13 | Nit | Line 299 | A split would change the logger names that a user sees. Confirmed: nine of the 31 modules log | Fixed: a part logs under `__package__`, which is the old name, and the comparison reads it so. The three modules of D7 that log keep their names too |

**What the fixer found besides**, each now in the plan:

- With the setting that reopens the last project on, as it is by default, a refused last project would stop the workbench from
  starting after the upgrade. Item 9 has it start with none and log the refusal (D5).
- A run solved under an earlier identifier is refused too, since its manifest embeds the case, and it cannot be edited. The In
  brief, D5, the project's refusal and the guide say so.
- A physics model that was taken from a library records its source's list of terms, which its refusal must name as well.

## The word targets

With the fixes the plan holds about 9,300 words against a target of 3,500: 2,150 in the grounding, 2,000 in the details
against 1,000, and 5,100 elsewhere against 1,500. Before the review it held 7,700, 1,700, 1,600 and 4,300. The growth is the
refusals' words, the checks over the moved tools, the importers and the tests of each; every one is a check or a fact that a
builder would otherwise guess (RUL-p988-3).
