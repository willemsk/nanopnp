---
id: REV-8.19-6
title: Through Vulkan on a Tesla T4, the browser takes the molecule's graphics context after two clicks
area: interface
severity: low
status: deferred
ruling: 'none; found by the card''s two runs at WP8.19''s item 50. Deferred to the project''s re-plan by WP8.19''s build on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18). Left out of that package, WP0.1201, by the author (RUL-0.1201-1)'
---

# REV-8.19-6: through Vulkan on a Tesla T4, the browser takes the molecule's graphics context

*Area:* interface. *Severity:* low. *Found:* both runs on the card at WP8.19's item 50 ([REV-258](REV-258.md)), on
27 December 2026.

*What was seen.* On a Colab machine with a Tesla T4 (driver 580.82.07), Chrome 159.0.8154.112 ran without a window and
drew through ANGLE on Vulkan, which the measure switches on by flags (`colab_t4.py`). Meso's *Charge map* was clicked 23
times beside its molecule. Mol\* drew on the first two clicks. The browser then took its context and gave it no other, so
21 clicks drew no molecule. The two runs, at `1b56aeb` and `633ae41`, did the same. Through OpenGL, on the same machine
minutes later, Mol\* drew on all 23 clicks and kept its context. It keeps it in software too.

*What the user would see.* The view says "The browser gave this view no graphics memory. Close another view, then show
this one again." The map beside it goes on working, and no result, file or setting is touched.

*What the browser said,* in this order: `getAttribLocation: program not linked`, `getUniformLocation: program not
linked`, `useProgram: program not valid`, then `Context has been lost` at each call, then `no WebGL2 context`.

*What is not known:*

- The cause. A shader program that failed to link stands first, but a context that is already lost also gives an unlinked
  program, so the order does not show which came first. No log of the driver or of the browser's graphics process was
  kept.
- Whether the fault is Mol\*'s, ANGLE's or the driver's. Nothing smaller than the workbench was tried.
- Whether it happens in a window on a desktop, on another card or with another driver.

*Whom it could touch:* somebody whose browser draws through Vulkan on an NVIDIA card. Which browsers do so without being
told to was not looked up.

*Until then:* the measure takes the redraw through OpenGL where the molecule was lost, and says so.

*Recommendation:* open Meso's *Charge map* on a desktop with an NVIDIA card, with Chrome's Vulkan switched on, and click
through 20 residues. Where the molecule is lost there too, make the case smaller with Mol\*'s own page before reporting
it to Mol\* or to ANGLE. Neither unused run on the card was spent on it, because no fix of ours was to be checked.

*Carried* (27 December 2026). Deferred to the project's re-plan, because it needs a machine that the project does not
have. WP8.19's build decided this and not the author, on the author's delegation. It is open to the author's change.

*Left open* (30 December 2026, RUL-0.1201-1). Asked whether WP0.1201 should make one run on the rented card to find which
program is at fault, the author chose "Nine, leave the graphics fault". The item stays open until somebody meets the fault on a
real computer. Its owner is the change that such a report starts, and otherwise Phase 16, whose round chooses the drawing
library of the 3D views (RUL-p1150-9). That placing in Phase 16 is the plan's proposal and open to the author's change.
