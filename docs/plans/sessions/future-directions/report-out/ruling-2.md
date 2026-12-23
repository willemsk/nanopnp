# Report-out, stage 1 — ruling 2: the length limits go, and rulings get a column

**Status:** ruling of the author, 23 December 2026, recorded by the parent session under the
[brief](brief.md), which is not edited. It follows the second check of the report, at `77bfd65`,
which [check.md](check.md) records. Planning only, not normative requirements: `SPECIFICATION.md`
always governs.

## What the author ruled

The second check found that the brief's length limits were costing content. The source checker
named sentences a planner would use that the front part, Spike 3 and Spike 2b had lost, and one cut
had left a wrong sentence. The reader found Spikes 2b, 5c and 3 too dense to follow in places. The
author was asked how the limits should change, and whether the front table should set rulings
apart from registered verdicts.

| Question | The author's answer |
|---|---|
| The length limits | "No limits, writer's judgement" |
| Rulings in the front table | "Separate rulings column" |

## What changes in the brief's marks

- **R5 is replaced.** No part has a limit. The whole report has a ceiling of 14,000 words, counted
  as before. The writer gives each spike the room it needs to be followed by a reader who did not
  run it.
- **The front part keeps its purpose.** A reader who stops after it knows every verdict, every
  ruling and every open decision, and can still read it in one sitting. Room is spent on what a
  planner uses, not on background.
- **R3 loses its usual reason.** An item was often left out because a section had no room. That
  reason is gone. Each item so left out comes back, unless it changes no verdict, no number and no
  statement on the replan and a planner would not use it. An item still left out stays listed in
  `sources.md` with its reason.
- **The front table gains a column, *The author's ruling*,** beside *Verdict as registered*. The
  verdict's cell holds the registered words alone, with the later wording where the brief's table
  gives one. The ruling's cell holds the ruling, its date and no more, and is empty where there is
  none.
- **Plain language has room now.** Where a class or a decision hangs on a rule of a spike's brief,
  the section states that rule in plain steps before it gives the numbers.

## What the report should now say, from the second check

These come from the two agents of the second check. The line numbers are of `report.md` at
`77bfd65`.

**From the source checker, to repair.**

1. Spike 2b says only how bad W2's values can be. The check has W2 within 20 % for 98 % of the
   designs at 1 nm and above; the checker recomputed 97.5 %, and 90.6 % for the whole set. The
   ruling plans W2 for a value with a stated tolerance, and the report gives nothing to draw one
   from.
2. Spike 3 describes the route O2 wrongly at l. 379. O1 alone takes the force from the open pore's
   mean velocity and mean field; O2 takes the flow's part from a reciprocal integral.
3. Spike 3 leaves out that O1 is the simpler route and does as well. That sentence chooses the
   route for BD-1, which is in Wave 1.
4. The front row of Spike 3 lost the blocked-pore tables on which the plan rests.
5. The front part lost that the wall's charge was not varied, so a trend with pH is untested.
   Wave 1's exit gate asks BD-1 for trends with pH.
6. Decision 7 gives the flow's fall of 4 to 12 % without saying that it is from one charged
   cylinder, that it is unmeasured on ClyA with its fixed charge, and that what Rung 4 lists hardly
   moves.
7. Spike 2b leaves out W2's ρ of 0.74 and 0.64 in the two cells at 0.6 M, where W1 has 0.56 and
   0.45. It is a main ground for choosing W2.
8. Spike 2b leaves out the second reading of admission, on `G` over its bulk value, under which W2
   would reach 1.00 on both ranges. Spike 2's section gives that reading for V3.
9. Spike 2b's "one test of it" lacks the check's caveat that the level of 0.8 was chosen with
   Spike 2's scores in view.
10. Spike 3 dropped the disclosure that the reviewer's probes, seen before the marks, shaped L1's
    allowance, L3 and C2, and that C2's agreement at the centre is not independent evidence.
11. Smaller: l. 578, a near-best design lies within one error of the last of the best; l. 388,
    "a crossover of"; Spike 1's N1 measured 2.1 × 10⁻² without the distance chain; the front part
    does not give the ruling's third term, that admission at 0.8 counts as tested once.

**From the reader, to repair.** Mark R6 fails on its second half, on the first two points.

1. The front part defines V3 wrongly at l. 15. V3 is Spike 2's best variant of the 1D model. W1
   and W2 are the two terms that replace its mouth term.
2. "M4's fourth objective" and "M1's floor" stand in the front part undefined. Spike 2's section
   lists three objectives for M4, and Spike 2b's speaks of a fourth.
3. The seam reads as a contradiction: fixed on `main` by pull requests at l. 72, and "stayed on that
   spike's branch" at l. 808. Say that they are two repairs, if they are.
4. "Both force routes hold at 0.1 and 0.2" at l. 390 stands beside the extrapolation at 0.2 with
   −8 e at l. 425. Say which combinations of ratio, bias and charge were run.
5. Spike 2's advice at l. 549, that Wave 2 plans Level 1 without the pre-filter, is not marked as
   superseded by Spike 2b and the ruling.
6. The report never says that W1 is the total-current series that Spike 2 tried after the fact,
   nor that its failing cells at 1 M were unscored there.
7. Spike 2's reference error of 1 %, "not a bound", stands beside Spike 2b's measured 0.16 % with
   no word on the reservoir's correction that separates them.
8. Two pairs of numbers are given with no link: a loss of salt flux of 24 % at l. 112 and of
   21.9 % at l. 192; the rim's share as 7 to 34 % at l. 741 and as about half at l. 750.
9. Spike 2's caveat blames the "ion-by-ion mouth term", and W2 keeps a series for each ion and
   passes on the whole set.
10. Decision 4 cannot be acted on: "the corrections' driver" is nowhere explained.

**What the reader wished for,** now that there is room.

- **Spike 2b:** M4's four objectives and the rule for a near-best design in plain steps; the two
  reference errors and which to believe; why W2 is preferred though it fails above 1 nm where W1
  passes, which the check's reading and the ruling's terms supply.
- **Spike 5c:** each of its three parts with its own result, check and meaning; the cost of one
  further species; a way to tell when the reduction is safe, if a source gives one.
- **Spike 3:** a small table of error against mark by ratio, bias and charge that shows what was
  run; "weakly charged at low bias" in numbers; what the current's route needs.
- **Labels reused between spikes** are told apart where each first appears in a section.

## The hand-back

The writer repairs the report under this ruling and hands back as before. The parent session has
the result read once more by a fresh reader and checked on its changes, and then puts it to the
author.
