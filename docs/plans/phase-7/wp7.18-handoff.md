# WP7.18 hand-off

## Step

Implement, by the third build helper (Opus 5.5 at high): items 5, 6 and 7 ticked; every item is done. The package's
PR is open; the ship is next.

## Done

- `f412b71` `feat: read a run in its own names or another run's (WP7.18 item 5)`; `03250cc` its tick.
- `e11aac6` `feat: the Physics suite's Variable names tool (WP7.18 item 6)`; `74cda45` its tick.
- `c75d63e` `docs: WP7.18's records (WP7.18 item 7)`; `279cced` its tick.
- `014915b` `fix: draw the Variable names table with no physics model open`: the land's push gate failed VER-78's
  `[empty-p-names]` (no `tool-parts` with no model); all 20 `p-*` screens pass across states, 45 s.
- The PR: #700, `feat: WP7.18 — a field's name in the physics model`, opened against `main` before the land.

## Measured

- `test_names.py`, parts (a) to (g): 15 passed, 2.6 s; part (g) fails with `_run_key`'s change reverted.
- Item 5's files with `test_case_bytes_round_trip.py` and `test_layering.py`: 71 passed, 43 s.
- Tier 1 whole after item 6: 1792 passed, 146 skipped, 153 s (`-n auto --dist loadfile`).
- `physics` render group: 32 shots, no page error, no new finding (the tree's selected fill, 1.2:1, is on every
  screen); about 3 min.
- `uv run just docs`: green, 11 s.

## Decided

- `_run_key(manifest, names=None)`: the default keeps `test_case_bytes_round_trip.py`'s calls.
- `Project.set_value` checked a physics model's leaf by `field_at`'s annotation alone, without pydantic's
  `FieldInfo.metadata`, so a duplicate-valued table was written. `FieldReference.constraints` now carries a field's
  metadata into `validate`, and `Physics.names`' check is an `AfterValidator` on its type
  (`io/case.py:_names_are_names`, listed in `validation/errors.py:BUILTIN_RAISES`). It brings the code to §5.3.1's
  "a refused edit writes nothing"; no clause changes. The PR names it as a restructure.
- A resolution clash (`{p: r}`) is written and shown as the study's problem; the tool lists its rows from the case
  resolved with an empty table. The Outcome under item 6 records it.
- The tool's rows key `physics.names.<library name>` in `self.rows`/`marks`; `_PhysicsPane.mark` reads a row as
  changed while the model's table renames it. `Tool.parts = ("physics.names",)` routes a refusal to the tool.
- `open: WP7.18` dropped from RUL-P7.2-1's holds line too, as its text equals RUL-7.05-4's.
- `render_shell.py`'s `physics` group shoots `names`, `names-renamed`, `names-clash` and `names-cleared`, before
  `conditions-in-tube`, which moves the shown study.

## Open

None.

## Next

Run `/np-ship wp 7.18` on PR #700: `.claude/skills/np-ship/SKILL.md`, then its `wp.md` from §0, which resumes from
the PR; the review's hunt covers `git diff origin/main...HEAD`.
