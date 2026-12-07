# WP8.04 hand-off

**Step.** Implement: item 8, its parts 1 (the glossary) and 2 (WB-67, WB-68) committed, the item unticked.

**Done.**

- a6fa27a feat: the glossary's one list and its markers (WB-72) (WP8.04 item 8)
- 6a66f42 feat: the tree's selection drives the form, linked to the views (WB-67, WB-68) (WP8.04 item 8)
- docs: WP8.04 hand-off, item 8's second part (this commit)

**Measured.**

- The earlier windows' figures stand in the main session's prompt; this window's are the main session's to add.
- `tests/tier1/test_gui_frame.py` (a to c, h) and `test_gui_plugins.py`: 16 passed in 23 s with `-n 4`;
  `test_gui_settings.py` and `test_gui_workbench.py`: 16 passed; `uv run just docs` passes on a6fa27a's tree.
- `render_workbench.py --only boards`: 3 min 45 s, near the 4-minute limit; `--only layouts`: 16 s.

**Decided.**

- The glossary as built is the plan's Outcome under *The glossary*. The design document is served from its copy,
  `_generated/design/workbench.md` (`mkdocs.yml` excludes the source; `docs/project/index.md` links the copy).
- WB-67 as built: a view whose subject has `item` (`<kind>/<name>`) is tied to that row
  (`workspace.showItem`, `workspace.activeItem`; `setActive` selects the row). With a row selected the pane shows
  the item's suite's tools under the item's name, then the active view's form where the view is that item's or
  no item's; with none, as before. The interface's `views.open` says so.
- WB-68 as built: a tooltip names each folded branch; `.np-FoldedCount` is a muted figure.

**Open.** None.

**Next.** Read REV-8.04-1 (`docs/project/review/REV-8.04-1.md`) and VER-102
(`uv run .claude/scripts/clause.py VER-102`). Item 8 still needs, one commit each where it helps:

1. REV-8.04-1's point 1: each suite's own dock. `io/project.py:Workspace.dock` becomes one tree per suite (a dict
   by suite id); `web/src/main.tsx`'s save and restore and `web/src/platform/workspace.ts` keep one tree per suite,
   save the shown suite's on a switch, restore the next one's, and call `frame/commands.ts:layOutDefault` on a
   suite's first show; *Reset the layout* resets the shown suite's alone. VER-102 (c)'s last assertion reads the
   shown suite's tree. Then points 2 (the changed list filters the tree and the form), 4 (a refusal told from a
   fault in the queue), 9 (a queue entry's time and its result's link; one refusal counted once in the status
   line) and 11 (the help dialog's height follows its section; the start's three actions weighted, *New project*
   first).
2. VER-102 (d) to (g) in `tests/tier1/test_gui_frame.py`, as VER-102's definition states them.

Then run `NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/usr/bin/google-chrome uv run pytest
tests/tier1/test_gui_frame.py -n 4`, render (`render_workbench.py --only layouts`, then `--only boards` in the
background), tick item 8 in its own commit, set REV-8.04-1's `status` to `fixed` where all its points but 3 are
built (3 is WP8.06's), and go on to item 9.
