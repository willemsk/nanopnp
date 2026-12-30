# Code review wp0.1202-2: The trial of Dockview in Lumino's place, the ship's review

2026-12-30 · PR #1215, base `767e7476f6213ba5d4bca4a227f1717fb34c8889`, head `57655b01a546732e8e417b6fa3481b4e17c05327` ·
scope: `git diff <base>...<head>` against the plan
[`records/plans/standalone/wp0.1202-dockview-trial.md`](../plans/standalone/wp0.1202-dockview-trial.md), RSK-20, ADR-004,
CON-09, QR-16, §8.2.13 N1, RUL-p1150-22, RUL-0.1202-1 to RUL-0.1202-4, RUL-P8.2-12, RUL-P8.2-13 and RUL-P8.1-4 · reviewer:
`np-reviewer`, Opus 5.6, with the four leads of the `/code-review` hunt on the same head · status: completed.

Checks run: the raw results of both docks, in the common git folder, compared with `results.json`; the hash of the trial's patch
at the commit that the trial's report names; the lines of `criteria.md` counted; `render_workbench.py --kit` with `--only k6`
alone, on today's workbench, over `gallery/views` and over `meso`; and `test_bibliography.py` and
`test_written_architecture.py` with `-m records` (5 passed). No tier, browser suite, benchmark, sweep, `gate.sh run` or
`--nightly`.

## Findings

Findings 1 to 4 are the hunt's leads, and 5 and 6 the review's own. None changes a ruling or a specified behaviour.

| # | Severity | Axis | Where | Finding | Disposition |
|---|---|---|---|---|---|
| 1 | Nit | Standards; older text | `records/plans/phase-15/wp15.03-the-servers-solves.md:45` | Confirmed. WP15.03's plan says that WP0.1202 changes `App.tsx`. Only the discarded patch did, and the diff under `web/` is empty | Left: the diff does not change that plan. *Recommendation:* drop the clause on WP0.1202 when WP15.03 is built; its part 2 still rebases on WP0.1201 |
| 2 | Nit | Standards | `.claude/scripts/gui/gallery/views.states.json:2` | Confirmed. The file's `about` left K6 out of the marks that its `measures` give | Fixed |
| 3 | Nit | Physics and numerics: a gate that passes without measuring | `.claude/scripts/gui/kit.cjs`, `frameMain` | Confirmed. `--only k6` over a states file that names no cut measured nothing, said nothing and exited 0 | Fixed: the script says on stderr that K6 is not measured, and why, with `--json` too. The exit status stays 0, as the header defines it. Seen over `meso` |
| 4 | Nit | Standards; `CLAUDE.md`, *Git* | Five hand-off commits | Confirmed. Their bodies cite no identifier | Left: a review rewrites no commit. *Recommendation:* land with `--group`, whose rule counts a hand-off commit as bookkeeping and joins it to the commit before it |
| 5 | Nit | Standards; provenance of a knowledge claim | `knowledge/07-software-stack/dockviews-free-package-as-a-dock.md:46` | Confirmed. "A played `pointercancel` does" cited the plan, which does not say it. The trial's patch does it, in `dropOnEscape` | Fixed: the footnote names the patch and where it is found |
| 6 | Nit | Standards; a record left behind by the ruling | `records/plans/sessions/phases-6-to-11.md:235` | Confirmed. The table still gave the dock to the author as an open question | Fixed: settled on 30 December 2026, Lumino stays (RUL-0.1202-4) |

## The rule of D3, applied by hand

Dockview is recommended only if it passes every mark of D4 with no changed file and no commercial feature, and both U1 and U2 are
lower for it. From the report's tables:

| Condition | Dockview | Holds |
|---|---|---|
| Every mark | K1, K2, K3, K6, K11, P1 and P3 met; K4 not met, with 3 of 55 criteria failing | No |
| No changed file, no commercial feature | `dockview-core` and `dockview` 8.11.1 alone | Yes |
| U1 lower | 14,935 lines against 15,091 | Yes |
| U2 lower | 12 rows against 10: 1 to 7, 11, 16 and 18 to 20, against 1 to 10 | No |

Two conditions fail, and either is enough, so the rule gives **Lumino**, as the report says. Without rows 19 and 20 U2 ties at 10,
and a tie also gives Lumino. K4 alone decides it whichever way the workarounds are counted.

## Checked and found true

- **The numbers.** The 13 raw results of each dock give 458 runs of K1 and 916 of K2 with none failing, 440 of 440 actions of K3,
  and K6, the saved form, K11, P1 and P3 met. Their times are those of `results.json`, both `about.json` files name one
  `BASE`, and no page raised an error.
- **The patch.** Its SHA-256 at the commit that the report names is the report's and that of `results.json`.
- **K4.** `criteria.md` holds 55 lines: 43 pass (A 25, AA 18), 3 fail (A 1, AA 2) and 9 are not applicable (A 5, AA 4).
- **K6 in `kit.cjs`** follows *Implementation details*: its steps, the separator chosen, the drag, the limits of 60 px and 2 px,
  and areas matched by their views. An area not found again is a miss, and `form` takes no part in `met`. The second tree
  cannot pass on the first one's arrangement, because their splits differ. Run alone, K6 and the saved form are met on Lumino,
  within 0 px. P1 and P3 follow K6 and first reset the layout that it leaves.
- **`_asked`** keeps the `measures` for `k6`, and the docstring says where K6 runs.
- **`physics.states.json`:** both walks press the arrow twice, and K3 over it holds 26 of 26 actions in each theme.
- **What stays.** `spikes/wp0.1202/` is empty, and nothing under `web/`, `src/` or `tests/` differs from the base. No dependency is
  added (CON-09), and no test, so none is dropped (§8.2.13 N1).
- **The specification.** RSK-20, ADR-004's table and the four holds say what RUL-0.1202-4 rules, with the report's numbers.
