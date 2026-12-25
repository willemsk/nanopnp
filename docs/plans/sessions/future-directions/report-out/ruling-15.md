# Report-out — ruling 15: Spike 4's slot is filled

**Status:** ruling of the parent session, 25 December 2026, with one answer of the author. It
fills the slot that [brief.md](brief.md), [brief-stage-2.md](brief-stage-2.md) and
[brief-storyboard.md](brief-storyboard.md) leave open for Spike 4, under
[ruling 5](ruling-5.md)'s row *The slot* and [ruling 14](ruling-14.md). No brief is edited.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## What happened

Spike 4 finished on 25 December 2026 and its result was checked independently on the same day.
Every registered mark and class stands, with qualifications that
[its check](../spikes/spike-4-md-calibration/check.md) records. The deck holds 70 slides, the
limit of the storyboard brief, with Spike 4's results and conclusion as one slide. Asked how that
part should be filled, the author answered **"Up to 73 slides"**: three slides of results and one
conclusion take the place of that one slide, and the limit of 70 is raised for this part alone.

## The sources

- **The result:** `report.md` of `spikes/spike-4-md-calibration/` on the branch
  `claude/spike-4-md-calibration` at `e2bf7780`, with `choices.md`, the rulings and the files of
  `results/analysis/` beside it.
- **The check:** `check.md` of the same folder on `claude/festive-allen-gqh2w1` at `e4d087f6`.
  **Where the two differ, the check governs.** The spike's session is correcting its report on
  the check's points; the writer does not wait for that commit, and the parent session compares
  the two afterwards.
- The earlier rule that nothing of Spike 4's branch is read is lifted for these files at these
  commits. The spike's messages and its working record `notes.md` are still not a source.

## The registered words

The verdict is four statements, and each is given word for word wherever a verdict is given.
By Spike 4's ruling 1, every statement after the first carries *held by a kernel call at each
poll*.

| Statement | The registered words |
|---|---|
| The executor | Colab is usable unattended (G0 passes), held by a kernel call at each poll |
| The cost | A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed |
| The calibration | Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with unscaled ions: *not calibrated* |
| The wall | *distorts* |

No ruling of the author bears on the result itself. The rulings column of Spike 4 keeps the
rulings that set it up and gains none.

## What the writer delivers, in one pass

1. **`report.md`.** Spike 4's section is filled as the brief's rules R1 to R6 ask of every spike:
   the verdict in its registered words, what was measured, the limits and what the replan may
   plan.
   - Every finding of the check, 1 to 10, every item under *What was not checked* and every limit
     of the spike's *What this pilot does not show* appears in the section (R3). The three
     misprinted densities and the −17 % are given as the check has them.
   - The front part, the table of *How the spikes were run* and every other sentence that says
     Spike 4 is not yet checked, or that it "is to measure" or "measures" something, are brought
     into line. *Decisions open* gains what Spike 4 leaves to the replan, from the check's *What a
     plan should carry*.
   - The ceiling of 17,000 words for the whole and of 2,000 for the front part holds. No checked
     sentence outside these places changes.
2. **`figures.md`.** The entry *Spike 4, a slot* is replaced by at most three static figures, each
   traced to a committed table: the calibration, each property against its target and band for
   both models at both concentrations; the cost, in T4-hours against the limits of the classes;
   and the wall, with the three shares and the distortion against the distance counted, with the
   registered cut-off marked. No interactive figure and no animation is added.
3. **`deck.md`.** Slide 4-04 is replaced by at most three slides of results and one conclusion, so
   that the deck has at most 73 slides.
   - Each result slide shows one of the figures above, or a diagram drawn from the same table.
   - The conclusion gives the four statements in one plain sentence each on the slide and in
     their registered words in the notes (K2), with the limit that matters most: the two classes
     that are narrow, by the check's findings 1 and 2.
   - Slides 4-01 to 4-03 change only where a sentence is no longer true.
   - Every other slide that names Spike 4 as unchecked is brought into line: the opening's slide
     on how the spikes were checked, the map, the closing's map and its verdict as registered, and
     the closing's sentences on what was not run and on Spike 5b's friction.
   - The limits of K4 on words, titles, labels and notes hold for each new or changed slide.
4. **`sources.md` and `deck-sources.md`** gain a row for each new or changed sentence.

The writer's hand-back names the commit, the word counts, the slides added and each slide and
sentence changed outside Spike 4's own part.

## The check, and the build

- **One check, on the new and changed sentences alone,** by one fresh source checker, on K1 to K3
  and K6 and on the report's rules R1 to R3. The writer repairs once, and the parent session
  confirms the repairs by reading the change.
- **The builder then builds from the commit the parent session names:** the new static figures,
  the new and changed slides, the illustrated report and the deck, with its own checks. The
  parent session draws every slide, looks at each new or changed one, and updates the private
  artifact. No further viewer is asked.

## What it does not change

- The registered words of every other spike, and every checked sentence that does not name
  Spike 4's state.
- The rule that a sentence has a source and that the builder builds only from a named commit.
- The Google credential is not used by the writer, the checker or the builder, and none of them
  calls a Google or Colab service.
