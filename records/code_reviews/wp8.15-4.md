# Code review wp8.15-4: the performance package, part 3, the marks whole, the card's pack and the records

2026-12-24 · PR #1052 (`claude/optimistic-wright-2ey92v-part3`), part 3 of the stack #1049, #1050, #1052, base
`1a73896c`, head `310b674f` · scope: `git diff 1a73896c...310b674f`, against items 12, 13 and 15 of
[the plan](../plans/phase-8/wp8.15-the-performance-package.md) (D8, D9, D10, D13), RUL-8.15-1 to RUL-8.15-4, RUL-P8.3-7,
the phase plan's criteria 6, 7, 14 and 16, REV-258, REV-8.15-2, REV-8.15-3 and
`.claude/rules/{python,tests,physics-numerics,internal-docs}.md`; item 14, the card's run, is open and not under review ·
reviewer: `np-reviewer`, Opus 5.6; the `/code-review` hunt gave one lead, confirmed · status: completed.

Checks run: the diff of the kept scripts read whole, with the marks of `frames.cjs` that the card runs and P3 of
`kit.cjs`; the figures of the plan, the phase plan, REV-258, REV-8.15-2, the changelog, `workbench.md` and the knowledge
note compared with the audit's JSON. After the fixes, `measure_served` and the results' printing were run on made-up
results (each mark raised, empty, lost, or in software) and on the audit's own, by a script that is not kept, and the
`records` tests passed. Not run: the dry run of the pack, any measure in a browser, the card, the gate. The diff changes
no test and no code under `src/`, `web/` or `tests/`.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `.claude/scripts/gui/colab_t4.py:304`; physics and numerics axis (a gate that passes with nothing measured), D10. The hunt's lead 1 | Confirmed. `frames.cjs` writes `{error, met: false}` for a mark that raised, or `drew: false`, and exits 0, and `measure_served` failed a run for its renderer alone. The dry run then passed on a pack whose page drew nothing, and a run on the card said `failed_at: null` | Fixed: where the control's or C2's drag or zoom, or the redraw, holds no timed step, the run fails the step `marks`, which says why; the other marks' results are kept. Written into the plan's item 13 |
| 2 | Minor | `.claude/scripts/gui/colab.sh:205`; specification axis (RUL-P8.3-7) | Confirmed. The summary printed MISS for a zoom that gates nothing because the control's is over 33 ms, printed MISS for a mark not measured, and left the control out | Fixed: it prints the control, *reported, gates nothing* and *not measured*. `gates` is null where the control's zoom was not timed, and such a zoom is printed as not judged |
| 3 | Minor | `.claude/scripts/gui/colab.sh:206`; standards axis | Confirmed. `marks` also holds an error's text, and `"met" in value` searches that text, so an error with "met" in it ("parameter") ended the summary in a `TypeError`. The trial's C1 and C2 marks printed `p95 None ms` | Fixed: only a mark is read, and a 95th percentile only where there is one |
| 4 | Minor | `specification/history/wp8.15-the-performance-package.holds.yaml:1`; standards axis (records) | Confirmed. RUL-8.15-1 and RUL-8.15-2 still named items 2, 10 and 12 as open, which are done | Fixed: closed, as RUL-8.15-3 and RUL-8.15-4 are |

Nothing is left to the author. Recommended before the card's last attempt: one dry run
(`NANOPNP_COLAB_DRY=1 colab.sh --workbench <out>`), since the fix of finding 1 has not met a real pack.

## Checked and found true

- **The rule of the card (D10, RUL-P8.3-7).** The drag and the zoom are held to 33 ms and the redraw to 200 ms, each at
  the 95th percentile, by nearest rank with the first three steps dropped. A step that changed nothing, or a click never
  drawn, is a miss. A renderer that is not the card's, in either run, fails the step `renderer`.
- **The pack.** The project folders' digest is worked out as `project_folder` does. The dry run gives the VM's script
  neither the login nor the environment's `NODE_PATH`, and its exit code is that of the check.
- **C1's fault and its mend.** The suite is shown before the layout is reset, and C1 refuses a map whose layers are drawn
  before the press; pages 2 to 5 now take what a first draw takes.
- **P3's mend.** The mark still fails on a context made by the move, a second mount, another canvas or a lost context. It
  no longer counts a molecule that a restored layout made before the map was drawn.
- **The big project's lines.** They are RUL-8.15-4's 10 s, 3 s and 1 s, and gate nothing. The one miss, 1,063 ms, is
  REV-8.15-2, in WP8.16's entry.
- **The records.** Every speed and byte count compared agrees with the audit to its rounding. The ledger's seven lines
  are fixed, each by a clause of VER-124. Criterion 7 is said to be not measured wherever it is named, REV-258 stays
  `deferred`, and the tests that the knowledge note names exist.
- **Tests.** The diff adds none, so none was dropped.
