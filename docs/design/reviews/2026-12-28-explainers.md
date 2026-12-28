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
figures* of [`figures.md`](../figures.md) for these pages alone, where they replace the choice *Meaningful values* of
27 December. A follow-up chore after the merge, `/np-chore fold the explainers' axis rules into the figure style`, puts
to the author whether they replace that choice for every figure of the documentation. It then changes `figures.md` and
`range_axes`, and adds them to the design document of the workbench's plots and to the `gui-reviewer`'s checklist. The
voice asked for is that of `.claude/rules/user-docs.md`, which already governs the pages.

**Decided under the author's delegation** (RUL-0.1127-15), all clear choices: the bulk's concentration stands above its
colour bar, so that it takes no round value's place; the unit of a swept axis stands in its title; the bars of the ions'
currents get no axis, because each states its value; a label that lacks room is left out and its tick stays.

**The screen review of the result.** A `gui-reviewer` read the real pages with these marks acted on: 7 major findings,
14 minor ones and 4 doubts, none blocking. Every one has its outcome in [round 3's findings](../explainers/round-3/findings.md).

**Round 3.** Ten cards over the real pages, the README and the documentation's front page
([the round](../explainers/round-3/picks.json)), on the same address. It asks again about the four parts marked `change`,
and for the first time about the README's figure, moving or still, the section's front page and the layout of six panels.
The author's marks on it are not collected yet.
