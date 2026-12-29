# The interactive explainers: the author's verdicts

The two pages of WP0.1127, *The equations at work* and *Voltage and salt*, as round 2 of the digest `explainers`: 13
cards over the render of 28 December 2026 with trial results for ClyA ([the round](../explainers/round-2/picks.json)), at
`https://claude.ai/artifact/RDvia9ezRpWvH17HPRXf6o`.

**The verdicts.** Collected on 28 December 2026, round 2: 13 cards, all marked, 9 `keep` and 4 `change`, with 4 notes and
3 pins. Each note and pin is acted on in part 5 of the package (#1138), and the result is rendered again from the real
data. The words are quoted as typed.

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `equations-full-light`, feel | Does the page read well from top to bottom: equations, current beside them, maps below? | 1 | keep | — | — | RUL-0.1127-2, RUL-0.1127-12, D2, D14 | — |
| `voltage-full-light`, feel | Does this page look like the first one's sibling, and is it clear how to move the voltage? | 3 | change | "Voice should be more natural scientific." | ① (694, 753): "Axis do need some ticks marks for the essential values. In case of sweeping parameters, adding ticks for the set points is also a good idea." | RUL-0.1127-4, D1 | Note: the prose of this page, of the equations page and of the section's front page, and the viewer's own labels, notes, status lines and reasons are rewritten. The sentences that the index holds wait for the next computation (REV-0.1127-2). The screen review of the result found several of the new sentences wrong or stilted, and they are corrected ([outcomes](../explainers/round-3/findings.md)). Pin ①: the voltage's axis has a tick at each of the 13 solved voltages, with a label at each on a wide page and every 50 mV at 390 px. The slider has the same ticks. |
| `equations-full-dark`, feel | Do the maps and the coloured names still read well on dark? | 5 | change | "This is a light screenshot." | — | D14 | Right: the shot is the light page. The page read the previous shot's theme from the storage. `shoot.cjs` now has the browser clear it, waits for the theme asked for, and fails a shot that shows the other. All 16 dark shots of the new render are dark: their mean brightness is 28 to 37 of 255, against 239 to 250 for the light ones. |
| `phone-wall-light`, feel | On a phone, can you find every part of the flux, and see the current answer a click? | 2 | keep | — | — | RUL-0.1127-12 | — |
| `names`, detail | Can a first-time reader tell what each button switches, and what the symbols mean? | 1 | keep | — | — | RUL-0.1127-3, RUL-0.1127-9, D12, review M7 | — |
| `wall`, detail | After one click on the mobility's wall factor, is it clear why diffusion's went off too? | 1 | keep | — | — | RUL-0.1127-18, Q11, Q17 | — |
| `shares`, detail | Do the bars tell you what the switch changed, with the short ticks for the full model? | 1 | keep | — | — | D3, Q7, review M3, M4 | — |
| `maps`, detail | Can you read a value off the maps, and compare it with the full model's? | 1 | keep | — | ① (189, 2234): "Ticks marks are bare visible. Should be same width and color as Axis line itself" | RUL-0.1127-12, D14, review M1, M2, M5 | Pin ①: a tick is drawn in the colour and width of its axis, whole at the ends too, and longer. The heights have one every 2 nm, and the colour bars have regular ticks. Each map's unit stands in its heading. The static figures follow, at the contrast of 3 that a line read against needs. |
| `flow`, detail | With the water's equation off, is it clear why advection and the viscosity's factors go quiet? | 1 | change | "Not obvious enough." | — | D4, review M6 | An idle part has a dotted frame, and its button says *no effect*. Beside *Momentum* stands "The momentum equation is switched off, so the water is at rest, and advection and the salt and wall factors of the viscosity have no effect." The flux's equation gives the reason at *Advection*, the bars say *no effect*, and the status line says it to a screen reader. A part that is off stays struck, with a dashed button. After the screen review the words and the frame are in ink, because the first colour was close to that of *Steric flux*. |
| `refused`, detail | Does this tell you in plain words what went wrong, and where to go next? | 2 | keep | — | — | D4, RUL-0.1127-20, review M8 | — |
| `curve`, detail | Are the lines, their names and the marked point easy to read? | 1 | change | "See comment" | ① (191, 722): "The axis should still have tick marks that are regular andmake sense. Special values like limiting or min/max points can be highlighted when relevant. For IV curves, minimal gridlines are x=0 and y=0" | D14 | Pin ①: ticks at −1000, −500, 0, 500 and 1000 pA, and at round voltages, in place of the least and the greatest current. The lines of zero current and zero voltage are drawn, dashed so that the curve at 0.05 M is told apart from them. The present voltage is marked besides, on the axis. |
| `text`, detail | Is this what you would want to copy to run the same state yourself? | 1 | keep | — | — | D7 | — |
| `composer`, detail | Does the new switch sit where you would look for it among the equations? | 4 | keep | — | — | RUL-0.1127-8, D11 | — |

The card `equations-full-dark` stood for `phone-refused-dark` as well, which was light too, and for three shots that were
dark.

**Rules that reach further.** Two marks state general rules: regular ticks on every axis, with special values besides
them and set points marked where a parameter is swept, and ticks drawn as the axis is. They stand in *Interactive
figures* of [`figures.md`](../../../docs/design/figures.md) for these pages alone, where they replace the choice *Meaningful values* of
27 December. A follow-up chore after the merge, `/np-chore fold the explainers' axis rules into the figure style`, puts
to the author whether they replace that choice for every figure of the documentation. It then changes `figures.md` and
`range_axes`, and adds them to the design document of the workbench's plots and to the `gui-reviewer`'s checklist. It also
merges the two Python copies of the rule that opens an axis's range, `_opened` of
`docs/scripts/_figures/explainers.py` and its use in `sweep.py`. The
voice asked for is that of `.claude/rules/user-docs.md`, which already governs the pages.

**Decided under the author's delegation** (RUL-0.1127-15), all clear choices: the bulk's concentration stands above its
colour bar, so that it takes no round value's place; the unit of a swept axis stands in its title; the bars of the ions'
currents get no axis, because each states its value; a label that lacks room is left out and its tick stays.

**The screen review of the result.** A `gui-reviewer` read the real pages with these marks acted on: 7 major findings,
14 minor ones and 4 doubts, none blocking. Every one has its outcome in [round 3's findings](../explainers/round-3/findings.md).

**Round 3.** Ten cards over the real pages, the README and the documentation's front page
([the round](../explainers/round-3/picks.json)), on the same address. It asks again about the four parts marked `change`,
and for the first time about the README's figure, moving or still, the section's front page and the layout of six panels.
Its verdicts follow.

## Round 3: the real pages

The ten cards of the digest `explainers`, round 3 ([the round](../explainers/round-3/picks.json)), at
`https://claude.ai/artifact/RDvia9ezRpWvH17HPRXf6o`.

**The verdicts.** Collected on 28 December 2026, round 3: 10 cards, all marked, 5 `keep`, 4 `change` and 1 `moving`
(the README's figure), with 5 notes and 1 pin. Each is acted on in part 5 of the package (#1138), and the pages, the
README and the figure are rendered again from the real data. No further round is built. The words are quoted as typed.

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `readme-figure`, try | Should the README show the moving figure or the still one? | 1 | moving | "Can you make the transitions smooth through interpolation? Pausing a little bit longer at each actual data point is fine." | — | RUL-0.1127-25 | The moving figure stays. It rests 1 s at each solved voltage and 2 s at each end, and moves to the next voltage in 0.6 s, so a loop takes 40.4 s. The marker runs along the drawn line, and the next state's maps and arrows fade in over the present ones, which stay opaque beneath them. The written voltage and current, and the values at the axes, fade out over the first half of a move and the next ones fade in over the second, so no state's numbers stand at full strength over another's maps. The captions of `README.md` and `docs/index.md` say that the figure rests at each solved voltage and interpolates between them. RUL-0.1127-26 replaces the rule of VER-132 (s) that each frame holds one state, and its test follows. |
| `readme-light`, feel | Does the top of the README introduce the program and the two pages in the right order and words? | 4 | change | "I would not mention COMSOL here, and in general as little as possible. Make these changes with a Sonnet high agent." | — | RUL-0.1127-25 | COMSOL is gone from `README.md` and `docs/index.md`. The other user-facing pages name it only where a reader needs the name: the import and export that `CONTRIBUTING.md` lists as deferred, the grid table of `docs/guide/fields.md`, the cross-checks of `docs/guide/running.md`, the reason for the `reference` mode in `docs/guide/stabilisation.md`, and the title of the export contract in `docs/project/index.md`. Elsewhere the text says "the reference model" or "the model report". The citations are unchanged. A Sonnet helper made the changes. |
| `home-light`, feel | Does the figure fit on the front page, or is the page too full with it? | 2 | change | "\"Choose your path\" is very dramatic. This is not a video game." | ① (337, 2090): "Maybe just \"Experimentalist\", \"Modeller\", ... Or something like it." | RUL-0.1127-25 | The section is *Where to start*, and its cards are *Experimentalists*, *Modellers* and *Developers*. No link pointed at the old heading's anchor. Other words of the same tone on that page and in the README are made plain: the headings of the checks that stop a run, of the reproducible runs and of the convergence at high salt and voltage, and the sentences under them. |
| `phone-voltage-full-light`, feel | Does the text of this page now read as a scientific text? | 1 | keep | — | — | RUL-0.1127-15, D1 | — |
| `equations-full-dark`, feel | Do the maps and the coloured names read well on dark? | 1 | keep | — | — | D14 | — |
| `curve`, detail | Are these the ticks and the zero lines that you asked for? | 1 | change | "Add end ticks on all axis, also put a dotted line+value to the y-axis for the selected point." | — | D14 | Every axis ends on a tick at both ends: the curve, the voltage slider, the maps' heights and distances, the colour bars, the profile, the static figures and the README's figure. A range that the figure chooses ends at a quarter, fifth or half of its labelled step, with the division ticks drawn, and an end is labelled where the value fits. A colour bar's range is fixed by the data, so it has a tick at each end and its value where no label collides. The selected point has a dotted line to the current axis, its current stands there in bold, and a regular label too near it gives way. The README's figure does the same. |
| `flow`, detail | With the momentum equation off, is it now obvious which other parts have no effect, and why? | 1 | keep | — | — | D4 | — |
| `maps`, detail | Are the ticks of the heights and of the colour bars easy to see now? | 1 | change | "Yes, but having an r-axis as well would be good." | — | D14, RUL-0.1127-12 | Each map has a distance axis below it, titled *r, nm*, with regular ticks and end ticks in the colour and width of the height axis, and labels counted from the pore's axis to both sides. It is in the live viewer and in the README's figure, wide and narrow. The sentence that both directions have one scale is removed, because the two axes now say so. |
| `system`, detail | Does this drawing make clear which side is cis, which is trans, and which way a positive current goes? | 1 | keep | — | — | D1 | — |
| `six`, detail | Is this layout right for a page that shows its study at six points? | 1 | keep | — | — | RUL-0.1127-24 | — |

**Rules that reach further.** `readme-light` and `home-light` state two rules for every user-facing page: name the
reference software only where a reader needs it, and give a heading a plain name of its content, not a call to action. A
follow-up chore after the merge, `/np-chore fold round 3's two rules into the user-docs rules`, adds them to
`.claude/rules/user-docs.md` (RUL-p801-5). The axis rules of `curve` and `maps` stand in *Interactive figures* of
[`figures.md`](../../../docs/design/figures.md), and the axis chore of round 2 above takes them with it.

**Decided under the author's delegation** (RUL-0.1127-15), all clear choices: the numbers fade through a move rather
than count along it or stand faint; the marker and the fades ease in and out; the current axis ends on a division of its
step (−275 to 125 pA in the README's figure), and its end is left unlabelled where the value would collide; a colour
bar's end value gives way to a regular one; a current of 1000 pA or more is written without a decimal beside the live
curve, so that it fits a phone's margin; the voltage labels of the live curve may stand 28 px apart instead of 34; the
distance axis is labelled every 2 nm; the export contract's page keeps its title.

**Seen and not changed.** Panel a of `axisymmetric-domain`, the sketch in the guide to meshes, draws the membrane at
mid-height of the pore, 3 nm above its place in the model and in panel b, and the connecting lines rest on that offset. A
follow-up chore after the merge moves it down.
