# Code review wp8.13-3: today's workbench leaves, the footer verdict test's wait

2026-12-16 · PR #886, commit `c43a1848` on its parent `c43a1848^` · scope: `git show c43a1848` (1 file), a small
finding fixed after the review (§8.2.58 BH1), against the plan
[`docs/plans/phase-8/wp8.13-todays-workbench-leaves.md`](../plans/phase-8/wp8.13-todays-workbench-leaves.md) and
VER-102 · reviewer: `np-reviewer`, Opus 5.5, diff only, no `/code-review` hunt leads · status: completed.

Checks run on `86eed9b6`: `uv run just web`, then `uv run pytest tests/tier1/test_gui_frame.py -k verdict` four
times (2 passed each, the passed-verdict test before the refused one, the order that failed in CI) and the whole of
`tests/tier1/test_gui_frame.py` once (81 passed). No benchmark, sweep, `gate.sh run` or `--nightly`.

## Findings

None. Nothing is fixed and nothing is left open.

## Checked and found true

- **The wait reads the tone.** `_verdict` now waits on `{FOOTER} [data-note='checks'][data-tone='{tone}']`. The
  `tight` server is module-scoped and keeps the last written verdict, so the earlier wait on any checks note was met
  by the passed-verdict test's leftover `ok` note; a leftover `ok` note cannot meet a wait for `error`.
- **The front end draws that tone.** The fixture's refused verdict is `FormNote(id="checks", tone="error", ...)` and
  `FormNoteView` (`web/src/frame/FormNote.tsx:26`) renders `data-tone={note.tone}`; the footer in `Properties.tsx`
  draws the same view, so `error` is the attribute the refused verdict really sets.
- **The callers.** The passed-verdict test passes `("ok", "ok")` and the refused one `("refused", "error")`, matching
  the fixture's tones.
- **Nothing weakened.** Both tests keep every assertion, `assert tone == "error"` among them; a verdict that never
  turned `error` now fails at the wait's timeout instead of at the assertion. No skip and no sleep is added; the
  timeout stays 10 s.
- **Rules.** The comment states why the wait names the tone (§8.4.2); the change adds no test and touches no
  tolerance (`.claude/rules/tests.md`). The diff changes no form, flux, boundary condition or gate.
