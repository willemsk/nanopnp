# WP8.23 hand-off, item 14's digest built

- **Step:** implement, item 14 (the digest), unticked until its marks are collected. `/np-gui publish` steps 1 to 6
  and 9 are done for topic `plugins`, round 1; steps 7 and 8 (publishing) are the main session's (`PUBLISH`). Then
  `MARKS`, `/np-gui collect`, the tick and the finish remain. No PR is open for the package yet.
- **Done:**
  - `aa30272` fix: a slider's thumb sits on its track, an empty default says so (WP8.23 item 14)
  - `b63f1d2` docs: WP8.23's digest, round 1 of plugins' own parts (WP8.23 item 14)
  - this note, in `docs: WP8.23 hand-off, item 14's digest built`
- **Measured** (this container, after `aa30272`):
  - `--kit --only k1,k2 --state-ids plugin-suite,plugin-tab,plugin-menu`: K1 0 of 6 runs failing, K2 0 of 12, no
    page error.
  - `test_gui_frame.py` with `test_gui_plugins.py`, browser required: 97 passed in 96 s (`-n 4 --dist load`).
- **Decided:**
  - The shots showed two faults, fixed in `aa30272`: React Aria's thumb style moves the thumb back by half its size
    on both axes, so `top: 4px` drew each slider and range thumb 8 px above its track (`top: 50%` now); and a field
    whose default is an empty text read a bare *Default* (now *Default empty*). The changelog lists both.
  - The gallery's sample macro (`frame.states.json`) also writes three lines of YAML to the code box, so that the
    box is judged with text in it.
  - Ten cards: one `feel` (the suite as a whole) and nine `detail` (the suite icon, the tree's *Samples*, the five
    fields, the *Samples* tab, the row menu). Dark shots are unjudged (contrast measured). There is no `earlier`
    render, because the topic is new.
  - Two cards put questions to the author instead of fixes: whether the code box (about 12 characters wide in the
    default properties pane, scrolling sideways) should take the pane's width under its label, and whether the row
    menu may cover the suite bar where the tree is narrow (React Aria shifts it inside the window).
  - The describe and crop-check passes (steps 2 and 6) were done by eye, because this helper has no agent tool and
    the round has three light shots.
  - The built page is in `/home/user/nanopnp/.git/wp8.23/gallery/plugins/` (a copy of the scratchpad's
    `/tmp/claude-0/s/248112165930/scratchpad/gallery/plugins/`).
- **Open:** none.
- **Next:**
  1. If the prompt carries the published URL and round 1, save the URL in `<s>/gallery/plugins/url`, then hand back
     `MARKS` with `url:`, `topic: plugins`, `round: 1`, `digest: docs/design/plugins/round-1/digest.json`.
  2. If the prompt carries the round's marks, follow `/np-gui collect` from step 2
     (`.claude/skills/np-gui/collect.md`): act on each `change` or `drop` (a fix in `web/src/frame/` with the
     render and the plugin states' K1 and K2 again, or an `ASK`), then tick item 14 in its own commit, and go on to
     the finish (`.claude/skills/np-implement/finish.md`), where `current.md` is written on `main`'s text.
