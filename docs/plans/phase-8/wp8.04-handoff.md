# WP8.04 hand-off

**Step.** Implement: item 12's measures K1 to K3 and K11 done and committed; K4's walk handed to `np-reviewer`
(`WORKER`); item 12 not yet ticked.

**Done.**

- d675ce7 feat: the frame measured, K1 to K3 and K11, six faults fixed (WP8.04 item 12)
- docs: WP8.04 hand-off, item 12's measures done, K4's walk handed out (this commit)

**Measured.**

- `render_workbench.py --kit`, all four marks with shots: K1 0 of 46 runs with a violation, K2 0 of 92 with a
  finding, K3 19 of 19 actions good in each theme, the six regions reached by Tab in 27 presses and by Shift+Tab in
  28, K11 met; no page error. K3 with K11 alone takes about 70 s; K1 with K2 about 4 minutes.
- `test_gui_frame.py` and `test_gui_plugins.py`: 20 passed in 25 s; `test_gui_workbench.py` and
  `test_gui_detach.py`: 6 passed in 5 s, each with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`
  (the Python Playwright's own build, 1255, is not installed here, and without it the browser tests skip).

**Decided.**

- The states file is `.claude/scripts/gui/frame.states.json`: servers, macros, 23 states (the boards' and
  `layout-a`, `uncharged` added), `dock`, and `keys` (K3's actions as key steps: `press`, `type`, `wait`, `focus` =
  Tab until a selector, `choose` = a list's option by typing). `kit.cjs` holds the checks, `FRAME_CHECKS`.
- `kit.cjs`'s `focusOf` judges a visually hidden input (React Aria's switch) by the label that draws it.
- The kit's shots, its JSON and the resolved states are kept at `.git/wp8.04/kit/` for the walk.

**Open.** None.

**Next.** The reply of the K4 walk's worker is in your prompt. Run `git log --oneline -3` to see its commit; if it
names a frame fix, run `NODE_PATH=$(npm root -g) uv run python .claude/scripts/gui/render_workbench.py --kit
.git/wp8.04/kit --json --only k1,k3 > .git/wp8.04/kit/after.json` (about 3 minutes) and, where a mark misses, fix it.
Then tick item 12 in `docs/plans/phase-8/wp8.04-the-frame.md` (`docs: tick WP8.04 item 12`) and start item 13. Item
13's guide must give the detached server's route from another computer: `nanopnp gui --detach --port <port>` there,
then `ssh -L <port>:localhost:<port>`, VS Code's port forwarding, WSL's `localhost`.
