# Code review wp8.19: the close of Phase 8, the plan's review

2026-12-26 · PR #1103, head `836cf89b` · scope: the plan
[`docs/plans/phase-8/wp8.19-the-close.md`](../plans/phase-8/wp8.19-the-close.md) and its amendments (the Phase 8 plan's
entry and criterion 7, the phase's record, the position page, REV-258 and the ruling record), against
`SPECIFICATION.md`, RUL-8.19-1 to RUL-8.19-8, §8.4.6, the Phase 8 plan's criteria and `np-plan/wp.md` · reviewer: the
main session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a
fresh `np-planner`, Opus 5.6 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `836cf89b`, in the files that it names and those that
its fix now names. Three things were tried and not only read:

- **The counters' proof (finding 11).** Example 01 was run to its quantities twice, the second time with
  `SOLVE_ALGORITHM_REVISION` and `CYLINDER_REVISION` raised by one. Stages 5 and 10 gave back the recorded hash with
  the counter's earlier value alone, and stages 6 and 11 with their recorded inputs.
- **Lumino's patch (findings 2 and 3).** On the published `@lumino/widgets` 2.11.0, in a folder outside the checkout,
  the change is a patch of 53 lines on `dist/index.es6.js`. `patch-package` 8.0.1 applies it at `npm ci`, passes over a
  package already patched, and exits 0 on a patch that does not apply unless it is given `--error-on-fail`.
- **OPM's interface.** Its description, which the author named during the review, was fetched and read whole, and one
  entry was looked up by its PDB ID.

No gate, no test, no benchmark and no browser was run here.

## Findings

Line numbers are the reviewed head's. The first sixteen are important, the last seven nits.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 339; item 26 | The fix of REV-8.28-4 named the project map's topics, which hold `analysis:results` already. Confirmed | Fixed: `LIST_TOPICS` in the table, the grounding, item 26 and the row, which asserts the topics of *Runs* and of each of Study's tools |
| 2 | Important | Line 350; item 29 | `release.yml` builds with `npm ci` and `npm run build`, never through `just web`, so the released wheel would hold Lumino unpatched. Confirmed | Fixed: `patch-package --error-on-fail` runs as `postinstall` and at the head of `build`, so both of the release's commands apply the patch or fail. `release.yml` needs no change. Item 29 builds by its two commands from an empty `node_modules` |
| 3 | Important | Line 568; item 29 | An installed checkout would never receive the patch, since only `package-lock.json` is compared. Confirmed | Fixed: item 29 holds the `justfile`; the recipes `web` and `web-test` compare the lock and the files of `patches/`, and `web-test` checks the patch first |
| 4 | Important | Lines 377 and 389 | A default could not be told from a typed value, for `form` with OPM and for `centroid_z_nm` with `keep_height`. Confirmed | Fixed: both default to `None`, in the functions, `ProjectInputs.fetch` and the two options, and are resolved inside. `fetched_name` takes the source too, since the workbench asks it for the file's name |
| 5 | Important | Line 340; item 5 | `check_document` checks a sweep's base case too, so the refusal placed there would refuse sweeps and `mesh_error`. Confirmed | Fixed: the check stands at the head of `pipeline/run.py:run_document`, the one entry of every walk, where the walk reaches the quantities. A sweep's point never holds the words (`SWEEP_ONLY_OUTPUTS`). `run.py` is lane B's, so the fix moved from item 5 to item 18 |
| 6 | Important | Line 337; item 15 | The page's side of the notebook's start was not planned: the blank tab would go to an address not known yet. Confirmed | Fixed: *The notebook server*, new in the details, gives the write's answer, a read of the address or the refusal, its topic, and what the page does. Item 15, lane B and a new verification row name `web/plugins/analysis/index.ts` |
| 7 | Important | Line 331; item 12 | The half of REV-8.15-3 in `outdated.py` was left out. Confirmed | Fixed: item 12 and lane B hold it. A run that could not be compared, or whose answer is a refusal, is read again after the same pauses and shows its last whole answer meanwhile |
| 8 | Important | Line 343; item 17 | `catch_up` drops held builds and refusals and touches no step of the history, against the plan's words. Confirmed | Fixed: `settle` calls `history.py:forget` for each model and study whose file it takes. Leaving to the next catch-up what the write did not record, the item's own way, cannot be built: a write's record holds another program's change within it too. The row asserts the refusal, the build and the steps that stand |
| 9 | Important | Line 55; D7 | Criterion 4 has the close measure each A and AA criterion over the whole, and D7 did not. Confirmed | Fixed: the 55 criteria are walked whole at item 54, so no criterion changes and nothing goes to the author |
| 10 | Important | Line 334; item 13 | `forget_project` does not wait for a solve of the earlier project, which would write into the new one. Confirmed | Fixed: `open_project` calls `vacate` first, as `_created` does, and refuses where the solve does not end in 15 s. The row keeps an entry running |
| 11 | Important | Line 346; item 6 | Two of the three counters are recorded nowhere that a reproduction reads. Confirmed | Fixed: *A moved counter*, new in the details, reads the recorded value from neither the manifest nor the store. It works the recorded hash out again with each earlier value and with none, which also proves that nothing else moved, and serves a run from before the counter existed |
| 12 | Important | Line 660 | The verification row lowered values that a manifest does not hold, and moved no hash. Confirmed | Fixed: the function is tested on artefacts that the test builds, a `C1` and an `axis: cavity` structure among them, and one reproduction runs with the constants raised |
| 13 | Important | Line 345; item 8 | Off Windows, `end_tree` would kill the `--dev` worker outright, which never made a group of its own, and orphan its notebook servers. Confirmed | Fixed: `end_tree` on Windows alone, and `terminate()` elsewhere, as today |
| 14 | Important | Line 545; items 23 and 24 | The functions between the form and `orient_pore` were not named, so a kept height would not reach the saved file or the preview. Confirmed | Fixed: the details and item 23 name `placement`, `prepared_pore`, `Draft`, `draft`, `prepare_choices` and what follows them, and put the height among the hashed choices. A row checks the preview against the saved file |
| 15 | Important | Line 330; item 21 | A save renamed the chains in the file and left the model's `chains` in the old names. Confirmed | Fixed: the save writes both, and Prepare translates back where it reads the original file. The map covers the chains not kept too, since a tick may add one, and a map of the kept ones alone would leave a name with two meanings |
| 16 | Important | Line 521; item 21 | The record's new field had no name, type or default, and an older record that no longer validates reads as none. Confirmed | Fixed: `chain_names: dict[str, str]`, empty by default, and `height`, `"typed"` by default. The row reads a record with neither |
| 17 | Nit | Line 357; D9 | A mark cleared as a tab is hidden is missing from the copy of a background tab. Confirmed | Fixed: cleared on `pagehide` alone and set again on `pageshow`. The rows cover a hidden page and a copy of one. A tab that crashed or was discarded takes a new identifier, which the table says |
| 18 | Nit | Line 418; item 11 | `sweep collect` without `--store` contradicts VER-123 (h), which lane A may not amend. Confirmed | Fixed: lead 13 moved to the serial item 25, which amends the clause; the changelog names the option and what an earlier script needs |
| 19 | Nit | Line 338; item 16 | How the launcher takes the token and hands it on was not said. Confirmed | Fixed: one line on a pipe held open, and a second pipe to Marimo that the launcher closes. The launcher also ends when Marimo does, so that a server that has gone is still seen |
| 20 | Nit | Line 334; item 13 | An export copies the project file, and so the identity. Confirmed | Fixed: an export is a project of its own and gets a new identity |
| 21 | Nit | Line 573; item 31 | The published interface, `web/src/workbench-api.d.ts`, was not named. Confirmed | Fixed: item 31 names it and item 58 the changelog's line. An unmerged phase's changes go to `changelog.d/`, and not to `CHANGELOG.md` as the finding has it |
| 22 | Nit | Line 32 | The In brief counted four changed designs, all in part 1; there are five, one in part 2. Confirmed | Fixed there and in the position page. The ruling record keeps its four, which are what that question showed the author; the fifth is RUL-8.19-8's |
| 23 | Nit | Line 62; D14 | The lanes' time was shorter than lane B alone. Confirmed | Fixed: 390 and 730 minutes after the moves of findings 5, 6, 7 and 18, so 1,120 serial and 745 in lanes, a gain of 375 |

## OPM's interface

During the review the author wrote: "The API is also described in this json file:
https://opm.phar.umich.edu/swagger-opm-api.json". The file is what OPM's page `/download` draws. It agrees with the
plan on the interface's address. It gives an entry's records by PDB ID, in lower case, and no structure file, so the
address of a file still rests on the site's own script. It states the interface's licence, Apache 2.0, and no terms for
the files. No choice of the author's changes. The grounding and RUL-8.19-8 hold this and the author's words, and item
22's check of the page in a browser is gone, with the question to the author that it might have raised.

## The word targets

With the fixes the plan holds about 13,700 words: 6,300 outside *Grounding* and *Implementation details*, 3,300 in the
grounding and 4,100 in the details, against targets of 3,500 for the whole, 1,500 for the first and 1,000 for the
details. Before the review it held 11,000, 5,500, 2,700 and 2,800. The plan places 56 review items, grounds 42 fixes and names each one's test, and sixteen of the
findings asked for a design that the builder would otherwise have made: the notebook server, the moved counter and the
chains' names took the most. No check and no grounding fact was cut (RUL-p988-3). Open: none.
