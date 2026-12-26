# WP8.18 hand-off, the round's marks and questions

- **Step:** Implement, part 2 of the stack, in item 10. The marks of round 1 are recorded; the round's first call of
  questions is handed back as `ASK`.
- **Done:** `docs: the composer round's digest published (WP8.18 item 9)`, and the commit of this note, which adds the
  review record, RUL-8.18-3 and RUL-8.18-4, D14 and items 18 and 19. No code changed.
- **Measured:** 11 cards: two *prefer*, one *borrow*, seven *keep*, one *change*; two notes, no pin. Items 6 and 7, which
  built the working cut, took about 35 minutes together.
- **Decided:** By the plan, and told to the author in the round's brief: each card's chips become one stop of the Tab key,
  with the arrow keys between them; the refusal that says "remove Terms" stays, because `refused` is marked *keep*; and an
  offered term shows its equation, the equation it goes to, its package and whether a case verifies it, whichever design
  wins (`offered`). None of these is a ruling.
- **Open:** Three questions, each with its recommended option first:
  1. "How should you put a model together on the Equations screen? You marked both the chips (built and working) and
     drawing B, the builder of two columns, "prefer", so the marks do not say which to build or how to join them."
     Options: *Chips, plus the builder's column*; *The whole builder, with dragging*; *The chips as they work today*.
  2. "On drawing A, the table of terms, you wrote "Equation settings to borrow." Which part did you mean?" Options: *Its
     settings form: each switch in one place*; *Only the box that says what differs*; *Its columns, for every term*.
  3. "A package can add a force to the flow without saying where it stands in the equations. […] What should nanopnp do?"
     Options: *The screen names the force*; *Refuse such a package*; *Both*.
- **Next:** With the answers, write each under *The questions* of `docs/design/reviews/2026-12-26-composer.md`, and
  complete RUL-8.18-4 with the third. Ask a second call only where the answers leave a choice open (D9 allows two in all).
  Then tick item 10 and build item 11 (the answers as rulings from RUL-8.18-5, each with its line in the `.holds.yaml`
  file, and rows of `docs/design/workbench.md`), items 12, 18 and 19 in that order, and stop at item 13. These facts help:
  - Item 12's design moves VER-129's words for the lists *Terms not used* and *Terms that can be added*.
  - `[+ …]` chips, the lists and the notes under a block are drawn by `web/plugins/views/equations/view.ts`; what a chip
    holds is `gui/web/physics.py:PhysicsModel.chip`.
  - Render the states with `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states
    .claude/scripts/gui/physics.states.json --only k1,k2,cut --state-ids <ids> --shots <out>/shots`, all the states of a
    digest in one run. It needs `uv run just web`, `npm ci` in `.claude/scripts/gui/`, and
    `NODE_PATH=$PWD/web/node_modules`.
  - Playwright's own browser is absent on this machine. Set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests.
