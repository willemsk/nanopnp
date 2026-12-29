---
type: Library Behaviour
title: Arrays sent once and graphics memory bounded (WP8.15)
description: How the workbench's page names the arrays it holds, so that none travels twice, how the vtk.js drawings keep and give back their graphics memory, and what vtk.js, Mol*, Lumino and Chrome did that shaped both.
tags:
- software
- library-behaviour
- gui
sources:
- id: wp8.15-plan
  resource: records/plans/phase-8/wp8.15-the-performance-package.md
  title: WP8.15 plan, D1 to D5, its Grounding, and the "As built" notes of items 8 to 10
- id: wp8.15-measures
  resource: records/design/audit/wp8.15.json
  title: The record of WP8.15's measures, before and after, and the count of contexts
generated:
  by: claude-code/0.9.0-alpha.26
  at: '2026-12-24T00:00:00Z'
---

## Arrays sent once and graphics memory bounded (WP8.15)

A binary read of the rebuilt workbench answers a JSON head and the bytes of its arrays. The page reads the same scene
again on every topic it listens on, so what travels and what is drawn again follow from what the page already holds.

### The arrays' keys

- **An array is named by what it holds.** Its key is a BLAKE2b digest of 8 bytes over its dtype, its shape and its
  bytes. The page names the keys it holds in the request's header `X-Nanopnp-Held`, and the server leaves those arrays'
  bytes out. It is done in `interface.Arrays.encode`, so a plugin's read has it with no code of its own.
  [tested: test_ver124_a_an_arrays_key_is_its_own_and_a_held_array_is_sent_without_its_bytes]
  [tested: test_ver124_b_a_read_that_names_an_array_it_holds_is_answered_without_its_bytes]
- **What it saves.** On 108,052 triangles a probe on Continuum's Mesh reads 1,159 bytes where it read 2,281,491, and a
  part picked 35 kB. A pick on Meso's charge map reads 26 kB where it read 1.06 MB.[^measures] [verified]
- **Two equal arrays share a key.** The page then has two objects for one key, and must take the array of the same name
  first: given the other's object, a part that had not changed looked changed and was built anew.[^plan] [verified]
- **An array filled from the held answer is the same object**, so `===` tells a drawing which layer is unchanged. Such a
  layer keeps its vtk.js objects, and the others' are deleted.
  [tested: web/tests/views/map.test.ts::test_ver124_g_a_scene_read_again_keeps_the_objects_of_unchanged_layers_and_deletes_the_others]

### What vtk.js 38.2.13 does

- **A removed actor's buffers are freed at the next render**, when the OpenGL window finds the actor gone. A hidden view
  renders nothing, so its replaced layers would keep their memory; `Stage.drop` (`web/plugins/views/stage.ts`) removes
  the actor's OpenGL node at once.[^plan] [verified]
- **An image is turned over as it is uploaded**: its first row lands at the texture coordinate t = 1. A texture not made
  `resizable` gets fixed storage and takes no second image, so a grid coloured again needs it set
  (VER-124 (h)).[^plan] [verified]
- **It asks the browser for a lost context back**, by preventing the event's default. The drawings hear the event first
  and draw on a new canvas instead.
  [tested: web/tests/views/map.test.ts::test_ver124_j_a_map_whose_context_the_browser_took_is_drawn_again]

### How many contexts a page may hold

- **Chrome allows 16.** Of 24 canvases given a WebGL 2 context 50 ms apart in headless Chrome 159, it took the 8 oldest
  away, and gave none back within 3 s, nor within 3 s of four others being let go.[^measures] [verified]
- **A canvas let go keeps its context until it is collected**, and counts until then. A drawing that closes or rests
  therefore calls `WEBGL_lose_context.loseContext()`.[^plan] [verified]
- **A drawing remakes a taken context no sooner than 2 s after the last one it made so.** Otherwise a page that shows
  more views than the browser allows would take each one's context from the next without end.[^plan] [verified]
- **Lumino 2.11.0 sends no `after-show` to a view that returns with its suite.** `DockLayout.restoreLayout` shows a
  widget before it attaches it, and `after-show` goes to attached widgets alone. Every way of showing a view ends in its
  `resize`, so the graphics budget wakes it there (WB-146).
  [tested: web/tests/frame/graphics.test.ts::test_ver124_i_a_map_hidden_and_rested_draws_the_newest_scene_and_theme_when_its_suite_is_shown]

### Mol* beside a map

Mol* 5.13.1 refines a still picture over several frames (its temporal multisampling). In software WebGL each took about
255 ms on `pore`, five in a row, and the page takes up a map's answer between them: 7 of 20 clicks on Meso's charge map
were drawn after more than 1 s, though the answer was there after 0.15 s. With the refinement switched off in the built
page, those clicks took 415 ms. After the package's reviews 5 clicks of 20 took more than 1 s, and neither the
profile nor the trial was repeated.[^plan] [verified]

**The order of the reads decides it (WP8.19).** A click asks the server for eight reads, answered one at a time in no
order. Where the molecule's scene was answered before the map's marks, Mol* began to draw, held the page, and the marks
waited: about 1 s, against 0.1 s the other way round. The marks are now read first, and the molecule beside Meso's map
last. In software, over 20 clicks with the molecule drawn, the map's next draw went from 979 ms at the 95th percentile
to 98 ms. On a Tesla T4 through ANGLE on OpenGL it takes 92.8 ms, and the molecule's next frame 925 ms on Colab's two
cores. Through Vulkan the browser takes the molecule's context, for a cause not known (REV-8.19-6).[^card] [verified]

[^plan]: WP8.15's plan, `records/plans/phase-8/wp8.15-the-performance-package.md`: *Grounding* under D1, D3 and D5, the
    "As built" notes of items 8 to 10, and the Outcome under item 2's marks.
[^measures]: `records/design/audit/wp8.15.json`: `before` and `after`, `bytes`; and `contexts`.
[^card]: `records/project/review/REV-258.md`, *The redraw: a fault, fixed* and *Met on the card*.
