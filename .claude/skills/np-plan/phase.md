# Plan a phase

`/np-plan phase <n>` operates one level above `/np-plan wp`. It turns a row of `SPECIFICATION.md`
§8.1 into the author's rulings and a sequence of work packages, each small enough for a single PR.
It delivers a ruling record in `specification/history/` and `records/plans/phase-<n>/phase-<n>-<slug>.md`
in a single commit. Package-specific decisions belong to `/np-plan wp <n>`; this level decides only
what spans multiple packages.

It plans Phase `n` in **two turns**: a ruling round, in which nothing is committed, and the write-up.
`/np-plan amend <n>` amends a phase already in flight (*Amend a phase* below).

## Turn 1 — the ruling round

### 1. Preconditions

1. If a `records/plans/phase-<n>/phase-<n>-*.md` file already exists, treat this as an amendment: follow
   *Amend a phase* below instead.
2. Verify that Phase `n−1` is closed: its close package must be merged, its end-of-phase report
   written, and its `vX.Y.0` tag either published or set as the author's next step. If not, report
   this **first** and place the closure first in the ruling round—either finish closing Phase `n−1`,
   or obtain a ruling that Phase `n` overlaps it along with what Phase `n` must not do before the
   closure lands.
3. Confirm that all version references agree, as *Versions agree* in `rulings.md` says.

### 2. Collect what the phase inherits

Read all sources listed under *What a phase inherits* in `rulings.md`, and maintain a list of every
item that requires a decision.

### 3. Survey the codebase and put the decisions to the author

1. Produce a survey (following *Surveys* in the core) of the codebase that Phase `n`
   builds on. Cover what already exists, what is currently rejected with the name of a later phase,
   and which seams can accept what Phase `n` needs. From that survey, write the **"true of the
   codebase today"** list yourself, containing roughly five facts, each citing its file and
   function.
2. Draft the decisions and put them to the author as `rulings.md` says.

## Turn 2 — the write-up

### Breaking the phase into packages

- **One PR per package** (or the stack the author chooses at the package's plan;
  `.claude/workflow/stack.md`): Keep each package green on tiers 1 and 2 before starting the next package
  in its stream. If a package cannot be verified by the end of its own PR, split it into two
  packages.
- **Order by evidence** (§7.1): Sequence a closed form before 2WCD, and 2WCD before the ensemble.
- **Opening study first:** When a phase begins with an opening study, it fixes only itself. Plan
  the opening study in full, and list the remaining packages as **provisional**—stating each one's
  scope in one sentence and what it waits on, with no identifiers. Use `/np-plan amend` to plan
  them after the study reports.
- **Close package last:** Place the close package last and plan it now. It resolves or carries each
  open decision, re-runs the end-of-phase numbers on its own tree, writes the end-of-phase report,
  and prepares the `CHANGELOG.md` section and `CITATION.cff`. Its final commit on `main` receives
  the release tag (§2.7 Versioning NOTE), and `/np-ship phase <n>` ships it.
- Number the packages starting from `WP<phase>.01` (§8.4.4). Continue proposed `VER-`/`VAL-`
  identifiers from the sequence in Appendix A.

### What to write

**The ruling record:** Write the record as described in `rulings.md`, titled `Phase <n−1> exit and
Phase <n> decisions, agreed <date>`. Amend every clause changed by the rulings, and update §8.1's
row if the deliverable, gate, or estimate moved.

**`records/plans/phase-<n>/phase-<n>-<slug>.md`:** Write the phase plan in the voice of
`phase-3/phase-3-charge-pipeline.md`, using the sections below.

| Section | Content |
|---|---|
| Title + status | Use `# Phase <n> (<name>): <what it achieves>` as the title, followed by **Status: planned, not started**, the planned packages, the date, and the target release `v0.<n+1>`. |
| `## In brief` | Place this immediately after the status, using the template in `.claude/workflow/pr.md`. |
| Normativity note | Place this as the first paragraph of `## Context` (never inside `## In brief`), stating that `SPECIFICATION.md` governs, identifiers are pointers, and the rulings come from this round (`RUL-P<n>.<k>-<j>`). |
| `## Context` | State the question the phase answers, its gate, the "true of the codebase today" list, the `RSK-` items it retires, and what it excludes along with where each excluded item goes. |
| `## Design decisions` | Include a `Decision \| Choice \| Why` table where every row cites its ruling (`RUL-P<n>.<k>-<j>`). |
| `## Conventions established by earlier phases` | List inherited rules that no package may re-decide, each with its source pointer. |
| `## Work packages` | Add a `### WP<n> — <name> (<identifiers>)` subsection per package giving its scope, identifiers, proposed `VER-`/`VAL-` items with oracles, and Tier 3 legs. Mark provisional packages clearly and state what each waits on. Place the close package last, noting that the repository tags each merge in merge order (§8.4.1). |
| `## Open decisions` | Include a `# \| Decision \| Owner and status` table, marking the rulings taken in this round as **Settled by the author, <date>**. |
| `## What the author supplies` | Include an `Item \| Needed by \| If it does not arrive` table. |
| `## Verification` | List the gate commands, a `Package \| Tier \| Identifiers` table restricted to in-scope tests (N1), and **The phase is complete when:** followed by numbered criteria specifying the test, tolerance, prediction, and ruled fallback. |
| `## End-of-phase report` | List only the numbers the close package must report, each paired with the test that logs it; the close package fills in the values. |

Target 2,500 words, excluding the end-of-phase report (§8.4.4). Where the plan needs more, give its
count and the reason in its report, and ask for no ruling on it (RUL-p988-3).

**`records/plans/current.md` and the stream's page** (`.claude/workflow/core.md`, *Streams*):

- Create `records/plans/phase-<n>/current.md` as the stream's position page, containing its In brief
  and its Position (with Phase `n` planned and `/np-plan wp <n>` next), following the *Handoff Rules*
  of `current.md`.
- In `records/plans/current.md`, add Phase `n`'s stream line alongside any other open streams—up to
  three in total (§8.4.4)—replacing `No stream is open.` if present. Include only the phase,
  series, and link to its page; omit the state and next step, which live on the stream's own page
  (*Streams* in the core). Update any "not to be re-decided" entries superseded by the new
  rulings.
- For each package, ensure the plan names what it needs from any other open stream and which package
  delivers it.
- Modify `CLAUDE.md`, `.claude/workflow/`, or the skills only if a ruling changes the workflow.

### Finishing

1. Commit the changes on the working branch with the subject `docs: Phase <n> plan and the author's rulings (P<n>.<k>)`, listing the identifiers and ruling numbers in the commit body.
2. Run the gate, push the branch, and open the PR as described under *Finishing a round* in `rulings.md`,
   listing the package sequence in the PR body. Wait for the author to merge this PR before planning
   the first package.
3. Report the following items and then stop:
   - the changed file paths and the PR;
   - the rulings taken;
   - the package sequence, noting which packages are provisional;
   - the open decisions and their owners;
   - **what the author must supply and when**;
   - the next step.
4. Pause as described under *The pause* in `SKILL.md`.

## Amend a phase

`/np-plan amend <n>` keeps an active phase plan accurate, in the same two turns, and only for these
changes; `/np-plan project` re-plans later phases:

- **Provisional packages after an opening study reports:** Read its report and findings log, put the
  resulting decisions to the author, and replace the provisional entries.
- **Adding or dropping a package mid-phase:** Record the author's reason, the package's position in
  the sequence, and its identifiers.

1. Read the items under *What a phase inherits* in `rulings.md` that the amendment affects, and hold
   the ruling round.
2. Record the rulings in a new record, with only a pointer in any superseded ruling.
3. Rewrite each amended package entry to its current scope, and move its old text to the phase's
   record (*The records of a ruling* in `rulings.md`).
4. In one commit titled `docs: amend the Phase <n> plan — <what changed>`, update the plan's
   **Status**, `## Open decisions`, `## What the author supplies`, and `## Verification`, the
   Execution brief of every planned package affected, and `records/plans/phase-<n>/current.md`.
5. Finish as *Finishing a round* in `rulings.md` says. Report the updated file paths, the PR, the
   rulings, the current package list, the open decisions and their owners, and the next step. Then
   pause as described under *The pause* in `SKILL.md`.
