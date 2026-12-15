# WP8.22 hand-off

**Step:** implement, item 8 (the measures, D9) done and ticked; item 9 (records and the user guide) is next. Written
by Opus 5.5 at high, a `/np-carry` helper, on the branch whose last push was `25868d6`.

**Done:**

- `e87c49d` fix: an undo refused for an outside change empties every page's Edit menu (WP8.22 item 8)
- `5b4cc00` test: VER-102 (t) and (u) wait for the typed temperature's file
- `aa68e05` docs: WP8.22's measures and K4's walk (WP8.22 item 8)
- `92e5899` docs: tick WP8.22 item 8
- `docs: WP8.22 hand-off, item 8 done` (this commit)

**Measured** (the `RUN` at `25868d6`, `<git common dir>/wp8.22/kit/`; the walk on a `charged-tube` server):

- K1 0 of 188 runs failing, K2 0 of 376, over 94 states; K3 123 of 123 key actions in each theme; K11 met in the six
  files; P1 met (Molecular table's first draw 3165 ms, Meso 3973 ms); no page error.
- K4: 37 pass, 18 not applicable, none fails (A 21 and 10, AA 16 and 8).
- After the refusal, the page's history read `{undo: null, redo: null}` within 0.5 s with `e87c49d`. Before the fix,
  it still offered the step after 3 s.
- VER-102 (t) and (u) before `5b4cc00`: 1 run in 3 failed (u)'s changed values' reset, reading 306.25 K. After it, 4
  of 4 runs passed.

**Decided:**

- The stale *Edit* menu after a refused undo is a small finding fixed (D4, WB-107). `History._check` empties through
  `_emptied(context)`, which names `frame:history`. The write route sends the topics of a refused write that names
  it. VER-111 (e) asserts the topic. Item 9's changelog and guide need nothing more for it.
- The walk records the `edit-menu` state's study ✕ as a look for the digest, not a fault: 301.25 K is outside the
  298.15 K fit.
- K1 to K3 were not rerun after `e87c49d`, because it only sends a topic.

**Open:** none.

**Next:** The main session lands these commits. The next helper, Opus 5.5 at high, does item 9 of
`docs/plans/phase-8/wp8.22-undo-and-redo.md`. It reads the ledger's lines 3-18 and 3-20 in
`docs/plans/phase-8/audit-ledger.md` and marks them per WP8.21's entries there. It writes `changelog.d/wp8.22.md`
(the interface's `outsideText`, `frame:history`, the `history`/`undo`/`redo` reads and writes, and `app:show-item`).
It updates `docs/guide/workbench.md` (Undo and redo, the Edit menu, the notice, the questions no longer asked) and
`docs/guide/plugins.md` (`outsideText`, the recorded write). Both follow `.claude/rules/user-docs.md`. It moves
`docs/plans/phase-8/current.md` to item 10. It then runs `uv run just docs` and
`uv run pytest -m records -p no:cacheprovider`, commits, ticks item 9, and hands back `land: yes`. Item 10 (the
digest) follows `/np-gui publish`, and its `edit-menu` and `undone` shots are under `.git/wp8.22/kit/frame/shots`.
