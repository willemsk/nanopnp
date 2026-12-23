# The source checker of Spikes 1, 3 and 4: the report in full, storyboard at `9eecf2e`

**Status:** the report of an independent agent of 23 December 2026, as it was handed back, with its
lines rewrapped, its headings set one level lower and nothing else changed. [check.md](../check.md) records what the parent session
took from it, and [ruling-12.md](../ruling-12.md) what follows. Where this report and the ruling
differ, the ruling governs. Planning only, not normative requirements.

## Check of `deck.md` at `9eecf2e`: Spikes 1, 3 and 4 (18 slides), with their rows of
`deck-sources.md`

**Outcome: the part is not yet checked.** K2 and K4 hold. K7 holds for what I tested. K1, K3 and K6
fail on a short list, and most repairs are one phrase. No slide states a result of Spike 4, and I
did not fetch or read its branch. `9eecf2e` and `48886e6` differ only in one measures log.

I opened the cited source of all 187 rows of the three parts (61, 81 and 45), 44 of them number
rows. Paths below are relative to `docs/plans/sessions/future-directions/`.

| Mark | Result | Why |
|---|---|---|
| K1 | **Fail** | 1-04's count of pores is not the spike's (B1), and 4-03's notes misstate a mark (B2). Every other numeral I compared matches its source within rounding. Some row and label faults are minor (m12) |
| K2 | **Pass with findings** | Registered words, rulings and dates are exact. 3-07 tells the verdict in two sentences (m1), and 3-08 tells what the plan "may" do as what it does (B7) |
| K3 | **Fail** | B1 to B7 |
| K4 | **Pass** | 70 slides, and order, kinds and fields are right. All limits hold by my own script |
| K6 | **Fail** | Two diagrams carry wrong or unfixed physics (B4, B5), and several entries leave something to guess |
| K7 | **Pass, land not run** | No prose line over 100 characters, no bare pipe in a cell, British spelling |

**Slide count.** Opening 3, Spike 1 6, Spike 2 9, 2b 11, 3 8, 4 4, 5a 6, 5b 8, 5c 11, closing 4: 70
in all.

**How I counted words.** As `deck.md` says: any run with a letter or digit, plus "%". A lone "×" is
then not a word. Counting it, 1-03 would have 42 words, not 40. Their counter misses a "%" that is
followed by punctuation:

| Slide | Deck says | I count |
|---|---|---|
| 1-04, words | 39 | 40 |
| 1-04, notes | 55 | 57 |
| 1-06, notes | 77 | 78 |
| 3-07, notes | 76 | 77 |

All stay under the limits. Every label count is right.

### Blocking findings

**B1. 1-04, Words 1 (K1, K3).**
- Deck: "Nine pores were meshed anew, each with a slightly different radius or thickness."
- The spike meshed 17 pores: nine for the radius and nine for the thickness, sharing the base.
  `spike-1-adjoint/brief.md` l. 263: "nine runs, each meshed afresh … the base and the base ± 0.02,
  0.05, 0.1 and 0.2 nm", for `s1` and for `s5`. `check.md` l. 26: "M1's seventeen fresh meshes".
  There are 17 `marks-m1-*` files at `3dbeea8`.
- One of each nine is the unchanged base, so "each … slightly different" is wrong too.
- The slide's own figure shows nine points in each of two panels. `report.md` ll. 1096–1097 is
  ambiguous and probably the origin.

**B2. 4-03, Notes (K1, K3).**
- Deck: "Two more marks cover the set-up of each force field on pure water and on the salt".
- `report.md` ll. 1168–1169: "of each model on pure water and of **one model** on the salt". Spike
  4's `brief.md` l. 215: "G2, the set-up, on the salt, model M at 1 mol/kg".
- The deck claims a set-up test that the second force field does not get.

**B3. 1-05, Title and grasp (K3).**
- Deck: "The current is most sensitive near the pore's two rims"; "The current responds most to
  changes of the wall near the pore's rims".
- This holds for the wall's position. It fails for the wall's charge, which is the second curve on
  the same slide.
- Spike 1's `results/reported-wall-0.1M+100mV.json` at `3dbeea8` gives the charge's sensitivity as
  −5.1 × 10⁻¹⁰ at one rim, −2.0 × 10⁻¹⁰ at z = −1.5 nm and only −0.93 × 10⁻¹⁰ at the other rim.
- By my integration, the 0.5 nm at that second rim (8 % of the wall) holds about 5 % of the charge's
  slope, which is below average. At −100 mV the sides swap (6 % and 24 %).
- At 0 mV both curves are zero to about 10⁻⁴ of the others along the wall, with only numerical
  residue at the rims, because the current is zero for any wall. That frame shows no sensitivity at
  all.
- The cited sentence is itself wrong against its data: `figures.md` ll. 689–690, "Both are largest
  near the two rims at every bias". That is the A1-1 text alternative the deck keeps. Report it as a
  fault of the source.
- Repair: limit the title and grasp to the wall's shape, and say what the 0 mV frame shows.

**B4. D1-02 (K3, K6): the chain is wrong for six of its eleven parameters, and one adjoint is shown
giving everything.**
- The row runs "parameters: 5 of shape, 6 of charge" → "mesh" → "distance to the wall" → "the
  model's equations", and the entry says the order carries meaning. Charge parameters pass through
  neither the mesh nor the distance. `brief.md` ll. 41–62 gives the fixed charge its own route into
  the residual. The grasp repeats the fault: "every parameter, if it also runs back through the mesh
  and the wall distance".
- The backward arrow starts at "current and flow" and reads "one adjoint solve: every slope".
  `brief.md` ll. 78–80: "one transposed solve of the state and one transposed pass through the
  distance chain **for each quantity**"; l. 180: "Each takes one adjoint solve". Fact F1 cites those
  lines and drops "for each quantity".
- Words 1 ("the slope of a result") is right; the diagram contradicts it.

**B5. D3-02 (K6, physics of the arrows).**
- Deck: "The arrows' lengths and directions are only drawn", for two force arrows on a picture that
  also shows the flow and the field.
- Their directions follow from what is drawn. With the negative wall and positive bias the flow runs
  with the field. The flow's part points with the hollow arrows, and the charge's part on a negative
  analyte points against them.
- Data at the pore's centre, ratio 0.2, +50 mV, −4 e: +0.35 pN and −0.91 pN (`pages/data/I3-1.json`
  at `ee4b99b`). `report.md` l. 602: the two parts "nearly cancel".
- As written, a builder may draw both arrows the same way, or the drag against the flow.
- The entry must fix the sign of the analyte and of the wall, and the four directions.

**B6. 3-06, Words 3 and grasp (K3).**
- "Outside the mouths both give nothing" follows a sentence on the uncharged sphere and one on the
  charged sphere, so "both" reads as the two spheres. That is false: the full solves still show 2.7
  % at 10 nm for a ratio of 0.7. `report.md` l. 626 says "both **routes** give nothing".
- Grasp: "The blocked volume explains the current for an uncharged analyte". The blocked volume
  alone gives 0.60 to 0.68 of the reference (`report.md` ll. 616–617) and fails from a ratio of 0.3
  (spike `report.md` ll. 192–194). Only the version times 3/2 holds, inside the pore. The figure
  draws the two as separate curves, so the grasp names the wrong one.

**B7. Scope and hedge lost (K3).**
- **3-04.** Title: "The force route holds up to a ratio of 0.2". The cited sentence, `report.md` ll.
  689–690, starts "On this pore". Rule 5 names exactly that scope, and neither the words nor the
  grasp give it back.
- **3-08.** Title: "The plan uses the empty pore within limits"; Words 1: "the force comes from the
  empty pore". The source column is headed "What the replan **may now plan**". No ruling was given,
  and the open route's range in charge, bias and pore is open decision 5 (`report.md` ll. 85–87).
  The slide's own grasp has it right: "The plan may take".

### Minor findings

- **m1. 3-07, two sentences for one verdict.** Ruling 7 keeps one plain sentence for every spike but
  2b. The content is exact, and joining the two would do. It is not listed among the departures.
- **m2. The current's test is never introduced.** 3-03 explains the landscape's limit only. 3-06
  then speaks of "a position that the test does not judge", and 3-07 says the current fails. Ruling
  7 orders every test introduced before its number. The limit is a fifth of the drop above 2 %, else
  0.4 % of the open current.
- **m3. D3-02, fact F3.** The current's routes are listed as depicted, and nothing of the current is
  drawn. This is the fault of ruling 7's item 23.
- **m4. 3-02, "Solve the empty pore once."** Beside 3-01's one solve per position, the slide hides
  that each position still needs a small linear flow solve. Only the notes say it.
- **m5. 3-06, voltage missing.** Neither the slide nor the built figure says that all four panels
  are at +50 mV.
- **m6. 3-05, "in its step across the pore".** "Step" is the registered term for the landscape's
  change across the pore, and it is not explained.
- **m7. 1-03, "wrong by 2.1 × 10⁻²".** It drops "at 0.1 M", which its own number row carries.
- **m8. 1-06.** "It costs about 0.67 of a solve" drops what it is set against: an undamped solve,
  for an optimiser. The grasp's "about the cost of one solve" is looser still; `check.md` l. 68 says
  "less than one solve".
- **m9. 1-05, grasp.** "Where the computed slope is least trustworthy" is a superlative no source
  gives. The source says "the mesh's as much as the pore's".
- **m10. 4-03 labels.** "conductivity 10 to 15 %" reads as a range. It is 10 % at 1 mol/kg and 15 %
  at 0.1. "By more than 0.15" does not say 0.15 of what; it is a relative change.
- **m11. Notes with unexplained terms:** "without stabilisation" (1-06, a term rule 2 names),
  "smoothing metric" (1-05), "the reference" (3-03, 3-04, 3-06, 3-07; the slides say "full solves"),
  and "Phase 11's sweep supplies the tables" (3-08; no table was mentioned).
- **m12. Rows.** 3-03 Number 2 places −0.02 C/m² and 0.3 M in the "diagram, notes", and they stand
  in neither. Number 3 does the same for 0.45 to 3.15 nm. No row covers the ratio 0.3 in 3-06's
  setting or the 13 directions in 1-03's. D4-02's "whole-charge ions" has no fact; Spike 4's
  `brief.md` l. 109 supports it.
- **m13. S1-1 on 1-03** keeps the row "a bump at the upper mouth", while the deck's pore lies on its
  side.
- **m14. S3-2's text alternative** still says "the slice formula", a name the slide replaces.
- **m15. 3-05 opens on the whole force.** The title is about the two parts, so the first view does
  not show it.
- **m16. 1-01, Words 2.** "It needs the **current's** slope": the brief says "a quantity" (ll.
  20–21).

### K6: what a builder would have to guess

- **1-01:** how the wall's own minus signs and the "change its charge?" signs share one line.
- **1-02:** whether D1-01's band, meter and arrows come along; the ring's look in a cut, its sign
  and place (−4 e, r 3.0 nm, z +1.5 nm in the brief); plus B4.
- **1-03, 1-04:** nothing beyond m13. Every quoted built label matches its module.
- **1-05:** the vertical axes' titles and units (two curves with different units); whether they
  share an axis; the clip at the rims; whether the 1 M frame keeps the scale. "Each frame keeps the
  status that the entry orders": A1-1's entry orders none by name. No module is built yet.
- **3-01:** whether to draw wall signs and ions.
- **3-02:** B5.
- **3-03:** the fifteen positions are uneven (0, ±2, ±4, ±5.5, ±6.5, ±7.5, ±10, ±14 nm) and the
  entry does not list them; where "kT: the thermal energy" stands; how the circles say that 0.1 to
  0.7 is a ratio.
- **3-04, 3-06:** nothing. The quoted labels match the modules.
- **3-05:** with 0 e there is no charge's part in the data, and the entry does not say that this
  option is disabled. "The status word stays" would print "mark L1", which other entries remove.
- **4-01:** which arrow kind joins the box to the pore.
- **4-02:** the sign of the slab's charge (negative in the brief).
- **4-03, and the text slides 1-06, 3-07, 3-08 and 4-04:** nothing.

No diagram breaks ruling 5's rule for moving schematics; none here moves.

### The writer's departures and omissions

- **Departure 3** (rulings that set up a spike stand on conclusion slides) is sound for Spikes 1 and
  4.
- **I0-1, I1-1 and I5c-1 left out:** the brief allows it, since they are "candidates" and each needs
  only a reason.
- **One reason is inaccurate:** "The shares that I1-1 prints are in the notes of 1-05". Only the
  shape's shares are there. The charge's shares are missing, and those bear on B3.
- **Derived numbers:** none of the four is in my part.

### Observations outside the marks

- 4-04 gives one budget as "110 T4-hours" and the other as "240 units" with no conversion, so a
  viewer cannot see how large the raise is. The report has 132 units.
- Conclusion items such as "Main limit: one pore; no curved or real wall, free rim, or re-meshing in
  a loop" are not sentences. A short list is allowed, but this one is hard to follow.
- Hardest for a master's student: 1-06's third item, 3-07's notes, and 3-06's third sentence.

### Not checked

K5; `just land`; the built figures in a browser (I read their modules and data); the opening, Spikes
2, 2b, 5a, 5b and 5c, and the closing beyond the slide count and a reading of C-01 and C-02. Nothing
I needed failed to open. I edited and committed nothing.
