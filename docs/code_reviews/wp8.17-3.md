# Code review wp8.17-3: the first study, the next actions and the guided route, part 2 of the stack

2026-12-25 · PR #1086, base `b21c7606`, head `ddb8d31a` · scope: `git diff b21c7606...ddb8d31a`, against items 9 to 16 of
the plan
[`docs/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md`](../plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md),
VER-126 (a), (g), (h) and (i) to (o), VER-102 (r), FR-36, QR-10, §5.3.5, WB-08, WB-139, WB-151 and RUL-8.17-2 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads · status: completed. The plan's review is
[`wp8.17.md`](wp8.17.md), and part 1's is [`wp8.17-2.md`](wp8.17-2.md).

Checks run: the Python and TypeScript diffs, the specification, the design document, the guide and the tests read against
the plan's decisions. The recorded answers under `web/tests/answers/` were not read one by one. What was run on the
reviewed head's code to show a finding is said with the finding, and the tests run are listed at the end.

## Findings

Line numbers are the reviewed head's. Findings 1 to 12 are the hunt's leads, all confirmed; 13 is the builder's lead; 14
and 15 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/route.py:379`; specification axis (VER-126 (i); FR-36) | A run that failed or was stopped before any stage marked steps 1 to 3 as done, and step 1 said that a tilted structure stands along the z axis | Fixed in the commit that holds this report. An ended run counts a step only where the store holds its result. A run that waits still counts, as the plan decides, and the card then says that the run reads the structure on its way. The plan's outcome on item 13 is corrected |
| 2 | Important | `src/nanopnp/structure/orient.py:575`; specification axis (§5.3.5: a file that does not read as a structure SHALL be refused) | An empty `.cif` or `.pdb`, a `.cif` of two data blocks, and a cut or damaged `.gz` each raised a bare exception, which the server answers with status 500 | Fixed in the same commit: `chain_group` refuses each in plain words. A refusal no longer shows the path of the server's temporary copy |
| 3 | Important | `src/nanopnp/gui/web/route.py:386`; specification axis (VER-126 (i)) | Step 1 called a structure loaded where the molecular model names none, and called a file that is gone tilted | Fixed in the same commit. The step lights the structure file's field, or says that the study reads no structure where the continuum model gives the pore. Step 2 follows |
| 4 | Important | `web/src/frame/Route.tsx:290`; specification axis (WB-08; VER-126 (l)) | Only the wheel ended the search for the control, so a swipe, a scrolling key or a press was answered by a jump back for up to 10 s | Fixed in the same commit: a touch, a press and a key end it too. On the card only a scrolling key does |
| 5 | Important | `web/src/frame/Route.tsx:451`; specification axis (VER-126 (l)) | *Show it* could move the keyboard focus long after it was pressed | Fixed in the same commit: the wish for the focus ends with the search |
| 6 | Important | `web/src/frame/FirstStudy.tsx:73`; specification axis (VER-126 (n); FR-35) | A first study refused while the user was in the Library was refused without a word, and a second upload could start beside a first | Fixed in the same commit: the work and its refusal are kept in the page's store, and a notice gives the refusal where the panel is not shown |
| 7 | Important | `web/src/frame/Route.tsx:346`; specification axis (VER-126 (l)) | The route left over an empty project dropped the focus to the page's body | Fixed in the same commit: the first study's panel takes it |
| 8 | Minor | `web/src/frame/commands.ts:478`; specification axis (WB-151) | A route asked for with no project opened later in any empty project of the tab, after its dialog was cancelled | Fixed in the same commit: closing *New project* without a project gives the route up |
| 9 | Minor | `web/src/frame/FirstStudy.tsx:189`; physics axis | The PDB ID box suggested 2WCD, whose two rings give the point group C24 | Fixed in the same commit: it suggests 7AHL, the α-haemolysin heptamer. The entry was not fetched here: that its file holds one ring is from general knowledge of it |
| 10 | Minor | `src/nanopnp/gui/workbench/suites/meso.py:244`; specification axis (VER-126 (j)) | With a supplied outline, Meso's empty molecule asked for a build that its tool does not have, with no button | Fixed in the same commit: it leads to the molecular model's own build |
| 11 | Minor | `suites/molecular.py:1926`, `suites/study.py:873` and `:712`; specification axis (VER-126 (j)) | Three empty states led to a field that is held | Fixed in the same commit: they lead to the ensemble's build, to *Runs*, and to the sweep's form, which says why it is refused |
| 12 | Minor | `web/plugins/views/plot/view.ts:876`; specification axis (VER-126 (m)) | A read of an empty view took the focus from its button | Fixed in the same commit for the plot, the map, the molecule, the table, the project map and the Library's matrix, by `chrome.ts:nextHeld` |
| 13 | Minor, older code | `web/src/frame/Form.tsx:436`, `CodeControl`; specification axis (VER-102 (r)) | A code box that is left between a new value's read and its next draw sends the old text again, over the new value. Reproduced with a test that was not kept: the box sent "old" after "new from elsewhere" was read | **Left to the author**, as a review item: the diff does not change this control. *Recommendation:* a chore that gives `CodeControl` the reference that `7abde82` gave `TypedControl`, with the same test |
| 14 | Minor | `src/nanopnp/gui/web/route.py:201`; specification axis (VER-126 (i)) | A structure file damaged after its study was made would end the route's read with a bare exception, as in finding 2. Read, not run | Fixed in the same commit: the file counts as not upright |
| 15 | Minor, older code | `src/nanopnp/structure/read.py:180`, `load_universe`; specification axis | The readers raise the bare exceptions of finding 2 for every other caller, so stage 1 and Prepare structure do not refuse a damaged file in words. Shown with `protein_chains`, which only calls the reader; the walk was not run | **Left to the author**, as a review item. *Recommendation:* a chore that turns them into `StructureInputError` in `load_universe`, after which `UNREADABLE` can go |

## Checked and found true

- **`7abde82`, the fix that the hunt did not read (VER-102 (r)).** `TypedControl` compares what is typed, sent and read
  through references set together, so no draw stands between them. Each place that sets the box's text sets its
  reference. Its test leaves the box between the two draws.
- **The first study (§5.3.5; RUL-8.17-2).** It is one change under the project's lock, asks again whether the project is
  empty once it holds the lock, and takes back every file when an error ends it. The preset is copied as from the
  Library, so no coefficient is written in Python.
- **The orientation (physics axis).** `Placement.upright` uses stage 1's own limit, `ORIENTATION_LIMIT_DEG`, with the same
  comparison. Its axis is the preparation's estimate, not stage 1's symmetry fit, so near the limit the two may differ;
  stage 1's refusal then still lights *Save prepared structure*.
- **`Project.runs.standing`.** A run stands only where the hash of the whole case and the text of every input agree, so
  a conductance of another bias is never shown as the study's.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or tolerance.
- **The test scope (§8.2.13 N1).** No test is dropped: VER-126 and VER-102 (r) name each new one.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** The shell reads what a step needs from the library; no new
  dependency.

## Tests run

All passed with the fixes. The new tests of findings 1 to 3, 5, 7, 8 and 12 (the table and the molecule) were also run
on the reviewed head's code and failed there; that of finding 6 did not end there within a minute. Finding 4 shares its
test with finding 5, which asserts the focus and not the scrolling. The new assertions of findings 10 and 11 were not
run on the old code, and findings 9 and 14 have no test.

- **Tier 1, the workbench:** `test_gui_route.py`, the walk (k) with it, `test_gui_scenes.py`, `test_gui_answers.py`,
  `test_gui_frame_side.py`, `test_gui_molecular_side.py`, `test_gui_meso_side.py` and `test_gui_study_side.py`. One
  recorded folder, `molecular/pore`, was recorded again for finding 11.
- **Tier 1, the library:** `test_project_first.py`, `tests/tier1/structure/` and `tests/tier1/architecture/`.
- **Component:** `route`, `first.empty`, `settings.empty`, `dialogs`, `project` and `robust` of `web/tests/frame/`;
  `library`, `molecular` and `study` of `web/tests/suites/`; `map`, `plot`, `table` and `molecule` of
  `web/tests/views/`.
- **Browser:** `test_gui_first_study.py` and `test_gui_frame.py`, over the page built with the fixes.

No benchmark, no sweep, no gate, no `--nightly`.
