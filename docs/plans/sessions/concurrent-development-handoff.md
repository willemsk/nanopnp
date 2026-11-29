# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretches A to E, items 1 to 17, are built, ticked and committed; stretch F (items 18, 19)
and item 20 remain.

## Done

- `ffee811` chore: up to three streams, each with its own position page (item 14)
- `67ba067` chore: a package's plan merges before its build (item 15)
- `4bbcfe8` chore: a branch behind main is brought up to date, and repaired where it can be (item 16)
- `90712da` chore: a package is claimed on main, and a chore by its draft (item 17)

## Measured

- Item 16's rehearsal, in a scratch clone with a bare remote, the gate and `just docs` stubbed to `exit 0`:
  two branches that each add a review item (`REV-6.17-1`, `REV-p700-1`), a changelog note, a log note, a ruling
  record and a note in `knowledge/02-electrokinetics-background/` rebase in turn with no conflict (10 files,
  44 lines). Two branches that each add `VER-85` to `03-tier-2.md` and the matrix: `just land <log> --onto-main`
  on the second kept both sides of both files and ended with `VER-85` and `VER-86`, its test `test_ver86_second`,
  `duplicates.py` passing, a leased push. A third branch changing a line the first changed stopped at
  `the repair`, rebase aborted, tree clean.
- `links.py`: 1,747 relative links, none broken; `decisions.py --check` and `duplicates.py` pass.
- `mirror_items.py --dry-run`: 306 rows, 100 packages, 307 writes planned; no open PR names a package today.

## Decided

- `docs/plans/phase-6/current.md` took Phase 6's In brief and Position, brought to WP6.16 merged and tagged
  `v0.7.0-alpha.16` and to this chore next. A stream's page holds 500 words (its *Handoff Rules*); `decisions.py`
  skips every `current.md`.
- §8.4.4 gained two bullets: the plan merges before its build (D4), and the up-to-date rule with `--onto-main`
  and `conflicts.yml` (D10, D17). The streams bullet, the chore bullet and the ticks bullet were rewritten.
- `land.sh --onto-main` rebases first, before the docs build and the gate; it refuses where `origin/<branch>`
  holds commits the checkout lacks, and leases on that sha. The record repair is `.claude/scripts/keep_both.py`
  (any `.md`, `.yaml`, `.yml` outside `.github/`). `duplicates.py --renumber <ref>` rewrites `P-N` and
  `test_<p>N_` in the branch's added lines only.
- `helper.md` gained `land: onto-main`, served by `np-carry` §4 with `--onto-main`; the ship's §1 uses it.
- `conflicts.yml` comments once per PR head (a marker `<!-- conflicts: <head sha> -->`).
- The mirror's `in-progress` label covers a plan's PR too (`docs: plan WP<n>:`); `mirror-items.yml` runs also on
  `pull_request_target` (opened, reopened, edited, closed).
- BQ3, BQ7, BQ9 and BQ10 now hold in `holds-now.yaml`; BQ2 stays open for item 18. BG2's "where no carry is
  running" is marked amended by BQ3, BG4's rebase by BQ7.
- Left for item 18: `CLAUDE.md` *Implementation workflow* (the plan's PR merge, `--onto-main`), `CONTRIBUTING.md`'s
  two doors and its mention of `--onto-main`; §7.6 names neither `conflicts.yml` nor `tag.yml`.

## Open

None.

## Next

Stretch F: read `docs/plans/sessions/concurrent-development.md`, *Work items*, item 18 with R2 and D12, then
`.claude/skills/np-chore/SKILL.md` as the nearest model for `.claude/skills/np-adopt/SKILL.md`, and
`uv run .claude/scripts/clause.py BQ2`.
