# Report-out, stage 2 — ruling 6: repairs after the check of the static figures

**Status:** rulings of the parent session of 23 December 2026, on the findings of the independent
check of the 14 static figures ([check.md](check.md), *Stage 2: the check of the static
figures*). The author confirmed them on 23 December 2026, with ruling 8: asked whether the
static figures are accepted subject to the repairs, the answer was "Accept with repairs".
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## For the writer: three entries of `figures.md`

The check found three slips in entries of `figures.md`, each confirmed against the spike's files.
The writer corrects them on `claude/report-out`, changes nothing else in the file, and leaves
`report.md` as it is. No caption changes.

1. **S5c-2.** *What the reader must read off* and the text alternative give one gap, 0.152, for
   both curves. The reacting species at the published rate lie up to 0.152 from the reduction,
   and the model with no reaction up to 0.165 (Spike 5c's report at `542fe70`, and the two JSON
   files of the entry). Both passages give both numbers. The check, 0.152 between the reacting
   species and the reduction, stands.
2. **S5a-2.** The status reads "registered, mark S1": the figure draws case K1 alone, and S2 is
   judged on K2. Under *What would mislead*, the first and the second level are both outside S1,
   which the spike's brief registers on the working mesh and the two finest levels.
3. **S5b-2.** The first configuration is registered: mark T2 judges the mode with the crosswind
   term, and the bars of the streamline term are what the brief orders to be reported beside it.

## For the builder

1. **The three entries above.** The figures follow the corrected entries once the parent session
   names their commit: S5c-2's bracket is labelled as the gap of the reacting species and the
   gap of the model with no reaction is shown as well; S5a-2's status is "registered, mark S1";
   S5b-2's frame says which bars T2 judges.
2. **A note under a drawing is allowed** where an item of the entry's *What would mislead* needs
   words. It retells a sentence of the entry or of `report.md` and states nothing more, and
   `build.md` lists each note with the sentence it retells. The eleven notes of `fb6fcd4` stand,
   with two changes: S3-1's note drops its reason or takes the report's sentence, and S1-1's note
   says what the report says of the guard, "a floor on the gradient's size".
3. **A number that a figure prints is in its table.** The bounds and the case's values that are
   typed in the modules of S1-2, S5c-2, S5a-1, S5a-2 and S1-1 move to the tables, with their
   sources in the manifest.
4. **The drawing.** The legend of S5b-1 shows the marker the plot uses, and where *open* or *in a
   diamond* has a meaning, the legend shows it once for all series. No label is crossed by a
   line (S5c-1, S5c-2, S1-2, S2b-1). Points that hide each other are set apart or drawn so that
   each can be seen (S5b-1, S3-2, S1-1, S2-2).
5. **What the reader could read two ways.** The builder looks at each of these and repairs it
   where a label or the drawing can, without new prose, and says in `build.md` what it did:
   whether a stalled path's charge in S5b-2 is the last that converged or the one that failed;
   that the two printed values of S3-2 stand at the mouths and are not the curve's extremes;
   what S1-2's horizontal axis for the thickness measures, against the unit of its slope; "G/V0"
   on S2-2's axes against the caption's words; the grey band of S5a-1 and the error bars of
   S5b-1, which no legend names.

## What this ruling does not change

No mark, no check number and no caption. `report.md` is untouched. A figure that changes is
exported again, and the parent session has the changed figures checked before the illustrated
report goes to the author.
