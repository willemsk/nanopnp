# Review of the explainer pages, WP0.1127 part 5, round 3

I opened all 38 shots, 16 dark ones included, and read the diff, the design documents, both study files and the viewer code behind each finding. The 390 px shots reached me scaled down to 123–214 px wide. I checked their small text against the CSS and `index.json`, not by eye.

**Result:** nothing is blocking. There are 7 major and 14 minor findings from these pages. The axes and the flow-off state meet the author's requests. The words do not yet, because several claims are wrong.

## The author's five marked cards

| Card | Verdict |
|---|---|
| `voltage-full-light`: voice, plus ticks at the set points | Ticks **satisfied**. Voice **partly** (M1–M4, m1–m4). |
| `equations-full-dark`: "This is a light screenshot" | **Satisfied.** All 16 dark shots are dark. |
| `maps` pin: ticks as wide and dark as the axis | **Satisfied** on the interactive drawings. The no-script figures match their own axis, but that axis is pale (m7). |
| `flow`: "Not obvious enough" | **Satisfied**, with one flaw in the colour (M5). |
| `curve` pin: regular ticks, lines at x = 0 and y = 0 | **Satisfied.** |

## 1. Axes

| Request | 1440 px | 390 px |
|---|---|---|
| Regular round ticks | Yes: current every 500 pA, heights every 2 nm, potential every 200 mV, speed every 20 or 25 mm/s, ions at each power of ten | Yes |
| Solved set points as ticks | Yes: 13 on the curve, all labelled; 13 on the slider, labelled every 50 mV | Yes: 13 ticks, labels every 50 mV |
| Zero lines on the I–V curve | Yes, solid | Yes |
| Ticks match the axis line | Yes: 1 px in `--np-x-edge` for both | Yes |
| No collisions | Yes, but the last two speed labels nearly touch (m6) | None seen at this scale |
| Label size | 12–15 px | About 12 px on the maps' heights (15 px × 435/534) |

The front page's figure breaks the tick rule (M6).

## 2. Flow-off state

It works at both widths.
- **Off:** struck through, with a grey dashed button.
- **Idle:** a dotted amber frame with *no effect* on the button.
- **Reason:** it stands under *Momentum*, under the flux, and under *Variable density* and *Body force*.
- **In view together:** at 1440 px, *Advection* (y ≈ 1240) and *Momentum* (y ≈ 1555) fit in one 900 px window, so a click shows cause and effect at once.

## Major findings (caused by these pages)

**M1. "Any part of the equations can be switched off" is false** (already known).
- Shots: every `equations-*` shot, first paragraph. `voltage-*` has "each part of the model can be switched off".
- Evidence: Poisson, diffusion, inertia, body force and density have no switch, and the figure says so.
- Rule: match with the real system; `user-docs.md`, *Verify against live code*.
- Change: "Most parts of the equations can be switched off, alone or together". On the voltage page: "most parts of the model can be switched off there".

**M2. The cause given for the asymmetric current is wrong.**
- Shots: `equations-*` and `voltage-*`, *The opposite voltage*: "ClyA is wide at one end and narrow at the other, so…". The no-script caption has "because the two ends of the pore differ".
- Evidence: `knowledge/02-electrokinetics-background/07-ionic-current-rectification.md` says rectification needs charged walls **and** an axial asymmetry. The page's own table agrees: −116.1 against 19.3 pA at 0.05 M, but −1263.8 against 1129.2 pA at 1 M, with the same shape.
- What the reader gets wrong: that shape alone rectifies.
- Change: "The wall of ClyA is charged, and the pore is wide at one end and narrow at the other. The current therefore depends on the direction of the voltage, most strongly at low salt concentration." Change the caption to match.

**M3. "The colour scales are the same for every state" is false for the ions on the voltage page.**
- Shots: `voltage-full-light` has ion bars labelled 0.001, 0.1, 1 M. `voltage-zero-light` has 0.1, 1, 10 M.
- Evidence: the comment on `key()` in `maps.mjs` says "its values move with the salt".
- What the reader gets wrong: in the suggested low and high salt comparison, the same blue is read as the same concentration. It is the same ratio to the bulk.
- Rule: *One scale per page*; visibility of system status.
- Change: "The colours of an ion show its concentration relative to the bulk value, so the values on the bar change with the salt concentration. The other colour scales are the same for every state."

**M4. The salt-factor comparison tells the reader to compare the wrong pair.**
- Shots: `equations-*`, *The salt factor of the mobility*: "Comparing this state with *Classical* shows how much of the difference between the two models is due to this single factor."
- Evidence: full −274.3, this state −380.6, Classical −460.6 pA. Comparing with Classical gives what the *other* parts account for. "The two models" are not named there. The last bullet then says changes do not add up.
- Change: "Its effect is the difference from the full model. *Classical* shows the effect of all the corrections and the steric flux together."

**M5. The idle colour is almost the colour of *Steric flux*.**
- Shots: `equations-flow-light` and `-dark`, both bar groups and the flux equation.
- Evidence: `flag` is `#a85c00` and `term_3` is `#996103`. In dark they are `#e0a040` and `#bb7b07`. The brown *no effect* stands one row below the brown *Steric flux*, and the idle *Advection* button beside the *Steric flux* button.
- What the reader gets wrong: that the idle mark belongs to the steric flux.
- Rule: `figures.md`, "A colour keeps its meaning in every figure".
- Change: write *no effect* in ink or muted and keep the dotted frame in ink, or give `term_3` another hue. The first option leaves the approved palette alone.

**M6. The front page's figure is not made for this reader and breaks the new axis rule.**
- Shots: all `index-*` and `phone-index-*`, *The system*.
- Evidence:
  - The ticks are 12.25, 0, −1.85 and 0, 1.65, 5.66.
  - It shows the code name `membrane_outer` and boundary conditions such as `σ·n = 0` and `V_T ln(…)`.
  - "2.8" has no unit and runs over the membrane's edge.
  - At 390 px its 8–8.5 pt lettering comes to about 5 px.
- What the reader gets wrong: a newcomer meets the full boundary-value problem before the first explainer.
- Rule: *An axis has regular ticks* ("the static ones alike"); match with the real world.
- Change: draw a simple figure for this page with the pore, membrane, cis, trans, where the voltage is applied and the direction of positive current. Link the present one. The figure is older, but this page chose it.

**M7. "Without a single correction" can be read as "with no corrections at all".**
- Shots: `index-*`, first card: "compares the current without migration, without the flow of the water or without a single correction with that of the full model".
- What the reader gets wrong: they expect the Classical model. The "without … with" chain is also hard to parse.
- Change: "Switch off migration, the flow of the water or one of the corrections, and compare the current with that of the full model."

## Minor findings (caused by these pages)

**m1. Smaller wrong claims.**
- "This page shows how much each part of the model contributes to the current" (`equations-*`) implies additive parts, which the last bullet denies. It also collides with the bars' "contribution". Change to "how the current depends on each part of the model".
- "A negative current **therefore** means…" (both pages) does not follow from where the voltage is applied, because it is a convention. Delete "therefore".
- "Both pages describe the same pore under the same conditions" (`index-*`) is wrong: one page has 0.15 M and ±150 mV, the other four salts and 13 voltages. Change to "Both pages use the same pore and the same conventions".
- "attracts one ion species towards the wall and repels the other" (`voltage-*`): the maps show both, with Cl⁻ gathered at the trans tip. Change to "Negative parts of the wall attract Na⁺ and repel Cl⁻, and positive parts do the opposite."
- "the ion fluxes that produce it" (`voltage-*`): the bars show currents in pA. Change to "the contributions to it".

**m2. The prose overstates the mesh check.**
- "The note states by how much the current differs on it" reads as if it covered every state. The label itself is honest: 2 states of 52 on the voltage page, both at 0.15 M, and 24 of roughly 870 on the equations page.
- Change: add "in the states that were compared", and give the total in the label.

**m3. Stilted or clipped sentences that can change now.**
- "Poisson: this equation is always solved." and "Corrections: it adds nothing by itself." The colon form comes from `reasons()` in `equations.mjs`, not from the index. Use "The Poisson equation is always solved."
- "Selecting a voltage and a concentration, or a point on one of the curves, displays the current in that state…" Use "Select a voltage and a concentration, or a point on a curve, to see…"
- "Parts of its equations can be switched off, and … can be varied, to examine their effect…" (`index-*`). Say directly what the reader can do.
- "Without Momentum" and "Momentum is switched off, so…" Use "the momentum equation".
- The viewer writes "A, B, and C", while the prose writes "A, B and C". Choose one.

**m4. Stilted sentences held in the index.** Two are missing from REV-0.1127-2: "The solve applies this force here: Body force." and "Each equation above that writes ϱ uses it." Add them, or they will miss the next computation. "By the share that its like slows their diffusion" is already listed there.

**m5. Water at rest is given a direction.**
- `voltage-zero-light` and `-dark` read "0.0 mm/s towards cis", and two stray arrows stand at z ≈ 9 nm. At 0 mV these are numerical residue.
- Change: say "at rest" when the speed rounds to zero, and raise the arrow threshold (`SLOW`).

**m6. The last two speed labels nearly touch.** They read as "60 80 mm/s" and "75 100 mm/s" (`equations-full-*`, `voltage-full-*`). Put the unit in the heading, *Velocity, mm/s*.

**m7. The no-script axes are pale.** Axis, ticks and zero lines use `scaffold`: by my calculation about 2.0:1 in light and 2.8:1 in dark. `figures.md` uses `edge` on these pages because a line that is read against needs 3:1. Use `edge` here too. The curve's axes are also titled differently from the interactive ones ("voltage" and no current title, against "Voltage, mV" and "Current, pA").

**m8. No-script figures at 390 px are too small.** Labels are about 5 px (`phone-equations-noscript-light`, `phone-voltage-noscript-light`). The table below carries the values, but the 1 M column is past the right edge with no cue. Draw a narrow version, or shorten the headings.

**m9. *Numerical values* at 390 px is cut at its last column.** In `phone-equations-text-*`, *Change in magnitude* runs past the edge, and that is the column that answers the page's question. Reduce the 1.25rem cell padding, or drop the *Full model* column at this width.

**m10. A number is parted from its unit at a line end.** Examples: "0.15 / M at 150 mV" (`voltage-full-light`), "z = 0.4 / nm" (`equations-refused-light`), "0 / mV" (`phone-voltage-zero-light`). Use a no-break space in `valued`, `pA` and the refusal text.

**m11. A third grey state has no explanation.** In `equations-refused-*`, *salt* and *wall* under the struck *Steric flux* are grey with a solid frame and no words. They still act on diffusion. Add a tooltip or sentence such as "still acts on diffusion".

**m12. Idle headings differ.** In `equations-flow-*`, the *Variable density* title goes grey and the *Body force* title stays bold ink, though both have no effect. Grey both.

**m13. The reason names buttons that are not on the screen.** "Viscosity (salt), Viscosity (wall)" stand there as *salt* and *wall* under η. Write "the salt and wall factors of the viscosity".

**m14. Movement between the pages is thin.** Both explainers hide the side navigation, so the other page is reached only through the tab or the footer. Their breadcrumb also stands 8 px right of the title (x = 134 against 126). Link the sibling page near the top. Only the voltage page links to the other, far down.

## What works

- **Front page and navigation:** the *Explore* tab after *Getting started*, the two cards, the side list and the footer order are clear.
- **Label:** it shows the real mesh check, with the same wording with and without JavaScript.
- **No script:** a figure, a table, the label and the links are all present.
- **Refused state:** the reason, the rings and five ways on read well in both themes.
- **Dark theme:** the maps keep their meanings, with dark as neutral and pale as extreme. `index.json` records no contrast failure inside a figure in either theme.

## The empty space above the footer

This comes from the capture and is not a page defect. The shots use a window as tall as 3300 px (`voltage-*`) or 2900 px (`phone-index-*`), and the theme pushes the footer to the bottom of the window. The no-script shots, taken with a 900 px window, have no gap. The reverse also happens: the `equations-*` shots with JavaScript end before the footer.

## From the site's theme (older code)

- Focus rings in the light theme: 1:1 on the header and tabs (`#5b3fd6` on itself), 2.39:1 on the footer links, 1.29:1 on the phone menu's repository link. The need is 3:1. Already in REV-0.1127-1.
- The phone menu's title *Explore* has 4.42:1 in both themes, against 4.5.
- Breadcrumb links are 37.7 × 16 and 46.2 × 16 px and not inline, under 24 px. The spacing exception of 2.5.8 may cover them.
- In dark, the footer has almost no edge against the page.

## Doubts

- **"As in the full model" beside a different number.** Na⁺ reads 0.36 M in the full model, and 0.37 (`equations-wall-*`) and 0.35 (`equations-text-*`) are both marked *as in the full model*. This follows the round 2 decision and the note explains it, but a reader who switches back and forth sees a contradiction. *No resolvable difference* would be more exact.
- **No radial scale.** The maps have no r axis. The z scale serves both directions, and nothing says so.
- **The speed bar's lower half has no tick** between 0 and 20 or 25 mm/s, because of the square-root scale.
- **The 0.05 M curve lies on the zero line** at positive voltage (19.3 pA at most) and is nearly the same grey.

## Not checked

- Hover, tooltips, keyboard use, the screen reader's status line, reduced motion, and whether the clipped tables scroll.
- Focus rings in the dark theme: `index.json` lists none there, which may mean that they were not measured.
- Contrast of text inside the drawings and of faded small text, which `index.json` lists as unmeasured.
- Dark no-script pages, the current-along-the-pore drawing, the 150 mV state, and the Classical and migration-off states, for which there are no shots.
- The renderer licence (CON-09): the diff adds no dependency, and I looked no further.

The main files for these changes are `/home/user/nanopnp/docs/explore/{index,equations,voltage-and-salt}.md`, `/home/user/nanopnp/docs/javascripts/explainers/{maps,equations,study,words}.mjs`, `/home/user/nanopnp/docs/javascripts/explainers/explainers.css` and `/home/user/nanopnp/docs/scripts/_figures/explainers.py`.
