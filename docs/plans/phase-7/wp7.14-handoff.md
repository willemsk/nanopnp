# WP7.14 hand-off

**Step.** Implement, finished: items 13 and 14 built, the records written and the PR opened. The ship is next.

**Done.**

- `7e91670` test: every message of the package holds the counted style rules (WP7.14 item 13); `3e55933` its tick.
- `139afcb` docs: the records of the reworded messages (WP7.14 item 14); `024ae4b` its tick.
- `cef448b` docs: WP7.14 delivered (both Status lines, the phase plan's row, `current.md`).
- this note's commit, docs: WP7.14 hand-off, implement.

**Measured.**

- `text_findings(Path('src/nanopnp'))`: 0 violations and 0 stale rows with `STYLE_EXEMPT`'s two rows; 11 without them;
  1,981 before the lanes.
- `uv run pytest tests/tier1/test_error_base.py`: 8 passed in 5 s.
- `uv run just docs`: green, built in 10 s, on the tree after item 14.
- Implement, this helper: no `usage.py` (a helper skips it); the earlier lines are in the PR's **Measured**.

**Decided.**

- `STYLE_EXEMPT` holds `io/expressions.py:_admit: capital` and `: stop`, one reason, `_REFUSE_FRAGMENT`: each
  raise passes `refuse()` the middle of a sentence that `refuse()` opens and closes.
- FR-35's NOTE drops its pointer to REV-254 and says the workbench's own words follow with Phase 8's polish pass,
  its four citations kept.
- REV-254's `ruling:` now names WP7.14; REV-269 gains a **Joined** line for the suites' words REV-254 left.
- The changelog note gains three **Changed** rows: the whole-sentence rule with "read the exit status and the
  class", `EXIT_MEANINGS`, and the extension-interface refusal (item 2's).
- The join's points for the ship's review stand as the join's note gave them: keyword arguments of the four gate
  errors' raises, `wall_of`'s `refused()`, `wall_distance_remedy`, `_REJECTED`, `post/qoi.py`'s route refusal,
  and `io/switches.py`'s `why` fragments, which the checker does not read (D2, the review's).

**Open.** None.

**Next.** Run `/np-ship wp 7.14`: read `.claude/skills/np-ship/SKILL.md` and its `wp.md`, from §0, on the PR named
in the hand-back; the review hands back `REVIEW`.
