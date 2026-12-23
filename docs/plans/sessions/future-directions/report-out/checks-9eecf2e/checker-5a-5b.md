# The source checker of Spikes 5a and 5b: the report in full, storyboard at `9eecf2e`

**Status:** the report of an independent agent of 23 December 2026, as it was handed back, with its
lines rewrapped, its headings set one level lower and nothing else changed. [check.md](../check.md) records what the parent session
took from it, and [ruling-12.md](../ruling-12.md) what follows. Where this report and the ruling
differ, the ruling governs. Planning only, not normative requirements.

## Check of Spike 5a (6 slides) and Spike 5b (8 slides), `deck.md` and `deck-sources.md` at
`9eecf2e`

Nothing was edited, solved or committed. I opened the source of all 145 rows of `deck-sources.md` in
this part (64 for 5a, 81 for 5b).

Shorthand:
- "R" is the approved `report.md`.
- "5a-R" is Spike 5a's report at `b7869d9`. "5b-R" is Spike 5b's report at `08427d0`.
- "5a-B", "5a-C", "5b-B" and "5b-C" are the spikes' briefs and checks at `7c190b1`.

### Marks

| Mark | Result | Why |
|---|---|---|
| K1 | Fail, on rows and not on values | Every measured number agrees with its source, and both derived numbers hold. Several rows cite a sentence that does not carry the item (findings 1, 2, 3, 9), and a few numerals have no row (18) |
| K2 | Fail | The registered words, dates and quoted rulings are exact. 5a-06's plain sentences misstate the verdict and its caveat (4, 5). 5b-08's first ruling has no object (14) |
| K3 | Fail | Findings 1 to 11 |
| K4 | Fail by one word | 5a-05's notes are 81 words by the deck's own counting rule. Everything else holds |
| K6 | Fail | All "in place of" labels for S5a-2 and S5b-2 match the built modules at `ee4b99b`. Six entries still need guesses, listed below, and one Setting is factually wrong (12) |
| K7 | Pass | No prose line is over 100 characters, and spelling is British. I did not run the land |

**Derived numbers**
- 0.32 / 0.007 = 45.7. The row's "46" and "more than forty times" hold on the meshes the test reads.
  On S5a-2's coarsest level the ratio is 0.3199 / 0.00972 = 32.9, so the grasp of 5a-03 is true only
  on the test's meshes.
- 100 − 21.9 = 78.1 holds. The unrounded value is 78.08.

**Shape**
- The deck has 70 slides.
- 5a has 1 problem, 1 solution, 3 results and 1 conclusion. 5b has 1, 2, 4 and 1. All are within the
  brief, and the order is right.
- I counted runs holding a letter or digit, plus percent signs.
- Titles are 5 to 10 words, words 30 to 40, and labels at most 38. Seven of the 14 slides stand at
  exactly 40 words (ruling 7, decision 3, asked for fewer).

### Blocking findings

**1. 5b-04, title: "The coupled law rests and conducts as v1 does".** The first half is false.
- R l. 235: "S rests as C⁺ does", which is the diagonal law and not v1.
- 5b-R ll. 70–71: v1's spread for Na⁺ is "38 to 64 times larger".
- 5a-01's own title says v1's ions are not in balance at rest. The slide's words 1 say "as the
  diagonal law does", so the title contradicts them.
- "Conducts as v1 does" holds only in a neutral bulk. The notes give 6.4 % more current on the
  charged cylinder.
- K3, and K1 for the title's row.

**2. 5a-06, grasp: "v1's laws can be made consistent at v1's cost".** False.
- The row cites R l. 148, which is about the count of iterations: "C takes v1's Newton iterations".
- 5a-R ll. 164–165: "One Newton step costs C 3.2 to 6.3 times A's wall time".
- R's front table, Rung 5: "counted at about three times v1's".
- The deck contradicts it on 5b-07 ("most of that comes with the consistent model") and on 5c-10
  (2.70 times v1's).
- 5a-05's words 3, "It needs as many solver steps", should not be left to suggest the same.

**3. 5b-01, title and words 1: v1's law is called "the diagonal law".** The words read "In v1 … each
ion is driven by its own potential alone: the diagonal law."
- R ll. 11–12 gives the diagonal law to the consistent model: "*Its* diagonal law drives each ion by
  its own potential".
- 5b-C ll. 22–24 tests "the diagonal law" and "v1's law" as two different laws.
- 5b-04 then draws "v1" at 100 and "diagonal law" at 78.1 as separate bars. A student told that v1
  is the diagonal law cannot read that chart.
- v1's flux has separate fitted D and μ and is not proportional to the gradient of the ion's own
  electrochemical potential. That is exactly why 5a-01 finds the potential not flat.
- The title "as if the other were absent" also says more than its source. In v1 the ions share the
  electric field and the steric term, and the fits depend on the salt concentration.
- The same wording is in the grasp, in label (b) of D5b-01 and in fact F1.

**4. 5a-06, words 3: "at sharp rims its rest would probably fail one or two levels finer".** The
wrong quantity is named.
- R l. 31: "Its *bound on the flow at rest, 3 times v1's*, holds on the brief's meshes and would
  probably fail one or two levels finer, because of the permittivity's decrement".
- What would fail is a ratio to v1's. The rest itself improves: "C's rest norm itself falls at every
  refinement" (R l. 165).
- "Levels" is not explained on this slide.
- The row "The limit of 3 … 5a-06, words" lists a number that is not on the slide.
- K2, K3.

**5. 5a-06, words 1: "v1's laws fit one free energy and rest at zero voltage".** C-02 repeats it.
- It is the prototype, "v1 with three changes" (R l. 130), that does so. One change replaces v1's
  fitted diffusivities, and it "carries nearly all of the shift" (5a-R l. 116).
- 5a-01's words 2 say v1's laws "do not come from one free energy", so the two slides contradict
  each other.
- "With three changes" has to come back into the sentence.
- K2, K3.

**6. 5a-04, grasp: "as the mesh is refined at a sharp rim".** This describes a test that was not
run.
- The levels "refine the wall alone" (R l. 188).
- "A mesh refined at the rims is untested" (5a-C l. 85). C-03 lists it as untested and as one of the
  open remedies.
- The slide tells the viewer that this remedy makes things worse.

**7. 5a-04, words 2: "On a fifth, finer mesh (exploratory) it is 2.63".** The scope "at 0.1 M" is
dropped. It is also missing from the notes' "what rises is its ratio to v1's".
- R ll. 165–167: "at 0.1 M it is 1.79 … and 2.63".
- At 1 M the fifth level gives 1.34, below the fourth level's 1.55 (5a-C ll. 43–44; `I5a-1.json`).

**8. 5a-02, words 2: "Tests at rest: potentials …, flow …, solver steps at most 1.5 times v1's".**
The third test is not at rest.
- N1 runs the path 0, ±50, ±100, ±150 mV (5a-B l. 112).
- 5b-04's words 1, "At rest the coupled law behaves as the diagonal law does, in as many solver
  steps", makes the same slip.

**9. 5a-02, title "derive *all* of v1's laws from one energy", and grasp "so that all come from one
free energy".**
- The spike's question covers "v1's fitted laws, its sterics and its permittivity fit" (R l. 125),
  and no source says "all".
- The mobility and viscosity fits are dissipative coefficients. They are kept as v1 gives them (5a-B
  l. 36) and are not derived from an energy.
- Words 1, "all its laws share one free energy", has the same fault.

**10. 5a-05, words 1, label (b) and title: "keeps v1's current within 0.8 %", with no scope.**
- The same chart shows the salt flux of the uncharged pore, where the current falls by 4.4 %.
- R ll. 173–175 is the check's caveat on exactly this: it "holds for K1 and not for K3".
- No slide of Spike 5a says that the shift was measured on one test cylinder and is unmeasured on
  charged ClyA (R ll. 90 and 189–190). The notes name ClyA-AS as if the smallness were known there.
- The words must carry "on the charged cylinder".

**11. 5b-03, words 1: "Too coarse a mesh for the double layer makes the solve abort."** Stated as a
rule, this is false.
- T1's cases at a wall size of 0.8 nm, −0.05 C/m² and 0.5 M (a Debye length of about 0.4 nm) all
  converged without stabilisation (5b-R ll. 129–135).
- The aborts come at strong wall charge. "Can make" would be true.

**12. 5a-04, Setting: "On the blended case the *two* levels that were not run read *not run*".** The
count is wrong.
- The axis has five levels, and the blended case ran on 0.05 and 0.025 nm alone. Three were not run:
  0.2, 0.1 and 0.0125 nm.
- The Setting is also silent on two gaps of the sharp case in `I5a-1.json`. "v1 with its own
  dielectric forces" has no fifth level, and "prototype without the cancelling force" has one point.
- K6.

### Minor findings

**13. 5a-01, title and words 1: "With no voltage nothing should move".** This suggests that v1's
ions move at rest.
- 5a-R ll. 81–83: "v1 too is therefore nearly without flux and without flow at zero bias. What it
  lacks is the Boltzmann distribution".
- 5a-04 then shows the prototype flowing more than v1 at rest, which a student will find
  contradictory.
- The approved report does not say this either. One sentence in the notes would settle it.

**14. 5b-08, first ruling: 'nanopnp's author: "Exact wall distance (Recommended)"'.** It stands with
no statement of what it decided.
- Ruling 11 ordered such a phrase for the ruling on 2b-07.
- Departure 3 says that these set-up rulings "are given as such". On this slide it is not; only the
  notes explain it. C-02 has the same.

**15. 5b-02, words 1: the coupled law "adds one term".**
- Its ion–water coefficients are reset too. The brief's 𝒟_i exceed the diagonal law's by 14 % at 0.1
  M and 34 % at 1 M (5b-B ll. 34–41, 64–69).
- A physicist will ask how added friction can *raise* the current by 6.4 % and the salt flux by a
  quarter. The deck gives no answer.

**16. 5b-04, grasp: "Adding the friction restores the salt transport".**
- 5b-R ll. 123–125 calls this "an identity of the law in a neutral bulk", which shows the assembly
  is right, and the friction was taken from v1's fits.
- The slide reads as a physical finding. The nearest limit (R l. 283, "never with a measurement")
  stands only under *What would mislead*, which no viewer sees.

**17. 5b-07, title and grasp: "two to four times", without "without stabilisation".**
- Words 1 restore it for the title. The grasp does not.
- No slide of 5b says that the streamline term alone, the mode 5b-08 relies on, was left out of the
  cost test (R ll. 103–104). C-04 does.

**18. Numerals with no row:** "0 V" on 5a-01, the axis "0 to 100 %" and the bars at 100 on 5b-04,
and "+50 mV" in the note that 5b-06 keeps.

**19. 5b-06, notes: "… and 92 with the streamline term alone. … on the last three solves it takes 67
against v1's 41".**
- The antecedent is now the streamline term. The 67 and 41 belong to both terms (5b-R ll. 527–529;
  with the streamline term it is 41 and 35).
- R ll. 265–266 adds that the diagonal law takes 67 too. The notes drop this.

**20. 5a-03, words 1: "between 0.005 and 0.007".** This is said without "on the meshes the test
reads". The figure prints 0.0097 and 0.0079 at the first two levels.

**21. 5a-04, words 3: "The cause: the mouths' sharp rims".** The source's cause is "the *decrement*
at the mouths' sharp rims" (R l. 169). v1 has the same rims without the effect. Only the notes
restore it.

**22. 5b-08, words 1:** it drops the condition "when they are fed its own diffusivity and wind" (R
ll. 232–233).

**23. Facts listed as depicted but not drawn** (ruling 7, item 23):
- D5b-04's F2 (the current within 7 × 10⁻⁵).
- D5b-03's F3, and the "streamline term alone" mode of its F2.
- The second half of D5b-01's F2.

**24. 5a-05, notes:** stated as 80 words, and 81 when the "%." of "4.4 %." is counted.

### K6: what a builder would have to guess

- **D5a-01.** Whether v1's line lies above or below the flat one. The electrolyte note's zero-flux
  relation and the wall concentrations of 5a-R put it *below* for Na⁺ at a negative wall. The
  bracket also marks a root mean square over the core as if it were the line's height.
- **D5a-02.** The kind of the arrow from base to pore, the arrows of the three pictograms (hollow is
  flow, but the label says force), and the permittivity symbol.
- **D5a-05.** The bar "from −4 to −6" floats while the others start at zero, although "the bars'
  lengths carry meaning". The extent of the bar "about zero" is not given.
- **D5a-05 and D5b-04.** Both draw to scale "from the report's numbers" and name no table, which the
  brief requires.
- **D5b-01 and D5b-02.** Which ion goes right. How a motion arrow and a force arrow that start on
  the same ion and point the same way are told apart.
- **D5b-03.** Which way "the ions' path" runs. The abort comes while the charge is raised at zero
  voltage, when the drift is *normal to the wall*. A builder would naturally draw it along the pore,
  which is wrong. The form of the warning mark is also open.
- **I5a-1 (5a-04).** The label of the spread's limit, and how the working mesh is marked beside the
  level of the same wall size.
- **A5b-1 (5b-05).** The orientation, the axis or colour scale, its units, linear or logarithmic,
  and how a negative concentration is shown. What becomes of the entry's "two runs' progress".
- **I5b-1 (5b-07).** Whether 3.7 and 6.4 appear only in their own mode, and only with v1 as
  reference.

No guess needed: S5a-2 (5a-03), S5b-2 (5b-06), 5a-06 and 5b-08.

### The writer's departures

- **I0-1, I1-1 and I5c-1 left out:** the brief allows it. They are "first candidates", and it asks
  only for the reason, which is given.
- **S5b-1 left out for room:** acceptable. 5b already has its four result slides.
- **I5b-1 opening on both runs:** `brief-stage-2.md` allows it by name.
- **Departure 3 (set-up rulings on conclusion slides):** right in principle, not carried out on
  5b-08 (finding 14).

### Observations outside the marks

- 5a-06's notes say "two salts", as R does. It is one salt, NaCl, at two concentrations.
- "Registered" is used on 5a-04 and in 5b-06's title without explanation in either part. "Long pore"
  on 5b-07 is unexplained on the slide. "Wall 1.0 nm" on 5b-06 reads as a wall's thickness. The
  title of 5b-03 ends on an "it" with no antecedent.
- The direction of the drag arrows on D5b-02 is right for ions that a field drives apart.

### Not checked

- K5, the land, and any slide or module in a browser.
- I5a-1, I5b-1 and A5b-1 have no module at `ee4b99b`, so I checked them against their entries and
  data tables only.
- The other parts of the deck, except where they repeat or contradict this one.
- There was nothing I needed that I could not open. I did not open Spike 4's branch, and no slide of
  this part states a Spike 4 result.
