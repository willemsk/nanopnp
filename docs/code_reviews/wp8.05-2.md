# Code review wp8.05-2: the shared views

2026-12-08 · PR #787, head `0315604` on base `a42e41a` · scope: the package's diff, `git diff a42e41a...0315604`
(34 commits, 87 files), against the plan [`docs/plans/phase-8/wp8.05-the-shared-views.md`](../plans/phase-8/wp8.05-the-shared-views.md),
VER-103 (a) to (i), QR-13, QR-16, CON-07, CON-09, IF-09, ADR-004's *Plugins* and *Renderers*, WB-22, WB-26, WB-57,
WB-65, WB-74, RUL-8.05-1, RUL-8.05-2 and REV-8.05-1 to REV-8.05-3 · reviewer: `np-reviewer`, Opus 5.5 at high
effort, with the session's `/code-review` hunt (13 findings) as input · status: completed. [The first
report](wp8.05.md) is the plan's review.

Checks run: `uv run just web` after the fixes (Biome, `tsc --noEmit`, the host's, the plugins' and the example's
builds), its list of bundled packages the same 35 as before, with `@lumino/widgets`' style sheet now counted by
its own module; `uv run pytest` over `test_gui_scenes.py`, `test_gui_views_map.py`, `test_gui_views_linked.py` and
`test_gui_views_others.py` (18 passed), and over `test_gui_plugins.py`, `test_analysis.py` and `test_gui_screens.py`
(172 passed), each with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by `NANOPNP_CHROMIUM`. No
benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 13 are the hunt's findings, in its order; 14 to 16 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/plugins/views/map/view.ts:615` | Axis 2 (D5, D7: "a click picks or moves a chosen mark"; the code's own comment, a mark "a click chose"). A drag's start set `chosen` and its end left it, so the next ordinary click after a drag wrote a `cut` or `vertex` move to the clicked point instead of picking. Confirmed by reading `gestures.ts`: a press without a move is the drag's start and cancel, the only way a pointer chooses | Fixed (`9c7c335`): a completed drag clears `chosen` and `target`; a press without a move still chooses |
| 2 | Important | `web/plugins/views/plot/view.ts:414` | Axis 2 (RUL-8.05-1; D6). The plot ignored `moving(cut, null)`, so a drag cancelled by the browser, or released and refused by the server, left the plot along a position the server never stored, since no topic fired. Confirmed | Fixed (`9c7c335`): the end of a followed cut's drag reads the plot with no extra parameter, where the cut stands; after a written release this is a second read of the same, which the one-in-flight source merges |
| 3 | Important | `src/nanopnp/gui/workbench/scenes.py:522` | Axis 2 (the plan's In brief: "the map draws every picture today's screens draw there"; D4). `from_plane` dropped a role line's `colour`, so the Conditions plane's boundary groups all drew in one ink with no key; it also drops a domain's `fill`, a mesh's `focus` (the picked material) and `outlined` (the quality band). Confirmed | Fixed in part (`9c7c335`): a `lines` layer carries `colour`, `from_plane` keeps it, `draw.ts` draws it, `scenes.d.ts` and the changelog say so. Left to the author: the fill, the focus, the band, and a key naming each line by its colour in the map's column, a change of the interface and the furniture beyond a small edit. Recommendation: WP8.06, which first shows Conditions in the map, carries `focus` and `outlined` on `CellsLayer`, `fill` on `RegionsLayer` and the lines' key; until then `from_plane` refuses a mesh layer with a focus or a band, as it refuses a picture without its grid, so a map never silently drops them |
| 4 | Important | `src/nanopnp/gui/workbench/scenes.py:604` | Axis 2 (D3: every text the server's, in the user's style). `analysis.field_map`'s picture sent `unit: "no unit"` for a unitless quantity, which the map wrote as `0.5 no unit` and `Density (no unit)`. Confirmed | Fixed (`9c7c335`): `analysis.py` sends `""`, and `plane.js` writes its own placeholder in its key, so today's view reads as before |
| 5 | Important | `web/plugins/views/plot/view.ts:321` | Axis 1. The draw queue had no `catch`: one rejected `Plotly.react` left the chain rejected, every later draw skipped and the view frozen with no message; a first-draw failure rejected the mount. Confirmed | Fixed (`9c7c335`): the chain reports a refused drawing through `views.refused` and stays resolved |
| 6 | Important | `web/build.mjs:130` | Axis 1 (CON-09). D9 puts the guard after the builds, but a refusal then left the refused bundle in `static/`, which the sdist and the wheel carry; and `rendered()` skipped a style sheet's module, whose `renderedLength` is 0, so a CSS-only package would ship unchecked (`@lumino/widgets`' sheet is counted today only through its script). Confirmed, the second by the build's own module listing | Fixed (`9c7c335`): a refusal removes the built folder before it throws; a `.css` module and an asset's original files count towards the guard. The list of bundled packages is unchanged |
| 7 | Nit | `web/plugins/views/map/view.ts:802` | Axis 1. `setRange` wrote the bar's old ends over a typed end still awaiting its read. Confirmed | Fixed (`9c7c335`): a typed end is kept, the bar's used only where none is typed |
| 8 | Nit | `web/plugins/views/map/view.ts:571` | Axis 2 (the strip's *Probe* and *Cut*: "a click places one"). A click on a cut's line or a vertex in those modes chose the mark and placed nothing. Confirmed | Fixed (`9c7c335`): every mode but none pressed hits the plane; a mark is dragged with no mode pressed |
| 9 | Nit | `src/nanopnp/gui/workbench/scenes.py:680` | Axis 3 (a plausible wrong answer). A finite `numpy.float32` probe value, not a `float`, became None beside its text. Confirmed | Fixed (`9c7c335`): any real number but a bool is converted to `float` and kept where finite |
| 10 | Nit | `src/nanopnp/gui/workbench/scenes.py:264` | Axis 3 (the plan: "a head with NaN is refused"). `PlotScene` allows the chart's own fields unchecked, so a NaN in a series' `x` or a rule's `x` passed and failed later as a 500 from the JSON response. Confirmed | Fixed (`9c7c335`): `plot` refuses a number that is not finite anywhere in the chart, naming its path, as `_checked` does |
| 11 | Nit | `web/plugins/views/molecule/view.ts:192` | Axis 1. A failed scene's blob addresses were never revoked, and a show queued behind a closed view built a new viewer that nothing disposed. Confirmed | Fixed (`9c7c335`): every file read settles, a failure revokes the addresses it made, and a closed view builds, loads and reports nothing more |
| 12 | Nit | `web/plugins/views/map/draw.ts:196` | Axis 1. A category outside the palette was baked with the light canvas at `setScene`, and `restyle` left it. Confirmed by reading; `plane.py`'s palettes cover every material, so only another plugin's scene meets it | Fixed (`9c7c335`): `restyle` sets a category's colours, so they follow the theme |
| 13 | Nit | `tests/tier1/test_gui_scenes.py:1` | Axis 1 (§8.4.2: identifiers live in test names and commit messages, not prose). Also `tests/tier1/gui_views.py:1`, and VER-, WB-, RUL- and ADR- pointers in seven of the views' TypeScript comments. Confirmed. A test module's docstring naming the VER its tests hold follows 104 of the 149 Tier 1 modules and is left | Fixed (`9c7c335`) |
| 14 | Nit | `web/plugins/views/plot/view.ts:88` | Axis 2 (WB-57; VER-103 (f): a square-root axis ticked in its own units). A tick the scene gives was written in two figures, so a given 0.125 would be labelled 0.13 at the root of 0.125. Today's ticks (`SQRT_TICKS_M`) have two figures at most. Confirmed by reading | Fixed (`9c7c335`): a given tick is written as it is; the page's own keep two figures |
| 15 | Medium | `tests/tier1/test_gui_scenes.py:188`, `tests/tier1/test_gui_plugins.py:236` | Axis 1 (§8.2.13 N1). `test_scenes_each_material_is_named_inside_its_own_elements_away_from_the_others` tests where a GUI label stands, and `test_ver101_the_examples_command_opens_the_shared_plot_over_its_own_read` the example's wiring to the shared plot, whose values VER-103 (f) covers; neither is physics, numerics, a core mechanism or a guard, nor a VER-101 assertion. Confirmed | Dropped (`b0ed665`), with the fixture's plot reads |
| 16 | Doubt | `examples/plugin/nanopnp_example_plugin/__init__.py:9` | Axis 2 (the plan's outcome of items 2 to 7 leaves it to this review; §5.5). The example, which an outside author copies, imports `nanopnp.gui.web.chart` and `nanopnp.core.scaling.debye_length_nm`. `scenes.plot` takes a `Chart`, so a plugin cannot build a plot scene without importing today's shell's module, which WP8.13 may move; and which names join the plugin interface, version 0, is the author's to rule | Left to the author. Recommendation: `nanopnp.gui.workbench.scenes` re-exports `Axis`, `Band`, `Chart`, `Panel`, `Rule` and `Series`, so the interface is one module and the example and the guide import from it; the example keeps `debye_length_nm`, a library function any Python caller may use before v1.0 |

The fix commit is `9c7c335` (findings 1 to 14, 3 in part), the tests' `b0ed665` (15). This report is its own
commit. Open: 3's remainder and 16, for the author.

## Checked and found true

- **The physics axis.** No form, flux, boundary condition, gate or tolerance changes. The map's values are
  `field_values`' nodes on `subdivided`'s linear triangles, scaled once by `display_of`'s factor; the bar is
  `map_scale` over every node; the twelve contour levels are `low + (i + 0.5)(high − low)/12`. A probe's value is
  the gallery's `field_at` in float64 through JSON, and float32 carries only what is drawn; VER-103 (c) and (f)
  compare at 10⁻¹² of the largest nodal magnitude and of the cutline's scale. A signed field's map follows
  `charge_colours` as `tools.py` reads it today.
- **What the tests could pass for.** (b) counts the page's triangles against `subdivided` over the run's own
  cells, (c) the page's held value against a call of `field_at` of its own, (d) the plot's trace against
  `axial_cutline` at the dragged place while the pointer is down, (i) pixels nearer the dark table than the
  light. The table test compares the page's cells with a fresh read and with the trace, which (f)'s first test
  ties to `axial_cutline`.
- **RUL-8.05-1.** One read in flight with the newest waiting (`source.ts`); the release writes; arrows and a typed
  value write each step; a plot mounted mid-drag reads at `movingAt`. After 2's fix the plot ends where the cut
  stands on every path.
- **CON-07, CON-09.** vtk.js 38.2.13 (BSD-3), plotly.js-dist-min 4.3.1 (MIT) and lucide-static 1.89.0 (ISC) are
  pinned, each text kept; spark-md5's `(WTFPL OR MIT)` passes by its MIT side; Mol* and KaTeX are copied
  unmodified from the vendored files with their licences; the front end ships prebuilt.
- **The layering.** `scenes.py` imports `gui/web`'s NiceGUI-free modules alone (`analysis`, `plane` and `chart` by
  annotation) and no backend; `interface.py` takes `numbers.shown`.
- **The open items.** REV-8.05-1 is fixed by the *Material names* layer, which today's view leaves out of its
  drawing and key; REV-8.05-2 is deferred to WP8.07 by the author's ruling; REV-8.05-3 stays open with its
  recommendation for WP8.06.
- **The TypeScript's pointers.** The views' comments keep the plan's decision labels (D1 to D12), as `web/src`
  keeps its own.
