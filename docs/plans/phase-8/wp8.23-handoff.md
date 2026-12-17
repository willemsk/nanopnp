# WP8.23 hand-off, the build finished

- **Step:** implement, finished. Item 14's marks are collected and ticked, and the finish (`np-implement/finish.md`)
  is done: the plan's Status and delivered summary, the phase plan's roll-up and WP8.23's delivered line, and
  `current.md`. The package's PR is not open yet: its title and body are in `np-pr-title` and `np-pr.md` under the
  git common directory, for the main session to open after the land. The ship (`/np-ship wp 8.23`) is next.
- **Done:**
  - `2138320` docs: WP8.23's verdicts, round 1 of plugins' own parts (WP8.23 item 14)
  - `a0a800a` docs: WP8.23 delivered, the records straight
  - this note, in `docs: WP8.23 hand-off, the build finished`
- **Measured** (this container, at `a0a800a`):
  - `uv run just docs`: exit 0, built in 14 s.
  - `uv run pytest -m records`: 3 passed.
  - Round 1's marks: 10 of 10 cards `keep`, 0 notes, 0 pins.
- **Decided:**
  - The author kept all ten cards with no note or pin, which settles the two questions the cards put: the code box
    keeps its width beside its label (`field-code`), and the row menu may open over the suite bar where the tree is
    narrow (`row-menu`). Nothing is fixed after the digest, and no rule goes to a follow-up chore (RUL-p801-5).
  - `current.md` records the WP8.30 amendment as merged (it is on `main` at `b52dd6a`), and names `/np-plan wp 8.30`
    as the step after WP8.23's merge.
  - No knowledge note arose, so `knowledge/log.d/` gains nothing for WP8.23; the PR's checklist leaves that box and
    the switches' box unticked with the reason.
  - The tag on merge is the open series' next alpha: `v0.9.0-alpha.15` if nothing else merges first (the local tags
    end at `v0.9.0-alpha.14`).
- **Open:** none.
- **Next:** The main session lands these commits, then opens the PR with `gh pr create --base main --title "$(cat
  <git common dir>/np-pr-title)" --body-file <git common dir>/np-pr.md`, and starts the ship, `/np-ship wp 8.23`, on
  Sonnet 5.5 at medium effort (§8.2.56 BF1), whose first step reads the PR (`.claude/skills/np-ship/wp.md` §0).
