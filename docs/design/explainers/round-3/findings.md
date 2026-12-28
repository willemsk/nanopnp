# The explore pages' screen review: outcomes

28 December 2026. What became of each finding of the [`gui-reviewer`'s review](review.md) of the real pages of WP0.1127's
part 5 (#1138). All seven major and fourteen minor findings are confirmed and fixed, and so are the four doubts. None is
rejected. Two of the minor ones keep a rest that waits for the next computation (m3, m4; REV-0.1127-2). Where the outcome
says *decided*, the choice was clear and made under the author's delegation (RUL-0.1127-15). No ruling is changed.

## Major

| # | Outcome |
|---|---|
| M1 | **Fixed.** "Most parts of the equations can be switched off, alone or together with others", and the voltage page says "most parts of the model" |
| M2 | **Fixed.** Three places name the charge of the wall and the two widths together, as `knowledge/02-electrokinetics-background/07-ionic-current-rectification.md` has it. Only the voltage page says that the effect is strongest at the lowest salt concentration, because only its own table shows it: the two currents at 150 mV differ by a factor of 6.0 at 0.05 M, 2.7 at 0.15 M, 1.4 at 0.5 M and 1.1 at 1 M |
| M3 | **Fixed.** Where a study varies the salt, the note says that an ion's colours show its concentration relative to the bulk and that the values on its bar move. On the other page one scale does serve every state, and the old sentence stays. The viewer reads from the index which of the two holds |
| M4 | **Fixed.** "The difference from the full model is the effect of this single factor. *Classical* shows the effect of the steric flux and all the corrections together." |
| M5 | **Fixed.** *No effect*, the frame of the button and of the term, and the rule beside the reason are drawn in ink. The palette is unchanged |
| M6 | **Fixed.** `pore-in-membrane` is new: the pore in its membrane, cis grounded and above, trans below with the voltage, Na⁺ and Cl⁻, and an arrow for a positive current. The sides follow PHY-09 (`V_bias` on trans, cis at 0) and the arrow NUM-24 (`ψ` = 1 in cis, so a current towards cis is positive). It is 442 px wide. At 390 px its lettering is 10.3 px, and that of the aside *ions not to scale* 8.7 px. The page links the fuller figure in the guide to meshes and the specification's table of boundaries |
| M7 | **Fixed.** "Switch off migration, the flow of the water or one of the corrections, and compare the current with that of the full model." |

## Minor

| # | Outcome |
|---|---|
| m1 | **Fixed,** all five. The first page now says how the current depends on each part, and names the ions' *share*, so that *contribution* is left to the bars |
| m2 | **Fixed.** "The current was compared with that on a mesh of 44,989 triangles in 24 of the 868 states, and differs there by less than 0.1%." The total counts every state of the page, those without a result included |
| m3 | **Fixed** in the pages and the viewer. A sentence names a part as a text would: "the momentum equation", "the salt and wall factors of the viscosity". Lists read "a, b and c". The reason for *Corrections* loses its colon and stands right under the equation, and its own words wait for the computation |
| m4 | **Added** to REV-0.1127-2, both sentences |
| m5 | **Fixed.** A speed that its digits show as zero reads *at rest*. No arrow is drawn below 0.0035 of the page's greatest speed. That share is measured: at 0 mV the fastest water at an arrow's place moves at 0.24, 0.23, 0.20 and 0.40 mm/s (0.05, 0.15, 0.5 and 1 M), of 116.9 mm/s. The step of a byte there is 0.006 mm/s, far finer. The note under the maps states the limit. **Not shown:** that this flow is round-off, as the review has it. In this model the diffusivity and the mobility have salt factors of their own, so a small flow without a voltage may be the model's. The colours therefore still show it, up to 2.7 mm/s beside the wall. Looked into since, in part: [REV-0.1127-3](../../../project/review/REV-0.1127-3.md) |
| m6 | **Fixed.** The unit stands in each map's heading, and no tick repeats it |
| m7 | **Fixed.** Axes, ticks and zero lines are drawn in `second`, 3.2 in light by calculation, and the axes are titled *Voltage, mV* and *Current, pA* |
| m8 | **Fixed.** Each figure has a narrow drawing for a page under 720 px, whose lettering is at least 10 px at 390 px. The table's headings are the values alone, and one sentence says that its currents are in pA, so that all five columns fit |
| m9 | **Fixed.** All four columns stand in sight at 390 px. The site's theme gives a table wider cells than the viewer's own rule asked for, so the component test now draws the table under the theme's rule |
| m10 | **Fixed.** A no-break space stands between a number and its unit in the viewer, in the static table and in the prose |
| m11 | **Fixed.** "The salt and wall factors of the diffusivity still affect diffusion, although steric flux is switched off." |
| m12 | **Fixed.** Both titles are grey |
| m13 | **Fixed,** as m3 |
| m14 | **Fixed.** Each page links the other in its first paragraph, and the breadcrumb starts where the title does |

## Doubts

- **"As in the full model" beside another number.** Replaced by *no resolvable difference*, and the note says that the
  two readings may then differ in their last digit.
- **No radial scale.** The note says that the distance from the axis and the height have the same scale. Decided: a
  sentence is lighter than an axis under each of three maps.
- **The speed bar's lower half.** It has a tick at 5 mm/s. Decided: a square-root bar gets the greatest round value up to a
  quarter of its first regular one, whatever the study.
- **The 0.05 M curve on the zero line.** The zero lines are dashed, and the curves that are not chosen are darker.

## Found in the states that had no shot

- *Classical:* "−1381.7 pA" broke between the *p* and the *A*. The column is wider, and a value does not break.
- *Migration off:* "0.150000 M" had six digits, because one value fills the map. Zeros past the third digit are left out.
- *Migration off:* *Velocity continuity* said that the momentum equation has no effect. Each equation now names itself.

## The capture

Each window is as tall as its page, measured first, so the footer stands where a reader sees it and no page is cut. The
round has 64 shots of the pages, in both themes at 1440 and 390 px, with the states that had none: 150 mV, *Classical*,
migration off, steric flux off, and the pages without a script in dark. The last are pages whose figure did not load:
without any script the site's theme always shows its light side.

The faults of the site's theme stay in REV-0.1127-1, which gains the height of the side navigation's entries, the title
of a phone's menu in the dark theme, and the dark footer without an edge.
