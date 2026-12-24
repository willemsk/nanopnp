# WP8.16: hand-off

**Step:** Implement, part 1 (items 1 to 8). Items 1 to 5 are done; the checkpoint is ticked. Item 6 is next.

**Done:**

- `aae4603` feat: the wording check reads the workbench's texts (item 1)
- `3804e46` chore: the kit marks each text that breaks a rule of the words (item 2)
- `874a261` feat: the frame's and the shared views' words read once (item 3)
- `c8e28f6` feat: Molecular's, Meso's and Continuum's words read once (item 4)

**Measured:**

- VER-88 (e) found 153 breaks once `gui/` was read: 65 `capital`, 59 `stop`, 24 `semicolon`, 3 `modal`, 2 `length`.
  No label or title broke a name's rules.
- The mark `words`, texts listed: 0 over the frame's 45 states, the shared views' 20 and Continuum's 14. Molecular's
  18 states listed 24 and Meso's 19 listed 5, all `minus`; run again over five of the states that failed, 0.
- `just web-answers all` takes 95 s; `tests/tier1/gui` 105 to 125 s on four workers.

**Decided:**

- `STYLE_EXEMPT` has two rows for `selftest.py:_exercise_mesh`, whose `PayloadError` takes a payload's name first.
- The stop rule stays a full stop. A confirming question therefore ends with a sentence of what follows, as each does.
- `fields.py:plain` is now `uncited`, then `numbers.py:typeset`. *Manifest* uses `uncited` alone, so its numbers stay
  as recorded; item 6 meets them in the mark `words` and settles whether they are typeset.
- `Setting.unit` is new, for *Store size cap*, whose title lost its "(GB)".
- Meso's conservation checks are named in `web/meso.py:_LEGS`; the record's keys and the command line keep theirs.
- The library's own "Stage 7's artefact" messages were left: they are not the workbench's texts.

**Open:** No question for the author.

**Next:** Item 6 of `docs/plans/phase-8/wp8.16-the-audit-and-polish.md`: read every literal of
`suites/{physics,study,analysis,library,served,console,views}.py`,
`gui/web/{physics,chart,study,runs,map,analysis,library,manifests}.py` and their four plugins. Seen already, not yet
changed: `suites/library.py`'s row "What it is"; `gui/web/study.py:PHYSICS_SHOWN`; the texts of `gui/convergence.py`
that Convergence shows (semicolons, "no Newton steps: this rung's model takes no Newton callback"); `run_model.py`'s.

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, and
  `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)` for the kit, after `npm ci` in `.claude/scripts/gui/`.
  The component tests need neither.
- The mark: `render_workbench.py --kit <out> --states <copy without measures> --json --only words`, 1 to 4 minutes a
  file.
- The answers: record with `OMP_NUM_THREADS` and its like unset, because the manifest records the threads. A recording
  also changes times, hashes and digits, so put back each file whose words did not change; but keep `gallery/solved`
  and `analysis/solved` whole or not at all, because their tests compare one file's numbers with another's. A `.bin`
  answer holds texts in its head too.
- The commit hook refuses the whole Bash call, so commit in a call of its own.
