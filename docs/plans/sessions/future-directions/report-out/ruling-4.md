# Report-out, stage 2 — ruling 4: three answers at the checkpoint

**Status:** rulings of the parent session of 23 December 2026, on doubts the builder raised with
its checkpoint slice (the builder's commit `1e88662` on `claude/report-out-figures`). The author
confirmed them the same day, answering "Confirm all three". The author's answer on the look of the
slice is still open. [brief-stage-2.md](brief-stage-2.md) is not edited; this file stands beside
it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## 1. I2b-1 draws the fourth objective at 0.8 of the median

**The doubt.** The entry's status names "the fourth objective at 0.8 of the median as the measure
the brief fixed outside the verdict". The brief's table *The checks of the interactive figures*
says that the other values of `results/scores.md` are not drawn. The builder followed the brief
and left the measure out.

**The ruling.** `figures.md` governs what a figure shows, and the entry names this measure. The
row of the brief was written to keep the timing M6 and the percentiles out of the checks, and it
reached too far. I2b-1 draws the measure apart from M1 to M5, with no *pass* or *fail*, marked as
fixed in the spike's brief and outside the verdict. Its values are added to the checks against
`results/scores.md`.

## 2. I3-1 takes the parts of the force as the spike does

**The doubt.** The entry lists `F_em_pN` and `F_hd_pN` for the parts of the force. Those columns
are not the parts its claim is about: a charged sphere's hydrodynamic force includes the drag of
its own cloud.

**What the parent session checked.** Spike 3's `compare.py` at `87110b6` takes the flow's part as
the force on the uncharged sphere and the charge's part as the difference, "at +50 mV".

**The ruling.** I3-1 follows the spike's script. The curves come from `results/reference.csv` and
`results/routes.csv`, and their steps are checked against `results/parts.csv`. The parts are
offered at +50 mV alone and read *not run* at +25 and +100 mV. `build.md` records it under
*Departures from the brief* as a correction to the entry's list of columns.

## 3. I1-1 prints the result file's share where the spike's report rounds differently

**The doubt.** The brief's check for I1-1 compares twelve shares with the table *The sensitivity
along the wall* of Spike 1's report. Eleven agree. For the current's sensitivity to the wall's
charge at 0.1 M and −100 mV the table prints 32 %, and
`results/reported-wall-0.1M-100mV.json` at `3dbeea8` gives 0.31495, which is 31 %.

**What the parent session checked.** Both values, at that commit. `report.md` of the report-out
does not quote this share.

**The ruling.** By stage 1's rule on sources a measured number comes from the result file. I1-1
prints 31 %. The check of this one share is against the file, and the other eleven stay checked
against the report's table. `build.md` records the disagreement and names the report's line.
Spike 1's report is not edited.

## What these rulings do not change

No mark of the brief, no other check, and no entry of `figures.md`. The builder still builds no
further figure module until the author's answer on the slice.
