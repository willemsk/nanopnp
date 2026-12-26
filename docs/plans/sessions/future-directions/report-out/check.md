# Report-out, stage 1 — the check of the written report

**Status:** record of the parent session, 23 December 2026. The report, its figure specification
and its table of sources are on the branch `claude/report-out`, in this folder, at `98c204c` as
checked, with the slots of Spike 2b and Spike 4 open. This file records the check that the
[brief](brief.md) asks for before the report goes to the author. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

**The check's result: the report is accurate in its numbers and its verdicts, passes the reader's
test, and fails three marks on points that small edits repair.** Two fresh agents on Opus 5.6 at
high effort checked it, as the brief asks. One had every source open and reported against R1 to R5
and R7. The other had `report.md` alone and the questions, and neither the brief nor the keys.

| Mark | Result | Why |
|---|---|---|
| R1, traced numbers | Fail, on one line | 104 numbers tested, 100 traced and right, none untraceable, none withdrawn and unlabelled. Four are right in value and wrong in order: Spike 4's bands stand in the reverse order of the concentrations named beside them |
| R2, verdicts | Pass | All eight verdicts are word for word the brief's table, in the front part and in the sections. Every ruling is dated and attributed |
| R3, limits and caveats | Fail | In Spike 3, two items left out bear on statements on the replan, and one limit is left out without being listed. The other 16 items left out pass the brief's test |
| R4, nothing new | Fail | "Each mark was measured once" has no source and Spike 5c's record contradicts it. *Decisions open* misses three matters that sources leave open |
| R5, length | Pass | 8,368 words of 10,500, every part under its limit |
| R6, the reader's test | Pass | All fifteen questions, the brief's ten and the five held back, answered as their keys have them. No case name, model's letter or variant's letter stands undefined in the front part |
| R7, form | Pass | No prose line over 100 characters, no table row with a wrong column count, no American spelling |

## What must be repaired

1. **Spike 3: the plan for BD-1 repeats the sentence its report qualified.** "An open route for
   small analytes alone" is the brief's registered consequence. The report's later section and the
   check have it differently: the flow's part of the force holds widely, within 0.03 kT up to a
   ratio of 0.3, and the charge's part only for weakly charged analytes at low bias. The row also
   says "small analytes alone" beside "not a size limit".
2. **Spike 3: the uncharged sphere's blockade.** The slice formula holds inside the lumen. Outside
   the mouths both routes give no blockade, so every event starts late and ends early. The item
   was left out with a reason that covers charged analytes alone.
3. **Spike 3: the limit at the ratio the plan adopts.** At a ratio of 0.2 with −8 e the force's
   error passes 1 kT near +70 mV, by extrapolation. The report-out gives only the looser example,
   0.1 with −4 e near +130 mV.
4. **"Each mark was measured once" is not true of every spike.** Spike 5c took void timing sets
   again after their marks had been seen, and Spike 2's check could not confirm it for that spike.
5. **Spike 4's bands are in reverse order.** The brief has 10 % and 0.04 at 1 mol/kg, and 15 % and
   0.05 at 0.1 mol/kg. The band of 10 % on the permittivity at 0.1 mol/kg is missing.
6. **Three open matters are missing from *Decisions open*:** the bound on assembly for Rung 5, of
   which Spike 5c withdrew 3 and kept 1.25 times its case B; the rim and the step between meshes
   that Wave 2b inherits from Spike 1; and whether v1's distance field should hold on coarser
   walls, which Spike 5b's ruling calls a question for v1's numerics.

## What should be repaired

- **The front part and Spike 5b.** The rescue rests on an exact wall distance the program does not
  have, so a user cannot reach it today, and the step's cost is absent from the front part.
- **"Never run together" omits Spikes 2 and 3,** which were scored on v1 alone, though Wave 2 is
  meant to run on the upgraded physics.
- **Spike 2's mechanism** is quoted at a radius of 1 nm, where the model did not fail. The check
  also gives 3 to 4 times bulk at 5 nm.
- **The price of the reacting species** omits a cold start of 18 to 20 iterations, and that the
  model as built cannot state a reservoir without buffer.
- **Spike 1's unchecked measures** are not named, though three numbers of the section rest on them.
- **BD-1's trends:** signs and orders hold up to a ratio of 0.7, so the open route serves trends
  more widely than its crossover suggests. The result is in the section and its meaning is not.
- **Decision 8** names Wave 1's plan as the decider, and no source does.
- **"110 T4-hours, and 240 compute units by ruling 4"** reads as a sum. Ruling 4 raised the budget
  to 240 units in place of 132.
- **Two labels are never defined:** Spike 2's "index" and Spike 1's "size guard".
- **`figures.md`** has two slips: the reduction of Spike 5c was also run at +25 mV, and Spike 1's
  second static figure has nine files for one parameter and eight for the other.

Seven smaller notes went to the writer with these.

## What the reader found

The reader answered twelve of the fifteen questions from the front part, at least in part, and the
three others from a section. Its observations, none of them a failed mark:

- In the row of Spike 5c's Part II the only bold text is the author's ruling, so the eye meets
  "Sound for planning" before "Not sound".
- The front part gives the consistent model's cost as 2.70 and 2.83 against a bound of 3 and omits
  the checker's ratio of minima, 3.04.
- Two pairs of statements read as contradictions until the section is read closely: the rescue
  "at one under-resolved configuration" against two further configurations that are exploratory,
  and "Current: at no ratio" against a crossover of "none to 0.1".
- The reacting species go by two names, and the mode `none` is never said to be the default.
- Two claims of the front part have no sentence in their spike's section behind them.
- Labels are reused between spikes: K1 is a case in three spikes and a mark in a fourth.
- For Spikes 5b, 1 and 5c's Part I, *The result* does not say mark by mark what held.

## What the check corrected outside the report

The overview's row for Spike 2 said that the best variant ranks the conductance with a pooled ρ
above 0.99. That spike's report has 0.938 on the whole set and 0.874 on radii of 1 nm and above;
the transport number and the flow are above 0.99. The row was the parent session's error, the
report-out used the right values, and the row is corrected in this commit.

## What was not checked

- The slots' branches, and whether the protocol's general statements hold for Spikes 2b and 4.
- Any number that lives only in a result file the checker did not open, and every caption of
  `figures.md` against the report's.
- The disagreements between sources beyond the four the checker read.

The writer has the findings and the reader's observations, with ruling 1, which fills Spike 2b's
slot. The filled slot and the whole front part are checked again when it hands back.

## The second check, at `77bfd65`

The writer filled Spike 2b's slot under [ruling 1](ruling-1.md) and took up all 24 points of the
source check and all but two of the reader's. The same source checker and a fresh reader checked
the result on 23 December 2026.

| Mark | Result | Why |
|---|---|---|
| R1, traced numbers | Pass | All 26 numbers of the front part and all 79 of Spike 2b's section trace and match. The checker recomputed Spike 2b's M1 and M4 from the committed tables |
| R2, verdicts | Pass | Every class, the sentence beside the classes and the ruling are word for word |
| R3, limits and caveats | Fail | Spike 2b gives half of one item a plan should carry, W2's errors in value, without listing the cut. One reason under Spike 3 is wrong |
| R4, nothing new | Fail | A shortened sentence of Spike 3 describes the route O2 wrongly |
| R5, length | Pass | 9,412 words of 10,500; the front part and Spike 1 stand at their limits |
| R6, the reader's test | Fail, on its second half | All nineteen questions, the twelve registered and seven held back, are answered as their keys have them. The front part defines V3 wrongly and leaves "M4's fourth objective" and "M1's floor" undefined |
| R7, form | Pass | As before |

**The limits were costing content.** The source checker found that the front part, Spike 3 and
Spike 2b had each lost sentences a planner would use, and that the other sections' left-out items
pass the brief's test. The reader named Spikes 2b, 5c and 3 as too dense, found ten pairs of
statements that are not reconciled, and warned that the author's rulings stand in the column of
registered verdicts. The author then ruled that the limits go and that rulings get a column of
their own. [Ruling 2](ruling-2.md) records both answers and lists every finding of this check.

## The third check, at `e1de364`

The writer revised the report under ruling 2. The same source checker and a third fresh reader
checked it on 23 December 2026.

| Mark | Result | Why |
|---|---|---|
| R1, traced numbers | Pass | The front part and Spikes 2b, 3 and 5c were read in full against the sources, 16 numbers were drawn from the other sections' added lines and 49 of the 136 changed rows of `sources.md`; all are right. Two numbers stand loosely attached to their range |
| R2, verdicts | Pass | The verdicts' cells hold registered words alone, and every ruling's words, date and author match |
| R3, limits and caveats | Fail, on Spike 5c | One estimate a planner would use is still out, and the scale of the reaction's length is neither in the report nor listed |
| R4, nothing new | Fail, on two sentences | A stated absence is wrong: a source does give the comparison for when the reduction is safe. One inference on Spike 2's failure is unmarked and contradicts that spike's later brief |
| R5, length | Pass | 13,975 words of 14,000 |
| R6, the reader's test | Pass on the questions | All nineteen answered as their keys have them. The front part still leaves "outside the ranges" and the two reference errors undefined, and gives W1 and W2 no physics |
| R7, form | Pass | As before |

The new tables, of Spike 3's error against its mark and of Spike 5c's cost by kind of species, and
the plain steps of Spike 2b's rules, match their sources entry by entry. The reader judged the
report fit for its reader and named three changes that would help most: a front part that stands
alone, one account of Spike 2's failure, and a line on whose reasoning *What it means for the
replan* carries. The author raised the ceiling to 17,000 words. [Ruling 3](ruling-3.md) records
that and lists every finding of this check.

## The fourth check, at `264b716`

The writer revised the report under [ruling 3](ruling-3.md). The source checker went over the
changes on 23 December 2026 and found the report fit to go to the author.

| Mark | Result | Why |
|---|---|---|
| R1, traced numbers | Pass | Every number in the front part's added lines is right, and so are 28 drawn at random from the 182 in the other sections' added lines. Of 36 changed rows of `sources.md`, none cites wrong lines and every value is right |
| R2, verdicts | Pass | The verdicts' words are unchanged. The column of rulings holds the three that bear on a result, and the sub-part holds every ruling |
| R3, limits and caveats | Pass | What the third check missed is back, and what is still left out is listed with a reason that holds |
| R4, nothing new | Pass | No invented result, mechanism or consequence. The account of Spike 2's failure is attributed rightly throughout and holds no inference |
| The ceilings of ruling 3 | Pass | 15,000 words of 17,000, which leaves 2,000 for Spike 4; the front part has 1,997 of 2,000 |
| R7, form | Pass | As before |

Four one-line repairs went to the writer, none of which touches a verdict, a ruling or a measured
number: the line that says whose statements Spike 3's part on the replan holds; O1's crossover at
+100 mV, which breaks what reads as a trend with bias; a rounded rim among decision 2's choices;
and "at or between" the levels that Spike 2 solved. R6 was not run again on this version. Spike
4's slot stays open, and its section and the whole front part are checked again when it is filled.

## The author's approval

The writer made the fourth check's four repairs and its notes at `ed83736`, changing no verdict,
ruling or measured number, and read each changed line against its source itself; no agent checked
that last commit. The report, its figure specification and its table of sources were copied to this
branch from that commit, at `b34c2ac`, and put to the author.

On 23 December 2026 the author answered **"Approve report text"**. The text of `report.md` at
`ed83736` is the approved text from which stage 2 starts, with Spike 4's slot open, as the author's
answer "Start with a slot open" allows. The writer's session stays open for that slot. The second
brief, for the figures, the four animations, the explorable page and the slides, is written next,
reviewed independently and put to the author before any builder starts.


## Stage 2: the check of the static figures

The author's remarks on the first slice changed stage 2 ([ruling-5.md](ruling-5.md)): the
explorable page is dropped, and the deck is rebuilt from a storyboard. The 14 static figures and
`report-illustrated.md` did not wait for that. The builder handed them back at `fb6fcd4` on
`claude/report-out-figures`, and two fresh agents (Opus 5.6 at high effort) checked them on
23 December 2026. One had every source open and was told to break the work. The other was B4's
reader, who saw the 14 images, their captions and one question each, and nothing else.

| Mark | The check's verdict | What it rests on |
|---|---|---|
| B1, traced data | Pass, with one lapse | Between 16 and 2,886 values for each figure equal the spikes' files; all 99 SHA-256 sums of the manifest match; a second extraction gave every table byte for byte; no module computes a ratio, a median, a fit or a rank. The lapse: a few printed numbers are typed in a module and stand in no table |
| B2, the checks | Pass | Every check number of the 14 entries came back three ways: from the checker's own code on the spikes' files, from the builder's table and from the drawn figure |
| B3, nothing misleading | Pass on every listed item | The checker inverted the axes from the SVG files and compared the marks with the tables; none is misplaced, and each bound stands at its value. Four findings concern what the entries do not list |
| B4, what must be read off | Pass | The reader answered all 14 questions with every element of the keys, which the parent session wrote before the test |
| B5, the text | Pass | `report.md` is the approved text byte for byte; the illustrated report differs by its first line and 16 image lines; all 18 captions equal their entries |
| B8, in part | Pass | In the recorded Chromium the export gave every SVG and PNG byte for byte. A rebuild from a clean clone was not run |
| B11, in part | Pass | Nothing outside the folder changed but the measures log |

**What the check found wrong.** None of it touches `report.md`.

1. **S5c-2's legend is false, and so is its entry.** The bracket's 0.152 is the gap of the
   reacting species from the reduction. The curve with no reaction lies further away, by 0.165,
   as Spike 5c's own report says. The entry's *What the reader must read off* and its text
   alternative give 0.152 for both. The reader's test met the same thing from the other side: the
   reader read 0.152 as printed and saw by eye that it is not the widest gap drawn.
2. **S5a-2's status names a mark that it does not draw.** Every point is case K1, and mark S2 is
   judged on K2 alone. The words are the entry's.
3. **S5b-2's frame calls six bars "mark T2".** T2 judges the mode with the crosswind term alone.
   The three bars of the streamline term are registered as what the brief orders to be reported
   beside it. The words are the entry's.
4. **A note under S3-1 gives a reason that its source does not.** It says the screening moves
   because the charge is fixed; the report names the pore's radius, the salt and the charge.
5. **Smaller points:** the typed numbers of B1's lapse; a legend that shows another marker than
   the plot (S5b-1); labels crossed by a line (S5c-1, S5c-2, S1-2); points that hide each other
   (S2-2, S1-1).

**The builder's three questions.** The checker confirmed that S5a-2 is right to draw two levels
as outside mark S1: the spike's brief registers S1 on the working mesh and the two finest levels.
It confirmed the five numbers that the figures take from a spike's `check.md`, each named as the
check's. It listed the eleven notes under the drawings word for word; all retell an entry or the
report but the reason in finding 4, and one sentence under S5a-2 that is true by the spike's
brief and stands in neither.

**What the reader added.** Private terms stand unexplained on the figures (*registered*, *mark*,
the names of models and routes), which the report explains and a figure seen alone does not. The
same short code means different things in different spikes. Several legends show a variant for
one series alone, and some series hide each other.

**Not checked:** the interactive figures, the animations and the deck; the figures at narrow
widths; a rebuild from a clean clone.

[ruling-6.md](ruling-6.md) carries the repairs to the writer and to the builder.

## Stage 2: the first check of the storyboard, at `dbe1f78`

The writer handed back the opening and the parts of Spikes 2 and 2b on 23 December 2026:
`deck.md` and `deck-sources.md` on `claude/report-out` at `dbe1f78`, 22 slides. Two fresh agents
checked them, as the storyboard's brief orders. A source checker reported against K1 to K4, K6
and K7 with every source open, and opened the cited text of all 235 rows that name a file. A
reader took K5 from an extract that a script of the parent session made: each slide's title,
words and rulings and the description of its visual, and nothing else. The parent session wrote
K5's key from `report.md` before it read the storyboard, and held it back.

**The first part is not yet checked.** Four of the six marks of the source checker fail, and K5
fails on its list of terms. No number is wrong and no registered word is misquoted.

| Mark | Result | Why |
|---|---|---|
| K1, traced | Pass with findings | Every numeral in digits has a row and agrees with its source; the checker recomputed the spikes' scores from their committed files. Some counts in words have no number row (13), and one pair of values stands under the wrong range (4) |
| K2, verdicts | Fail | 2b-10 leaves out what each repair fails at the measured errors, which rule 4 orders on the slide (1); 2b-11 gives the ruling without its object (2). The registered words, ruling 1's sentence, the rulings and their dates are exact |
| K3, nothing new | Fail | Seven sentences or titles say more than their source or lose a scope (2 to 8) |
| K4, shape | Fail on one count | D2b-07 has 42 words of labels against 40 (9). Every other count, the order, the kinds and the fields hold |
| K5, the viewer's test | Fail | Nine of ten answers hold every element of the key. The list of unexplained terms is not empty |
| K6, buildable | Fail | The data suffices for every figure. Five entries leave the builder to guess on points that matter (10 to 12, and the list below) |
| K7, form | Pass, land not run by the checker | No prose line over 100 characters, no American spelling, no bare pipe |

**What must be repaired**, in the source checker's numbering.

1. **2b-10** says "At the measured error neither passes" and not why. Rule 4 orders both halves
   on the slide. The verdict also takes four sentences where K2 says one; the writer declared
   that departure.
2. **2b-11** says the plan "sets no hard threshold". The report has "no hard threshold on a
   conductance".
3. **2-06** makes the factor of 2.55 follow from the missing conduction of the double layer. By
   the report and Spike 2's check it follows from giving each ion a series of its own with bulk
   electrolyte at the mouths; the missing conduction is a reading that the check does not prove.
4. **2-04's notes** set the pooled values 0.996 and 0.997, which are of the whole set, after a
   sentence on radii of 1 nm and above, where the values are 0.997 and 0.992.
5. **2-03's** *What the viewer must grasp* says the 1D model passes if it orders the pores nearly
   as the full model does in every group. A pass needs five marks, and the floor is 0.50.
6. **0-02** says a fresh checker tried to break each result. Spike 4's is not yet checked, and
   that stands in the notes alone.
7. **0-02** calls a spike a study that answers one question. The cited lines do not say so, and
   Spike 4's brief asks four things.
8. **0-03's** title has each spike serve one part of the plan. Spikes 1 and 3 have two rows in
   the report's front table.
9. **D2b-07** has 42 words of labels with the label its second setting adds.
10. **D0-01 and D2b-02** use the solid arrow, which the conventions give to an ion's current, for
    the direction in which an ion moves. As drawn, the two ions' currents on 0-01 cancel, and the
    point of 2b-02 is reversed.
11. **A2-1** is built with the pore's axis upright and one mouth. The deck's convention is an
    axis from left to right, and neither entry says which gives way.
12. **2b-08** leaves out of I2b-1 more than it names: the fourth objective at 0.8 of the median,
    which ruling 4 has the figure draw, and the block's rank agreement.

**What should be repaired.** 13: counts in words without a number row. 14: 2b-10 and 2b-05 give
the block as support and drop that Spike 2's model holds there too. 15: "failed on all 450 pores"
reads as "wrong for every pore". 16: 2b-02's third sentence has lost "Spike 2's model" and
"wide". 17: 2-03 gives rank agreement from 0 to 1, and two later figures print negative values.
18: the one-line formula of 2-04's notes does not hold for the flow. 19: 2b-08's text alternative
says W2's points lie about the line, and 88 % lie above it. 20: 2b-09's notes drop "at most" and
"taken as". 21: 2-01 says the design tool solves the full model for every candidate, which its
source does not. 22: 2-07 does not say its numbers are of the whole set. 23: D2b-03 lists a fact
that it does not depict. 24: both files cite the brief at `641b6f3`; its valid text is `d27f25b`.

**K6, what a builder would have to guess.**

- 0-01 and 2b-02: what the arrows mean (10).
- 0-03: the order and width of the bands; the lines cross, and one band holds two waves.
- 2-03: what the gauge shows, and how many pores and crossings to draw.
- 2-04: whether the one-line formula shows limits, whether a failed number is marked, and
  whether the outline at 0.50 goes for the two observables that have no floor.
- 2-05: whether the built note on ranks and values stays on the slide.
- 2-06: whether the enlarged resistors are to scale, and the struck-through arrow's direction.
- 2b-01 and 2b-04: the orientation (11); whether the curve along the axis and its legend stay;
  whether the animation starts by itself; how each frame's status is worded.
- 2b-07: where the mark at the limit sits on a row of 20 dots, and why the failing row has none.
- 2b-08: see 12; whether the rings and the salt legend stay.
- Nothing for 0-02, 2-01, 2-02, 2-07, 2-08, 2b-03, 2b-05, 2b-06, 2b-09, 2b-10 and 2b-11.

No diagram breaks ruling 5's rule for a moving schematic. Putting V3, M1 and M4 in plain words
contradicts no entry, caption or amended mark.

**K5, the reader.** Against the key, the reader gave every element for Spike 2's problem,
proposal, verdict and limit, and for all five questions of Spike 2b, the author's ruling
included. For Spike 2's main result one element is missing: that the 1D model ranks the cation's
share and the flow almost perfectly and misranks the conductance. It stands in the notes alone.
The reader had to choose Spike 2's main limit, which no slide states as such.

The reader's list of terms is long. Those it could not work out: "the plan", "the author",
"registered words", "Wave 2 and 2b", a *scored* group, *recall*, *selective*, *the best*,
"version 1, 2, 3", "one-line formula", *reference* and *reference error*, "the flow's salt",
"set against", "enter no mark", "corrected for the reservoir", "errors in the rule" and "stated
tolerance". The slides it found hardest are 2b-09, 2b-02 and 2-06; the clearest are 2-01, 2b-01
and 2-03.

Where the reader was lost: 2-03 does not say what is ranked, and the filter test first appears
with its result; 2.7 on 2-05 and 2.55 on 2-06 look like one quantity with two values; 2b-03 does
not say why W1, which keeps bulk mouths, helps; 2b-09 seems to contradict 2b-06, and does not say
why a smaller error is the harder test; "v1" on 0-01 never returns. The reader would also doubt
the choice of W2 over W1, which no slide explains, and the tolerant threshold, which is shown on
the pores that revealed the fault.

**Observations outside the marks.** Sixteen of 22 slides stand at exactly 40 words, the ceiling.
2b-10 is a table of three models, two ranges and two error assumptions told in sentences, and it
is followed by a second slide of text.

**Not checked:** `just land`, which the writer ran; the timing of 0.46 ms and M5's interval
beyond the source's text; 2.7 and 2.55 from raw solves; the built modules in a browser; the other
spikes' own files behind the labels of 0-03.

[ruling-7.md](ruling-7.md) carries the repairs to the writer, with three readings of the marks
that the author has yet to confirm.

## Stage 2: the second check of the static figures, at `60317e6`

The builder repaired twelve of the 14 static figures under ruling 6 (`b3c4f89` and `d7b49b0` on
`claude/report-out-figures`), after the writer corrected three entries of `figures.md` at
`4a1822f`. The checker of the first pass read the repairs on 23 December 2026, told to try to
break them.

**The repairs hold.** No figure states anything false, and every printed number is right.

- **Each earlier finding is repaired,** but two in part: S2-2's points still crowd, and in S5c-1
  the check's diamond still hides one bar, which ruling 6 did not order repaired.
- **Ruling 6's five items for the builder are followed.** `figures.md` on the builder's branch is
  the writer's at `4a1822f` byte for byte. No note under a drawing adds a reason or a claim.
- **S5b-2.** The builder had found that the figure printed the last charge solved under the word
  "stalled". All 18 bars match the spike's files and its report's table. v1 stalls on the step to
  −0.12 C/m² and last solved −0.10; S stalls on −0.10 and last solved −0.08. The figure prints
  both, and the spike's report says "Stalls at −0.12" and "Stalls at −0.10".
- **S5c-2.** By the checker's own reading of the spike's files the widest gaps from the reduction
  are 0.15246 for the reacting species and 0.16533 for no reaction at +100 mV, and 0.15202 and
  0.16494 at −100 mV, each just inside a face of the membrane. The figure prints 0.152 and 0.165.
- **Nothing else moved.** `report.md` is untouched, the 18 captions equal the corrected entries,
  and the 14 text alternatives fit the drawings. S2-1 and S2b-2 are byte for byte those of
  `fb6fcd4`. Extraction, build and export reproduced every table and every exported file byte for
  byte; the builder's 141 checks pass and all 104 hashes of the manifest match.

**Six new findings, all minor.**

1. S2-2: the outlined markers merge into a band between about 0.45 and 0.85, at 0.3 M as well as
   at 1 M. What must be read off, the ringed points at low salt, is clearer than before.
2. S5b-1, and less so S3-2: a broad pale line beside plotted uncertainties can be taken for an
   uncertainty band. Its width means nothing.
3. S1-2: a heading that gives a unit per nm stands over rows that are percentages.
4. S2b-1: the numbers of V3's panel are set slightly smaller than those of W1's and W2's.
5. S5c-2: the mask behind the two gap labels shows grey on the white ground, and the two brackets
   merge into one thick line.
6. Three registered values are still constants of the extraction scripts with no source in the
   manifest: the factor 1.5 of S5b-1, the band of 0.1 kT of S3-1, and the floor of 0.50 of S2-1
   and S2b-1. They are in the tables and are correct.

**Not checked:** the interactive figures, the animations and the deck's frame; the figures at
narrow widths; a clean clone; mark B4 again.

[ruling-8.md](ruling-8.md) carries the six points to the builder.

## Stage 2: the second check of the storyboard, at `4d58cab`

The writer revised the first part under ruling 7: 23 slides, with a new slide for the filter test
and a table of plain words for Spike 2b's verdict. The source checker of the first pass read the
revision in full on 23 December 2026, and a new reader took K5 from a new extract with the same
key and with the three classes of terms that the author confirmed.

**The first part is close, and not yet checked.** K2, K4 and K7 now hold. K3 fails on seven
sentences, three of which the revision broke, K6 on two entries, and K5 on two terms.

| Mark | Result | Why |
|---|---|---|
| K1, traced | Pass with one minor finding | Every numeral agrees with its source and every item has its row. One row cites a ruling for a fact of physics (13) |
| K2, verdicts | Holds, under the confirmed readings | 2-09, 2b-10 and 2b-11 tell their verdicts rightly; both halves of rule 4 stand on 2b-10 with their reasons; registered words, rulings and dates are exact |
| K3, nothing new | Fail | Seven findings (1 to 7) |
| K4, shape | Holds | Opening 3; Spike 2 has 1, 3, 4 and 1; Spike 2b has 2, 3, 4 and 2. The checker's recount equals every stated count |
| K5, the viewer's test | Fail on two terms | All ten answers hold the key's elements. Two card labels of 0-03 must be looked up |
| K6, buildable | Fail on two entries | The limit mark of D2b-07 contradicts itself (8); 2b-04 says its notes hold what they no longer hold (9) |
| K7, form | Holds; land not run by the checker | |

All 24 findings of the first pass are repaired, two with a remainder (4 and 10 below). The
checker accepts the three points that the writer read differently from ruling 7: the block left
out of I2b-1 as a range; no reason given for W1's conductance being too high, because
`report.md` gives none; and "the factor of 2.55 goes" on 2b-03. The physics of the arrows in
D0-01, D2b-02 and D2-07 is now right.

**What must be repaired.**

1. **2-03 and 2-04 name the wrong quantity.** They say the models rank the pores "by
   conductance". The marks rank the conductance over its bulk value. The checker ranked the plain
   conductance from the committed files: the 1D model then gives 0.992 pooled, 0.902 in the
   median group and 0.543 in the lowest, and meets every ranking limit. The failure exists for
   the conductance over its bulk value alone.
2. **2-04's recall is not the registered one.** The report counts kept designs that are best or
   near-best. By the slide's own definition 0.76 would be 0.72 and 0.90 would be 0.85.
3. **2-05 and 2b-07 have lost the goal.** The recall of 0.76 belongs to the third goal alone, the
   most selective pores among those that conduct at least the median; on the other two it is
   1.00. 2b-07 names its goal nowhere.
4. **2-07 says "an ion alone".** The factor of 2.55 is Na⁺'s; for Cl⁻ alone the same arithmetic
   gives about 1.6.
5. **2b-11 drops a scope and an attribution.** "W2 ranks the conductance better than W1" is the
   parent session's reading, of the pooled value, the median group and the lowest scored group;
   W1 ranks better in 5 of the 22 scored groups. "Its one failure" holds at the assumed error
   alone.
6. **2b-06's title** says both repairs rank the pores, without "in every scored group". W1 has
   0.454 in a group that is not scored, and the figure prints it.
7. **D2b-10 is marked *registered* as a whole.** Its line on the errors as measured is
   exploratory, by the entry of S2b-2.
8. **D2b-07's limit mark** on the row of 12 stands "between the tenth and the eleventh" dot. Ten
   of 12 is 0.83 and fails; eleven are needed.
9. **2b-04's setting** sends the rest of *What must be said* to the notes, which no longer hold
   the 20 to 29 times nor that it is a guide and not a test.

**What should be repaired.** 10: 0-02's *What the viewer must grasp* still has every result
checked. 11: 0-02's notes have "registered" cover the words of each verdict, and Spike 3's report
gives no class in words. 12: "ranked almost perfectly" on 2-05 has lost "pooled"; the flow's
lowest group is 0.294. 13: the row of 0-01's fact F4 cites a ruling for physics. 14: the tag
"selective: one ion carries most of the current" is not the goal, which is the cation's share.
15: 2-07 credits the reading to the check, and it is the spike's session's. 16: 2b-01 no longer
says "at low salt" or "charged" on the slide. 17: "the two faults" on 2b-04 can be taken for the
two parts of 2-07. 18: 2b-03 does not say what W1 does about the salt that the water carries.
19: the row of 2b-10's "one set below the model's median" cites too little. 20: "by up to 2.1
times" on 2b-08 can be read as 210 % too high. 21: 2b-07's notes say "before any of these pores
was solved", and the brief's reviewer had solved 28 of them; the report says "before any solve".

**K6, what is still to guess.** 2b-09's setting quotes the report's table and not the built
figure's labels, and gives its two middle rows no heading. 2b-06 names a "line at 0.50" that the
figure does not have. On the turned A2-1 the curve's legend still reads "V3", the axis title
still says "the upper mouth", and 2b-01 does not say whether W2's curve goes with its picture.
Four entries give axis labels without units. The struck-through arrow of D2-07 has no direction.

**K5, the reader.** Every element of the key is in the answers; for Spike 2b's proposal the
reader names the new set of 360 pores and does not repeat why it had to be new. Two terms must be
looked up, both card labels of 0-03: "design gradients" and "consistent energy model". Nineteen
terms could be worked out from the slide, and the rest are standard. The hardest slides are
2b-02, 2b-09 and 2-07. Where the reader was still lost: on 2b-07 the 17 filled dots before a
limit mark after the eighteenth look like a fail, with the near-best dot beside the row; 2b-06's
words count pores while its picture shows rank agreement; 2-02's title has three resistors and
its picture six; "as measured" on 2b-10 names no range; and the 20 best of 2b-07 cannot be
derived from 360 pores without knowing that they are five at each of four concentrations.

**Not checked:** `just land`, which the writer ran; the modules in a browser; the other spikes'
files behind the cards of 0-03.

[ruling-9.md](ruling-9.md) carries the repairs to the writer and names the entries that the
builder may start on.

## Stage 2: the third check of the storyboard, at `29eb1e0`

The writer repaired the first part under rulings 9 and 10: still 23 slides. Its session ran on
another model for this repair, by the author's choice. The source checker of the first two passes
read the repair on 23 December 2026, with every changed row opened at its source, and a new
reader took K5 from a new extract with the same key.

**The first part is closer, and not yet checked.** K1, K2, K4 and K7 hold. K3 fails on two
sentences, K6 on one entry, and K5 on four terms, two of which the repair brought in.

| Mark | Result | Why |
|---|---|---|
| K1, traced | Holds | Every new numeral agrees with its source and has its row |
| K2, verdicts | Holds | 2-09, 2b-10 and 2b-11 change no verdict's strength; registered words, rulings and dates are exact |
| K3, nothing new | Fail on two sentences | The bulk value of 2-03 (1) and the first sentence of 2b-11 (2) |
| K4, shape | Holds | The checker's recount equals every stated count; ten slides stand at exactly 40 words and five diagrams at exactly 40 label words |
| K5, the viewer's test | Fail on four terms | All ten answers hold the key's elements. Four terms must be looked up |
| K6, buildable | Fail on one entry | The limit mark of D2b-07 has no place at the diagram's second setting (3) |
| K7, form | Holds; land not run by the checker | |

Every order of rulings 9 and 10 is carried out, two with a remainder (1 and 2 below). The
checker confirms each "in place of" label against the modules at `ee4b99b`; between `60317e6`
and that commit the one label that changed in this part is a new legend entry on S2-2, which no
setting names. The recall of 2-04 is the registered one and its drawn example counts rightly.
The title of 2-05 is true as worded: within a set of one salt, radius and thickness, the 1D
model also misranks the plain conductance of wide pores, in 21 such sets at 3.5 and 5 nm.

**What must be repaired.**

1. **2-03 explains the bulk value wrongly.** It calls it the conductance "of the same pore filled
   with bulk solution alone". Spike 2's brief defines it with the conductivity from the ions'
   mobilities at infinite dilution, which the solution at 1 M does not have: by the spike's own
   files it conducts 0.68 of that. With the bulk value at each salt's own concentration the
   checker gets 0.877 for all pores together, and not 0.938. The note that the bulk value
   includes both mouths is right.
2. **2b-11's first sentence is false as worded.** "W2 beats W1 on all measures but one" comes
   from a sentence of the parent session in Spike 2b's `check.md`, which the report repeats and
   which overstates: W1 leads on the filter test, by 0.001 to 0.004 on the ranking of the
   cation's share, and in cost. The slide dropped the list that narrowed the sentence to the
   conductance, and "a reading in the check" will be heard as the independent checker's.
3. **D2b-07's limit mark at the second setting.** The mark on the first row stands after the
   near-best mark, and at 0.8 of the median that mark is hidden.

**What should be repaired.** 4: 2b-06 and 2b-09 never name the ranked quantity, and the plain
conductance ranks at 0.964 in the group where W1 has 0.454. 5: "its numerical error is the
reference error" on 2-03 does not sit with 2b-09, where the measured error is smaller than the
assumed one. 6: "Beside the grids:" on 2b-06 reads as a place on the slide. 7: the tables of 2-08
do not say that their numbers are rank agreement. 8: 2b-06's notes and 2-07's text alternative
name slides by identifier, which the built deck does not show. 9: `deck-sources.md` writes "ll."
for a single line.

**K6, what is still to guess.** 2b-08 gives the rings no legend label, and does not say what the
built status line reads where it prints "V3" and "the whole set". 2-05 does not say what becomes
of the key's "5 of 28 scored groups" when another observable is chosen.

**K5, the reader.** Every element of the key is in the answers; as before, the reader does not
repeat why Spike 2b's set had to be new. Four terms must be looked up: "laws from one energy" on
Spike 5a's card of 0-03; the ruling "Keep Spike 2's mark" on 2b-07, of which the slide does not
say which mark or what the other choice was; and "a reading in the check" and "all measures but
one" on 2b-11. The hardest slides are 2b-07, 2b-11 and 2-04. Where the reader was still lost: on
2-04 the example loses a best pore and shows "recall: 2 over 2", which looks like a mistake; on
2b-10 and 2b-11 W1 passes on both ranges and W2 fails on one, and no slide lists what W2 does
better; "without a hard threshold" on 2b-11 sounds like no threshold; and 2-05's title speaks of
the conductance while its words speak of two other quantities.

**What the check corrected outside the storyboard.** Finding 2 is a fault of this session's own
sentence. Spike 2b's `check.md` now carries a dated correction under it. The author was shown
the values on 23 December 2026, answered that the ruling "W2, tolerant threshold" stands, and
ordered the report's sentence corrected too.

**Not checked:** `just land`, which the writer ran; any module or slide in a browser; the seven
built slides against the new text.

[ruling-11.md](ruling-11.md) carries the repairs to the writer and names the entries that the
builder may build.

## Stage 2: the fourth check of the storyboard's first part, at `a1e964e`

The writer repaired the first part under ruling 11 and corrected the report's one item. The
source checker of the first three passes read every changed entry on 23 December 2026, and a new
reader took K5 from a new extract of the first part.

**The first part holds on every source mark but one phrase.** The parent session releases it to
the builder.

| Mark | Result | Why |
|---|---|---|
| K1, traced | Holds | Every new numeral agrees with its source. Of 883 citations of `report.md`, whose lines moved, all land on their sentences |
| K2, verdicts | Holds | 2-09, 2b-10, 2b-11 and the two entries of C-01 change no verdict's strength |
| K3, nothing new | Fail on one phrase | "By every score" on 2b-11 (1) |
| K4, shape | Holds | All limits are met; one stated count is one too low (9) |
| K5, the viewer's test | Met, by the author's answer below | All ten answers hold the key's elements. Seven terms are listed |
| K6, buildable | Holds | Nothing is left to guess in the changed entries |
| K7, form | Holds; land not run by the checker | |

Every order of ruling 11 is carried out, the second in part. `report.md` differs from `ed83736`
in its status line and the item "Why W2" alone, has 16,339 words, and the item holds clause by
clause. On 2-04 the labels count 40: the script that counts 41 takes a quoted word of prose for
a label.

**Ruling 11 was wrong on one phrase.** It had W1 "keep every best design" at the hard
threshold. By Spike 2b's report W1 loses one of the 20 on all pores, and a near-best design
covers it. The writer wrote the recall instead, 1.00 on both ranges, and the checker confirms
that wording.

**What must be repaired.**

1. **2b-11, "by every score".** In the block beyond the ranges at 0.06 M, W1 ranks the
   conductance over its bulk value at 0.990 and W2 at 0.983; the recall for that conductance is
   a tie; and W1 ranks better in 5 of the 22 scored groups. What holds is the three scores, on
   both ranges. The sentence also does not say better than what.

**What should be repaired.** 2: on 2b-11 the 0.90 and the 0.75 stand without their ranges. 3:
2-09's "Spike 2b's repair does" gives to the spike what the author's ruling decided, and names
no ruling. 4: the card "one free energy behind v1's corrections" presupposes that v1 has one.
5: on 2b-10 the ruling is said to fix 0.8 of the model's median; its terms say that the level
counts as tested once. 6: "Neither repair has earned an unqualified pass" has left the deck. 7:
"1 best + 1 near-best over 2" on D2-04 can be read as one plus a half. 8: in the report's item,
"W1 leads elsewhere" is a little wide; "on the other marks W1 leads or ties" would be exact, and
the parent session has brought its own correction in Spike 2b's `check.md` to those words. 9:
the notes of 2b-08 have 78 words, not 77, because the counter misses a "%" before a full stop.

**K5, the reader.** Every element of the key is in the answers; as in each round, the reader
names the new set and does not repeat why it had to be new. The parent session told this reader
to class a card of the opening's map by whether it says roughly what its part is about. The
reader lists seven terms to look up: "v1's corrections" and "one free energy behind" on Spike
5a's card; how the mouth's concentration is chosen and "passes outside the chains" on 2b-04;
the 72 pores of 2b-06; "reference corrected to an unbounded reservoir" in 2b-08's status line;
and how the reference error of 2b-09 was measured. Five of the seven stand on slides that did
not change and that two earlier readers passed. The hardest slides are 2b-07, 2b-10 and 2-07.

Asked why the plan takes W2 and not W1, the reader could give half an answer. The argument it
had to assemble stands on no slide: W2's failure is cured by moving a threshold, and W1's at
the measured error is in the ranking, which no threshold cures.

**The author's two answers, 23 December 2026.**

- **"Close it on answers (Recommended)".** K5 is met when a fresh reader's answers hold every
  element of the key. Terms that a reader lists are repaired once, as ordinary findings, with
  no further reader for that round. This replaces the second reading of ruling 7.
- **"Add it as my reason (Recommended)".** The argument above is the author's reason for the
  ruling "W2, tolerant threshold", and 2b-11 gives it.

**The builder's thirteen slides.** The builder landed the thirteen entries of ruling 11 at
`bed2164`, from `deck.md` at `29eb1e0`, with 167 comparisons and a browser test of its own that
find nothing. The parent session drew each at 1280 by 720, with no console error and no request
to another host. No independent check has read them, and five of them have changed words since.

**Not checked:** `just land`; any slide in a browser by a checker; the built slides against the
new text.

[ruling-13.md](ruling-13.md) carries the repairs to the writer and releases the first part to
the builder.

## Stage 2: the first check of the storyboard's other parts, at `9eecf2e`

The writer handed back the whole storyboard on 23 December 2026: 70 slides, which is the brief's
limit, with the first part word for word as at `29eb1e0`. The parts of Spikes 1, 3, 4, 5a, 5b
and 5c and the closing, 47 slides, had been read by no one else. Three new source checkers took
them the same day, one for Spikes 1, 3 and 4, one for Spikes 5a and 5b, and one for Spike 5c and
the closing. Each opened the source of every row of its part, 187, 145 and 177 rows, and
recounted with its own script. Two new readers took K5 on the whole deck in its order, with a key
that the parent session wrote from `report.md` before it read those parts.

**These parts are not yet checked.** K4 and K7 hold but for one word, the registered words and
every quoted ruling are exact, and no slide states a result of Spike 4. Twenty-four findings
must be repaired, most of them under K3 and four under K6. The readers' answers hold every
element of the key, and about 25 terms must be looked up.

| Mark | Spikes 1, 3 and 4 | Spikes 5a and 5b | Spike 5c and the closing |
|---|---|---|---|
| K1, traced | Fail on two statements (B1, B2); every other numeral agrees | Fail on rows, not on values (1, 2, 3, 9); both derived numbers hold | Fail on one statement (1) and one number without a row (13) |
| K2, verdicts | Holds, with one verdict told in two sentences (m1) | Fail: 5a-06 misstates the verdict and its caveat (4, 5) | Fail: the closing misstates Spike 5a (3) and upgrades Spike 2b (4) |
| K3, nothing new | Fail (B1 to B7) | Fail (1 to 11) | Fail (1 to 4) |
| K4, shape | Holds | Fail by one word: the notes of 5a-05 have 81 | Holds; 70 slides |
| K6, buildable | Fail on two diagrams (B4, B5) | Fail on one setting (12) and six entries with guesses | Fail on one diagram (5) |
| K7, form | Holds; land not run | Holds; land not run | Holds; land not run |

The writer's counter misses a "%" that punctuation follows, so four counts of Spikes 1 and 3 are
one or two too low, all under their limits. One checker counts 41 label words on 2-04, where the
first part's checker counts 40. Seven of the 14 slides of Spikes 5a and 5b stand at exactly 40
words. The checkers accept the writer's departures from the brief's letter: the closing's
verdicts as list entries beside the map, the three interactive figures left out, each with its
reason, and S5b-1 left out for room.

### Spikes 1, 3 and 4

**What must be repaired.**

- **B1. 1-04** says "Nine pores were meshed anew, each with a slightly different radius or
  thickness". The spike meshed seventeen: nine for the radius and nine for the thickness, which
  share the unchanged base. The report's caption of S1-2 is loose in the same way.
- **B2. 4-03's notes** give the set-up mark on the salt to each force field. The brief gives it
  to one model, at 1 mol/kg.
- **B3. 1-05's title and grasp** say the current is most sensitive near the rims. That holds for
  the wall's position. For the wall's charge the second rim lies below the wall's average, and
  the sides swap with the bias. At 0 mV both curves are zero. The fault comes from the text
  alternative of A1-1 in `figures.md`.
- **B4. D1-02** runs all eleven parameters through the mesh and the wall distance. The six of
  charge pass through neither. Its backward arrow reads "one adjoint solve: every slope", and the
  brief has one adjoint solve for each quantity.
- **B5. D3-02** leaves the two force arrows' directions "only drawn". They follow from what is
  drawn: with a negative wall and a positive bias the flow's part points with the flow, and the
  charge's part on a negative analyte against it, and the two nearly cancel.
- **B6. 3-06.** "Outside the mouths both give nothing" reads as both spheres, and the report
  means both routes. The grasp credits the blocked volume, which alone gives 0.60 to 0.68 of the
  reference; the version times 3/2 is the one that holds, inside the pore.
- **B7. Two scopes.** 3-04's title has lost "on this pore". 3-08 tells what the plan may do as
  what it does; no ruling was given, and the route's range is an open decision.

**What should be repaired.** m1: 3-07 tells one verdict in two sentences. m2: the current's test
is never introduced before 3-06 and 3-07 judge by it. m3: D3-02 lists the current's routes as
depicted and draws none. m4: "Solve the empty pore once" on 3-02 hides the small linear flow
solve that each position still needs. m5: 3-06 does not say that its panels are at +50 mV. m6:
"its step across the pore" on 3-05 is not explained. m7: 1-03's "wrong by 2.1 × 10⁻²" has lost
"at 0.1 M". m8: 1-06's "about 0.67 of a solve" has lost what it is set against, and its grasp
says "about the cost of one solve" where the check says less than one. m9: "least trustworthy" in
1-05's grasp is a superlative that no source gives. m10: on 4-03 "conductivity 10 to 15 %" reads
as a range, and "by more than 0.15" does not say of what. m11: four notes use terms that no
slide explains. m12: four rows of `deck-sources.md` place numbers where they do not stand or
leave a number without a row. m13: S1-1 on 1-03 keeps "a bump at the upper mouth" for a pore
that lies on its side. m14: S3-2's text alternative still says "the slice formula". m15: 3-05
opens on the whole force, and its title is about the two parts. m16: 1-01 says the current's
slope, and the brief says a quantity's.

**K6, what is still to guess.** 1-01: how the wall's own signs and the signs of the question
share a line. 1-02: the look, sign and place of the ring of charge. 1-05: the axes' titles and
units for two curves of different units, the clip at the rims, and the status of each frame.
3-01: whether wall signs and ions are drawn. 3-03: the fifteen positions, which are uneven, and
how the circles say that 0.1 to 0.7 is a ratio. 3-05: what the charge's part shows at 0 e, and a
status word that would print "mark L1". 4-01: the kind of arrow from the box to the pore. 4-02:
the sign of the slab's charge.

### Spikes 5a and 5b

**What must be repaired.**

1. **5b-04's title** says the coupled law "rests and conducts as v1 does". It rests as the
   diagonal law does, and v1's spread is 38 to 64 times larger. It conducts as v1 in a neutral
   bulk alone.
2. **5a-06's grasp** says "at v1's cost". The source is about the count of iterations. A step
   costs about three times v1's, as 5b-07 and 5c-10 say.
3. **5b-01 calls v1's law the diagonal law.** The report gives the diagonal law to the
   consistent model, and 5b-04 draws the two as separate bars. "As if the other were absent"
   also says more than its source: in v1 the ions share the field and the steric term.
4. **5a-06 names the wrong quantity:** "its rest would probably fail". What would fail is the
   bound on the flow at rest, a ratio to v1's. The rest itself improves at every refinement.
5. **5a-06 and C-02 say "v1's laws fit one free energy and rest at zero voltage".** The
   prototype does, which is v1 with three changes. 5a-01 says that v1's laws do not.
6. **5a-04's grasp** says "as the mesh is refined at a sharp rim". The levels refine the wall
   alone, and a mesh refined at the rims is untested and one of the open remedies.
7. **5a-04's 2.63** has lost "at 0.1 M". At 1 M the fifth level gives 1.34, below the fourth.
8. **5a-02 lists three "tests at rest".** The third, on solver steps, runs a path of biases.
   5b-04 makes the same slip.
9. **5a-02 says "all" of v1's laws** come from one energy. The spike's question names the
   fitted laws, the sterics and the permittivity fit. The mobility and viscosity fits are kept
   as v1 gives them.
10. **5a-05 keeps v1's current "within 0.8 %" without a scope.** It holds on the charged
    cylinder; in the uncharged pore the current falls by 4.4 %, and on ClyA the shift is
    unmeasured.
11. **5b-03 states as a rule** that too coarse a mesh makes the solve abort. Coarse cases at a
    weaker wall charge converged. "Can make" would be true.
12. **5a-04's setting** says two levels of the blended case were not run. Three were not, and
    the setting is silent on two gaps of the sharp case.

**What should be repaired.** 13: "nothing should move" on 5a-01 suggests that v1's ions move at
rest; v1 lacks the Boltzmann distribution, and one sentence of notes would settle it. 14:
5b-08's first ruling stands with no word on what it decided. 15: the coupled law "adds one term"
on 5b-02, and its ion–water coefficients are reset too, which is why the current can rise. 16:
"restores the salt transport" on 5b-04 reads as a physical finding; it is an identity of the law
in a neutral bulk, with the friction taken from v1's fits. 17: 5b-07's grasp has lost "without
stabilisation", and no slide of Spike 5b says that the streamline term alone was left out of the
cost test. 18: four numerals have no row. 19: in 5b-06's notes the 67 against 41 belongs to both
terms, and the sentence gives it to the streamline term. 20: "between 0.005 and 0.007" on 5a-03
holds on the meshes the test reads. 21: 5a-04 gives the cause as the sharp rims; the source's
cause is the permittivity's decrement there. 22: 5b-08 has lost "when they are fed its own
diffusivity and wind". 23: three diagrams list facts that they do not draw. 24: the notes of
5a-05 have 81 words.

**K6, what is still to guess.** D5a-01: whether v1's line lies above or below the flat one; the
sources put it below for Na⁺ at a negative wall. D5a-02: the kinds of its arrows. D5a-05: a bar
that floats among bars that start at zero. D5a-05 and D5b-04: no table is named for what is
drawn to scale. D5b-01 and D5b-02: which ion goes right, and how a motion arrow and a force
arrow on one ion are told apart. D5b-03: which way the ions' path runs; the abort comes while
the charge is raised at zero voltage, when the drift is normal to the wall. I5a-1: the label of
the spread's limit. A5b-1: orientation, scale, units and how a negative concentration is shown.
I5b-1: where 3.7 and 6.4 appear.

### Spike 5c and the closing

**What must be repaired.**

1. **5c-03 calls two further ions "the closest"** to their limit. One tracer on the finest mesh
   is closer, at 1.26 against 1.4. The fault comes from the text alternative of S5c-1 in
   `figures.md`.
2. **5c-03's grasp** says each further species adds a quarter to half a step. The second further
   ion adds 0.7 to 0.8, and the report gives a step 2.2 to 2.3 times as long for a cation and an
   anion together, which 5c-04 leaves out where the plan is told what to budget.
3. **C-02 repeats finding 5 of Spikes 5a and 5b.**
4. **C-01's grasp** says of Spike 2b that "its repair passed with conditions". There are two
   repairs; the one the plan takes is registered "fail" on one range, and neither passes at the
   errors as measured.
5. **D5c-06 contradicts itself.** The total buffer is a horizontal axis with zero at its right
   end, and the gate is a line "just under the zero line" that the path "dips under".

**What should be repaired.** 6: C-01 drops "where Spike 2's model holds too" from the block
beyond the ranges. 7: C-01's text alternative gives the result at the measured errors without
"exploratory". 8: C-01 says "all pores" without naming the new set of 360. 9: "with any ruling
of the author beside it" on C-01 is not so. 10: C-04 counts three kinds of thing not run, and
its third entry is a dependency. 11: 5c-11's grasp gives the limit to assembly; it judges the
whole step. 12: on 5c-03 and 5c-10 whiskers cross the limits, 3.04 stands beside a limit of 3,
and no slide says that the test reads medians. 13: the built S5c-1 draws a second diamond, at
1.015, which the setting does not mention. 14: on C-03, "the trend with the mesh" names no
quantity, "converges without the gate" has lost "exploratory", and "Wave 1" and "Wave 2b" are
unexplained. 15: 5c-08's notes tell the check's estimate of times and lengths as fact. 16:
5c-07's notes drop "at ±100 mV", and "6 nm pore" will be read as a diameter. 17: 5c-04 and 5c-06
do not say what the check did not test. 18: 5c-01's notes put every part on the cylinder, and
Part III also ran on ClyA. 19: five rows cite a line that does not carry the item. 20:
"affordable" on 5c-04 is the report's word for the reacting species. 21: C-02 drops "plan a cost
item" and quotes a ruling without what it decided. 22: "one idea at a time" on C-04 has no
source, and "left out the streamline term alone" reads two ways.

**K6, what is still to guess.** 5c-01: how the further ions differ from the salt's. 5c-02: how
many dots and ions are drawn. 5c-05: which species the reaction arrows join; a ring of four
would be wrong chemistry. 5c-10: whether the second diamond stays. C-01 and C-02: entries said
to open with the spike's number open with the word "Spike". C-03's list has about 270 words, and
its fit is untested.

### K5, the readers

Every element of the key is in the answers, for all six spikes; the reader of Spike 3 does not
mention the linear flow solve at each position. The parent session's extract first dropped the
closing's lists, by a fault of its script; the same reader then read the closing again with its
lists, and with them could say what the plan may do, what is open and what no spike tested.

**Terms that must be looked up.**

- *Spike 1:* the three quantities and three states of 1-03, and its 13 rows against 11
  parameters; "at one state" on 1-04.
- *Spike 3:* the factor of 3/2; the first and the second force route, which no slide tells
  apart.
- *Spike 4:* the 0.15 of 4-03.
- *Spike 5a:* "force on the water, from the composition"; "v1 with its own dielectric forces";
  "prototype without the cancelling force".
- *Spike 5b:* "diagonal law", by finding 3.
- *Spike 5c:* "v1's fitted corrections"; "the gate replaced by a record".
- *The closing:* "Wave 1" and "Wave 2b"; "the sources"; "smoothing metric"; "the step between
  meshes"; "hold on coarser walls".
- *Rulings that set a spike up:* "Confirm both", "one diagnostic" and "the parent session" on
  1-06 and C-01; "units", "unit rate" and "under the author's delegation" on 4-04; "Exact wall
  distance (Recommended)" on 5b-08 and C-02.

The hardest slides are 4-04, 3-06 and 3-05, and 5b-04, 5a-04 and C-03. Where the readers were
still lost: 5a-03's title has the ions in balance and 5a-04's has the flow at rest larger than
v1's, with no absolute size for that flow; "barely move" on 5a-05 stands beside a bar of −24 %;
5c-08 says not sound, usable and "Sound for planning" at once; 5c-04 gives limits to an
iterative solver that 5c-03 says has none; 3-07's "at any ratio" clashes with the uncharged
case that matches on 3-06; C-03 brings two numbers that the spikes' own slides never showed;
and the deck ends on a list of caveats.

### What the check corrected outside the storyboard

Five statements of documents already approved or accepted are loose or wrong. In `report.md`:
the caption of S1-2, "nine freshly meshed pores"; Spike 5c's "Every part ran on Spike 5a's
charged cylinder"; and "two salts" in Spike 5a's limits, which is one salt at two
concentrations. In `figures.md`: the text alternatives of S5c-1 and of A1-1, by findings 1 and
B3. The author answered "Correct all five (Recommended)" on 23 December 2026.

**Not checked:** `just land`; any slide or module in a browser; the modules of I3-1, I5a-1,
I5b-1, A1-1 and A5b-1, which are not built; the eight ratios of the iterative solver that S5c-1
prints, beyond the spike's own table.

[ruling-12.md](ruling-12.md) carries the repairs to the writer, with the author's three answers.

## Stage 2: the third check of the static figures, at `ee4b99b`

The builder made the six repairs of ruling 8, and the same checker read them on 23 December 2026.
**All six hold, and none broke anything.** The static figures are checked.

- Seven figures changed: S1-2, S2-2, S2b-1, S3-2, S5b-1, S5c-1 and S5c-2. The other seven are
  byte for byte those of `60317e6`. No data table, caption or entry changed.
- The new numbers and units are right: 1.015 and 2.83 on S5c-1 are the values of Spike 5c's
  `check.md`; the slopes of S1-2 are in pA/nm, as Spike 1's report prints them; each cap of
  S5c-2's brackets lies on the point measured.
- The factor 1.5, the band of 0.1 kT and the floor of 0.50 are now read from the briefs' own
  sentences, and the manifest names the briefs.
- Extraction, build and export reproduced every file byte for byte, and the builder's 141 checks
  pass.

One statement is wrong, in `build.md` and in no figure: it gives 104 of the 261 small points of
S2-2 as lying within one pixel of another, and the checker counts 129 by two routes. The builder
corrects the count or states the rule that gives 104. On S2-2 the points at 1 M still merge under
the rings between about 0.5 and 0.65, which `build.md` says.

The author accepted the static figures on 23 December 2026, subject to the repairs of rulings 6
and 8. **Not checked:** narrow widths, a clean clone, and mark B4 again.

## Stage 2: the one check of the whole storyboard, at `86b4528`

Under [ruling-14.md](ruling-14.md) the writer's hand-back of the whole deck (70 slides, repaired
under rulings 12 and 13) was checked once, on 23 December 2026, by the four source checkers of
the earlier rounds. Each read the changed sentences of its part alone, on fact (K1 to K3) and on
whether each entry can be built (K6). No reader read it, and nothing was raised on wording.

**It holds, with 20 corrections of a phrase each.** Every must-repair finding of rulings 12 and
13 is repaired. The registered words and the author's rulings are exact, slide 2b-11 carries the
author's reason as ruling 13 asks, and no slide states a result of Spike 4. The labels that 3-05,
5a-04 and 5b-07 quote exist in the builder's modules at `89e5d1b`.

| Part | Corrections | The gravest |
|---|---|---|
| Opening, Spikes 2 and 2b | 1 | 2b-09's notes, and the report with them, put on the meshes an error of 0.00005 that came from doubling the reservoir |
| Spikes 1, 3 and 4 | 9 | 1-06 says "no re-meshing" where the limit is meshing within a loop; D3-02 hatches a slice of the channel where the blocked volume is the sphere |
| Spikes 5a and 5b | 4 | 5a-04's title puts the flow at the rims, where the source puts the force; 5a-05's status is "reported, outside the verdict" |
| Spike 5c and closing | 6 | C-03's notes give 16 and 19 % in the wrong order |

The parent session sent the writer the list in one message, each item with its source line, and
orders one correction more: the caption of S1-2 in `figures.md` follows the report's corrected
caption. The parent session reads the writer's change itself, and no agent reads it again.

The storyboard is released to the builder whole at `86b4528`, with the entries above named as
due a last change of words and D3-02 and D5c-05 as due a change of drawing.

**The built first part** (23 slides at the builder's `9bb68f2`, from `deck.md` at `a1e964e`) was
drawn by the parent session at 1280 by 720 px with no console error and no outside request, and
put on the private artifact. It is not independently checked: the built deck is checked once, as
a whole.

**The corrections are made.** The writer repaired all of them at `a16fd8f` on
`claude/report-out` (head `b4888e6`), on 19 slides, in `figures.md` and in two places of
`report.md`, and brought the grasp of 5a-06 to the same cost of a step, 3.2 to 6.3 times v1's.
The parent session read the whole change against the list: each correction says what its source
says, no identifier moved, and the deck keeps 70 slides. That commit is named to the builder as
the one the whole deck is built from.

**Not checked:** unchanged text; any slide in a browser by a checker; the K4 counts beyond the
writer's own generator.

## Stage 2: the one check of the built deck, at `0f13eed`

The builder handed back all 70 slides on `claude/report-out-figures` at `0f13eed`, built from
the storyboard at `a16fd8f`. Its own checks: 249 comparisons with none failed, no finding in the
browser test at 1280 by 720 and 1920 by 1080 px, seven planted faults caught, and a rebuild from
a fresh clone that reproduced every file byte for byte. The parent session drew every slide: no
console error and no request outside the folder.

Under [ruling-14.md](ruling-14.md) one independent viewer (Opus 5.6 at high effort, on 24
December 2026) then went through the whole deck in order, looked at every slide, operated
controls on six slides and played all five animations.

**The deck holds as a complete and coherent whole.**

- **Facts:** no wrong number or verdict word on 70 slides. All 691 sentences of text and notes
  equal the storyboard's. Each registered verdict stands word for word in the notes of its
  conclusion slide and again in the closing. Slide 4-04 reads *Result: not yet checked*, and no
  slide gives a result of Spike 4.
- **Screen:** nothing clipped, overlapping, empty or too small, and every slide fits.

**Repaired after it** (five points; the parent session confirms each on the next commit):

| Slide | What the viewer found | Who repairs |
|---|---|---|
| 5b-07 | The opening view shows the first run, whose medians give the diagonal law 38 % of the extra time; the words say two thirds, which is the second timing's, and "withdrawn" shows only after a switch | Writer and builder |
| 5b-07, 5a-05, 5c-10 | The consistent model's step costs 3.2 to 6.3, 1.70 to 1.96 and 2.70 times v1's on three slides, and none says that these are separate timings | Writer, one sentence of notes |
| 3-05 | Three settings draw an axis with "0" as its only number | Builder |
| 5c-06 | The guesses run on past the gate, where the entry ends them there | Builder |
| 4-02 | The two force fields' tags read as captions of the two concentrations | Builder |

**The five points are repaired.** The writer changed 5b-07 alone, at `248f57d` on
`claude/report-out` (head `fa88db9`): the two thirds is given "by the second timing", the first
run's ratio of 1.66 carries "withdrawn" in every view, and the notes say that three spikes timed
separate builds whose ratios do not multiply. The builder repaired the four drawings at `f3a29ca`
on `claude/report-out-figures` (head `60e3ade`), with 249 checks and none failed. The parent
session read the writer's change and looked at each repaired slide, 3-05 at the ratio 0.7. The
private artifact holds the complete deck of 70 slides from that commit.

**Left for the author's eye,** not repaired:

- The animations of 2b-01 and 2b-04 open on an empty first frame, at zero wall charge, under a
  title that says the ions spill out. The conventions ask for the first frame. **The author,
  25 December 2026: "Keep first frame".** Nothing changes.
- Some conclusions lean on the notes for the step that makes them follow: 3-08's limit to weak
  charge and low voltage, the third test of 5a-02, the cost on 1-06, the three ranking scores of
  2b-11, and C-04's link from Spike 4 to the friction of Spike 5b.
- Spike 5c's Part II reads as both yes and no between 5c-06 and 5c-08, because only the notes of
  5c-05 say that the sixth test used reactions far faster than published.
- 3-06 says the estimate "matches" where, at a ratio of 0.1, it lies 10 to 20 % under a drop of
  about 0.05 %, inside the mark.

**Not checked:** the storyboard against the spikes' reports again; every combination of
controls; other window sizes and browsers; a screen reader.

## Spike 4's slot: the one check of the new text, at `52ed9d3b`

**Status:** record of the parent session, 25 December 2026, under [ruling 15](ruling-15.md). The
writer filled Spike 4's slot at `40bd4190` and `8c8d90e8` on `claude/report-out` (head
`52ed9d3b`): the report stood at 16,921 words with 1,999 in *In brief*, and the deck at 73 slides,
with 4-04 to 4-07 and the static figures S4-1, S4-2 and S4-3 new. One fresh checker on Opus 5.6
at high effort, in its own worktree, read the new and changed text alone against Spike 4's report
at `9d404b20` and its check at `5c3efe95`.

**The result: every number and every registered word is right, and nine places said more than
their source or left a builder to guess.** Each numeral traces to a source with its value, unit,
sign, model and error. The four statements are word for word in the report's section, the front
table, the notes of 4-07 and the notes of C-02, each *held by a kernel call at each poll*. No
ruling of the author on the result is invented. Nothing stale remains. Every limit holds. The
checker redid the arithmetic from the committed files: 84.9 and 98.4 compute units for the state
points, 263.7, 260.6 and 280.9 for the friction, which is nowhere given as an addition, and 87 %
for the box term.

| Place | What the checker found |
|---|---|
| Report, *Limits* | "Lengths differ by at most 1.3 times" had lost "at the same concentration, for the state point"; the friction's differ by 1.6 |
| Report, 4-05, S4-1 | "The conductivity is right to 3 %" did not say that it is scored with whole charges; with the charges as simulated it is 4.62 S/m for 8.41 |
| 4-04, title | "No cost is beyond renting", where the viscosity has no class and nothing below 0.1 mol/kg is classed |
| 4-04, 4-07, C-02 | "Rented GPUs" in general, where the registered statement and the evidence are Colab, on one account |
| 4-04, S4-2, report | The range of a cost was "by the statistics"; it is the range at 95 % from the blocks alone, and finding 7 puts two costs outside it |
| Report, finding 1 | The window of 5 to 50 ps, which is the evidence for "probably real", was missing |
| Report, *The author's rulings* | Spike 4's line had lost what its rulings decide, cut for the 2,000 words |
| C-03, notes | Entries 10 and 11 had no detail |
| S4-3 and 4-06 | The classes along the curve had no distances between 0.85 and 1.0 nm, and no file holds a standard error away from 0.575 nm |

Thirteen smaller points went with them: a line too long, "every bulk property" for a state
point, "Neither model fails G1 or G2" where one model took G2, the 19 % without "against the
model's published value", "check" used for a poll, and the like.

**The repairs.** The writer repaired all but one in one pass, at `fd6a59d6`: the report has
16,989 words, *In brief* 1,999, and the deck 73 slides. The parent session read the whole change
of `report.md`, `deck.md` and `figures.md` against the list, and it holds. The point left is the
checker's eighteenth: 4-06 keeps its words, at 38 of 40, and says in its notes that the spike
does not show which wall is nearer to a real one.

**What the repairs cost elsewhere.** To keep the limits the writer shortened checked text: in
*In brief*, the lines of the rulings on Spikes 5b and 5c and the sentence before the rulings; in
the notes of C-03, entries 1 to 9, which lost that the gate "only took note", that Spike 5b
supplied the exact distance, and the word "withdrew" in entry 8; and in the notes of 4-05, what
blocks longer than 2 ns do. The parent session read each and found no fact changed.

**A departure the parent session allowed.** *What the spikes found beside their questions* moved,
word for word, out of *In brief* to a section of its own after Spike 4's, because *In brief*
would otherwise pass the 2,000 words of [ruling 3](ruling-3.md). The brief puts it in the front
part. The author is told.

**Not checked:** the renumbered rows of `deck-sources.md` for the other spikes; the literature
values against their papers; any built slide or figure, which the builder now builds from
`fd6a59d6`.

## Spike 4's slot: the built slides, at `49b5d1c6`

**Status:** record of the parent session, 25 December 2026. The builder built Spike 4's part
from `fd6a59d6` and from the spike's tables at `9d404b20`, at `05f4a439` on
`claude/report-out-figures` (head `49b5d1c6`): the static figures S4-1, S4-2 and S4-3, the slides
4-04 to 4-07 with the diagram D4-07, and the changed slides 0-02, C-02, C-03 and C-04. Its own
checks give 286 checks with none failed and no finding in the browser at 1280×720 and
1920×1080. It confirmed that the other 65 slides are unchanged, by the built text of each and by
a picture of each alone, identical to the pixel. It repaired one fault of its own: the small
reader of I0-1 showed stray asterisks for italics inside bold, which Spike 4's verdict is the
first to have.

**The parent session's look.** By [ruling 14](ruling-14.md) no further viewer is asked. The
parent session drew all 73 slides at 1280×720, with no error in the console and no request
outside the deck's own files, which are the earlier ones and eight new ones for Spike 4. It
looked at each new or changed slide and compared what 4-04 to 4-06 draw with the spike's tables.

- **4-04:** the eight costs are 10.5 and 10.0, 60 and 72, 42 and 25, and 178 and 192 T4-hours,
  each with its range at 95 %, against the limits of 50 and 500. The viscosity's line stands
  under the panel.
- **4-05:** each of the 22 marks stands where the tables put it, in bands from v1's value, with
  bars of two standard errors: the scaled-charge ions' share of the current at 1 mol/kg at 1.63
  bands with its bar ending just outside the band, and the whole-charge ions' conductivity at
  −3.17.
- **4-06:** the shares are 0.846, 0.638 and 0.587, the distortion 0.326 at 0.575 nm, and the
  classes are marks at the eight distances of the spike's table, told by shape with a key.
- **4-07, 0-02, C-02, C-03 and C-04** read as the storyboard has them.

The builder's choices where an entry left something open are in its `build.md`: a key of three
shapes for the classes of 4-06, where a word at each distance would not fit; the status of 4-05,
"registered; the verdict rests on the transport properties"; and closer line spacing in the
lists of C-02 and C-03. The private artifact holds the 73 slides from that commit.

**Not checked:** the controls of the unchanged slides again; other window sizes and browsers by
the parent session; a rebuild from a fresh clone, which the builder did not repeat.


## The deck's layout: one pass over every slide, at `396e7c00`

**Status:** record of the parent session, 25 December 2026. The author asked for a Sonnet agent at
high effort "to go over each slide to judge the layout and fix anything overlapping, out of place,
or unclear". The agent looked at each of the 73 slides as an image at 1280×720, at the options of
2-05, 2b-07, 2b-08, 5a-04 and 5b-07, at a part of those of 3-05, and at the first, a middle and
the last frame of each animated slide. It drew the deck at 1024×768 and 1920×1080 too, and looked
at a few slides there.

**What it repaired**, in three commits on this branch and not on the builder's:

- **Lines that ran through a fixed charge**, so that a minus read as a plus: 0-01, 2-02, 3-02 and
  5c-01.
- **Marks that touched or overlapped:** the strike through a cation on 2-07, which one cation less
  now clears; the force's arrow on 3-01; the tag on 5b-02; the mesh behind two labels on 5b-03;
  and *off the scale* on a grid line on 1-05.
- **Keys and tables:** the key of 2-05 has a line for each kind of entry, that of 2b-04 stands on
  one line, the rows of 5b-06 line up across its three panels, and the ratios of 5b-07 have one
  line each. The heads of 3-04 stand clear of the first row.
- **Line breaks:** most sentences no longer end in one word alone, and the eleven notes of C-03
  start on a line each.

**The parent session's look.** It read the whole change, drew the deck again and compared the 34
slides that differ with their earlier pictures. The text of every slide is the same but for its
breaks, the deck loads the same files, and no table, number or scale of values changed. The checks
give 286 with none failed, and the agent's run of the browser's checks has no finding. A new export
of the figures changes no file, so the illustrated report is as it was.

**Left as it is:** the dashed line of 1-02 that crosses one arrow, and the close lines under the
panels of 5b-06. On 5a-01 the curve of Na⁺ is orange, which is v1's colour on every slide of
Spike 5a, and not that of Cl⁻.

**Not checked:** every combination of the controls, every frame, and a browser other than
Chromium. The even line breaks need a browser that knows `text-wrap: pretty`. A later change of the
drawing starts from this branch, because `claude/report-out-figures` lacks these repairs.

## The paper: the one check of the text, at `f2479324`

The check that [brief-paper.md](brief-paper.md) asks for, on 25 December 2026. The text has about
57,000 words, so three fresh agents (Opus 5.6 at high effort) each read one part of it, in one
round. Their reports stand in full in [checks-f2479324/](checks-f2479324/), with line numbers of
`paper/report.md` at `f2479324` on `claude/report-paper`.

**Outcome.** No verdict is stated stronger or weaker than registered, and no value of a result table
is wrong. The derivations lead to their last lines, and all 27 DOIs resolve to the work cited. The
checkers list 38 findings, which the parent session accepts in full and the writer repairs. Those
that matter to a reader's understanding:

- **Two further ions cost more than twice one.** One further ion of a salt takes half a Newton step
  and two take 1.24 to 1.33, which Spike 5c's report states. The paper, and the present report's
  front table before it, gave half a step for each. A new salt brings two ions.
- **The cost of a state point is not that of all bulk properties.** The 10 to 72 T4-hours leave out
  the friction share, at 25 to 192, and the viscosity, which has no class.
- **The drift estimate of the force** is too large for big spheres probably because it multiplies
  the mobility in open water by the friction inside the pore. The field squeezed beside the sphere,
  which the text gave as the reason, acts the other way.
- **The reaction length of the buffer.** Eq. (5c.7) gives 9.2 nm with the reservoir's concentrations
  and 7.0 nm with the lumen's, which covers the check's 7 to 9 nm. Without its proton term it gives
  14.5 nm, near the brief's 14 nm. It leaves out the field, and the text now has to say so.
- **A mobility in the wrong unit** in two expressions of Spike 2, where a factor of Faraday's
  constant was missing. The spike's code is right.

**The parent session's look at the figures and the page,** built from the same text at `b310ee042`
on `claude/report-paper-figures`: all 39 figures at the page's width, at 1440 px. None needs a new
drawing. Two captions do not say what is drawn. S5a-2 shows 1 M beside 0.1 M, and in 5a-a the
blended permittivity has a small step at 2 nm, because the membrane's side blends towards water
without ions.

**Not checked:** the simulations and the solves themselves, a browser other than Chromium, and the
points that each report lists.

**The repairs, at `8592a1cb` on `claude/report-paper`.** The writer applied all 38 findings, and the
parent session read the whole change and confirms it. One nuance is the writer's: two further ions
are what a second salt brings where it shares no ion with the first, so that KCl beside NaCl costs
half a step. Text, figures, scripts and page stand together in [paper/](paper/) on this branch,
where the page was rebuilt; its own check finds no fault at 1440 and at 390 px.

**The author's approval.** On 25 December 2026 the author read the page and wrote: "Approve the
report, draft the slides brief". The paper is now the report. The earlier report stays in the folder
while the present deck rests on it.

## The new slides: the one check of the text, at `58793897`, and the look at the built deck

**Status:** record of the parent session, 25 December 2026, under
[brief-slides.md](brief-slides.md). The writer wrote [slides/deck.md](slides/deck.md), 48 slides, on
`claude/report-slides`, and one fresh Opus 5.6 agent at high effort checked it against the report.

**Outcome.** No verdict and no headline number is wrong, and every paragraph *As registered* is word
for word that of the report's Appendix A. The checker listed 17 findings, six points of wording and
seven gaps for the builder. The parent session accepted all of them, the writer repaired them at
`40786f48`, and the parent session read the whole change. The four errors of fact:

- 3-04 said that no size gave a reliable estimate of the current. The estimate works for an uncharged
  sphere, and for charged ones again at 0.7 of the pore's radius, too large to be useful.
- 1-03 drew the nine meshed pores on the gradient's straight line. They lie on a slightly bent curve,
  and the gradient is its tangent at the base pore.
- The notes of 5c-01 said that nobody works in pure NaCl. The report says "seldom".
- C-01 called the simulations affordable without supervision. They need a program that visits them.

**The built deck,** from that text, at `bd0b35d28` on `claude/report-paper-figures`, where the
builder stayed because its session may push there alone. Its own check finds no fault at 1280 by 720
and 1920 by 1080 px in any state of a control. The parent session looked at all 48 slides at 1280 by
720 px, at eight other settings and at one panel of notes, and found nothing to repair. The
builder's departures are accepted: on 2-02 the names *mouth* and *lumen* stand in place of lines to
the equation, the sliders show their value and not their name, and the resistances of 2-05 are typed
into its module, because no table holds them.

**Not checked:** a browser other than Chromium, the deck on a phone, and every frame of the
animations by the parent session.

## The report-out closed, 26 December 2026

**Status:** record of the parent session. The author approved the report on 25 December and the deck
on 26 December: "Slides are a bit text heavy, but fine otherwise. Let's keep them like that."

**Removed,** on the author's word "you may remove the old artifacts when done", and last at
`98ec6da03`: the first report and its illustrated form, the storyboard and page of the deck of 73
slides, their exported figures, `build.md`, and the scripts that built only these. The briefs, the
rulings and the earlier sections of this file name them, so read those names at that commit. The
three links of [brief-paper.md](brief-paper.md) and [brief-stage-2.md](brief-stage-2.md) to the
first report now lead there, and no word of a brief is changed.

**Kept,** because the report and the deck build on them: `sources.md`, `figures.md`, the tables, now
in `data/`, and the scripts that make and check them, described in `scripts/README.md`.

**Checked after the removal.** `scripts/extract.py` writes every table again byte for byte, and all
191 checks of `scripts/check.py` that concern a kept table hold. The deck's check finds no fault. It
did report once that *Reset the view* does nothing. The check looked before the browser had drawn the
box again, and now waits for that.
