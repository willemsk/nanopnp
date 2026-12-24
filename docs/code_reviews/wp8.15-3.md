# Code review wp8.15-3: the performance package, part 2, what the page draws and holds

2026-12-24 · PR #1050 (`claude/optimistic-wright-2ey92v-part2`), part 2 of the stack #1049, #1050, #1052, base
`b6348cdf`, head `8ecfe170` · scope: `git diff b6348cdf...8ecfe170`, against items 8 to 11 of
[the plan](../plans/phase-8/wp8.15-the-performance-package.md) (D3, D4, D5), VER-124 (g) to (j), RUL-8.15-2, WB-146,
RUL-p986-1, the phase plan's criterion 6 and `.claude/rules/{tests,user-docs,internal-docs}.md` · reviewer:
`np-reviewer`, Opus 5.6; the `/code-review` hunt gave six leads, all confirmed · status: completed.

Checks run: the drawing, the shared stage, the revolution, the workspace's budget and the plugin interface read whole,
the molecule and the map's view where they changed or call the drawing; each lead traced through vtk.js 38.2.13's
render window and renderer and the vendored Mol*'s start. Tests run after the fixes: the component files
`views/map`, `views/revolved`, `views/molecule`, `frame/graphics` and `suites/meso`, and of `views/linked` the tests of
linked views; the browser files `views/test_gui_views_map.py`, `views/test_gui_views_others.py` and
`frame/test_gui_frame.py`, with the Chromium installed here named by `NANOPNP_CHROMIUM`: all passed. Each of the six new
tests fails on the reviewed source. No gate, no whole tier or browser suite, no benchmark, no `--nightly`. Criterion 6
was not measured: its marks are part 3's.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/plugins/views/map/draw.ts:592`; physics axis (a value drawn at the wrong place). The hunt's lead 1 | Confirmed. A grid whose cells differ in size was stretched evenly over its rectangle, so its colours disagreed with `Grid.at` and with the contract, "`r` and `z` its edges". Only a plugin's own grid has such cells | Fixed: along an axis with an edge more than a hundredth of a cell from its even place, the rectangle is cut at every edge, each cut with its own texture coordinate. Even cells keep one rectangle. Written into VER-124 (h) |
| 2 | Important | `web/plugins/views/stage.ts:198`; specification axis (D5). The hunt's lead 2 | Confirmed. vtk.js renders the picture in a later task, on a window that `rest` may have deleted; the promise then never settles and *Save PNG* stays dead | Fixed: the drawing is rendered and its canvas read in one task, as `read` does, so nothing can come between them. A context already taken is refused with words |
| 3 | Important | `web/plugins/views/stage.ts:226`; specification axis (D5, item 10's *As built*). The hunt's lead 3 | Confirmed. The wait was counted from the loss, so every other context was remade at once | Fixed: it is counted from the time the last context was made. Written into VER-124 (j) |
| 4 | Important | `web/plugins/views/molecule/view.ts:832`; specification axis (WB-146, "no view stays blank"). The hunt's lead 4 | Confirmed, by another path than the lead's: Mol* does not raise to its caller where it gets no context, it stands without a canvas, and the view took that for a viewer | Fixed: a viewer with no canvas is let go and refused with words. The scene and the camera are held, and the next show or read builds again and clears the refusal. Written into VER-124 (j) |
| 5 | Important | `web/plugins/views/stage.ts:158`; specification axis (WB-146). The hunt's lead 5 | Confirmed. A revolution, or a map with no grid, failed later still, at its first frame, with no refusal | Fixed: `wake` asks for the context first. A wake that fails gives back what it began, and the next show or the next scene of a shown view wakes it again and clears the refusal |
| 6 | Important | `web/plugins/views/revolved/view.ts:111`; specification axis (D5, "its camera kept"). The hunt's lead 6 | Confirmed | Fixed: a fit asked for with no part drawn or shown stays due until one is. *Fit* pressed with every part hidden waits too, where it moved the camera to the origin |
| 7 | Minor | `web/plugins/views/stage.ts:176`; specification axis | Confirmed while testing finding 3. The browser says that it took a context in a later event; a frame drawn before it made vtk.js raise an error that nothing caught | Fixed: a drawing whose context is gone draws nothing |
| 8 | Minor | `web/plugins/views/stage.ts:226`; specification axis (D5) | Confirmed by reading. A view hidden during the 2 s wait was woken while hidden, and took a context that a shown view may need | Fixed: the wait's end wakes a shown view alone. It has no test of its own |
| 9 | Minor | `web/tests/views/molecule.test.ts:128`, `:141`; standards axis (`tests.md`, *Tag a slow component test*) | Confirmed. Three of the new tests take 4.3, 7.2 and 5.2 s and had no `ci` tag | Fixed: tagged |
| 10 | Minor | `web/plugins/views/map/draw.ts:3`, `map/view.ts:3`, `revolved/view.ts:2`, `molecule/view.ts:3`; standards axis (prose in code) | Confirmed. Three headers still said that the canvas or the viewer is made once, and one line was twice the others' length | Fixed |

Nothing is left to the author. D4 still says that a grid is one rectangle: item 9's *As built* may take finding 1's
exception with part 3's records.

## Checked and found true

- **What a drawing keeps (D3, VER-124 (g)).** A layer is kept by its description, its height, whether its bar stands,
  and the identity of each array its build read. What `restyle` reads instead is compared by its own list: the table,
  the span, the canvas's colour, the theme and the focus. `decodeArrays` prefers the array of the same name, so
  equal arrays do not exchange places.
- **What it deletes.** Each object of a dropped layer is deleted, and `Stage.drop` removes the actor's OpenGL node at
  once, which frees its buffers with no render.
- **The isolines.** The rule for a crossing, the vertex case and the interpolation are those of the code before; the
  buffer grows before a triangle is written, by at most six numbers.
- **The image (D4, (h)).** Its rows, its flip, the blank cell's colour and the tiles' offsets are right in both themes;
  the test's six different values fail a mirrored or turned image.
- **The budget (D5, (i)).** A visible view is never rested. The pass runs after each layout change and each mount, and
  each way of showing a dock view ends in `wake`. A view outside the dock, in a dialog or a bottom tab, is mounted only
  while it is shown, so it needs no wake.
- **The molecule's turns.** A rest, a wake and a scene take their places in one queue. A rest undone before its turn
  gives nothing up, and a scene read meanwhile is held, the newest alone.
- **The plugin interface.** `rest` and `wake` are optional, the two copies of `workbench-api.d.ts` are the same, the
  guide says what the workbench does, and the version stays 0 (RUL-8.15-2).
- **Tests.** Each new test guards a mechanism that VER-124 names, within the test scope. None was dropped.
