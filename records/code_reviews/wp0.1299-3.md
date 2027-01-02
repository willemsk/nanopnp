# Code review wp0.1299-3: Warm colours and an accent setting, part 2, the package's review

2027-01-02 · PR #1302, base `654ff149`, head `b349b959` · scope: `git diff 654ff149...b349b959`, items 11 to 15 of the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md)
(D2, D7, D12), against VER-45, CON-09, QR-16, WB-20, WB-21, WB-26, WB-27, WB-171, WB-172 and RUL-0.1299-1 to
RUL-0.1299-4 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's thirteen leads · status: completed. Part 1's
review is [`wp0.1299-2.md`](wp0.1299-2.md).

Checks run: the hand-written diff read whole; ten of the drawn figures, the two banners and the nine pictures looked at, and
the three figures of findings 1 and 6 also as the base draws them. The palette's contrasts were computed on the page's
grounds, and the fonts' character maps read again. With the fixes, `just docs-build`
passed, `brand.py --check` and `figures.py --check` among it, and so did `tests/tier1/plot/test_style.py`, the component
tests of `web/tests/explainers/` and the `records` tests. The print colours were read in Chromium from Material's style sheets
with the site's. No gate, no browser suite, no measure of K1, K2 or `cut`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 13 are the hunt's leads, in its order; 14 is the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/scripts/_figures/geometry.py:71`; standards axis (`docs/design/figures.md`) | In the light *structure-to-mesh*, neighbouring chains had two greys 1.09:1 apart, so the twelve chains of ClyA merged into one ring | Fixed: the chains alternate between `protein_edge` and `protein`, over 3:1 apart in both themes |
| 2 | Important | `docs/scripts/_figures/physics.py:342`; standards axis (QR-16's 4.5:1) | Two labels of the dark *correction-curves* stood at 3.87:1 | Fixed: the two curves and their labels are in `muted`, 7.2:1, and the palette's table in `figures.md` says so |
| 3 | Important | `docs/stylesheets/brand.css:41`; standards axis | A page printed from the dark theme had its titles, captions and keys in the dark theme's pale text on white | Fixed: the two text colours stand in `@media screen`, as Material's own do. Printed, they are now Material's dark text |
| 4 | Older code | `src/nanopnp/plot/style.py:95`; standards axis | Labels in the light `wall` and `cis` are 4.07:1 and 3.91:1 on the page, and were 4.29:1 and 4.12:1 on white | **Left to the author.** D7 keeps every colour that means something, and both were under 4.5:1 before. *Recommendation:* a review item, to write such a label in `ink` beside a mark in its colour, which changes no colour's value |
| 5 | Nit | `docs/javascripts/explainers/explainers.css:1134`; standards axis | On a phone, the explainers' bar of the current was a white band on the cream page | Fixed: it takes the page's ground. The docstring of `LIGHT` names both grounds. The white disks of *sweep-waves* stay: each is an outlined node that must cover what lies under it, and the README shows the figure on white |
| 6 | Nit | `docs/scripts/_figures/common.py:108`; standards axis | In the dark mesh figures the elements' edges were 1.84:1 on the protein, and its triangles were lost at the page's width | Fixed: the edges take `protein_edge`, 3.4:1 or more on each of the three domains; in the light theme it is within 1.1:1 of the colour before |
| 7 | Nit | `docs/scripts/_figures/geometry.py:29`, `workflows.py:78,84,161`; standards axis | The arrows and the line that lead from stage to stage were 1.67:1 in the light theme and 2.28:1 in the dark | Fixed: they take `second`, 4.8:1 and 3.9:1. Boxes and guides keep `scaffold`, because the text in a box carries its meaning |
| 8 | Nit | `docs/javascripts/explainers/explainers.css:22`; physics axis | The pore's body is nearer than before to the colour of *less of this ion than in the bulk* | **Refuted.** The distance is smaller, as the hunt says, but the two are not read for each other: the body is one flat colour inside a line of ink, and the ramp's tone stands only outside that line, as a halo that fades. Looked at in *voltage-sweep-still-light*. D7 gives `solid` this value |
| 9 | Important | `docs/guide/img/workbench-continuum.png`; specification axis (the plan's item 13) | The Mesh picture showed the pore as a dark block, without the protein's colour that its three alternative texts name. The picture before it was zoomed in and showed the colour, so the fault is this part's | Fixed: taken again from the same project, zoomed to the wall of the pore in the membrane, with *Edges* on |
| 10 | Nit | `changelog.d/wp0.1299.md:4`; standards axis | *No … saved file changes* stood above a bullet that says how a saved map changes | Fixed: *project file*, there and in the plan's delivered summary |
| 11 | Nit | `records/plans/standalone/wp0.1299-warm-colours-accent-setting.md:3`; standards axis | The plan says *delivered* while the hand-off lists work still due | **Refuted.** `np-implement/SKILL.md`, *Finishing*, sets that line when the last item is built, before the ship. The hand-off holds what the ship still owes, the new run of K1, K2 and `cut` among it, whose result it adds to the audit that the plan links |
| 12 | Nit | `knowledge/07-software-stack/the-characters-that-the-shipped-fonts-lack.md:20`; standards axis | No claim carried a tag | Fixed: each is `[verified]`, with its source |
| 13 | Nit | the same, `:35`; standards axis | The fallback of Newsreader left out Iowan Old Style, which comes first | Fixed |
| 14 | Nit | the same, `:28`; standards axis | The table says that Newsreader's file lacks *the raised figures*, and it holds ¹, ² and ³ | Fixed |

## Checked and found true

- **The values.** `brand.py`, `style.py`, `brand.css` and `explainers.css` hold the values of the plan's items 11 and 12, and
  the two tables of `figures.md` give the same. No colour that names an ion, a side, a term or a status moved, nor any ramp.
- **The terms' colours** are 4.54:1 or more on the page and on the explainers' box, in both themes, as `figures.md` says.
- **Nothing cool is left.** None of the replaced greys stands in the sources of the site, its scripts or its figures.
- **The other eight pictures** show what their alternative texts say.
- **The fonts' other claims** hold in the files: what JetBrains Mono lacks, and that Inter holds all that was tried.
- **The test scope (§8.2.13 N1).** This part adds and changes no test.
