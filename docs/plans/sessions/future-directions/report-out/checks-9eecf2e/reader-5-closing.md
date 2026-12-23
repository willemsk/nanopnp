# The test reader of Spikes 5a to 5c and the closing: the report in full, storyboard at `9eecf2e`

**Status:** the report of an independent agent of 23 December 2026, as it was handed back, with its
lines rewrapped, its headings set one level lower and nothing else changed. [check.md](../check.md)
records what the parent session took from it, and [ruling-12.md](../ruling-12.md) what follows.
Where this report and the ruling differ, the ruling governs. Planning only, not normative
requirements.

The reader's first report read an extract from which the parent session's script had dropped the
closing's lists. Its second report, after the rule, replaces what the first says on the closing.

I read only the brief and the extract. All 1,574 lines were read once, in order. My parts are 5a,
5b, 5c and the closing.

## A. The spikes in my own words

### Spike 5a: one consistent energy model
1. **Problem.** With no voltage and equal reservoirs, nothing should be driven and each ion's
   electrochemical potential should be constant. In v1 it is not: Na⁺ varies by 0.32 RT along the
   pore. The cause given is that v1's laws were fitted separately and do not share one free energy.
2. **Proposal and test.**
   - A prototype is made from v1 with three changes: diffusion tied to mobility, the salt-dependent
     permittivity counted in each ion's energy, and a force on the water derived from the
     composition.
   - It is tested at zero voltage on several meshes. The limits are a spread of 0.01 RT, a spurious
     flow at most 3 times v1's, and at most 1.5 times v1's solver steps.
   - Its results under voltage are then compared with v1's.
3. **Main result.**
   - The spread drops to 0.005–0.007 RT at 0.1 M. Tying diffusion to mobility alone gives 0.022,
     which is not enough.
   - The current stays within 0.8 %. The water flow falls by 4–6 % at 0.1 M and 12 % at 1 M. The
     salt flux between unequal reservoirs falls by 24 %.
   - The leftover flow at rest is larger than v1's: up to 1.79 times, and 2.63 on an extra finer
     mesh.
4. **Verdict.** Sound; the plan may build on it. No author's ruling is shown.
5. **Main limit.** At the sharp rims the leftover flow grows as the mesh is refined, and would
   probably break the limit one or two levels finer. Blending the permittivity across the wall is
   said to cure it.

### Spike 5b: friction between the ions
1. **Problem.** v1 drives each ion by its own potential only, although ions moving in opposite
   directions also drag on each other. The plan wants that friction, but it is unclear whether the
   solver can handle it, especially on coarse meshes, where solves abort.
2. **Proposal and test.**
   - One drag term is added to Spike 5a's model. Its size is a placeholder taken from v1's fits, so
     only the form of the law is tested.
   - The tests cover behaviour at rest, salt flux against v1, and whether v1's two
     artificial-diffusion terms (along and across the path) rescue a solve on a mesh too coarse for
     the double layer.
3. **Main result.**
   - The coupled law behaves at rest as the law without friction does. It recovers v1's salt flux to
     1 × 10⁻⁴, where the law without friction loses 21.9 %.
   - In the one registered case the plain solve aborts and the stabilised one converges. In two
     later exploratory cases the along-the-path term alone always converged, while both terms
     together stalled for two models.
   - A step costs 2.1–3.7 times v1's without stabilisation, and 5.6–6.4 times with both terms.
4. **Verdict.** The coupled law can be stabilised with v1's own terms, so the plan may add friction
   using the streamline term. The author accepted the cost ("Acceptable, plan a cost item") and
   chose "Exact wall distance".
5. **Main limit.** There is only one registered rescue. It used an exact wall distance that the
   program does not have, and the friction value is a stand-in. The rescued currents are also said
   to be inaccurate.

### Spike 5c: more species, a buffer, and the cost of the model
1. **Problem.** The plan wants more salts and a pH buffer, and each species is another field to
   solve. Three questions follow: the cost of a species, whether a buffer shortcut is valid, and the
   cost of 5a's model.
2. **Proposal and test.**
   - Part I times one solver step with one or two tracers, or one or two further ions, against
     limits of 1.4/1.8 and 1.8/2.6.
   - Part II replaces four reacting species by two equations (total buffer and pH), assuming a fast
     reaction, and runs six tests.
   - Part III times the consistent model's step against 3 times v1's and 1.25 times that of v1 with
     dielectric forces.
3. **Main result.**
   - Part I: about a quarter of a step per tracer and half per ion. The tightest case is 2.33
     against 2.6.
   - Part II: five of six tests pass. The step from 0.1 mM to zero buffer is stopped because a trial
     value goes slightly negative. In a more realistic case the reaction is too slow for
     equilibrium, and the pH is off by up to 0.152.
   - Part III: 2.70 times v1's on the cylinder (the check got 2.83, or 3.04 by fastest times) and
     2.24 on the protein pore ClyA.
4. **Verdict.** Part I scales. Part II is not sound as registered, on one test, but the author ruled
   it "Sound for planning". In Part III the cost is bounded.
5. **Main limit.**
   - Part I: the input files cannot yet describe such species.
   - Part II: the shortcut assumes an equilibrium that the case run does not reach. To me this is
     more serious than the test it failed.
   - Part III: the margin is very thin.

## B. The closing
- **What the plan may now do.** I had to assemble this from the conclusion slides.
  - Plan the gradient-based design tool.
  - Filter candidates with W2 and a tolerant threshold.
  - Take the analyte's force from the empty pore up to a radius ratio of 0.2.
  - Build on the consistent model and add ion friction with the streamline term.
  - Add species, and use the buffer shortcut with a rule near zero.
  - It can take nothing from Spike 4 yet.
- **What is still open.** I cannot say. C-03 says there are nine open decisions and who decides six
  of them, but names none.
- **What no spike tested.** I cannot say either. C-04 says "three kinds of thing" were not tested
  and names none. My guess from the individual limits is real or curved pore shapes, measured
  friction values, and validation against experiment.

If the lists for C-03 and C-04 exist, they are missing from this extract. If they do not, the deck
fails to answer two of its three closing questions.

## C. Terms not explained on their slide or earlier

### Must look up
| Slide | Term | Where |
|---|---|---|
| 5a-02 | "force on the water, from the composition" | label |
| 5a-04 | "v1 with its own dielectric forces" (again on 5c-09 and 5c-10) | figure's model names, label, words |
| 5a-04 | "prototype without the cancelling force" (which force, cancelling what?) | figure's model names |
| 5b-04 | "diagonal law" as something different from v1; 5b-01 defines it as v1's law | words, bar label |
| 5b-08 | "Exact wall distance (Recommended)": what the alternatives were | ruling |
| 5c-02 | "v1's fitted corrections": what they correct is never said | words, labels |
| 5c-06 | "the gate replaced by a record" | words |
| C-03 | "Wave 1", "Wave 2b" | words |
| C-03 | "the sources" | words |

### Could work out
| Slide | Term | Where |
|---|---|---|
| 5a-01, 5a-02 | "the laws" (which ones is never listed) | words |
| 5a-01 | "spread" (largest minus smallest?) | label |
| 5a-02 | "at rest"; "flow at rest" (a spurious numerical flow) | words |
| 5a-02 | "solver steps" (first explained on 5c-02) | words |
| 5a-02 | "permittivity's drop with salt" | label |
| 5a-03 | "working mesh", "finest levels" | figure's note |
| 5a-04 | "registered meshes", "fifth level" | words, figure |
| 5a-04 | "blending the permittivity across the wall" | words |
| 5a-05, 5b-04 | "salt flux between unequal reservoirs" | label, words |
| 5b-03 | "stabilisers", "stabilised mode", "artificial diffusion" (partly explained) | title, words |
| 5b-03 | "streamline term", "crosswind term" (explained by labels only) | labels |
| 5b-04 | "neutral salt" | words |
| 5b-05 | "iterate", "positivity gate" | frame label |
| 5b-05, 5b-08 | "exact distance to the wall"; 1-01 says the model uses it, never what for | words |
| 5b-06 | "either mode", "stall", "the framed case", "charge path" | words, figure |
| 5b-07 | "long pore", "charged cylinder" | figure controls |
| 5b-08 | "cost item"; "ion by ion" | ruling, words |
| 5c-02, 5c-03 | "direct solver", "iterative solver" | caption, words |
| 5c-06 | "gate" (roughly explained); "one guess of the solver" | words, label |
| 5c-07 | "case run", "acetate-like", "published rate", "the spike's point" | title, words, figure |
| 5c-09 | "each term built once" | words, label |
| 5c-10 | "by median times", "by fastest times" | words |
| 5c-11 | "assembly" (explained); "bounded" (just means under a limit) | title, words |

### Standard
Electrochemical potential, free energy, RT (also explained), mobility, diffusivity, drift,
permittivity, double layer, counter-ion and co-ion, surface charge in C/m², pH, buffer, weak acid,
tracer, reaction rate, equilibrium, median, quartiles, logarithmic axis.

## D. Slide by slide

### Spike 5a
- **5a-01.** Clear. It does not say at which salt concentration 0.32 RT holds, or whether 0.32 RT
  matters in practice. "The laws" are not named.
- **5a-02.**
  - The three blocks are names, not explanations; I could not say why these three changes give one
    energy.
  - "Flow at most 3 times v1's" puzzled me. Why may a model built to be in balance flow three times
    more at rest than the faulty one?
- **5a-03.** Good: a number, a limit and a comparison. The 1 M panel is shown but the words never
  mention it.
- **5a-04.**
  - Hard. The previous title says the ions are in balance; this one says the rest flow is larger
    than v1's.
  - No absolute size of this flow is given, so a ratio of 1.79 or 2.63 could be trivial or serious.
  - The figure opens on the sharp wall, so the claimed cure is invisible unless someone switches the
    case. Two blended levels were not run.
  - Five model names appear in the control, two of them unexplained.
- **5a-05.** Title and picture pull apart. "Barely move", yet the longest bar is −24 % for the salt
  flux, which the words never mention. It is also unclear which quantities are the "validated" ones
  and whether the flow is one of them.
- **5a-06.** "v1's laws fit one free energy" can be read as v1 already being consistent, the
  opposite of 5a-01. "Sound" sits beside "would probably fail" with no reconciliation.

### Spike 5b
- **5b-01.** Clear alone, but it defines the diagonal law as v1's law.
- **5b-02.** Clear. "Stand-in" is honest.
- **5b-03.** Clear, with a good picture. "For it" in the title has no referent unless you remember
  the last slide.
- **5b-04.**
  - Here I was lost. v1 and the diagonal law are now two bars, 21.9 % apart. I guess "diagonal law"
    now means 5a's model without friction.
  - I also could not see why adding friction to a model brings it back to v1, which has no friction.
  - Claim 1 has no picture. The words say "neutral salt", the picture's text says "uncharged pore".
- **5b-05.** Vivid. "Not accurate" comes with no number.
- **5b-06.**
  - Hard. The title makes two claims, and "sturdier" rests on exploratory runs only.
  - "Either mode" is not defined on the slide. "At the coarser" needs the figure. The two models
    that stall are not named in the words.
- **5b-07.**
  - The title says 2 to 4 times, but the plan needs stabilisation, and that costs about 6 times with
    both terms.
  - The cost with the streamline term alone, the option chosen, is never given.
  - "The excess" (over v1's step?) must be guessed.
- **5b-08.** The first ruling answers a question the viewer never sees. "A wall distance the program
  lacks" is compressed to the point of being cryptic.

### Spike 5c
- **5c-01.** Clear map of three parts. Part III has nothing to do with the title.
- **5c-02.** The tracer/ion distinction hangs on "corrections", which are unexplained. No reason is
  given for the limits.
- **5c-03.** The title can be read as the total cost instead of the added cost. "No more iterations"
  than what?
- **5c-04.** Contradiction: it says every limit holds "for the direct and the iterative solver", but
  5c-03's status line says the iterative ratios have no limit.
- **5c-05.** Very clear. The six tests are only names, with no pass marks.
- **5c-06.** Clear picture of the failure. The five passes have no numbers at all.
- **5c-07.**
  - Important, but underplayed. I had to infer that the reaction is too slow compared with the
    passage through the pore.
  - Nothing says whether 0.152 pH units is acceptable.
  - It is unclear how this fits with "five of six tests pass".
- **5c-08.** Three messages at once: not sound, may be used, and ruled "Sound for planning". I could
  not tell which one counts.
- **5c-09.** "v1 with its own dielectric forces switched on" is unexplained, so the second limit
  means nothing to me.
- **5c-10.** The words give 3.04, above the limit of 3. The figure shows only 2.83, and no one says
  why the median is the one that counts.
- **5c-11.** "Bounded" is an odd word for "under the limit". It repeats 2.70 and 2.83 but drops
  3.04.

### Closing
- **C-01, C-02.** The verdict sentences are described only in the text alternative; the element list
  says "No label". If they are on the slide, good. The faint map adds little.
- **C-03.** Nine decisions announced, none shown. "The first five" and "the sixth" refer to a list I
  cannot see. "Wave" is new. "The sources name no one" is baffling for an audience.
- **C-04.** Same: three kinds announced, none named. A weak last slide.

**Clearest three:** 5a-01, 5b-03, 5c-05.
**Hardest three:** 5b-04, 5a-04, C-03 (C-04 has the same fault). 5b-06 is close behind.

## E. Claims I would doubt or want evidence for
1. **5a-06, "sound".** The rest flow rises from 1.79 to 2.63 on one refinement and is expected to
   fail soon after. A result that worsens with a finer mesh is not converged. I want the absolute
   flow and the trend.
2. **5a-04, blending "removes" the problem.** Two blended levels were not run, and the default view
   does not show it.
3. **5a-05, "barely move".** A 12 % change in flow and 24 % in salt flux are not small. Nothing
   shows which model is nearer to experiment.
4. **5a-05, "as many solver steps".** True of the count, but each step costs about 2.7 times more,
   which appears only on 5c-10.
5. **5b-04, the coupled law returns v1's flux to 1 × 10⁻⁴.** The friction was taken from v1's fits,
   so this may be built in and not a test. The slide should say so.
6. **5b-08, "relying on the streamline term".** The registered test judged both terms together. The
   evidence for the streamline term alone is reported beside it or exploratory.
7. **5b-05, the rescue is useful.** If the rescued currents are inaccurate, by how much? Converging
   to a wrong answer is not obviously a success.
8. **5b-08, "can be stabilised with v1's own terms".** It needed an exact wall distance the program
   lacks, so it is not shown with the real program.
9. **5c-04, all limits hold for the iterative solver.** The figure says there are none.
10. **5c-08, failure "on one test alone".** The 0.152 pH gap in the case run looks like a physical
    failure of the shortcut's main assumption, while the failed test looks like a numerical detail.
    I want to know why the first does not count and the second does.
11. **5c-06, five passes.** No values or limits are shown for any of them.
12. **5c-11, "both limits hold".** One of the check's two readings is 3.04. No timing uncertainty is
    given in the words.
13. **5c-07 generality.** One buffer, one pH, one pore, as the slide admits; I would not generalise
    in either direction.

---

I read only /tmp/claude-0/s/705259568090/scratchpad/deck4/k5-closing.md in addition to the earlier
files. This replaces my earlier answers on the closing. The rest of my first report is unchanged,
except for the points noted at the end.

## Which earlier remarks fall away, which stand

**Fall away**
- C-03 "nine decisions announced, none shown", and that "the first five" and "the sixth" point to a
  list I cannot see. The list is there and the numbering works.
- C-04 "three kinds announced, none named", and "a weak last slide".
- C-01 and C-02: my doubt whether the verdict sentences are on the slide. They are.
- Section B: "I cannot say" for the open decisions and for what was not tested, and the claim that
  the deck leaves two of its three closing questions unanswered.
- My guess at what was untested was only partly right. The friction value is there. Real or curved
  pore shapes and comparison with experiment are not on C-04.

**Stand**
- "Wave 1" and "Wave 2b" are never explained.
- "The sources name no one" is odd for an audience: which sources?
- The faint map on C-01 and C-02 adds little. It now also takes a third of a slide that is full of
  text.
- What the plan may do is still not gathered in one place. The closing gives verdicts; most of the
  permissions are on the earlier conclusion slides.

## B. The closing
The plan may now include the gradient-based design tool, filter candidates with W2 and a tolerant
threshold, and take the force from the empty pore up to a ratio of 0.2. It may also build on the
consistent model, add ion friction and further species, and use the buffer shortcut for planning;
from Spike 4 it can take nothing yet. Nine decisions are open: mainly how the solver treats a
species near zero, how to keep sharp rims at rest, when the buffer shortcut is good enough, which
concentration the corrections read in mixed salts, how far the empty-pore force reaches, and how a
wall and rim are moved in design. The other three are whether measured water flow joins the
comparison with experiment, what cost limit to set, and whether v1's wall distance must work on
coarser walls. No spike ran the new pieces together (species, buffer and gradients ran on v1 alone,
and so did the references for the 1D models and the force), none solved a 3D mesh, and Spike 4's
pilot leaves out KCl, 2 M, viscosity and a protein wall.

## C. Terms in the closing

**Must look up**
| Slide | Term | Where |
|---|---|---|
| C-01 | "the parent session" (also unexplained on 1-06 and 4-04) | list 1 |
| C-01 | "its reading of one diagnostic as holding" (which diagnostic?) | list 1 |
| C-02 | "Exact wall distance (Recommended)": the question it answers | list 3 |
| C-03 | "Wave 1", "Wave 2b" | words |
| C-03 | "the sources" | words |
| C-03 | "smoothing metric" | list 6 |
| C-03 | "the step between meshes" (a step size, or the act of re-meshing?) | list 6 |
| C-03 | "hold on coarser walls" (what fails there?) | list 9 |

**Could work out**
| Slide | Term | Where |
|---|---|---|
| C-01 | "Level 2" (glossed as the design tool; Level 1 is never mentioned) | list 1 |
| C-02 | "ion by ion"; "cost item"; "bounded" | lists 3, 4 |
| C-03 | "trace species"; "trial value" | list 1 |
| C-03 | "trend with the mesh" | list 2 |
| C-03 | "conserved fluxes" (total buffer and total acid?) | list 3 |
| C-03 | "v1's fitted corrections": I had this as must look up. Item 4 at least shows that they depend on a concentration. | list 4 |
| C-03 | "how a displacement is extended into the membrane" (how mesh points behind the wall follow it) | list 6 |
| C-03 | "v1's wall-distance field" | list 9 |
| C-04 | "the concentrations' logarithms as its variables" | list 1 |
| C-04 | "references" of Spikes 2, 2b and 3 (the full solves) | list 2 |

**Explained earlier, so fine:** reference error, ranking and filter tests, W1, W2, tolerant
threshold, block beyond the ranges, ratio, kT, gate, coupled law, consistent model, crosswind and
streamline terms, scaled-charge model, exploratory, registered.

**Standard:** KCl, 2 M, viscosity, extrapolation, permittivity, free energy, flux, 3D mesh.

## D. Slide by slide

**C-01**
- A useful recap; I could follow every verdict.
- The Spike 2b entry is too dense: two models, two ranges, two error levels, a control and a ruling
  in one paragraph. A small table like the one on 2b-10 would read faster.
- Spike 2 stops at "failed". It does not say that 2b supersedes the conclusion to drop the sieve.
- Spike 3 omits that its use is provisional until the model's forces are validated (3-08).

**C-02**
- Clear for Spikes 4 and 5a.
- "v1's laws fit one free energy" can still be read as v1 already being consistent. 5a-01 says the
  opposite.
- "Not sound as registered" next to "Sound for planning" is still a puzzle. The slide does not say
  why the ruling differs from the verdict.
- 5a's main limit, the sharp rims, is missing beside "sound". It turns up only on C-03.

**C-03**
- Informative, but nine technical entries on a text-only slide are far too much for one sitting. I
  would read three and lose the speaker.
- The nine carry equal weight. I could not tell which could sink the plan and which are details.
- The entries mix forms: some are questions, some are topics ("For gradient-based design: …").
- Item 3 brings a new and important number, fluxes 16 and 19 % apart, that never appeared in the
  Spike 5c slides. It is unclear what the two values belong to.
- Item 5 also brings a new result (error above 1 kT near +70 mV at −8 e) that the Spike 3 slides did
  not show.
- Item 8 confuses me. A suggested limit of 3 times was withdrawn, but 5c-09 to 5c-11 judge against a
  limit of 3 and tell the plan to count on about 3. I guess one is the spike's test limit and the
  other the plan's future limit; the slide should say so.
- Item 9 is too short to understand.

**C-04**
- Item 1 is concrete and good. Item 2 is the most valuable statement of the closing, because it says
  the pieces were never combined.
- Item 3 does not fit. The slide promises three kinds of thing that were not run, but "which builds
  on which" is a list of dependencies.
- Items 2 and 3 seem to disagree. Item 2 says further species and the buffer ran on v1 alone; item 3
  says Spike 5c builds on 5a's model. I think only Part III does.
- "Left out the streamline term alone" can be read two ways: only that term was left out, or the
  case with that term by itself was left out. From 5b-07 it must be the second.
- "Spike 4 measures the friction" is new. Spike 4's own slides list density, diffusivity,
  conductivity, the cation's share and permittivity, not friction.
- The deck ends on a caveat list with no final sentence on what it all means.

**Clearest of the four:** C-02. **Hardest:** C-03, now for density and not for missing content.

## E. Claims of the closing I would doubt
1. **C-02, 5a "sound … rest at zero voltage".** C-03 item 2 lists how to keep it at rest at a sharp
   rim as still open. "At rest" is therefore only true within the test's limit.
2. **C-02, buffer "not sound … on one test alone".** With fluxes 16 and 19 % off and pH off by up to
   0.152 in the case run, the physical error looks more serious than the failed test. "Sound for
   planning" needs a reason.
3. **C-03 item 1, "converges without the gate".** That was exploratory on 5c-06; the label is lost
   here. I would also want to know that the converged result is right.
4. **C-03 item 2, "the blend removes the trend with the mesh".** Two blended mesh levels were not
   run.
5. **C-03 item 5, 1 kT near +70 mV.** It is an extrapolation, as the slide says, and no uncertainty
   is given. It also qualifies the flat "up to a ratio of 0.2" on C-01, which carries no voltage or
   charge condition.
6. **C-03 item 7, flow lowered by 4 to 12 %.** One charged cylinder only, as stated. It is not
   evidence of which model is nearer to experiment.
7. **C-02, 5b "can be stabilised … with v1's own terms".** The plan relies on the streamline term
   alone, and C-04 admits that its cost was never measured. The author accepted costs for two other
   settings.
8. **C-04, Spike 4 "measures" the friction.** Spike 4 has no checked result, so "is meant to
   measure" would be honest.
9. **C-04, completeness.** Limits named earlier are missing: curved or real walls and re-meshing in
   a loop (Spike 1), non-uniform or shaped pores (Spike 2b), and any comparison with experiment.

## Effect on my first report
- The remark on 5b-07 that the cost of the streamline term alone is never given is confirmed by
  C-04. It should be said on 5b-07 itself.
- My doubt about 5c-08 is strengthened by the 16 and 19 %, which belong on 5c-07.
- The contradiction on 5c-04 (limits "for the iterative solver" that has none) stands. C-02 words it
  without that error.
- C-03 stays among my three hardest slides, for the new reason above.
