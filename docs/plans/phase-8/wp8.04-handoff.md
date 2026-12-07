# WP8.04 hand-off

**Step.** Implement: item 7's last amendment, the background server's architecture, done; item 8 started, its
first part committed, the item unticked.

**Done.**

- 6c82069 docs: the background server's architecture ruled (WP8.04 item 7)
- cde8ffe feat: the frame's one layout, the suites' keys and the first view (WP8.04 item 8)
- docs: WP8.04 hand-off, item 8's first part (this commit)

**Measured.**

- Plan: 1 session, 2 sub-agents, 1.0 agent hours, 4 touches; claude-fable-5-2 0.13 M out, 22 M cached,
  claude-opus-5-5 0.05 M out, 8 M cached.
- Implement, items 1 to 4: 1 session, 1 sub-agent, 0.7 agent hours, 0 touches; claude-opus-5-5 0.11 M out, 27 M
  cached.
- Implement, item 5 to its block: 1 session, 8 sub-agents, 1.9 agent hours, 1 touch; claude-haiku-5-5 0.05 M
  out, 10 M cached, claude-opus-5-5 0.27 M out, 46 M cached, claude-sonnet-5-5 0.03 M out, 3 M cached.
- Implement, item 5's tick: 1 session, 1 sub-agent, 0.0 agent hours, 0 touches; claude-opus-5-5 0.01 M out, 1 M
  cached.
- Implement, items 6 and 7, the round's calls: 1 session, 4 sub-agents, 0.9 agent hours, 5 touches;
  claude-opus-5-5 0.13 M out, 13 M cached.
- Reading, the first implement window: 10,962 words of project text before the first edit (instructions 3,636;
  records 5,370; CLAUDE.md 1,956); code 0; commands 2,851.
- `uv run just docs` passes on 6c82069's tree; `tests/tier1/test_gui_frame.py`, `test_gui_plugins.py` and
  `test_gui_workbench.py` pass on cde8ffe's (with `NANOPNP_CHROMIUM=/usr/bin/google-chrome`, as Playwright's own
  Chromium is not installed here).

**Decided.**

- The fourth call's answers are in the round's record; RUL-8.04-4, WB-69, ADR-004's NOTE and the plan's D12, D13,
  items 10 and 13, Verification and In brief carry them. The guide's page from another computer is item 13's.
- WB-71 as built: `frame/commands.ts:layOutDefault(suite)` opens the kinds of the suite's tools' `views`, at the
  start where the dock is empty and after *Reset the layout*; no project, no views. VER-101's test runs
  `workspace:show-plugins` before reading the table; VER-102 (c) opens four panes, so it no longer leans on a
  first view.
- WB-70 as built: `platform/commands.ts:listen` passes a Ctrl+Alt keydown whose target takes text to the field.
- `render_workbench.py`'s `LAYOUTS` is `("a",)`; its `start-c` and `layout-c-properties` shots are gone.

**Open.** None.

**Next.** Read the plan's item 8, D14 and *The glossary*, WB-65 to WB-72 in `docs/design/workbench.md`, and
REV-8.04-1. Item 8 still needs, then one commit each where it helps, the last ticking nothing:

1. The glossary (D14, WB-72): `gui/web/glossary.py:GLOSSARY` as a tuple of `Term(id, name, meaning)`; its readers
   `gui/workbench/frame.py:glossary` and today's `gui/web/frame.py`; `docs/scripts/generate.py` rendering the
   table at `<!-- glossary: nanopnp.gui.web.glossary -->` in its copy of `docs/design/workbench.md`, whose
   *Glossary* table goes; `web/src/frame/Term.tsx`, the frame's words marked, *Help › Glossary* opened at a term.
2. WB-67: the tree's selection drives the form, linked both ways with the views. WB-68: each folded mark named on
   hover, its count drawn unlike its state's mark.
3. REV-8.04-1's points 1 (each suite's own dock; `layOutDefault` on a suite's first show), 2, 4, 9 and 11.
4. VER-102 (d) to (g) in `tests/tier1/test_gui_frame.py`, and the glossary's check as (h), which VER-102's
   definition (`specification/07-verification/02-tier-1.md`) gains in the same commit.

Then run `NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/usr/bin/google-chrome uv run pytest
tests/tier1/test_gui_frame.py`, tick item 8 in its own commit, set REV-8.04-1's `status` to `fixed` where all
its points but 3 are built (3 is WP8.06's), and go on to item 9.
