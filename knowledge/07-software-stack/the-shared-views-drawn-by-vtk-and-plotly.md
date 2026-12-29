---
type: Library Behaviour
title: The workbench's shared views, drawn by vtk.js and Plotly (WP8.05)
description: What vtk.js 38.2.13, Plotly 4.3.1, KaTeX and Vite 8 do when the rebuilt workbench's views plugin bundles and draws them, the licence guard's reading of a build, and how a large map stays within C2 in software WebGL.
tags:
- software
- library-behaviour
- gui
sources:
- id: wp8.05-plan
  resource: records/plans/phase-8/wp8.05-the-shared-views.md
  title: WP8.05 plan, its Grounding and the Outcomes of items 2 to 8
- id: wp8.05-measures
  resource: records/design/audit/wp8.05.json
  title: The record of WP8.05's measures, C1 to C3, K1 to K4, K7, K11, P1 to P3
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-08T00:00:00Z'
---

## The workbench's shared views, drawn by vtk.js and Plotly (WP8.05)

The rebuilt workbench's plugin `views` draws the (r, z) map with vtk.js (`@kitware/vtk.js` 38.2.13), the plots
with Plotly (`plotly.js-dist-min` 4.3.1), the molecule with Mol* and the equations with KaTeX, each loaded at the
first view of its kind (ADR-004's *Renderers*; WP8.05's D1, D8, D9).

### The build

- **A dynamic import is a chunk of its own.** Vite 8.4.1's library build of a plugin with three dynamic imports
  writes an `index.js` of 226 bytes and one hashed chunk for each. With `rolldownOptions.output.minify` the vtk.js
  chunk is 0.84 MB (0.24 MB gzip) and Plotly's 4.63 MB (1.57 MB gzip); `build.minify: true` alone leaves Plotly at
  6.45 MB.[^plan] [verified]
- **What npm installs is not what a build bundles.** vtk.js 38.2.13 installs over 60 packages, among them
  `argparse` (Python-2.0) and `caniuse-lite` (CC-BY-4.0), which no build bundles; WP8.01's trial map's seven imports bundle ten,
  one of them `spark-md5` under `(WTFPL OR MIT)`. The licence guard therefore reads the modules a build rendered
  (`renderedLength > 0`, by the last `node_modules/<package>` of each id), and takes an SPDX `OR` where one side is
  allowed (CON-09).[^plan] [verified]
- **KaTeX's sheet through Vite.** Importing `katex.min.css` through Vite inlines its 60 fonts, 1.46 MB; the build
  copies the sheet and its 20 `.woff2` files instead, as the sheet's `url(fonts/…)` names them: beside the plugin's
  module in WP8.05, and from WP8.06 beside the host's page, where `workbench.math` sets every formula.[^plan]
  [verified]

### The drawing

- **vtk.js lines have no dash.** Its line actors draw every line solid, so the map tells its lines' roles apart by
  colour and width.[^plan] [verified]
- **A large map in software WebGL.** On the 2WCD fixture's map, 438,776 linear triangles, one full draw takes about
  87 ms in Chromium's software WebGL, and a pan or zoom drawn in full missed C2 (median 110 ms, p95 141 ms). Where a
  full frame takes over 34 ms, the map moves its last drawing by a CSS transform while the pointer pans or zooms,
  draws its axes and marks at the new camera, and draws again 150 ms after the gesture rests: C2's median fell to
  29.4 ms and its p95 to 46.8 ms.[^plan][^measures] [verified]
- **A mark's value is the library's.** A probe's, a cut's and a table's values are the server's, read through
  `post/fields.py:field_at` and `plot/data/fields.py:axial_cutline`; at 20 probes and along three cuts they differ from
  the library's by 0 (C3).[^measures] [verified]

[^plan]: WP8.05's plan, `records/plans/phase-8/wp8.05-the-shared-views.md`: *Grounding*, D1 and D9, and the Outcomes
    of items 2 to 7 and of item 8.
[^measures]: `records/design/audit/wp8.05.json`, the measures of item 8 after the walk's fixes.
