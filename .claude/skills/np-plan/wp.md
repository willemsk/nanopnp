# Plan a work package

`/np-plan wp <n>` turns a package of the phase plan into an execution plan that `/np-implement` can carry out without re-deciding anything that matters. Deliver it as a commit under `records/plans/`, not as a chat message. Under `/np-carry`, the first helper stops once the decisions have been put to the author, and the second begins at *What to write*.

## Before writing anything

1. If the package is absent from its phase plan or marked **Provisional**, `/np-plan amend` comes first. A standalone package (`WP0.<pr>`) has no phase plan: check that it fits (*Standalone packages* in the core), and draft its `## Scope` from the author's request, which its plan's file holds until the plan replaces it.
2. Read `knowledge/index.md`, then the sections of the knowledge files this package touches. Read `.claude/rules/physics-numerics.md`, `.claude/rules/python.md`, and `.claude/rules/tests.md` yourself, so that the plan obeys them.
3. Read `SPECIFICATION.md` §8.1, the sections the package implements, and its Appendix A rows. Collect the `FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`, and `RSK-` identifiers it discharges, the `IF-` interfaces it satisfies, the `ADR-` records that constrain it, and any open `OPN-` items in its area (closing one needs a specification edit; an unresolved one belongs in `### Open questions`).
4. Read the package's scope, phase decisions, and verification rows (for a standalone package, the author's request and the open packages' plans that it could overlap), following a dependency's link only if it constrains this package. Repair an absent or stale brief from the phase and WP headings.
5. Survey the code this package builds on (*Surveys* in the core): what exists, which empty package reserves a slot, and which seams accept the arguments you need.
6. Check every library API the plan names against its current documentation with Context7.

## Grounding the plan

The implementer is `np-builder`, on Opus 5.6 or Sonnet 5.6 at high effort as its stretch's scope says, without this session's context, and a sub-agent item goes to the Sonnet or Haiku model it names (§8.2.16 R11; §8.2.38 AN8; §8.2.56 BF1). Once the decisions are drafted, read the code that each decision and work item changes or relies on, and settle every point the implementer would otherwise guess (§8.2.15 Q1):

- **Where:** Name each function, class, or constant that changes, as `path:symbol`, and whether the change belongs in that seam or in a caller of it.
- **Does it run:** Trace the call path, and say whether it runs by default or only when a caller passes a hook, option, or extra. Recording on an optional callback records nothing when a caller passes none.
- **Shapes:** Specify types, fields, units, payload keys, and file formats, with the exact layout of any new file or record.
- **Variants:** List every variant the obvious path misses, such as supplied versus generated inputs, cached before versus after the change, an extra installed or absent, or an optional upstream stage present or absent, and how each is handled.
- **Rows:** List the registry entries, `modularity-layering.yaml` rows (static or string-based, with their finding), and public names the package adds, and the guard that reads each.
- **Tests:** Say how each test obtains the object it checks (a fixture, store, working directory, or an existing example's commands), and name the existing helper to reuse.

Record each answer, checked at the plan's commit, inside `### Grounding`. A fact that alters a choice is itself a decision, so update the decision. The plan is complete when no work item needs a file the plan does not name or a choice between two behaviours.

## Putting the decisions to the author

Classify each grounded decision (§8.2.33 AI6):

- **Settled:** A specification clause, an author ruling, or the phase entry decides it. Cite that source.
- **Technical:** The code and the specification leave one defensible answer. Decide it in the plan, with the grounding fact as the reason.
- **The author's:** The choice changes what an existing user sees or does, fills a gap in the design document or phase entry, widens or narrows the package, deletes or moves a user's data, trades time or a dependency against quality, or gives the user different things under two defensible options. When in doubt, treat it as the author's.
- **Untested:** The choice rests on a method, an accuracy, or a cost that nothing has measured, and a short run could settle it. Offer the author a spike (`/np-spike`) as one of the options, and say what the plan would do for each answer. Never start one from a plan. If the author takes it, give them the command `/np-spike <question>` to run in a session of its own. The decision then waits in `### Open questions`, and the plan stays unfinished, until the spike's pull request merges (RUL-p1090-5).

Put each of the author's decisions as `.claude/workflow/author.md` says, and record the rulings as `rulings.md` beside this file says. A package that changes what a user sees typically has two to four; a mechanical one may have none, and its report says why. The ship's model belongs to its agent (§8.2.56 BF1), and each stretch's builder model follows its scope, which the plan states without asking (*Work items*, **Builders**).

**A standalone package's scope is the author's.** Put the drafted `## Scope` to the author as the first question of the first call, with the reason it is neither a chore nor a phase's work, and record the answer as `RUL-0.<pr>-1`, in a record that quotes the request. The call's other questions assume the drafted scope. If the author changes it, ground the plan again on the new scope, and ask again each question that the change affects.

**Scope.** Deliver one PR, or the stack the author chose (`.claude/workflow/stack.md`), green on Tiers 1 and 2 before the stream's next package begins. Split a package that cannot be verified within its own PR, preferably so that an analytic benchmark isolates an error to a single term (§7.1).

## What to write

Write `records/plans/phase-<p>/wp<n>-<slug>.md` with these sections:

| Section | Content |
|---|---|
| Title + status | `# WP<n> — <name>`, then **Status: planned, not started**, the date, the model and effort that wrote it with `as recommended` or `the author's pick` (RUL-p1284-6), each helper's model and effort under `/np-carry`, and what it inherits. |
| Normativity note | One paragraph: the parent phase plan (for a standalone package, that it has none and that the author's ruling sets its scope), that `SPECIFICATION.md` governs, and that identifiers are pointers. |
| `## In brief` | The template in `.claude/workflow/pr.md`, before `## Execution brief`. |
| `## Scope` | For a standalone package alone, before `## Execution brief`: what it delivers, what it leaves out, its numbered completion criteria, each checked as *Verification* says, why it is neither a chore nor a phase's work, and the open packages and pull requests it overlaps, with the order of their merges. |
| `## Execution brief` | The scope, dependencies, requirement pointers, and the subsections below. Link to evidence rather than retelling earlier packages. |
| `### Decisions` | **The deliverable:** a `Decision \| Choice \| Why/source` table of roughly six rows (*The word targets*), each a choice rather than an implementation detail. Settle every choice that affects correctness, and end each *Why/source* cell with `ruled by the author` (citing the ruling) or `decided by the plan`. |
| `### Grounding` | The facts of *Grounding the plan* by decision (`D1`, `D2`, …), one bullet each: `path:symbol`, what the code does today, and what the change does. Verified facts only, with no alternatives, history, or restated specification, and symbols rather than line numbers. |
| `### Implementation details` | Optional, about 1,000 words, by work item: the exact steps, layouts, commands, and file formats a smaller model needs. Choices belong in *Decisions*. |
| `### Work items` | A checklist in dependency order, one commit per item: `- [ ] 3. <files and deliverable> (D4); done when <tests> pass. **Executor:** <main, or a sub-agent type on a model>`. See *Work items* below. |
| `### Verification` | In-scope tests only (N1): test file, tier, identifiers, oracle, tolerance source, and command, with a row for every in-scope `VER-` or `VAL-` identifier claimed. |
| `### Out of scope` | Every deferral, with its owner. |
| `### Open questions` | Any author ruling still needed. Resolve every blocking one before committing the plan. |

**The word targets.**

| What is counted | About |
|---|---|
| The plan, outside its Outcome annotations | 3,500 |
| Of those, the words outside `### Grounding` and `### Implementation details` | 1,500 |
| `### Implementation details` | 1,000 |

These are targets, and so are the six decisions. Trim what repeats the code, the specification or another plan. Where a plan needs more to hold every choice that affects correctness, every required check and every grounding fact, keep it whole, and give its counts and the reason in its report. Ask the author for no ruling on length, and split a package for its scope, not its words (§8.2.15 Q1; §8.2.16 R11; §8.2.33 AI15; RUL-p988-3). Include no per-item design prose and no `## Design` heading; a new load-bearing derivation goes in `SPECIFICATION.md`, with a link from the plan.

## Work items

Leave every checkbox unticked, and commit no test code: the implementer writes each test with its item from the *Verification* rows.

- **Done when:** Name the item's test files in backticks, or `the land's push gate`, and also any `ci` test file that checks its code, since the push gate skips `ci` tests. For an item that changes a screen, name that screen's own files in `web/tests/` and `tests/gui/` (RUL-p827-3), each new test placed as `.claude/rules/tests.md` says (*Where a GUI test goes*). Never write `Tier 2` or `the carried tests` alone. For an item outside the test scope (`SPECIFICATION.md` §8.2.13 N1, N3), write `done when the code and review say so`.
- **Checkpoints:** After each group of items, add `- [ ] 5. Compaction checkpoint. **Executor:** main` (§8.2.16 R11).
- **Executor** (§8.2.16 R6, R11): Keep judgement on normative text, physics, or numerics on `main`. Give a sub-agent only an independent, mechanical item whose checks it can run itself, such as a sweep, slice, rename, or fixed list of edits: `general-purpose` on Sonnet at high effort, or Haiku where *Models* in `CLAUDE.md` allows and *Implementation details* leaves it no choices.
- **Amendments go with their behaviour** (REV-8.11-3): The item that builds a behaviour also amends its clause of `SPECIFICATION.md` (text, NOTE, or `VER-` row), never a later records item. A records item may carry the changelog fragment, the user guide, and the hand-off.
- **Builders:** Add a row to `### Decisions`, `D<k>. Builders | stretch 1 (items a to b): <model>, stretch 2 (items c to d): <model>, … | what each stretch touches; decided by the plan`, with each stretch's model from *Models by scope* in the core. A stretch ends at a checkpoint, and a plan with none is one stretch. For lanes, name each lane's model.
- **Delivery:** Add the `Delivery` row to `### Decisions` with the author's answer and, for a stack, each part's closing item (*What the plan writes* in `.claude/workflow/stack.md`).
- **Lanes** (RUL-p722-1 to RUL-p722-3): Add the `Lanes` row. If the author chose "Lanes where they pay", judge the drafted items by *Can it be split* and *Does it pay* in `.claude/workflow/lanes.md`, and write a split as *What the plan writes* there says. If the author chose "Serial", say so in the row.

A decision that says *never*, *always*, or *every* has a verification row listing each point of failure, with one assertion per point. An oracle looser than its decision is a defect.

## Finishing

1. Amend `SPECIFICATION.md` in the same commit for whatever the plan decides now, note each amendment in the plan, and define any new requirement identifier here, with its row in its tier's table and in the traceability matrix, so that merging the plan claims its number. Record the author's rulings in `specification/history/wp<n>-<slug>.md`; later ones, at the build or the ship, become new rows.
2. In `records/plans/phase-<p>/current.md`, link the plan and its live dependencies, other streams' included, within the word target of *Handoff Rules* in `records/plans/current.md`. A standalone package names its next step in its plan's **Status** line instead.
3. Run *The self-check* below and fix what it flags (§8.2.56 BF3).
4. Commit as `docs: WP<n> implementation plan`, with the identifiers in the body, and gate and push.
5. Open the plan's PR as a draft, or bring a standalone package's already open one up to date (*The PR contract* in `.claude/workflow/pr.md`) with the plan's In brief. Say under *What this delivers* that the plan is ready and that merging approves it, tick the gate and the self-check under *Verification*, and add this unticked box, which the review ticks (`review.md`):
   ``- [ ] Fresh-context review: `code-review` at high on the plan's head, before the author approves it (RUL-p855-1).``
6. Report the plan's path, the PR, any close calls, any count over a word target with its reason, what the grounding changed, every specification amendment, and any open questions. Then pause (*The pause* in `SKILL.md`); `/np-implement` runs after the plan merges. A `/np-carry` helper returns `DONE` with *The manager's summary* (`.claude/workflow/author.md`), and its note's **Next** names the main session's review of the plan.

## The self-check

Before committing, check the plan against the code at the current head, running no tests. Every item passes or is fixed first; a fix that would change an author's ruling goes to the author. This does not replace the review, which reads the committed plan in a context that did not write it (RUL-p855-1).

1. Every claim in `### Grounding` holds: each symbol exists and behaves as described.
2. Every decision agrees with `SPECIFICATION.md` and the author's rulings, and its *Why/source* cell ends as *What to write* says.
3. Every choice that is the author's was put to the author.
4. Every work item names its files, its decisions, its executor, and a done-criterion of the kinds *Work items* allows, and can be completed without opening a file the plan does not name or choosing between two behaviours. The `Builders` row names a model for every stretch, and the `Lanes` and `Delivery` rows are present where the author was asked; a split meets every condition of *Can it be split* and its estimates satisfy *Does it pay* in `.claude/workflow/lanes.md`, and a stack's row and closing items match *What the plan writes* in `.claude/workflow/stack.md`.
5. Every verification row says how its test obtains its object, every *never*, *always*, or *every* has an assertion per point of failure, and every claimed in-scope `VER-` or `VAL-` identifier has its row.
6. Every section of *What to write* is present, a standalone package's `## Scope` included, the report gives the reason for any count over *The word targets*, and the In brief is at most 275 words with no identifiers or backticks.
7. Every deferral names its owner, and every open question genuinely blocks implementation.
8. Any change to specified behaviour amends its clause in `SPECIFICATION.md` in the same commit (*Amendments go with their behaviour*).
