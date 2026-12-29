# Review of the two explainer pages: 13 shots, `index.json`, `change.diff`
  
  Nothing is blocking. There are 9 major findings. The core route works at 1440 px: click, struck part, new current, reason. It breaks at three points:
  - reading the maps
  - reading small currents
  - reaching Migration and Advection on a phone
  
  "Code" below means I confirmed the cause in `change.diff`. The rest comes from the pixels.
  
  ## Confirmed: major
  
  **M1. The map readings show a digit the data do not hold.**
  - **Shots:** `equations-full-light` and `voltage-full-light`, the line under the maps.
  - **Evidence:** both pages show the same state (0.15 M, −150 mV, −274.3 pA, identical term currents) at the same place (r = 0, z = 0). They disagree:
  
  | | Equations page | Voltage page |
  |---|---|---|
  | Na⁺ | 0.36 M | 0.357 M |
  | Cl⁻ | 0.257 M | 0.261 M |
  | Speed | 31.9 mm/s | 32.4 mm/s |
  
  - **Cause (code):** `digits()` in `maps.mjs` uses `Math.ceil(-Math.log10(fine))`, so it prints one digit finer than the byte's step. By that formula, Cl⁻ at 0.257 has a step of 0.007 to 0.01 M.
  - **What a reader gets wrong:** they take Cl⁻ 0.257 → 0.266 (`equations-wall-light`) as an effect of the click. It is about one step of the encoding.
  - **Rule:** the function's own comment; figures.md, "a drawing that claims to show a result shows a real one".
  - **Change:** round down (`floor`), or store the probe's values more finely. Use the same number of digits for both ions.
  
  **M2. A click's effect on the maps cannot be seen.**
  - **Shots:** `equations-first-light`, `equations-full-light`, `equations-wall-light`.
  - **Evidence:** the maps start at y = 2002 on a 900 px screen (`boxes.maps`), so no map is in sight when the reader clicks. The full and wall maps look identical by eye, although the current moves by 11.8%. Nothing gives the full model's value beside the reading.
  - **What a reader gets wrong:** they conclude that the switch does nothing to the ions, or never learn that the maps changed.
  - **Rule:** Nielsen 1 (visibility of system status) and 6 (recognition rather than recall).
  - **Change:** put the full model's value beside each reading ("0.37 M, full model 0.36 M"). Offer the difference from the full model as a map choice. Move the maps above *Variable density*, *Body force* and *Corrections*, which hold no switch.
  
  **M3. The bars are too short, and the fine line hides the small ones.**
  - **Shots:** all equations shots, "What carries Na⁺ / Cl⁻".
  - **Evidence (code):** the scale is the largest term over every combination at that voltage. In the full model the largest bar (−462.4 pA) is about 35 px long. The same value is about three times longer in `voltage-full-light`. Advection (−14.6 pA) and three of the four Cl⁻ bars vanish under the black line. In the full model that line only repeats the bar's end.
  - **What a reader gets wrong:** they see a black tick and cannot tell sign, size or colour. They may read the tick as the bar.
  - **Change:** hide the line while the full model is shown. Draw it above and below the bar rather than across it. Scale to the full model and the states one click away, and mark a bar that runs past the end.
  
  **M4. "What carries" claims more than the numbers say.**
  - **Shots:** all desktop shots and `phone-full-light`, the side panel and its note.
  - **Evidence:** the page shows Cl⁻ as diffusion −157.8 pA and migration only 12.6 pA. The note says "Each is a mean from z = −1.1 to 1.1 nm". `profile.mjs` itself says that "a term's own current changes from height to height; their sum, the ion's, does not". The reader is not told this.
  - **What a reader gets wrong:** they learn that diffusion carries Cl⁻ through the whole pore and that the field hardly moves it.
  - **Change:** say "In the narrow part of the pore. At other heights the split differs, but the sum does not." Rename the headings *Na⁺ current* and *Cl⁻ current*. "What carries…" is also a clause (WB-127).
  
  **M5. The ion colour bars and readings do not share a unit on the voltage page, and no bar says it is not linear.**
  - **Shots:** `voltage-full-{light,dark}`, `tablet-voltage-light`; scale type on all shots.
  - **Evidence:** the bar reads "0.00083× · 1 · 53×" and the reading under it "0.357 M". The page never says "times what". The ion bars are logarithmic to each side of the bulk value, and the speed bar is a square root (0, 25, 98). Only the middle number hints at either.
  - **What a reader gets wrong:** they cannot place 0.357 M on the bar. They read half the bar's length as half the value.
  - **Change:** label the bar in M for the chosen salt, or write "× bulk" and add "2.4 × bulk" to the reading. Add one or two more ticks, or say in the note that the steps are not even.
  
  **M6. With the flow off, the page still says that the force is applied.**
  - **Shot:** `equations-flow-light`.
  - **Evidence:**
    - Under the struck Momentum equation stands "The solve applies this force here: Body force."
    - "Inertia… stays as it is in the base case" also remains.
    - The *Body force* and *Variable density* equations stay in full black.
    - `physics.flow` governs all of these (`src/nanopnp/io/switches.py`, lines 74 to 86).
  - **What a reader gets wrong:** they think the body force still acts on water that is at rest.
  - **Change:** grey those equations as idle and replace the notes with "Has no effect while Momentum is off."
  
  **M7. The symbols and the names "salt" and "wall" are never explained.**
  - **Shots:** all equations shots.
  - **Evidence:**
    - The only key is in *Corrections*, at the bottom. It speaks of the "bulk part" and "wall part", while the button says "salt".
    - The headline says "Without Diffusivity (wall) and Mobility (wall)". Both buttons say only "wall", and nothing links D to diffusivity or μ to mobility.
    - φ, c, J, u, σ, η and ϱ have no definition.
  - **What a reader gets wrong:** the intended first-time reader cannot tell which part the headline names or what "salt" switches.
  - **Rule:** Nielsen 2 (match with the real world) and 6.
  - **Change:** define salt and wall in one line above the equations: "salt: the effect of concentration; wall: the effect of a nearby wall". Use "salt" rather than "bulk" in the *Corrections* note. Name the symbols under each equation, and give each small button its full name as a tooltip.
  
  **M8. The refusal is in the program's words.**
  - **Shot:** `equations-refused-light`.
  - **Evidence:** "The packing fraction gate fails: packing fraction Phi = 1.04 at r = 2.107 nm, z = 0.393 nm." It gives no limit, "gate" is jargon and "Phi" is spelled out. Two amber rings on each map mark the place, and nothing says what they are.
  - **What a reader gets wrong:** they learn neither what was wrong nor that the rings show where.
  - **Rule:** WB-81; Nielsen 9 (help users recover from errors).
  - **Change:** "The ions would fill 104% of the space at the ringed place. The limit is 100%." Confirm the limit from the gate first. Keep the raw text in the data.
  
  **M9. On a phone, two of the four flux terms are out of sight.**
  - **Shot:** `phone-full-light`, Nernst–Planck.
  - **Evidence:** the line fades out at "+ zᵢ μ". The *Migration* button is not visible, and only a corner of *Advection* shows. Both stand in the current panel below, with no way to press them there.
  - **What a reader gets wrong:** they think that diffusion and steric flux are all that can be tried.
  - **Rule:** Nielsen 1 and 6; WCAG 1.4.10 is arguable, since an equation may count as two-dimensional content.
  - **Change:** break the flux after each term on a narrow page. Failing that, make the term names in the current panel switch the terms too.
  
  ## Confirmed: minor
  
  **Wording**
  1. **`equations-full-light`, held parts.** "Inertia: the model can switch it. Here it stays as it is in the base case." does not say whether it is on. The same holds for *Variable density* and *Body force*. Write "Always on here."
  2. **`equations-full-light`, Poisson.** "Poisson: it is the main part of its equation" makes no sense, because Poisson is the equation. Write "Poisson cannot be switched off."
  3. **`equations-flow-light`.** "Viscosity (salt) and Viscosity (wall): it changes nothing" has the wrong number. Use "They change". *Variable density and Density (salt)* has the same fault.
  4. **`equations-wall-light`, the reason box.** "by the share that its like slows their diffusion" cannot be followed. Write "Near the wall, one factor slows the ions' drift and another slows their diffusion equally."
  5. **Headings worded as clauses or longer than their job (WB-127).**
     - *A check refused it* → *Refused result*
     - *The numbers as a table* → *Numbers*
     - *Why more than one part is off* → *Reason*
     - *The base case* → *Base case*
  6. **`voltage-full-light`, two names for one thing.** The title and lead say voltage and salt, while the controls say *Bias* and *Concentration*. The salt (NaCl) is never named.
  7. **All shots, sign and sides.** Nothing says what a negative current means, what cis and trans are, or on which side the voltage is applied.
  8. **`equations-wall-light`.** "11.8% larger" for −306.5 against −274.3 is ambiguous for negative numbers. Write "11.8% stronger".
  9. **`equations-text-light`, the *Compared* column.** It repeats "than the full model's" in every filled row. "+0.8%" and "−1.3%" would do, defined as change in size.
  
  **State shown inconsistently**
  
  10. **`equations-flow-light`.** Advection is struck out and "off" in the panel, but only greyed and not struck in the equation. In `equations-text-light` the panel says "off" and the table says "none". Use one word and one look for each state.
  11. **`equations-refused-light`, buttons under a struck term.** *salt* and *wall* under the struck *Steric flux* look fully on.
  12. **`equations-refused-light`, the ways out.**
      - "Turn Migration off, 0.0 pA" is offered first, although nothing moves in that state. Put it last or leave it out.
      - The missing values are drawn as "–", which reads as a minus sign in a column of signed numbers.
      - The notes still say that grey marks the body and invite pointing at the empty maps.
  13. **`equations-flow-light` and `equations-refused-light`, strikes.** The line runs along the fraction bar of βᵢ and through the minus signs, so the struck formula is hard to read. Use a diagonal line, or grey alone for whole equations.
  14. **`equations-text-light`, *Reproduce this state*.** It prints 13 term names, and the change is the one that is absent. Add a comment line, "# Advection removed". The list also names *Dielectric-gradient force*, which the page never mentions.
  
  **Maps**
  
  15. **Ion map, all shots.** Nothing says that the left half is Na⁺ and the right half Cl⁻ of the same round pore. A reader may think that the ions separate left and right. Add that sentence to the note.
  16. **Potential map, all shots.** The note says that grey is the body and the membrane, but this map has no grey. Add "The potential is also drawn inside them."
  17. **Velocity map, all shots (code).** Arrows are never shorter than 30% of full length, so slow water looks lively. Say that colour gives the speed and arrows only the direction.
  18. **Velocity reading, all desktop shots.** "31.9 mm/s" and "towards trans" stand about 100 px apart and read as two items (`justify-content: space-around`).
  19. **Probe.** The box asks for r and z, but no axis is named z and no scale of r exists. A value out of range is silently clamped while the box keeps what was typed (code).
  20. **Cross on a light map.** It is almost invisible in `equations-flow-light` and `equations-refused-light` (white on white with a thin halo).
  21. **Colour-bar outlines and zero lines.** I calculate 2.0:1 in the light theme and 2.8:1 in the dark one, from the palette's `scaffold`. The target is 3:1 (WB-24, WB-26; WCAG 1.4.11). `index.json` does not measure them.
  
  **Curve (`voltage-full-*`, `tablet-voltage-light`)**
  
  22. The vertical axis has no name; add *Current*. Every tick repeats its unit, while figures.md puts the unit on the last tick alone.
  23. Nothing shows that the points can be clicked.
  24. On the tablet the axis text grows to about 19 px, larger than the page's own text.
  
  **Layout**
  
  25. **Side column (code and `boxes.side`).** It sticks 120 px from the top and is 799 px tall when refused and 680 px with a reason. At 900 px the refused column's end is cut off, and at 768 px the wall state's is too, until the equations end. The "Illustration, not a prediction" label is what gets cut. Put it higher.
  26. **`equations-wall-light` against `equations-full-light`.** The reason box pushes the bars down by about 150 px at the click, so the reader loses the bar being watched. Put the box under the bars.
  27. **Crowding.** The Diffusion reason touches its brace. The map note sits against the input row. In `phone-wall-light` the *Why…* button touches the ion currents.
  28. **Alignment.** *Velocity continuity* and *Body force* start at different left edges (about 568 and 500 px), so the second column looks accidental.
  29. **figures.md.** The Palette section does not list the maps' own colours (`water`, `less`, the deep ends). They are set only in `explainers.css`.
  
  ## WCAG measurements in `index.json`
  - **Explainers:** no contrast, focus-ring or target failure is recorded for any explainer element. SVG text is `unmeasured`.
  - **The site's own theme:**
    - Contrast: the nav title is 4.42 against 4.5 (`#6d6d6d` on `#ededed`).
    - Focus rings: 1.0 on the header, 2.39 on the footer links, 1.06 to 2.68 on the footer credit.
    - Targets under 24 px: breadcrumbs at 37.7 × 16 and 46.2 × 16, tabs at 18.2 high. The footer credit is `inline` and so excepted by 2.5.8.
  
  ## Doubts
  - **Clause identifiers (PHY-03, NUM-04) beside each title.** WB-80 allows them in documentation, and ruling RUL-0.1127-2 asks for the clause's link, so I do not count them as a breach. They are grey and look like codes rather than links. *Specification* as the link text would serve this reader better.
  - **The build string** "0.9.1.dev53+g85d7bca49.d20261228" may be part of the trial data. If it is not, shorten it.
  - **Term sums.** The Na⁺ terms add to −129.4 pA against −129.2 pA shown. The gap may be the mean over the band or a stabilisation part. The page says nothing.
  - **Fixed Diffusion with its reason** is the author's ruling, so I did not question it.
  
  ## Not checked
  - Hover, focus, keyboard order, the loading state, the Copy button and screen-reader output: these are stills.
  - +150 mV, *Classical*, Migration off, other salts and other voltages. No shot shows them.
  - Dark versions of the flow, refused, table, phone and tablet states, and the voltage page on a phone.
  - The foot of `equations-text-light`, which is cut off before the Copy button and the base case.
  - The physics of the equations against the specification.
  - Workbench rules that do not apply here: tree guides (WB-83, WB-160), form resets (WB-82), zoom and legend clicks (WB-85), §8.2.17 S6 links and "later phase" banners. CON-09's renderer clause: the diff adds only plain modules and KaTeX, and I did not check licences.
  
  Files:
  - /home/user/nanopnp/.git/wp0.1127/screens/part4/index.json
  - /home/user/nanopnp/.git/wp0.1127/screens/part4/change.diff
  - /home/user/nanopnp/docs/design/figures.md
  - /home/user/nanopnp/docs/explainers/equations.yaml
  - /home/user/nanopnp/src/nanopnp/physics/equations.py (lines 383 to 391, the force note)
  - /home/user/nanopnp/src/nanopnp/numerics/gates.py (line 67, the refusal text)
