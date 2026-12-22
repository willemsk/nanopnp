# Plan a work package

`/np-plan wp <n>` turns a package from the phase plan into an execution plan that `/np-implement`
can carry out without re-deciding anything that matters. Deliver the plan as a commit under
`docs/plans/`, not as a chat message.

## Before writing anything

1. If the package is absent from its phase plan or is marked **Provisional**, run `/np-plan amend`
   first.
2. Read `knowledge/index.md`, then read the relevant sections of the knowledge files touched by this
   package. Explicitly read `.claude/rules/physics-numerics.md`, `.claude/rules/python.md`, and
   `.claude/rules/tests.md` yourself so the plan obeys them.
3. Read `SPECIFICATION.md` §8.1, the specification sections the package implements, and its Appendix A
   rows. Collect the `FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`, and `RSK-` identifiers it
   discharges, the `IF-` interfaces it satisfies, the `ADR-` records that constrain it, and any open
   `OPN-` items in its area (remembering that closing an `OPN-` item requires a spec edit, and
   unresolved ones belong in `## Open questions`).
4. Read the package's scope, phase decisions, and verification rows, following a dependency link
   only if it constrains this package. Repair an absent or stale brief using the phase and WP
   headings.
5. Survey the code this package builds on (following *Models and executors* in the core) to identify
   what already exists, which empty package reserves a slot, and which seams accept the arguments
   you need.
6. Verify every library API named in the plan against its current documentation using Context7.

## Grounding the plan

The implementer is `np-builder` running on Opus 5.6 at high effort without access to this session's
context, while any sub-agent item is executed by the Sonnet or Haiku model assigned to it (§8.2.16
R11; §8.2.38 AN8; §8.2.56 BF1). Once the decisions are drafted and before you commit, read the code
that each decision and work item modifies or relies on, and settle every point the implementer would
otherwise have to guess (§8.2.15 Q1):

- **Where:** Identify each function, class, or constant that changes using `path:symbol`, and clarify
  whether the change belongs in that seam itself or in a caller of it.
- **Does it run:** Trace the call path to verify whether the code runs on the default path or only
  when a caller passes a hook, option, or extra. Note that recording on an optional callback records
  nothing when a caller passes none.
- **Shapes:** Specify all types, fields, units, payload keys, and file formats, including the exact
  layout of any new file or record.
- **Variants:** Account for every variant the obvious path might miss—such as supplied versus
  generated inputs, cached before versus after the change, an extra installed or absent, or an
  optional upstream stage present or absent—and state how each is handled.
- **Rows:** List any registry entries, `modularity-layering.yaml` rows (whether static or
  string-based, along with their finding), and public names the package adds, as well as the
  existing guard that reads them.
- **Tests:** State how each test obtains the object it checks—such as a fixture, store, working
  directory, or commands from an existing example—and name any existing helper to reuse before
  writing a new one.

Record each answer as a fact verified at the plan's commit inside `### Grounding`, or directly inside
its decision if the fact alters the choice (since a fact that alters a choice is itself a decision,
and the decision must be updated). Then read the finished plan from the implementer's perspective: if
any work item requires opening a file the plan does not name or choosing between two behaviours, the
plan is not yet complete.

## Putting the decisions to the author

Before writing the plan, classify each grounded decision (§8.2.33 AI6):

- **Settled:** A specification clause, an author ruling, or the phase entry already decides it. Cite
  that source.
- **Technical:** The code and the specification leave only one defensible answer. Decide it in the
  plan and use the grounding fact as the reason.
- **The author's:** The choice changes what an existing user sees or does, fills a gap in the design
  document or phase entry, widens or narrows the package relative to its entry, deletes or moves a
  user's data, trades time or a dependency against quality, or presents two defensible options that
  give the user different things. When in doubt, treat it as the author's.

Put each author decision to the author as described under *Putting a choice to the author* in
`.claude/workflow/author.md`, listing the recommended option first, and record the resulting rulings
as described in `rulings.md`. A package that changes what a user sees typically has two to four
author decisions; a mechanical package may have none, in which case the report explains why. The
models used for building and shipping belong to the agents (§8.2.56 BF1), and are not for the plan
to propose.

## Scope of one work package

Deliver one PR, or the stack the author chose (`.claude/workflow/stack.md`), that passes tiers 1 and 2
before the next package in the stream begins. If a package
cannot be verified within its own PR, split it into two packages, preferring a split that lets an
analytic benchmark isolate an error to a single term (§7.1).

## What to write

Write the plan to `docs/plans/phase-<p>/wp<n>-<slug>.md` with the following sections:

| Section | Content |
|---|---|
| Title + status | Begin with `# WP<n> — <name>`, followed by **Status: planned, not started**, the date, the model and effort that wrote it with one reason (`the package's signals`, `Fable's quota spent`, `to save Fable's quota`, `for speed`, `judged small`, or `judged harder`; RUL-p927-2, RUL-p927-7), plus each helper's model and effort under `/np-carry`, and what it inherits. |
| Normativity note | Include one paragraph stating the parent phase plan, that `SPECIFICATION.md` governs, and that all identifiers serve as pointers. |
| `## In brief` | Place this before `## Execution brief`, following the template in `.claude/workflow/in-brief.md`. |
| `## Execution brief` | State the scope, dependencies, requirement pointers, and the subsections below. Link to evidence rather than retelling earlier packages. |
| `### Decisions` | This is **the deliverable**. Provide a `Decision \| Choice \| Why/source` table of roughly six rows (*The word targets*), where each row states a choice rather than an implementation detail. Resolve every choice that affects correctness now, and end every *Why/source* cell with either `ruled by the author` (citing the ruling) or `decided by the plan`. |
| `### Grounding` | Group the facts from *Grounding the plan* by decision (`D1`, `D2`, …), with one bullet per fact stating `path:symbol`, what the code does today, and what the change does. Include verified facts only—no alternatives, history, or restated specification—and cite symbols rather than line numbers. |
| `### Implementation details` | Add this optional section (about 1,000 words) organised by work item to specify exact steps, layouts, commands, and file formats needed by a smaller model. Include execution steps only, as design choices belong in *Decisions*. |
| `### Work items` | Provide a checklist in dependency order with one commit per item, formatted as `- [ ] 3. <files and deliverable> (D4); done when <tests> pass. **Executor:** <main, or a sub-agent type on a model>`. Replace `<tests>` with the item's test files in backticks or `the land's push gate` (for an item that changes a screen, that screen's own files in `tests/gui/`; RUL-p827-3; and also name any `ci` test file that checks its code, since the push gate skips `ci` tests—never use `Tier 2` or `the carried tests` alone). For an item outside the test scope (`SPECIFICATION.md` §8.2.13 N1, N3), state `done when the code and review say so`. After each group of items, add `- [ ] 5. Compaction checkpoint. **Executor:** main` (§8.2.16 R11). |
| `### Verification` | List in-scope tests only (N1), specifying test file, tier, identifiers, oracle, tolerance source, and command. Ensure every claimed in-scope `VER-` or `VAL-` identifier has its own row. |
| `### Out of scope` | List all deferrals along with the owner responsible for each. |
| `### Open questions` | List any author rulings still needed before implementation; resolve all blocking questions before committing the plan. |

**The word targets.**

| What is counted | About |
|---|---|
| The plan, outside its Outcome annotations | 3,500 |
| Of those, the words outside `### Grounding` and `### Implementation details` | 1,500 |
| `### Implementation details` | 1,000 |

These are targets, and so are the six decisions. Trim what repeats the code, the specification or
another plan. Where a plan needs more to hold every choice that affects correctness, every required
check and every grounding fact, keep it whole, and give its counts and the reason in its report. Ask
the author for no ruling on length, and split a package for its scope, not its words (§8.2.15 Q1;
§8.2.16 R11; §8.2.33 AI15; RUL-p988-3). Treat the plan as an index and an execution contract: include no
per-item design prose and no `## Design` heading, and place any new load-bearing derivation in
`SPECIFICATION.md` and link to it from the plan.

Next, write the work items and update the stream's position page, then finish the plan as described
in `write.md` in this directory. Before the author approves the plan, `code-review` at medium reviews
it in a context that did not write it, and its findings are fixed (*The review* in `review.md`;
RUL-p855-1); the writer's self-check does not replace that review.
