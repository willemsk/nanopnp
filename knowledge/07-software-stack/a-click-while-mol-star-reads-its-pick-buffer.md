---
type: Library Behaviour
title: A click while Mol* reads its pick buffer finds nothing
description: Why Mol* 5.13.1 hands on an empty click just after a redraw, for how long, and how the workbench's molecule view looks again.
tags:
- software
- library-behaviour
- gui
sources:
- id: bundle
  resource: web/vendor/molstar/molstar.js
  title: The vendored Mol* 5.13.1 bundle, its PickHelper, PickBuffers and interaction events
- id: rev
  resource: docs/project/review/REV-p975-1.md
  title: REV-p975-1, the lost click's measures
generated:
  by: claude-code
  at: '2026-12-22T00:00:00Z'
verified:
- by: process:the browser test of the lost click, failing on the view before its fix and passing after it
  at: '2026-12-22T00:00:00Z'
---

## A click while Mol* reads its pick buffer finds nothing

Mol* finds what stands under the pointer in a picture it draws for picking, which each redraw makes out of date. There
are two ways to read it **[verified][^bundle]**:

- A **hover** calls `asyncIdentify`. It draws the picture, marks it as up to date and copies it back in the background.
  Each frame asks whether the copy has arrived. After five frames without an answer it is given up, and the picture is
  marked out of date again.
- A **click** calls `identify`. It draws and reads at once, but only where the picture is out of date.

So a click between a hover's draw and its copy's arrival finds the picture up to date and its bytes missing. `identify`
answers nothing, and the click event carries an empty loci, as on the background. Nothing tells the two apart. Where the
graphics card answers later than five frames, each move of the pointer starts such a read again, and click after click
finds nothing: 24 of 24 with a card that never answers and a frame between the move and the click **[verified][^rev]**.

The molecule view therefore looks again at a click that found nothing (`web/plugins/views/molecule/view.ts:lociAt`). It
calls `asyncIdentify`, asks at each frame until the answer is not `"pending"`, and calls `identify` where it is nothing:
by then the bytes are there, or the picture is out of date and `identify` reads it anew
**[tested: tests/gui/views/test_gui_views_others.py::test_ver103_l_a_click_made_while_the_molecule_reads_what_it_drew_picks_its_residue]**.

By the time the read ends, the molecule may have turned or another document may stand there, and the point clicked shows
another residue. The view then picks nothing
**[tested: tests/gui/views/test_gui_views_others.py::test_ver103_l_a_click_whose_molecule_turns_before_it_is_read_picks_no_other_residue]**.
It writes the clicks in their order, since a later one may be found first. While the card never answers and the pointer
keeps moving, each move may start the read again, so the click is answered once the pointer rests.

`identify` called for another purpose has the same gap, as the view's measure `front` has, which only the tests ask for.

[^bundle]: The vendored Mol* 5.13.1 bundle, its PickHelper, PickBuffers and interaction events
    (`web/vendor/molstar/molstar.js`).
[^rev]: REV-p975-1, the lost click's measures (`docs/project/review/REV-p975-1.md`).
