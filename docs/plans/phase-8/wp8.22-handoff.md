# WP8.22 hand-off

**Step:** implement, item 9 (the records and the user guide) done and ticked; item 10 (the digest) is next. Written
by Opus 5.5 at high, a `/np-carry` helper, on the branch whose last push was `6cc5d45`.

**Done:**

- `121b4c8` docs: WP8.22's records: the ledger's lines, the changelog and the user guide (WP8.22 item 9)
- `e0ca74a` docs: tick WP8.22 item 9
- `docs: WP8.22 hand-off, item 9 done` (this commit)

**Measured:** `uv run just docs` passed (0 user-docs findings over 45 files); `uv run pytest -m records` 3 passed;
the static Tier 1 checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`) 38 passed.

**Decided:**

- The ledger's 3-18 and 3-20 are marked `fixed`, 3-20's package cell now citing RUL-8.22-2. Line 4.2-1 stays open
  for WP8.26.
- `changelog.d/wp8.22.md` also names `Project.reload` and `ProjectWindow.close_item` as added, since both are on the
  public `nanopnp.api.project` path.
- `docs/guide/workbench.md` gains *Undo and redo* under the rebuilt workbench's layout, and its Meso paragraph says
  the outline's *Undo* and *Redo* buttons run the same history. `docs/guide/plugins.md` gains the recorded write
  (what is tracked, that held values in a plugin's memory are not), `outsideText` and `app:show-item`.
- No knowledge note: item 9 names none, and the findings of items 1 to 8 are held by the plan's Outcomes and the
  specification.

**Open:** none.

**Next:** The main session lands these commits. The next helper, Opus 5.5 at high, does item 10 of
`docs/plans/phase-8/wp8.22-undo-and-redo.md`: it reads `.claude/skills/np-gui/SKILL.md` and `publish.md` and runs
steps 1 to 6 and 9 over the kit at `$(git rev-parse --git-common-dir)/wp8.22/kit/` (the `edit-menu` and `undone`
shots are under `frame/shots`), starting with
`uv run python .claude/scripts/gui/digest.py similar <kit>/<suite>/index.json...`. The `edit-menu` state's study ✕
(301.25 K outside the 298.15 K fit) is a look to put on a card, not a fault. It commits the round under
`docs/design/<topic>/round-1/` and hands back `PUBLISH`; once published, `MARKS`, then acts on the marks per
`collect.md` and ticks item 10.
