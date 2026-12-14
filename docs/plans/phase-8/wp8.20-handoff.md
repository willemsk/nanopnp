# WP8.20 hand-off

**Step:** implement, item 14 (the records) done and ticked; item 15 (the digest, `/np-gui publish`) is next, then the
finish (`.claude/skills/np-implement/finish.md`).

**Done:**
- `374282a` docs: WP8.20's records: the ledger's lines, two review items, the changelog, the plugin guide and a
  knowledge note (WP8.20 item 14).
- `5e3e4c3` docs: tick WP8.20 item 14, the records.

**Measured:**
- The ledger: 32 lines marked fixed (2-1 to 2-3, 2-5, 2-6, 2-8, 2-9, 3-1 to 3-7, 3-9 to 3-17, 3-19, 3-21 to 3-27,
  4.3-7); 4.1-10 stays open for WP8.14, its footer fixed.
- The static Tier 1 checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`): 38 passed. `pytest -m
  records`: 3 passed. `uv run just docs`: exit 0.
- The kit's second RUN at `b1bd7d8` (`<git common dir>/wp8.20/kit2/<set>/shots/`, sets `frame`, `views`, `physics`,
  `continuum`, `molecular`, `meso`, `study`): 104 light shots, each set's `index.json` beside them.

**Decided:**
- REV-8.07-2 and REV-8.10-2 are `fixed`. REV-8.10-2's text says the digest's five widths are the author's
  judgement, and a card the author marks becomes an item of its own.
- The changelog names two breaks at interface version 0: a number field's `set` and a served write receive the
  text typed, null for an emptied box; `states` with no item answers for every item. `docs/guide/plugins.md` says
  both, plus `ok`, `verdict` and `Command.hidden`.
- The knowledge note is `knowledge/07-software-stack/the-workbench-frame-tightened-and-made-robust.md`, its log
  `knowledge/log.d/2026-12-14-wp8.20.md`.
- `current.md` now says WP8.20 is being built, with the digest next. Its open REV list drops REV-8.07-2 and
  REV-8.10-2.
- The kit2 shots can serve the digest: `git diff b1bd7d8 HEAD -- web/` changes only focus moves, a `title`
  attribute, a screen-reader status and a CSS comment, none of which shows in a still image.

**Open:** none.

**Next:** item 15, `/np-gui publish frame` (round 2; `.claude/skills/np-gui/publish.md`), topic `frame`, with
`earlier` from `docs/design/frame/round-1/` and the suites' `docs/design/<suite>/round-1/`:

1. The seven sets' shot ids all start with `frame-` and collide: `electrolyte`, `equations`, `exposed` (three sets),
   `log`, `mesh`, `new-study` and `outline`. Before `digest.py`, copy each set's shots and `index.json` into
   `<scratchpad>/gui-render/wp8.20/<set>/` with ids renamed `<set>-<state>-<scheme>` (rewriting each entry's `id`
   and `file`). Do not re-render.
2. Run `uv run python .claude/scripts/gui/digest.py similar <the seven index.json>`. For the describers (step 2),
   hand back `WORKER` (Haiku, `describe.md` brief 1), one batch of about 14 light shots per hand-back, or pick the
   cards by eye if the stretch is short.
3. Use at most 4 feel cards and 12 change cards. Put feel cards at 1280 (`frame-1280`), 1440, 2560
   (`conditions-2560` or `runs-2560`) and 900 (`drawer-900`), and cover 700 (`stack-700`) by a card or `stands_for`.
   Change cards cover D1 to D3, D5, D7, D8 and D12. Quote the two looks in their cards' hints: the tree's level-2
   label is 51 px wide at 188 px, where "charged-tube" needs 86; the head's parts are 61 of 86 px and 78 of 110 px
   at 230 px. Use `*-dark` as `unjudged`.
4. Build (step 5), check the crops (step 6), commit `docs/design/frame/round-2/` (step 9), and hand back `PUBLISH`.

On a fresh worktree run `uv run just web` first.
