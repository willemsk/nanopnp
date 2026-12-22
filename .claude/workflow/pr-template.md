<!--
Use this template for the body of a pull request opened by the author's own sessions: a work package's PR, a plan's PR, or a chore's PR (`finish.md`, *The PR contract*; `np-chore/SKILL.md` step 8). An outside contributor's pull request uses `.github/pull_request_template.md` instead (section 8.2.67 BQ2).

A part of a stack opens with its chain, above these sections (`.claude/workflow/stack.md`, *The description*).

Delete any sections that do not apply — except "Specification changes", where "None." is a required answer and silence is not allowed.

`/np-implement` fills this template in for a work package, and `/np-ship` keeps it current.
-->

## What this delivers

<!-- Write one paragraph summarising the change, then list the new or substantially changed modules by path. -->

## Identifiers discharged

<!-- List every FR-, QR-, CON-, PHY-, NUM-, VER-, VAL-, and RSK- identifier that this PR closes or implements, paired with the test or module that discharges it. Appendix A traceability is mechanical when this table is accurate. -->

| Identifier | Discharged by |
|---|---|
|  |  |

## Specification changes

<!-- Record every amendment and NOTE with its supporting argument. Never slacken a tolerance to accommodate a computed number: explain why the specified *reference* was the wrong quantity, or write "None." -->

None.

## Measured

<!-- Report concrete numbers with the configuration that produced them: convergence rates and the meshes they were measured on, route-agreement figures, timings and DOF counts, the minimum damping factor and the rung that needed it, and the stabilisation mode under which every number was measured. A rate quoted without its meshes is not evidence. At ship time, include the work's cost from `.claude/scripts/usage.py --summary` (SPECIFICATION.md §8.4.5). -->

## Deliberately not done

<!-- State what a reader will expect here and not find, which package owns it next, and any switch left behind a flag along with its default. -->

## Verification

- [ ] `.claude/hooks/gate.sh run` passed on this branch (running lint, format, types, the lock check, and the per-push selection excluding the `ci` tests run by CI; or ruff alone when the branch changes only Markdown).
- [ ] The strict documentation build passed (`uv run just docs`), which CI's `docs` job checks on every push, including prose-only pushes.
- [ ] Every added or changed test is in the test scope (`SPECIFICATION.md` §8.2.13 N1) and its name states which silent failure it catches; any test outside the scope was deleted rather than kept.
- [ ] No test was skipped, `xfail`ed, or had its tolerance loosened to make the suite pass.
- [ ] `uv.lock` was regenerated if `pyproject.toml` changed.
- [ ] Any switch set away from the validated default is opt-in, default off, and recorded in the FR-25 manifest.
- [ ] Durable findings were written into `knowledge/` as concepts, marked `[tested: <test>]` (naming an in-scope test) or `[verified]` with their source, and logged.
- [ ] `docs/plans/` was updated with Outcome annotations wherever a prediction was wrong, and the work-package section of the phase plan was updated.

<!-- Tiers 3 and 4 do not run in CI. If either was run locally, state that and give the result; if a `slow` benchmark backs a claim above, name it. -->
