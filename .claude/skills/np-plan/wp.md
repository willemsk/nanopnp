# Plan a work package

`/np-plan wp <n>` turns a package of the phase plan into a plan that `/np-implement` executes without
deciding again anything that matters. The plan is a commit under `docs/plans/`, not a chat message.

## Before writing anything

1. A package absent from its phase plan, or listed **Provisional**, goes through `/np-plan amend`
   first.
2. Read `knowledge/index.md`, then the sections of the files the package touches. Read yourself
   `.claude/rules/physics-numerics.md` and `.claude/rules/python.md`: the plan must obey both.
3. Read `SPECIFICATION.md` §8.1, the sections the package implements and its Appendix A rows. Collect
   the `FR-`/`QR-`/`CON-`/`PHY-`/`NUM-`/`VER-`/`VAL-`/`RSK-` it discharges, the `IF-` it satisfies,
   the `ADR-` that constrain it, and each open `OPN-` in its area: closing one is a spec edit, and
   `## Open questions` is for it.
4. Read the package's scope, phase decisions and verification rows; follow a dependency link only if
   it constrains this package. Repair an absent or stale brief from the phase and WP headings.
5. Survey the code it builds on (the core, *Models and executors*): what exists, which empty package
   reserves a slot, which seams take the argument you need.
6. Check each library API the plan names against its current documentation (Context7).

## Grounding the plan

The implementer is `np-builder` on Opus 5.5 at high, who has not seen this session; a sub-agent item
is for the Sonnet or Haiku model that runs it (§8.2.16 R11; §8.2.38 AN8; §8.2.56 BF1). Once the
decisions are drafted, and before you commit, read yourself the code each decision and work item
changes or relies on, and settle each point the implementer would otherwise guess (§8.2.15 Q1):

- **Where.** The function, class or constant that changes, as `path:symbol`: the seam the change
  belongs in, or a caller of it?
- **Does it run.** Trace the call path: default path, or only when a caller passes a hook, option or
  extra? A recording on an optional callback records nothing for a caller who passes none.
- **Shapes.** Types, fields, units, payload keys, file formats; a new file or record's exact layout.
- **Variants.** Supplied or generated, cached before or after the change, an extra installed or not,
  an optional upstream stage present or absent: name the variant the obvious path misses, and its fate.
- **Rows.** Registry entries, `modularity-layering.yaml` rows (static or string, with their finding)
  and public names it adds, and the existing guard that reads them.
- **Tests.** How each test gets its object: fixture, store, working directory, an existing example's
  commands. Name an existing helper to reuse before you write one.

Each answer is a fact verified at the plan's commit, in `### Grounding`, or in its decision where it
changes the choice: such a fact is a decision, and the decision moves. Then read the plan as its
implementer: a work item that needs a file the plan does not name, or a choice between two
behaviours, means the plan is not finished.

## Putting the decisions to the author

Before you write the plan, sort each grounded decision (§8.2.33 AI6):

- **Settled.** A clause, a ruling or the phase entry decides it. Cite it.
- **Technical.** The code and the specification leave one defensible answer. Decide it; the grounding
  is the reason.
- **The author's.** It changes what an existing user sees or does; fills a gap in the design document
  or phase entry; widens or narrows the package against its entry; deletes or moves a user's data;
  trades time or a dependency against quality; or two defensible options give the user different
  things. In doubt, it is the author's.

Put each of the author's as `.claude/workflow/author.md`'s *Putting a choice to the author* says,
recommendation first, and record the rulings as `rulings.md` says. A package that changes what a user
sees usually has two to four; a mechanical one may have none, and the report says why. The build's
and the ship's models are the agents' (§8.2.56 BF1), not the plan's to propose.

**Under `/np-carry`, the plan is two helpers** (§8.2.56 BF2). The first ends here: it writes the
plan's file with `### Grounding` and drafted `### Decisions`, the author's marked, commits
`docs: WP<n> plan draft`, gates and pushes, and hands back `ASK` with the note
(`.claude/workflow/helper.md`). The second, that helper resumed or a fresh one reading the note
and the draft, as `helper.md` says (RUL-p808-2), records the rulings, writes the rest, runs the
self-check and finishes.

## Scope of one work package

One PR, green on tiers 1 and 2 before the stream's next package starts. A package its own PR cannot
verify is two; prefer the split that lets an analytic benchmark localise an error to one term (§7.1).

## What to write

`docs/plans/phase-<p>/wp<n>-<slug>.md`:

| Section | Content |
|---|---|
| Title + status | `# WP<n> — <name>`, **Status: planned, not started**, the date, the model and effort that wrote it (under `/np-carry`, each helper's), what it inherits |
| Normativity note | One paragraph: its phase plan, that `SPECIFICATION.md` governs, that identifiers are pointers |
| `## In brief` | Before the Execution brief; the template in `.claude/workflow/author.md` |
| `## Execution brief` | Scope, dependencies, requirement pointers, the subsections below. Link evidence; retell no earlier package |
| `### Decisions` | **The deliverable.** A table `Decision \| Choice \| Why/source`, about six rows (*The caps*), each a choice, not a detail. Resolve now each choice that affects correctness. *Why/source* ends "ruled by the author" with the ruling, or "decided by the plan" |
| `### Grounding` | *Grounding the plan*'s facts by decision (`D1`, `D2`, …), a bullet each: `path:symbol`, what it does today, what the change does. Facts only: no alternatives, history or restated specification. Cite symbols, not line numbers |
| `### Implementation details` | Optional, about 1,000 words: by item, the exact steps, layouts, commands and file formats a smaller model needs. Steps, not design: a choice belongs in *Decisions* |
| `### Work items` | A checklist in dependency order, one commit per item: `- [ ] 3. <files and deliverable> (D4); done when <tests> pass. **Executor:** <main, or a sub-agent type on a model>`. `<tests>` are the item's test files in backticks, or "the land's push gate", which runs no `ci` test, so an item whose code a `ci` test checks names that file too; never "Tier 2" or "the carried tests" alone. Name the files in backticks. An item outside the test scope (`SPECIFICATION.md` §8.2.13 N1, N3) is done when the code and review say so. After a group of items, `- [ ] 5. Compaction checkpoint. **Executor:** main` (§8.2.16 R11) |
| `### Verification` | In-scope tests only (N1): test file, tier, identifiers, oracle, tolerance source, command. Each claimed in-scope `VER-`/`VAL-` has its row |
| `### Out of scope` | Deferrals and their owner |
| `### Open questions` | Author rulings needed before implementation; ask the blocking ones before you commit |

**The caps.**

| What is counted | About | At most, with 10% |
|---|---|---|
| The plan, outside its Outcome annotations | 3,500 | 3,850 |
| Of those, the words outside `### Grounding` and `### Implementation details` | 1,500 | 1,650 |
| `### Implementation details` | 1,000 | 1,100 |

A count within its 10% needs no rewording; beyond it, trim prose or split the package. A plan that
needs more than six decisions holds them, and its report says why (§8.2.15 Q1; §8.2.16 R11; §8.2.33
AI15). The plan is an index and an execution contract: no per-item design, no `## Design` heading. A
new load-bearing derivation goes into the specification, which the plan links. Where the caps with
their allowance cannot hold the correctness-critical choices and their facts, split the package;
never omit a required check or a grounding fact to meet a count.

### Work items

Leave the boxes unticked; `/np-implement` ticks them. **Each item names its executor** (§8.2.16 R6,
R11): `main`, or a sub-agent type and model, such as `general-purpose` on Sonnet, high effort.

- A sub-agent takes only an independent, mechanical item whose checks it can run: a sweep, a slice,
  a rename, a fixed list of edits. Sonnet at high; Haiku only as `CLAUDE.md`'s *Models* allows, with
  the item covered in full by *Implementation details*, so it chooses nothing.
- Judgement on normative text, physics or numerics stays `main`.

**Lanes** (RUL-p722-1 to RUL-p722-3). On "Lanes where they pay", read `.claude/workflow/lanes.md`
and, once the items are drafted, judge the split by its *Can it be split* and *Does it pay*. Either
way write the `Lanes` row of `### Decisions`, and for a split the lane executors, the join item and
the lanes' table, as its *What the plan writes* says. On "Serial", the row says so; nothing else
changes.

The plan commits no tests: the implementer writes each with its item, from the *Verification* rows.
A decision that says *never*, *always* or *every* gets a row listing each point of failure, one
assertion each. An oracle looser than its decision is a defect.

### The stream's `current.md`

In `docs/plans/phase-<p>/current.md`, link the planned package and its live dependencies, another
stream's among them. Edit no other stream's page, nor `docs/plans/current.md` (the core's
*Streams*). The page's word target is in the *Handoff Rules* of `docs/plans/current.md`.

## Finishing

1. A necessary spec amendment goes in the same commit, and the plan says so. A ruling the author makes
   now goes into the package's record, `specification/history/wp<n>-<slug>.md`, as `rulings.md`,
   beside this file, says; a later ruling at the build or the ship joins it as a row. A new
   requirement identifier is born here, with its rows in its tier's table and the traceability
   matrix, so the plan's merge claims its number.
2. Run `review.md`'s *The self-check* on the plan and fix what it finds (§8.2.56 BF3).
3. Commit `docs: WP<n> implementation plan`, the identifiers in the body. Gate and push (the core),
   so another session can work from the branch.
4. Open the plan's PR by `.claude/workflow/finish.md`'s *PR contract*, which sets its title. Its In
   brief is the plan's; *What this delivers* says the plan is in and its merge approves it;
   *Verification* ticks the plan's gate and self-check. The author approves by merging, which claims
   the package on `main`; the build opens its own PR from `main` (the core's *The package's PR and
   branch*).
5. Report the path, the PR, the close calls, what the grounding pass changed, each spec amendment and
   the open questions. Then pause as `SKILL.md`'s *The pause* says; `/np-implement` runs in a later
   turn, after the plan's merge. A `/np-carry` helper instead hands back `DONE` with `review.md`'s
   manager's summary.
