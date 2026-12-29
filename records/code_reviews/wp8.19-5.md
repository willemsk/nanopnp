# Code review wp8.19-5: the close of Phase 8, part 4, the measures, the last fixes and the records

2026-12-27 · PR #1108, base `9ab777ed`, head `bf219a15` · scope: `git diff 9ab777ed...bf219a15`, against items 48 to 60 of the
plan [`docs/plans/phase-8/wp8.19-the-close.md`](../plans/phase-8/wp8.19-the-close.md), §5.3.5, QR-16, VER-102, VER-103,
VER-112, VER-114 to VER-116, VER-119, VER-122, VER-124 to VER-126, the Phase 8 plan's criteria 4, 6 to 8 and 14 to 16,
REV-258, REV-8.19-7 and RUL-8.19-1 to RUL-8.19-9 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads ·
status: completed. Part 3's review is [`wp8.19-4.md`](wp8.19-4.md).

Checks run: the code, the tests, the scripts, the clauses and the records read; the recorded answers, the digest's pictures,
the log of measures and the ledger's lines not read line by line. Tests run, all passing with the fixes: the component tests
of `web/tests/views/{map,plot}.test.ts` (89) and of `suites/` and `frame/` less those tagged `ci` (214), Tier 1's Analysis,
scenes, Meso, Molecular, Continuum and charge files (393), and VER-122 over every recorded folder (55). On the fixed code the
kit's K1, K2, `cut`, `words`, K3 and K11 were taken on the 84 states of Analysis, Meso, Molecular and the shared views, and
Analysis's C3: all hold. No gate, no benchmark or speed mark, no sweep, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, in its order; 10 to 14 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important, confirmed by a run | `.claude/scripts/gui/exact.py:321`; specification axis (criterion 8) | Analysis's C3 failed on the names of unlabelled probes, whose spaces no longer break since the ship's screen fixes, with every number equal | Fixed: the script expects those spaces, written apart from the server. C3 holds on the page as it now is, with a largest difference of 0 and no change to the tolerance |
| 2 | Important, confirmed by a failing test | `web/plugins/views/plot/plot.css:26`; specification axis (VER-125 (o)) | In a low view a plot's table, switched on, was 1 px high, and no scroll reached it | Fixed: it keeps 120 px, and the view scrolls to it, with a test |
| 3 | Important, confirmed by a run | `src/nanopnp/gui/workbench/suites/analysis.py:3831`; physics axis | A comparison listed 0.1 V and 0.10001 V as `+100 mV and +100 mV` | Fixed: the figures rise until unlike values differ, in the comparison's name in the tree too, with a test |
| 4 | Important, confirmed by a failing test | `web/plugins/views/map/furniture.ts:749`; specification axis (VER-103 (ab); QR-16) | The keys' focus fell to the page where the notes that held it moved under the plot | Fixed: the map takes it, with a test |
| 5 | Important, older, confirmed by a run | `src/nanopnp/structure/read.py:153`; standards axis | A trajectory refused for its atom count stays open until Python collects garbage, so that Windows neither deletes nor replaces it | Fixed after the review, below |
| 6 | Minor, confirmed | `src/nanopnp/gui/workbench/scenes.py:1494`; physics axis | A difference's map named the 99th percentile as its colours' end also where `map_scale` had fallen back to the largest value or to 0.5 | Fixed: each of the three ends has its own words, with a test against `map_scale` |
| 7 | Minor, confirmed by a run | `src/nanopnp/gui/workbench/suites/analysis.py:4333`; specification axis | A map had a note on arrows or streamlines that it did not draw | Fixed: the note names the layers drawn, with a test |
| 8 | Minor, confirmed | `CHANGELOG.md:86`; specification axis (§5.3.5) | The release note said that a prepared file's chains are kept when every chain is ticked, where stage 1 refuses the build until the structure is prepared again | Fixed, in the guide's sense |
| 9 | Minor, confirmed | `src/nanopnp/gui/workbench/forms.py:507`; standards axis (WB-127) | *Record*'s tables had the head *Value* over the names, which their sister tables had lost | Fixed; the nine folders of answers that hold such a table are recorded again |
| 10 | Important, confirmed | `docs/design/audit/wp8.19.json:2`, `docs/plans/phase-8/phase-8-the-workbench-rebuilt.md:416`; specification axis (criteria 4 and 8) | The audit called item 60's fix the package's last change to code, and the report did not say that the ship's screen fixes had changed styles, words and code after every mark. Only K1 and `cut` had been taken since, on 10 states | Fixed: the marks named above were taken again with the review, and the rest after it, below |
| 11 | Minor, confirmed | `specification/07-verification/02-tier-1.md`; specification axis | The ship's screen fixes specified behaviour that no clause held: a difference's notes, the first run's layers, a comparison without the case's name, the spaces in Analysis's names, and *Go to Build* | Fixed: VER-114 (k), VER-125 (d) and (g) and VER-126 (j) hold it, with VER-103 (ab) and VER-125 (o) for findings 2 and 4 |
| 12 | Minor, confirmed | `docs/plans/phase-8/phase-8-the-workbench-rebuilt.md:553`; specification axis (§8.4.6) | The report gave ten items to the re-plan and left out REV-8.19-8 to REV-8.19-12 | Fixed: fifteen |
| 13 | Minor, confirmed | `specification/history/wp8.19-the-close.md:84`; specification axis | The record held no NOTE of the session's choice at the ship, which defers those five items | Fixed: a NOTE from what the five items say, open to the author's change like the others |
| 14 | Minor, confirmed | `tests/tier1/gui/test_gui_continuum_side.py:574`; standards axis (§8.2.13 N1) | `test_ver105_a_head_stands_over_the_names_of_the_region_built` checks a look that VER-105 does not name | Dropped, in its own commit |

**Taken after the review** (finding 10). A map's key and notes are now measured at each of its draws
(`furniture.ts:reach`), a drag's frames among them, and the speed marks were older than that. At `e503172a5`, C1, C2, K7,
P2 and the redraw were taken again in software, alone on the machine, and K1 to K3, K11, `cut` and `words` on the 145
states of the frame, Library, Study, Physics and Continuum. Every mark is met. Continuum's keys missed one action at
their first take, beside three other measures, and met alone: the script checked a build before it had ended
(`68a3d09eb`). Since then no file under `web/` has changed, and under `src/` only the text of two log lines. The card's
measure was not taken again. The numbers are in [the audit](../design/audit/wp8.19.json).

**Fixed after the review:** the refused trajectory's file (finding 5). The main session pulled it into this package on the
author's delegation; the choice is open to the author's change. A trajectory refused for its atoms, or that cannot be read,
is now closed in each format, as is the structure's file, and the message is the same.
`test_ver48_a_structure_read_or_refused_is_not_held_open` covers it with seven refused trajectories that fail without the
fix. One case was not in the finding: MDAnalysis never closes a TRR file whose first header it cannot read, not even once
Python collects garbage. `structure/read.py:_check_trr_header` therefore refuses such a file before MDAnalysis opens it, in
MDAnalysis's own words.

The report's sizes are of an earlier commit, as it says; the hand-off already has the ship bring them up to date.

## The commits after the review

2026-12-27 · base `bf219a15`, head `bdac41e8` · scope: five commits, each on its own diff: `2ec4491b3`, `647848fb5`,
`2c061c4bf`, `68a3d09eb` and `b24525347`, against VER-48, VER-88, VER-126 (k) and criterion 4 · reviewer: `np-reviewer`,
Opus 5.6 · status: completed. The two items that these commits leave open, REV-8.19-13 and REV-8.19-14, were not judged.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 15 | Minor, confirmed | `specification/07-verification/02-tier-1.md:42`; specification axis | The commits and the test cite VER-48 for a file that is not held open, and the clause did not say it | Fixed: VER-48 says it, of a structure read and of a structure or trajectory refused |
| 16 | Minor, confirmed | `src/nanopnp/gui/web/queue.py:252`; standards axis | The error's class went into the workbench's log alone. The server's own log, written two lines above, still gave the text alone, which some errors lack | Fixed: both lines name the class |
| 17 | Minor, confirmed | `knowledge/log.md`; standards axis (`knowledge/00-orientation/04`) | The concept note gained two facts with no line in the knowledge log | Fixed: one line, put in `log.md` itself because the release's fold had already run |
| 18 | Minor, older, confirmed | `specification/07-verification/02-tier-1.md:42`; specification axis | VER-48 lacks a comma between "a trajectory of other atoms" and "an mmCIF model listing its atoms in another order", so that two refusals read as one | Fixed after this review: the comma is added, by the main session's choice on the author's delegation |

No test was dropped: the test of the files held open guards a mechanism that VER-48 now names.

Checked by a run and found true:

- **The TRR header's check refuses no sound file.** Its offsets were read against MDAnalysis's `xdrfile_trr.c`. It took each
  file that MDAnalysis took, in single and double precision, with and without a box, and with positions, velocities or
  forces. Over those files cut at each of the first 100 bytes, and one with a header byte altered 4,000 times (the
  version text's length left out), both refused the same files. The words differ only where a file with no box and no
  block ends at bytes 68 to 75: *integer* here, *header* there. An altered length of the version text can end the
  process inside MDAnalysis, and the check refuses it first.
- **A cut trajectory is not held open.** DCD, XTC, TRR and NetCDF files of three frames, each cut at eight or more places,
  were free right after the call, with garbage collection off. Some cut NetCDF files still end in `IndexError`, as
  REV-8.19-14 says.
- **The keys' walk** (read, not run). The longer wait hides no miss: the action's own check is unchanged, a lost key press
  still misses 4 s after the last build shown, and the whole wait ends at 30 s.
- **The tests' log.** `Queue.log` is a list, and the route test fails under the same condition as before.

Tests run, all passing: the files of stage 1, the route, Molecular's and Study's server side, and the error base.

## Checked and found true

- **The redraw's order.** A read that goes first waits for the one that works and for no other, and a wait still ends at the
  bound, so a line of clicks holds nothing back for longer than 2 s. The count is given back where a wait times out.
- **The card's control.** Both pages' steps go through one function, which now takes the event's own time. The map's listener
  can stop the scroll, so its steps were already timed so; the empty page's were about 16 ms short. The correction makes
  the control slower, and by RUL-P8.3-7 the zoom is then reported. No line moved. The drag and the redraw, which gate, hold.
- **`SearchControl`.** A value read while a text is typed waits, and is taken once the text is taken or left. The choice sent
  is not selected again when it is read back. Its three tests assert the choice sent, not only the text shown.
- **`opened_universe`.** Every caller reads its frames before the close and only the current frame after it.
- **Chains and runs** (item 59). `all` is written only where the prepared file holds every chain, and a model counts as
  the project's own only where the run's case stood in that project, before and after a move.
- **The numbers.** The report's marks, the card's and QR-07's figures equal the audit's, REV-258's and `speed-up.json`'s.
  The cost table adds up to its totals, the criteria to 46 and 9, and the ledger to 111, 12 and 2. Each test that the two
  walks name exists.
- **The fold.** Every paragraph of the 56 change notes and the 61 log fragments stands in `CHANGELOG.md` and
  `knowledge/log.md`, with its links' paths moved.
- **Layering and guards.** No coefficient, no backend construct and no new dependency. No tolerance changed.
