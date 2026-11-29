# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretches A to F, items 1 to 19, are built, ticked and committed; item 20, the session's
own steps 6 to 9 of `np-chore/SKILL.md`, remains.

## Done

- `704d82d` chore: an outside pull request is reviewed by /np-adopt, and taken over by a chore (item 18)
- `69b80f8` chore: the one-off record converter goes (item 19)

## Measured

- `links.py`: 1,750 relative links, none broken; `decisions.py --check` and `duplicates.py` pass.

## Decided

- `/np-adopt <pr> [take]` (`.claude/skills/np-adopt/SKILL.md`) runs in a session of its own on Sonnet 5.5 at
  medium; its take-over runs as a chore, on Opus 5.5 at high where it touches `src/` or `tests/`. It writes the
  diff under `<git dir>/adopt/`, from `gh pr diff`, and checks the head did not move. Its comment opens with
  `<!-- np-adopt: <head sha> -->`, one per head; a head already commented is not reviewed again.
- `np-reviewer`'s file gained a read-only mode, keyed by **read-only** in the prompt: no fetch, no run, no edit,
  no report file; the reply is the review.
- The take-over refuses unless a comment names the present head, refuses any protected path (they run in the
  checkout) and any merge commit, fetches `pull/<pr>/head` without a checkout, and cherry-picks
  `origin/main..FETCH_HEAD`. The chore's title is the session's own words, never the outside title; its step 6
  review takes the adoption's comment as leads.
- §8.4.4 gained a two-doors bullet after the chore bullet; AY5's bullet points to it. §8.4.5 names the adoption's
  model and the reviewer's read-only review. BQ2 now holds in `holds-now.yaml`; BQ1 and BQ8 stay open for the
  session (BQ8 is spent at the merge).
- `CLAUDE.md`'s *Implementation workflow*: the plan's PR merge, no tag commands at the ship, `--onto-main`,
  `/np-adopt`. `CONTRIBUTING.md` gained *Two doors* (with the up-to-date rule and `--onto-main`); a packaging or
  CI fix now goes to an issue, as it touches a protected path.
- §7.6 left without `conflicts.yml` and `tag.yml`: its table lists checks a change must pass, and neither is one.

## Open

None.

## Next

Item 20, the session's: the `/code-review` hunt on the landed head, per `.claude/skills/np-chore/SKILL.md` step 6,
then `np-reviewer` once with `docs/plans/sessions/concurrent-development.md` as the statement.
