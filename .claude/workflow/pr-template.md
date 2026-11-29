<!--
The body of a pull request that the author's own sessions open: a work
package's, a plan's or a chore's (`finish.md`, *The PR contract*;
`np-chore/SKILL.md` step 8). An outside contributor's pull request takes
`.github/pull_request_template.md` instead (section 8.2.67 BQ2).

Delete the sections that do not apply — except "Specification changes", where
"None." is the answer and silence is not.

/np-implement fills this in for a work package, and /np-ship keeps it current.
-->

## What this delivers

<!-- One paragraph. Then the new or substantially changed modules by path. -->

## Identifiers discharged

<!-- Every FR-/QR-/CON-/PHY-/NUM-/VER-/VAL-/RSK- this PR closes or implements,
     against the test or module that does it. Appendix A traceability is
     mechanical if this table is right. -->

| Identifier | Discharged by |
|---|---|
|  |  |

## Specification changes

<!-- Every amendment and NOTE, with the argument. A tolerance is never slackened
     to accommodate a number: say why the specified *reference* was the wrong
     quantity, or say "None." -->

None.

## Measured

<!-- Numbers, with the configuration that produced them: convergence rates and
     the meshes they were measured on, route-agreement figures, timings and
     DOF counts, minimum damping factor and the rung that needed it, and the
     stabilisation mode every number was measured under. A rate quoted without
     its meshes is not evidence. Then the work's cost: one line of
     `.claude/scripts/usage.py` per level and pause (SPECIFICATION.md §8.4.5). -->

## Deliberately not done

<!-- What a reader will expect here and not find, what owns it next, and any
     switch left behind a flag with its default. -->

## Verification

- [ ] `.claude/hooks/gate.sh run` green on this branch (lint, format, types, the lock and the per-push selection, as CI gates it; ruff alone when the branch changes only Markdown)
- [ ] The strict documentation build green (`uv run docs/scripts/generate.py && uv run mkdocs build --strict`), which CI's `docs` job gates on every push, prose-only ones included
- [ ] Every added or changed test is in the test scope (`SPECIFICATION.md` §8.2.13 N1) and its name says which silent failure it catches; a test outside it is deleted, not kept
- [ ] No test was skipped, `xfail`ed, or had its tolerance loosened to make this pass
- [ ] `uv.lock` regenerated if `pyproject.toml` moved
- [ ] Any switch away from the validated default is opt-in, default off, and recorded in the FR-25 manifest
- [ ] Durable findings written into `knowledge/` as concepts, marked `[tested: <test>]`, naming a test in scope, or `[verified]` with their source, and logged
- [ ] `docs/plans/` updated — Outcome annotations where a prediction was wrong, and the work-package section of the phase plan

<!-- Tiers 3 and 4 do not run in CI. If either was run locally, say so and give
     the result; if a `slow` benchmark backs a claim above, name it. -->
