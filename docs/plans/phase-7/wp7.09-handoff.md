# WP7.09 hand-off

## Step

Implement, done: items 1 to 10 are ticked, the plans and the stream's page say delivered and built, and PR #714 is
open. The ship is next.

## Done

- `ed2eda48` `feat: the drawn equations follow the corrections set to none (WP7.09 item 9)`; `3571939d` its tick.
- `f3e810dd` `docs: the correction file's comments corrected, and the package's records (WP7.09 item 10)`, with
  VER-59's stage-ten key re-recorded in `tests/tier2/test_exclusion_keys.py`.
- `b86a6a17` `docs: tick WP7.09 item 10; the package delivered in its plans`.
- PR #714, `feat: WP7.09 — the model's open terms: …`, opened against `main` on this branch; its body holds the
  Measured lines up to item 8.
- This commit: this note.

## Measured

- Item 9's render, `/np-gui render shell --only physics`: 32 shots, 0 page errors, 0 console errors, 0 contrast
  findings; 32 shots carry the tree's selected-fill finding (1.2:1) and 2 a hidden input's target finding, the
  same on a render of `f9611e41`.
- Item 10: `uv run just docs` exit 0; `tests/tier2/test_exclusion_keys.py` 2 passed; the correction file's
  sha256 `38f07876…` to `e47446f5…`; stage-ten key `d0d89166…` to `445e0d6a…`.
- Reading (this helper, np-implement wp 7.09, items 9 and 10): about 8,000 words of project text before the first
  edit, estimated, not counted.

## Decided

- `terms.CORRECTED` holds each property's swaps and the terms a constant property empties; `written` leaves those
  out, and the page's `term_state` lists them under *Not in force* as "<property> is none, so the term adds
  nothing". The kernel's `Term.correction` is unchanged: it would have changed what the kernel assembles.
- With no corrected property read, the corrections' record is PHY-21's, or, where the steric flux stays, a PHY-22
  record `f^c = f^w = 1`. `Written.declared` names the model's own term, so the case badge is the declared term's
  (VER-03 on `epnp-ns`'s, VER-17 on `pnp-ns`'s).
- With diffusivity and mobility both constant, the flux's parts join the bracket on its line.
- `WITHOUT_FLOW` loses its `Corrections` record: the note is composed from the properties read.
- REV-255 stays `accepted`, its equations part marked fixed; the rest is Phase 8's.
- The first change of this helper was made by a shell script, not an edit tool (AZ17): a slip, no effect on the
  tree.

## Open

None.

## Next

Run `/np-ship wp 7.09` on PR #714 (`.claude/skills/np-ship/SKILL.md`, then `np-ship/wp.md` §0): the `/code-review`
hunt and the `np-reviewer`'s review of the whole package, items 1 to 10. Add this helper's Measured line to the
PR's **Measured** before the review.
