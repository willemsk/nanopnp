---
name: np-gui
description: Render, review and publish GUI screens and mockups for the author's verdicts, collect them, or run a design round with the author. Use when a change touches a screen, a mockup or the workbench design, or on /np-gui.
argument-hint: <render | review | publish | collect | grill> [target|topic|url]
---

# GUI: `$ARGUMENTS`

1. Treat the first argument as the level and the second argument as its target, topic, or URL. If the level is missing or unknown, print `Usage: /np-gui <render | review | publish | collect | grill> [target|topic|url]` and stop.
2. Read the level file beside this one at `${CLAUDE_SKILL_DIR}/<level>.md` and follow it. In these instructions, `<s>` denotes the session's scratchpad, `<r>` denotes a render directory `<s>/gui-render/<target>-<short sha>/`, and the design document is `docs/design/workbench.md` (§8.2.17 S21, S22).
3. Before building or changing a screen, read the craft floor of the `impeccable:impeccable` skill if the host provides it; otherwise skip it. The plugin is a tool and never the authority (§8.2.34 AJ6). `DESIGN.md` at the repository root is derived from `docs/design/tokens.css`: after any change to the tokens, run `uv run python .claude/scripts/gui/design_md.py` and commit the result.
