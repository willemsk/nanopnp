# WP7.05 hand-off, ship: REV-7.05-2 fixed, in review

## Step

Ship, `np-ship/wp.md` §4 item 1 (a finding pulled in, BF8). PR #696. The builder fixed REV-7.05-2 in `ab4bfa9`,
landed and pushed. Next is the medium-effort review of that diff alone.

## Done

- `33b6ca1` docs: WP7.05 review recorded.
- `d4bf3c9` docs: WP7.05 hand-off, ship REV-7.05-2.
- `ab4bfa9` fix: a definition's evaluation takes its units from the check (builder; option A, `ArrayOps` carries the
  exact value of each constant subexpression; test `test_ver92_every_expression_the_check_passes_evaluates_without_a_refusal`;
  two example exponents, `0.7*3` and `1/3`, already snapped and are kept as controls). The builder edited neither §3.1's
  NOTE, VER-92's row nor `docs/guide/python.md`, and added no changelog line.
- This step's commit: this note only.

## Measured

- Builder: `tests/tier1/test_definitions.py`, `test_results.py`, `test_variables.py`: 21 passed; `mypy src/` clean.
- Red before the fix: six of eight cases refused with `DefinitionError ... different dimensions`.

## Decided

- The main session has stopped all check-ins and is unsubscribed from PR #696, at the author's request: a `WAIT` is
  handed back only with that said, for the main session to ask the author.
- The review is at `effort: medium`, on `d4bf3c9..ab4bfa9` alone.

## Open

None put to the author.

## Next

1. The fresh helper reads the reviewer's reply. If it confirms and fixes a small finding, handle it (BH1); if clean:
2. Set `docs/project/review/REV-7.05-2.md` to `status: fixed` with the fixing commit's `ruling`; drop it from the PR's
   **Deliberately not done**; edit `docs/plans/phase-7/current.md` (*Your call* and the WP7.05 bullet no longer name an
   open item); amend the WP7.05 plan Outcome (REV-7.05-1 stays open for WP7.11) and §3.1's NOTE / VER-92 text only if
   wording changed; update the PR body's Verification with the re-review (reply, base `d4bf3c9`, head). Commit
   `docs: WP7.05 REV-7.05-2 fixed` and delete this note in it. Then `WAIT` (`land: yes`) and read CI on the landed
   head; say that no check-in is scheduled and the main session must ask the author.
