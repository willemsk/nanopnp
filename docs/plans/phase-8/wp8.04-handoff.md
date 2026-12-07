# WP8.04 hand-off

**Step.** Implement, item 12: K4's walk is in, and three of its four fails are fixed. The author is asked about
the fourth, 1.4.10 Reflow (`ASK`). Item 12 is not ticked yet.

**Done.**

- 3d9b802 fix: Tab through a split dock, act on the release, ask before a reset (WP8.04 item 12)
- docs: WP8.04 hand-off, K4's three fixes, 1.4.10 put to the author (this commit). It also holds the walk's rows,
  `wp8.04.json`'s marks and K4, REV-8.04-2, -3 and -5 set to `fixed`, and item 12's Outcome.

**Measured.**

- After 3d9b802 by `render_workbench.py --kit .git/wp8.04/kit --json --only <mark>`, over 24 states, with no page
  error: K1 0 of 48 runs failing; K2 0 of 96; K3 19 of 19 actions in each theme, the six regions reached in 22 presses
  of Tab and 23 of Shift+Tab, none unringed; K11 met. K1 with K3 took 2 min, K2 alone 1.7 min.
- K4 is 39 pass, 1 fail (1.4.10) and 15 not applicable.
- `test_gui_frame.py` and `test_gui_plugins.py` with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`:
  20 passed in 25 s.
- The walk was run again in Playwright through `/tmp/claude-0/s/363926503685/scratchpad/k4check*.py`. That folder may be
  gone. Findings:
  - The dock's Tab order is now tab, tools, separator, tab, tools.
  - A press on a dock tab, *Log* or a tree row selects nothing until the release, and a release elsewhere leaves it.
  - Each reset asks first, with Cancel focused.
  - Quit's dialog still holds the focus.

**Decided.**

- `store.askFirst({title, text, action, run, asked?})` asks in the `confirm` dialog unless the setting `confirm` is
  off. `workspace:reset-layout` takes `{asked: true}`, which a script passes; `frame.states.json`'s `@reset` macro
  passes it. The new state `reset-layout` shows the question.
- React Aria's `Tab` takes `shouldSelectOnPressUp` at run time, though `TabProps` does not declare it
  (`BottomPanel.tsx`, `ON_RELEASE`).
- A dock tab dragged into the panel area and released there is docked by Lumino's drag. That is the drag's own action
  on the release, not a 2.5.2 fault.

**Open.** The `ASK` on 1.4.10 Reflow (REV-8.04-4), verbatim in the hand-back.

**Next.** Read the author's answer in your prompt.

- **They pick the stacked frame:**
  1. Record the ruling as RUL-8.04-5, following `.claude/skills/np-plan/rulings.md`: the record
     `specification/history/wp8.04-the-frame.md`, its `holds-now.yaml` entry, and a WB row in
     `docs/design/workbench.md`.
  2. Build the media query in `web/src/frame/frame.css`. Take the trial's
     (`git show 2da6e04:spikes/wp8.01/host/src/frame/frame.css`, lines 137-150) as the model.
  3. Run `uv run just web`.
  4. Walk 320 × 256 and 1280 × 800 in Playwright.
  5. Re-measure with `NODE_PATH=$(npm root -g) NANOPNP_CHROMIUM=… uv run python .claude/scripts/gui/render_workbench.py
     --kit .git/wp8.04/kit --json --only k1,k3`, then again with `--only k2`.
  6. Set row 1.4.10 of `docs/design/audit/wp8.04-criteria.md` to pass, with its intro's counts (40 pass), and
     `wp8.04.json`'s K4 to met. Set REV-8.04-4 to `fixed`.
- **They accept the miss:** record the ruling the same way, with REV-8.04-4 left open for the package the author
  names.
- **Then, either way:**
  1. Tick item 12 in `docs/plans/phase-8/wp8.04-the-frame.md` (`docs: tick WP8.04 item 12`).
  2. Start item 13. Its guide gives the detached server's route from another computer:
     `nanopnp gui --detach --port <port>` there, then `ssh -L <port>:localhost:<port>`, VS Code's port forwarding,
     and WSL's `localhost`.
