# The explainers' screen review: outcomes

28 December 2026. What became of each finding of the [`gui-reviewer`'s review](review.md) of round 1's screens
(WP0.1127 item 19). All nine major findings are confirmed. Eight are fixed whole, and M2 but for a map of the change.
Every ruling stands, and no finding asks to change one. Pixels are of the 1440 px page.

## Major

| # | Outcome |
|---|---|
| M1 | **Fixed.** A reading keeps the digits that its byte holds: half a step to the next byte is at most one of the last digit. Both pages now read 0.36 M, 0.26 M and 32 mm/s for that state. At its 3,444 points of water the two pages' readings are the same or one apart in the last digit but for at most 19 points of a quantity, where they are two apart, and the note under the maps says that the last digit can be off by one. Rounding by the whole step, as proposed, would have left Na⁺ one digit (0.4 M). Each ion keeps its own digits, since a small value holds finer ones |
| M2 | **Fixed, but for a map of the change.** The full model's value stands under each reading, or *as in the full model* where the two bytes' margins meet. The maps begin at 1,666 px in place of 2,002, because the equations without a switch follow them, and a button beside the current leads there. No map of the change: for seven of the eleven clicks at −150 mV at least 92% of the points of each ion move by one step of their byte or less, so it would mostly show the encoding. Finer maps need another computation |
| M3 | **Fixed.** The track spans the full model and each state one press from it, and starts at its lowest value in place of being even about zero. The full model's largest bar is 94 px long, from 35. The full model stands as ticks above and below the bar, and only once a part is off. A current too small for a length keeps 2 px of its colour on its side of the zero. A bar past the scale ends in a point |
| M4 | **Fixed.** The headings are *Na⁺ current* and *Cl⁻ current*, and the note says that the terms differ at other heights and only their sum does not. It says *inside the membrane* and not *in the narrow part*, because the band is set about the middle of the membrane whatever the pore |
| M5 | **Fixed.** Both pages label the ions' bars in M at the present salt, with the bulk's value and a power of ten to each side at their own places, and the note says that the bar is logarithmic. The speed's bar has two more values and its scale is named |
| M6 | **Fixed.** An equation that needs one which is off is grey, and says "No effect while Momentum is off." in place of its notes |
| M7 | **Fixed.** A line above the equations says what *salt* and *wall* stand for. Each symbol is explained under the first equation that writes it, from the program's own table. A small button gives its whole name as a tooltip. The note on the corrections says that the salt factor is the bulk part |
| M8 | **Fixed.** "The ions would take up 104.3% of the space at one place, and the limit is 100%. The rings on the maps mark the place: r = 2.1 nm, z = 0.4 nm." The limit is read from the gate (`PACKING_LIMIT`, PHY-06). Positivity and the two current routes have such words too. The solver's own stand behind *Solver's message* |
| M9 | **Fixed.** On a page under 700 px each part of the flux has a line of its own, so all four and their buttons are in sight at 390 px |

## Minor

| # | Outcome |
|---|---|
| 1, 2, 3 | Fixed: "Inertia: always on here.", "Poisson: this equation is always solved.", "Viscosity (salt) and Viscosity (wall): no effect while Momentum is off." |
| 4 | **Right, and held back** (REV-0.1127-2): the words are the study file's, whose digest guards the computation that is running |
| 5 | Fixed: *Refused result*, *Numbers*, *Reason*, *Base case* |
| 6 | Fixed: *Voltage* and *Salt concentration*. That the salt is NaCl is for the page's prose (item 20) |
| 7 | Fixed in part: "towards trans" stands beside the current. What cis and trans are, and on which side the voltage is applied, is for the page's prose (item 20) |
| 8, 9 | Fixed: "11.8% stronger", and "+0.8%" under *Change in size* |
| 10 | Fixed: a part that the reader switched off is struck, one without effect is grey, and both read "off" |
| 11 | Fixed: the factors of a part that is off are grey there |
| 12 | Fixed: a state in which nothing moves is no way on unless it is the only one, the missing values are left out, and so are the notes and the probe |
| 13 | Fixed: the line is aslant, and an equation that is off as a whole is grey under a struck title |
| 14 | Fixed: "terms:  # without Advection". The list is the model's own, so it names every term |
| 15, 16, 17 | Fixed in the maps' notes |
| 18, 19, 20 | Fixed: one line for the speed and its direction; both coordinates are named, *z* stands on its scale, and the probe goes to the place that it reads and writes that back; the cross is ink over paper |
| 21 | Fixed: the outlines, axes and zero lines have the colour of a control's edge, 4.0 in the light theme and 5.3 in the dark one |
| 22, 23, 24 | Fixed: *Current, pA*; whole numbers with the unit once; "Press a point to go to it."; the curve is drawn at its own width, so its lettering has one size on every page |
| 25, 26 | Fixed: the refused column is 523 px tall, from 799, because the shares leave it; the label stands above the reason, and the reason under the bars |
| 27, 28, 29 | Fixed: more room; the equations after the maps stand in columns; `figures.md` lists the maps' colours |

## Measurements and doubts

- **The site's own theme,** focus rings on the header and the footer, the tabs' and the breadcrumbs' size and one title:
  older code, so REV-0.1127-1.
- **Clause identifiers** stay, as RUL-0.1127-2 has it, underlined now so that they read as links.
- **The build string** loses its commit on the page. The index keeps it.
- **The sums** agree: the four terms of Na⁺ add up to −129.249 pA, which is its current. The 0.2 pA is the rounding of
  four numbers to a tenth.
- **A solve that did not converge** is new since the review. It has a title and words of its own, *Unfinished solve*, and
  no ring, since no check failed.
