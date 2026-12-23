# Report-out, stage 1 — ruling 1: the slot of Spike 2b is filled

**Status:** ruling of the parent session, 23 December 2026, under the [brief](brief.md), which is
not edited. It gives the writer what the brief's section *The two slots* promises for Spike 2b: the
commits, the verdicts word for word, the sections that mark R3 reads, and the questions of the
reader's test. Spike 4's slot stays open. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

## The sources

| What | Where |
|---|---|
| The report and its result files | `claude/spike-2b-mouth-terms` at `271764f` |
| The check, with the spike's answer and the author's ruling | [check.md](../spikes/spike-2b-mouth-terms/check.md) on this branch, at this ruling's commit |
| The overview's row | [00-overview.md](../00-overview.md), *Spike outcomes*, at this ruling's commit |

The writer may now open that branch at that commit. `development.md` stays unquoted: its scores are
on designs already seen.

**Which source governs, for this spike.**

- The report's section *After the independent check* governs the text above it. It withdraws
  "18 of the 20 best designs", which is 17 and one near-best design; the sentence "At that size
  every class holds"; and the shares of `Q` too high, which are 45 % and 24 % by magnitude.
- Two things in that section are the spike's own and were not verified by the check: W2's ρ of
  0.314 at 1 M and 5 nm on Spike 2's designs, and the scan of admission levels from 0.30 to 0.95.
  The report-out may give them, each named as the session's and unverified. The scan is
  exploratory.
- In the report's subsection *The author's ruling*, the terms of the second answer are the ruling.
  The two bullets before it are the session's remarks and no part of it.

## The verdicts, word for word

| Model, range | The verdict | The source of the wording |
|---|---|---|
| W1, the whole set | "pass", "and outside the ranges" | The report's table *In brief* |
| W1, radii of 1 nm and above | "pass", "and outside the ranges" | The same |
| W2, the whole set | "pass", "and outside the ranges" | The same |
| W2, radii of 1 nm and above | "fail", "on M4's fourth objective" | The same |
| V3, the control, both ranges | "fail" | The same |

The report's later section asks that its table be read with one sentence beside it, and the
report-out gives that sentence wherever it gives the classes: "The passes hold at the registered
nominal reference error; at the measured error W1 misses M1's floor and W2 misses M4."

The author's ruling is quoted as **"W2, tolerant threshold"**, the second answer of 23 December
2026, with its four terms as the check and the report record them. It stands beside the registered
classes and not in their place.

## What changes in the marks

- **R3** reads, for Spike 2b: every finding of the check, its *What was not checked* and its *What a
  plan should carry*; and of the report, the three qualifying points of *In brief*, the paragraph
  *Limits* under *What it means for Tier B's Level 1*, and *After the independent check*.
- **R5** allows the section on Spike 2b 1,200 words. The limit of 10,500 for the whole stands.
- **The front part.** Spike 2b's row is filled. The decision on whether Wave 2 plans the 1D
  pre-filter is settled by the author's ruling, so it leaves *Decisions open* and joins the settled
  matters. Spike 2's own row keeps its verdict and its words "on this evidence".
- **`figures.md`.** The animation *Ion cloud at the mouth* may now name Spike 2b's designs, and the
  entries for Spike 2b are written.

## Two questions added to the reader's test

| Question | Key |
|---|---|
| 11. What are Spike 2b's registered classes, and on what do its passes rest? | W1 passes on both ranges; W2 passes on the whole set and fails on radii of 1 nm and above, on M4's fourth objective; V3, the control, fails on both; the passes hold at the registered nominal reference errors; at the measured errors W1 misses M1's floor, through its ranking in wide pores at 0.6 M, and W2 misses M4 |
| 12. Which 1D term does Wave 2 plan its pre-filter with, and on what terms? | W2 with a tolerant threshold, by the author's ruling of 23 December 2026; the registered classes are unchanged; W2 ranks, and gives a value with a stated tolerance; no hard threshold on a conductance; admission at 0.8 of the median counts as tested once on cylinders not seen before; the limits are uniformly charged cylinders and concentrations up to 0.6 M; a new check when the filter first meets shaped pores |

The parent session holds back two further questions on this slot.
