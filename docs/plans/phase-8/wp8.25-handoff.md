# WP8.25 hand-off

**Step:** implement; items 1 to 10 built and ticked. Item 11 (the digest) is next.

**Done:**

- `8ac14ed` docs: the records of Python beside the workbench (WP8.25 item 10).
- `a9088b0` docs: tick WP8.25 item 10.

**Measured:**

- `uv run just docs`: exit 0; relative links 2,962, broken 0 (7 known); user-docs lint 45 files, 0 findings;
  `mkdocs build --strict` in about 16 s.
- `uv run pytest -m records`: 6 passed, about 25 s.

**Decided:**

- The workbench guide holds the user's account in a new section, *Python beside the workbench* (anchor
  `#python-beside-the-workbench`), with *Copy Python and Open in Marimo*, *The console* and *Changes from outside*;
  the Python guide's `#a-plot-groups-numbers-and-figure`, the notebooks guide's *A notebook of your own project* and
  the install pages (`README.md`'s extras table, `docs/getting-started.md`'s *Optional extras*) point to it.
- The plugins guide states that a change from outside to a plugin's item file names the frame's topics
  (`frame:project`, `frame:changes`, `frame:problems`), not the plugin's own, so a plugin listens to `frame:project`
  too; and documents `app:show-bottom`.
- The changelog's last bullet records, as a change, the frame's item writes naming their kind's topics (item 2's
  Outcome).
- Knowledge: `knowledge/07-software-stack/ipython-and-marimo-driven-headless-from-the-workbench.md`, its claims tagged
  by VER-115 (g), (h) and (k)'s tests; its log line in `knowledge/log.d/2026-12-18-wp8.25.md`.
- Looks for the digest, from item 8 and still standing: IPython's traceback layout (`Cell In[2], line 1`, the header
  spread to the rule's width), in `docs/design/audit/wp8.25.json`'s `looks`.

**Open:** nothing is with the author.

**Next:** start item 11 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`, the digest, by `/np-gui
publish` (`.claude/skills/np-gui/SKILL.md`, then `.claude/skills/np-gui/publish.md`): render the new screens, the
states `console` and `console-output` of `frame.states.json` and `copy-python` of `analysis.states.json`, run
`uv run just web` first, and build and check the digest (steps 1 to 6 and 9); commit, then hand back `PUBLISH` as
`.claude/workflow/handbacks.md` says. WP8.24's round (`docs/design/analysis/round-3/`, commit `dfe4f92`) is the
model.
