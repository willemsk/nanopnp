# The source checker of Spike 5c and the closing: the report in full, storyboard at `9eecf2e`

**Status:** the report of an independent agent of 23 December 2026, as it was handed back, with its
lines rewrapped, its headings set one level lower and nothing else changed. [check.md](../check.md)
records what the parent session took from it, and [ruling-12.md](../ruling-12.md) what follows.
Where this report and the ruling differ, the ruling governs. Planning only, not normative
requirements.

## Check of `deck.md` at `9eecf2e`: Spike 5c (11 slides) and the closing (4 slides)

I opened the cited source for all 177 of 177 rows in this part of `deck-sources.md`, including the
spike-level lines behind every number row. I recounted with my own script. Nothing was edited or
committed, no solve was run, and nothing of Spike 4's branch was fetched or read.

Short names below: "report" is `report-out/report.md`. "5c report" and "marks" are `report.md` and
`results/` of Spike 5c at `542fe70`. "5c check" is its `check.md` at `7c190b1`.

| Mark | Result | Why |
|---|---|---|
| K1 | Fail | One false statement about the numbers (finding 1). One printed number has no row (13). A few rows cite a line that does not carry the item (19). Every other numeral matches its source |
| K2 | Fail | The registered words are exact for all eight spikes and every quoted ruling is exact. The closing misstates Spike 5a (3) and upgrades Spike 2b (4) |
| K3 | Fail | Findings 1 to 4, plus the minor losses of scope below |
| K4 | Pass | 70 slides, exactly the ceiling. 5c has 1 problem, 3 solution, 4 result and 3 conclusion slides; the closing has 4 of at most 6. All limits hold and all fields are present |
| K6 | Fail | D5c-06 cannot be built as written (5). The other gaps are small |
| K7 | Pass by reading and script | No prose line over 100 characters in either file, no bare pipe, no American spelling in my part. `just land` not run |

No slide in my part states a result of Spike 4. The closing does not repeat "on every measure but
one"; that phrase survives only on 2b-11. "Exploratory" stands on C-01's list entry for the errors
as measured, but see finding 7.

### Blocking findings

**1. 5c-03, Words 2 and text alternative (K1, K3): "the closest" is false.**
- Deck: "every case is under its limit; the closest, two further ions, has 2.33 against 2.6".
- `marks-species.csv`: one tracer on the finest mesh is 1.2617 against 1.4, a gap of 0.14 and 90.1 %
  of the limit. Two further ions are 2.329 against 2.6, a gap of 0.27 and 89.6 %.
- One tracer is closest by difference and by ratio, and the bars on the same slide show it.
- `report.md` does not say it. The error comes from the text alternative in `figures.md`, ll.
  265–266, which needs the same repair.

**2. 5c-03, *What the viewer must grasp*, and by extension the title (K3).**
- Deck: "Each further species adds a quarter to half a solver step".
- The second further ion adds 2.33 − 1.51 = 0.82 of a step on the working mesh and 2.24 − 1.55 =
  0.69 on the finest.
- Report ll. 476–478 limits "about half a step" to "one further ion of a salt" and adds "a step 2.2
  to 2.3 times as long for a cation and an anion together". The deck omits that pair figure,
  including on 5c-04, where the plan is told what to budget.

**3. C-02, list 2 (K2, K3; the same sentence as 5a-06).**
- Deck: "v1's laws fit one free energy and rest at zero voltage".
- v1's laws do not rest. 5a-01's own title is "At zero voltage, v1's ions are not in balance".
- What rests is the prototype, "v1 with three changes" (report, *What was done* of Spike 5a). Even
  there the flow at rest is up to 1.79 times v1's.
- The row cites only l. 123, "Verdict: 'sound'", which carries none of this.

**4. C-01, *What the viewer must grasp* (K2).**
- Deck: "its repair passed with conditions".
- There are two repairs. W2, the one the plan takes, is registered "fail" on radii of 1 nm and
  above, and neither passes with the errors as measured. The report says "Neither term has earned an
  unqualified pass".
- The sentence hides a registered failure, against rule 4 of the words. 2b-10's own grasp sentence
  is right and could be reused.

**5. D5c-06 (K6): the axis contradicts itself.**
- The total buffer is a *horizontal* axis with zero at its right end. The gate is "a dashed line
  just under the zero line", and the path "dips under" both.
- On that axis, below zero is to the right and not down. The diagram needs a vertical axis for the
  total, or the gate placed to the right of "none".

### Minor findings

6. **C-01, list 3, the block.** "The passes also held in the block beyond Spike 2's ranges" drops
   "where Spike 2's model holds too". Ruling 7, item 14, asked for that caveat and 2b-10 has it.
7. **C-01, text alternative.** It gives the result at the measured errors without the word
   "exploratory".
8. **C-01, "all pores".** The new set of 360 cylinders is not named, and the entry above it says
   450. A viewer will read the same 450, or all pores.
9. **C-01, Words 1.** "With any ruling of the author beside it" is not so. "Keep Spike 2's mark" (23
   December) is missing for Spike 2b, and C-02 does not say that Spike 4 has rulings.
10. **C-04, Words 1.** "Three kinds of thing were not [run]." The third list entry, *Which builds on
    which*, is a dependency and not something left unrun.
11. **5c-11, *What the viewer must grasp*.** "Assembling the consistent model costs about three of
    v1's steps, just inside the limit." The limit judges the time of the whole step, which is
    assembly plus the linear solve (report l. 398 and the item on Rung 5), not of assembly.
12. **5c-03 and 5c-10: whiskers cross the limits and nothing explains it.**
    - In `S5c-1.json` the upper quartiles on the finest mesh pass the limit for one tracer (1.53
      against 1.4), two tracers (1.81 against 1.8), two further ions (2.63 against 2.6), the
      consistent model over v1 (3.51 against 3) and over v1 with its dielectric forces (1.29 against
      1.25).
    - 5c-10 also puts 3.04 beside "The limit is 3". Neither slide says that the test reads medians,
      which the 5c check states.
13. **5c-10, a second diamond.** The built module also draws and prints the check's 1.015 in the
    other group. The setting speaks only of the diamond at 2.83, and 1.015 has no row.
14. **C-03.**
    - Item 2, "The blend removes the trend with the mesh", never says the trend of what. The source
      names the flow at rest, 2.63 times v1's.
    - Item 1, "converges without the gate", lacks the "exploratory" that 5c-06 gives the same run.
    - "Wave 1" and "Wave 2b" stand unexplained on the slide, although ruling 7 listed those terms.
15. **5c-08, notes.** The transit times, reaction times and reaction length are told as fact. The 5c
    check calls them "an independent estimate", and the report says "the check gives the scale".
16. **5c-07.** The notes' +19.0 %, −15.9 % and 1.4 % drop "at ±100 mV". "6 nm pore" will be read as
    a diameter: 6 nm is the membrane's thickness, and the pore is 4 nm wide.
17. **5c-04 and 5c-06, limits of the check.** Neither says that the iterative solver's limits (X2,
    X3) were not independently checked, though 5c-04 says "every limit holds, for the direct and the
    iterative solver". 5c-06's notes drop that the checker tested one state, +50 mV.
18. **5c-01, notes.** "Every part ran on Spike 5a's charged cylinder" contradicts 5c-09 and 5c-10,
    where Part III also ran on ClyA. The report's l. 324 has the same looseness.
19. **Weak rows.**
    - 5c-05 Words 2, "assumes equilibrium": ll. 319 and 386 do not say it; the spike's brief does.
    - 5c-09 Words 1: ll. 321–322 do not say "every law from one free energy".
    - C-02 list 3, "v1's own terms": l. 209 does not say it.
    - D5c-01: no depicted fact covers the pore with four kinds of species.
    - 5c-06 Number 1 lists "6 iterations each", which the slide never shows.
20. **5c-04, *What the viewer must grasp*.** "Affordable" is the report's word for the reacting
    species, not for further species.
21. **C-02.** "The author accepted its cost" (text alternative) drops "plan a cost item". "Exact
    wall distance (Recommended)" is quoted without saying what it decided.
22. **C-04.** *What the viewer must grasp* says "one idea at a time", which has no source. "Left out
    the streamline term alone" reads as "left out only the streamline term"; the mode is meant.

**Knock-on of ruling 11.** Spike 5a's card on 0-03 must change. DC-01 and DC-02 repeat that card and
stand at exactly 40 label words, so the ruling's example wording would push both over. C-02's list
also uses the old name "laws from one energy".

### K6: what a builder would have to guess

- **5c-01:** how the "further" ions differ from the salt's while keeping + and −; whether the buffer
  dots carry signs.
- **5c-02:** how many dots and extra ions to draw, since each limit pair is for one and for two.
- **5c-03:** nothing.
- **5c-05:** which of the four species the opposed arrows join. The spike's brief gives HB ⇌ H⁺ + B,
  and H⁺ with OH⁻ for water; a ring of four would be wrong chemistry. The species are never named.
  The style of the reaction arrows and of the long "limit" arrow is not given.
- **5c-06:** finding 5.
- **5c-07:** nothing.
- **5c-09:** nothing of substance.
- **5c-10:** whether the 1.015 diamond stays.
- **C-01, C-02:** "each entry opens with its spike's number", but the entries open with the word
  "Spike".
- **5c-04, 5c-08, 5c-11, C-03, C-04:** text only, nothing to guess. C-03's list is about 270 words,
  so fit at 16 px should be tested.

All other "in place of" labels on 5c-03, 5c-07 and 5c-10 match the modules at `ee4b99b`. The arrow
conventions are not broken in my part, and no diagram here moves.

### The writer's departures

- **Verdicts as list entries beside the map: acceptable.** The brief exempts the closing's lists
  from the count and asks for the map "over as many slides as it needs". Eight verdicts with rulings
  cannot fit 40 label words, and the shared spike number links entry to card. The cost is that the
  map itself says little.
- **I0-1, I1-1 and I5c-1 left out: allowed.** The brief calls them "first candidates" and asks only
  for a reason, which each has. As a result Spike 5c has no interactive figure beyond the
  animation's slider.

### Observations outside the marks

- "Every law from one free energy" (5c-01, 5c-09) is too broad as physics. Mobilities are kinetic
  and do not come from a free energy.
- C-01 uses "ratio" on the slide and explains it only in the notes.
- Terms a master's student could not follow on these slides: "replaced by a record" (5c-06),
  "conserved fluxes" (5c-07 notes, C-03), "dielectric forces" (5c-09, 5c-10), "crosswind term"
  (C-02), "smoothing metric" and "wall-distance field" (C-03), "the parent session" and "one
  diagnostic" (C-01).
- My script also puts two slides outside my part one word over: 2-04 (41 label words) and 5a-05 (81
  words of notes).

### Counting rule and what I did not check

A word is a run between spaces that holds a letter, a digit or a percent sign. A hyphenated word is
one, and a number and its unit are two.

Not checked: K5, `just land`, any built slide (none exists for this part), and the iterative
solver's eight ratios that S5c-1 prints on 5c-03. Those eight have no row of their own; I compared
them only with the 5c report's table, where they agree. Every source I needed could be opened.
