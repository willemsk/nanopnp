---
type: Software
title: A picture of the window copied by SnapDOM
description: How faithful the workbench's picture of its window is. SnapDOM copies the page through an SVG foreignObject, and each WebGL view draws its canvas afresh and reads it in the same task, so the picture differs from the browser's screenshot in under 0.1 % of the window's pixels where text is antialiased in greyscale, none of them inside a view's canvas; a picture takes 0.3 to 0.7 s at 1440 x 900.
tags:
- workbench
- front-end
- webgl
sources:
- id: snapdom
  resource: https://github.com/zumerlab/snapdom
  title: SnapDOM, its README and its type declarations (3.11.0)
- id: ver-103
  resource: specification/07-verification/02-tier-1.md
  title: SPECIFICATION.md VER-103 (y), the window's picture
generated:
  by: claude-code/0.8.0-alpha.16
  at: '2026-12-21T00:00:00Z'
verified:
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_y_the_windows_picture_holds_each_webgl_view_as_the_screen_shows_it
  at: '2026-12-22T00:00:00Z'
---

## A picture of the window copied by SnapDOM

The plugin interface's `picture()` copies the page with SnapDOM (`@zumer/snapdom`, MIT, no runtime
dependencies), which clones the page, inlines its styles and fonts, and draws the clone through an
SVG `foreignObject`. A WebGL canvas that keeps no drawing buffer, as vtk.js's, reads blank once the
browser has shown its frame, so each such view gives the host `drawings()`: the canvas drawn afresh
and read with `toDataURL` in the same task, put in the copy at the canvas's box through SnapDOM's
`resolveNode` hook. Mol* keeps its drawing buffer by default, so SnapDOM reads the molecule's
canvas as it stands.

### How faithful the picture is **[verified][^window-picture]** {#how-faithful-the-picture-is}

Measured 21 December 2026 in headless Chromium under SwiftShader, at 1440 x 900 and a device pixel
ratio of 1, on the workbench in the state `solved` with the gallery's views, each picture against
Playwright's screenshot taken just before it, in the light and the dark theme:

| Shown | Pixels differing by more than 16 of 255 | Of them, inside a view's canvas | Time for the picture |
|---|---|---|---|
| The potential's map | 0.74 % | none | 0.61 to 0.63 s |
| The potential turned in 3D | 0.85 % | none | 0.65 to 0.67 s |
| The molecule | 0.85 % | none | 0.29 to 0.34 s |
| The plot along the cut | 0.85 % | no canvas | 0.30 to 0.32 s |

The differing pixels lay in the scrollbars, in one pane title's ellipsis, and in a pane footer drawn
about 15 px higher in the copy. Until WP8.32 (below) the copy drew classic scrollbars where the
headless screen draws none. Text, icons, the views' furniture and their WebGL drawings match.

The table's copies were sized by SnapDOM's `width` and `height`, which scale the whole body to that
size. Below 768 px the frame stacks and the page scrolls, so at 700 x 900 such a copy shrank the
whole page into the window and differed in 74 % of its pixels. The picture now copies with
`clip: "viewport"`, the part of the page the window shows. Re-measured on the light theme by the
code review of #945, it differs in 0.01 % of a stacked 700 x 900 window at the top and 0.15 %
scrolled 600 px down, and at 1440 x 900 in 0.35 % (map), 0.46 % (revolution) and 0.46 %
(molecule), none inside a view's canvas.

### An empty block past a collapsed margin moves the copy **[verified][^empty-body]** {#an-empty-block-past-a-collapsed-margin-moves-the-copy}

SnapDOM 3.11.0 keeps a block's computed `height` in the copy unless its content's bottom, the
lowest bottom of its children's boxes, lies within 2 px of that height. An empty block after a
last child whose bottom margin collapses through its parent lies a margin below the parent's box.
The copy then fixes the parent's height and contains that margin, so all below it draws a margin
higher than the screen. WP8.27 item 7 gave every form section a body that a section of notes alone
left empty, and the Molecular pane's notes-only first section drew the pane's form 6 px higher in
the copy. The differing share grew to 1.85 to 1.98 % locally and 3.37 to 3.58 % on CI, against
VER-103 (y)'s 3 %. With the body drawn only where the section holds fields, tables or actions,
the share falls back to 0.36 % (map), 0.47 % (revolution) and 0.49 % (molecule) locally.

### The copy draws scrollbars the screen does not show **[verified][^bars]** {#the-copy-draws-scrollbars-the-screen-does-not-show}

The copy is an image, in which Chromium draws a classic bar on every box that scrolls, also where the
screen's bars are hidden or lie over the content and take no room. Such a bar covers what the screen
shows and narrows the box by 15 px, which can add a second bar across. WP8.32's project tree is longer
than its pane, so the copy gained two bars there. With the *Study* pane's own bar they made 0.79 to
0.84 % of the window. `picture()` now sets `scrollbar-width: none` in the copy of each box whose bars
take no room on the screen, read as its outer size less its inner size and its borders. The window at
1440 x 900 then differs in 0.03 % of its pixels for all three views, where it differed in 0.84 to
0.89 %, and `main` without the project tree in 0.32 to 0.41 %.

Where the screen shows classic bars, the copy keeps them, on either axis and in nested boxes, except
on a box that is scrolled. SnapDOM 3.11.0 itself hides the bars of each such box, and its content
then fills their room.[^scrolled]

### Text antialiased by subpixels differs in the copy **[verified][^bars]** {#text-antialiased-by-subpixels-differs-in-the-copy}

An image's text is antialiased in greyscale. Where the browser draws the page's text by subpixels, as
Chromium does on CI's runners, the edges of every letter differ, so the share grows with the text on
the screen. In CI's three failed pictures it was 2.37 to 2.49 % of the window, beside the bars'
0.79 to 0.84 %, against VER-103 (y)'s 3 %. A Chromium started with `--disable-lcd-text`, as the cloud
host's is, shows none of it. The browser suite starts every Chromium with that flag
(`tests/gui/gui_server.py`, `BROWSER_ARGS`), so that a share measured on any host is CI's; a user's
browser still draws its text by subpixels where it did.

### A canvas read in the same task as its draw keeps its drawing **[tested: tests/gui/views/test_gui_views_others.py::test_ver103_y_the_windows_picture_holds_each_webgl_view_as_the_screen_shows_it]** {#a-canvas-read-in-the-same-task-as-its-draw-keeps-its-drawing}

Two animation frames after the map's last draw, its canvas reads blank, in headless Chromium as on
a GPU. A picture taken with no view's `drawings` has the map and the revolution blank, and VER-103
(y) fails for both; the molecule passes either way. A plain copy right after a view's own draw,
in the same task, would read the drawing, so a test that does not withhold the drawings cannot
tell the swap from luck.

[^empty-body]: The fix of the red `tests (gui-frame)` job on pull request #949, 21 December 2026: the picture and the screenshot of VER-103 (y) compared region by region at 1440 x 900, the moved rows traced to the section's fixed height in SnapDOM's `dist/snapdom.mjs`.

[^bars]: The fix of the red `tests (gui-frame)` job on pull request #989, 22 December 2026: the pictures and the screenshots in the traces of CI run 51056519331, and the same three cases of VER-103 (y) run on the cloud host on the branch, before and after the fix, and on `main` at `9e1b03c`.

[^scrolled]: The code review of that fix, 22 December 2026: a throwaway browser test that drew seven boxes over the workbench, in Chromium started with and without `--hide-scrollbars`, with the fix and without it; `scrollbarWidth` in SnapDOM's `dist/snapdom.mjs`.

[^window-picture]: The window picture's chore, 21 December 2026: each of five screens shot in both themes by a throwaway browser test, the picture against `page.screenshot()`; pull request #945, *Measured*.
