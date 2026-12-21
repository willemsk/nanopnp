# WP8.27 hand-off

**Step.** Implement: items 1 to 11 built and ticked; next is item 12 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), the digest.

**Done.**

- `f86b035b` docs: WP8.27's records, the ledger, the design rows, the changelog, the guides and the notes (WP8.27 item 11).
- `2b901539` docs: tick WP8.27 item 11.

**Measured.** Nothing new; item 10's numbers stand in `docs/design/audit/wp8.27.json`.

**Decided.**

- The design document's Physics › Equations row also gained the *Unverified* mark and *Terms not verified* (D14),
  beside the five rows the item names.
- The knowledge log note is `knowledge/log.d/2026-12-21-wp8.27.md`; the changelog fragment is `changelog.d/wp8.27.md`.
- `current.md` now reads "built to its records, its digest next", with REV-8.30-2 and REV-8.14-2 dropped from its
  open list. The plan's **Status** line, the delivered summary and the phase plan's `### WP8.27` line wait for the
  finish (`finish.md`), as WP8.26's did.
- The branch was behind `main` by about ten commits of another stream when this step started, so the hand-back asks
  for `onto-main`.

**Open.** None.

**Next.** The main session lands these commits onto `main`. The next helper, on Opus 5.5 at high, does item 12:
read `.claude/skills/np-gui/SKILL.md` and its `publish` steps, build the digest of the four looks in
`docs/design/audit/wp8.27.json`'s `looks`, and hand back `PUBLISH` (steps 7 and 8 are the main session's):

- *Edges* read twice on Mesh's map;
- the set's name cut in *Parameter set*'s chooser;
- the 132 px *Text* box;
- the centre grip's text drawn over the cis face's line at *Whole region*.

After the marks are collected, the finish (`finish.md`, *Keeping the record straight* and *Finishing*) writes the
plan's delivered summary and both **Status** lines, and the PR body goes to `np-pr.md`.
