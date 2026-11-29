# The ruling round and the records

`phase`, `amend` and `project` read this file. `wp` reads it when the author rules while a package is
planned. A ruling that changes a clause amends that clause in the same commit. The ruling's row names
the clause.

## Versions agree

Before you name a new version, these agree:

- §2.7 and its Versioning NOTE;
- §3's Release column and §8.1;
- `CHANGELOG.md` and `current.md`;
- the published tags (`git ls-remote --tags origin 'v0.*'`; a hosted clone is shallow).

The rule for versions, tags and `CHANGELOG.md` entries is `CONTRIBUTING.md`, *Versions and releases*. A disagreement goes into the round.

## What a phase inherits

1. `knowledge/index.md`, then `.claude/rules/physics-numerics.md` and `.claude/rules/python.md`. A
   path-scoped rule does not load while you write only Markdown.
2. `SPECIFICATION.md` §8.1: Phase n's row and its GUI and documentation increments. Then §8.4 and
   `specification/history/holds-now.yaml`, for the rulings that already bind Phase n, with the index
   for their records. Read a record only where a ruling bears on the phase. Cite a ruling already
   taken; never ask it again.
3. The previous phase plan. Read its `## End-of-phase report`, above all what it **carries**. Read its
   open `## Open decisions` rows. Read each **Live for later packages** line in its delivered summaries
   and WP Outcomes.
4. §10's open `OPN-` items and §9's `RSK-` register: which of them this phase retires or can close.
5. Each input note under `docs/plans/` that names this phase. Its decisions bind. Its open questions
   join the round.
6. Appendix A: the requirements tagged for this phase's version and not yet discharged.

## Draft the decisions

A phase decision is one that more than one package depends on, or one the author must own. Examples are:

- the order of evidence;
- a choice that each later package inherits;
- scope and deferrals;
- a new dependency;
- a spec amendment;
- versioning and the close.

Always cover these:

- **The gate, pre-registered.** Each completion criterion names its test, its tolerance and where the
  tolerance was argued. It names a predicted value where one is possible. It also names the **fallback
  on a miss**: investigate, argue the tolerance again (a spec amendment, never a quiet slackening), or
  waive and carry.
- **What the author supplies**: archive data, rulings that only the author can give, and observations
  by a person (QR-10). Give each the package that needs it and what happens if it does not arrive.
- **Who merges and who tags.** The author merges. A session can be unable to push tags, so say whether
  the close tags or prints the commands. Say whether it takes the release tag alone, with no `-alpha.N`
  (as §8.2.5 E5 ruled for Phase 3).

Draft each decision as one question with its identifiers. Give two to four options. For each option,
give its consequence for correctness, scope and gate cost, and the clause it amends. Put the
recommendation first, with the reason. Also draft:

- the **work-package sequence**;
- the numbered **completion criteria**. Each is checkable by a named test in the test scope of §8.2.13
  N1, by the code and review for an item outside it, or by a named observation;
- what the phase **excludes**, and where each excluded item goes.

## Put it to the author

Ask through `AskUserQuestion`, as *Putting a choice to the author* in `.claude/workflow/author.md` says. Each question also
carries the clause at stake and what is already ruled. Ask first the decisions that change the
package sequence, then the sequence, then the rest. Record a prose ruling in the author's words. If
`AskUserQuestion` is not available, put the questions in one numbered message and end the turn. If the
author volunteers a scope change, it is a ruling. Record it, then check again what it moves.

Stop when each decision is ruled, or left open with an owner. Never write the plan on a guess. Ask each
unruled decision that affects correctness. Or carry it into `## Open decisions` with the package that
must settle it.

## Where the rulings are written (§8.2.16 R3, R4, R11, R12)

- **A ruling round is a new record named after its unit** (§8.2.67 BQ9):
  `specification/history/phase-<p>.<k>-<slug>.md` for the k-th plan or amendment of Phase p,
  `wp<n>-<slug>.md` for a package (`wp7.03-…`), `pr<number>-<slug>.md` for a project plan or a chore,
  whose pull request is opened as a draft first for its number. It starts with the front matter
  `type: Ruling Record`, `title` and `description`. Then come `#### 8.2 <unit>: <title>, agreed <date>`,
  the unit `P7.2`, `7.03` or `p641`, a paragraph on how the round was taken, and the table
  `| # | Decision | Consequence | Clause changed, and when |`. Its rulings are `RUL-<unit>-<k>`, k from
  1 (`RUL-P7.2-1`), and a citation is that name alone. The lettered records and their citations stay.
- `specification/history/index.md` takes no line: the site lists the record from its front matter,
  and a phase's close writes its line (`uv run just listing specification/history`). The record's
  own `<record>.holds.yaml`, beside it, gets one `<id>: <where it holds now>` line per ruling, in
  order: the ruling's clause, `open: <the package that lands it>`, `spent` or `superseded by <id>`.
  A value that holds `: ` is single-quoted, as YAML needs (`RUL-7.03-1: 'open: WP7.04''s spike'`).
  `holds-now.yaml` takes no new line; a lettered ruling's line is still edited there in place.
  `uv run .claude/scripts/decisions.py --check` then passes; the site builds the decisions register.
- Each ruling amends its clause in the same commit. If a ruling sets a standing rule of process with no
  clause of its own, restate it in §8.4, with a pointer to the ruling (R3).
- **A ruling taken at a package's plan is a row of the package's own record**, `wp<n>-<slug>.md`,
  which the first such ruling creates. Mark it *Added <date>, at WP<n>'s plan.* An earlier ruling transcribed into a later record opens *Ruled <date>
  (<source>); recorded at <where>.* Either row takes its own date on the decisions page. A superseded
  ruling gets only a pointer in its first cell, such as *Its command names are amended by R12.* Its text
  stays.
- **A phase plan states its current scope** (R4). Rewrite an amended package entry to what holds now,
  with no `Amended` blockquote. Append the amendment's text to `docs/plans/phase-<n>/phase-<n>-record.md` as
  `## Amended <date> (<ids>)`, with the entry quoted as it was. If the record is missing,
  create it with `phase-4/phase-4-record.md`'s header: a title, a paragraph saying that it is read on demand,
  and `---`.

## Finishing

Gate and push (the core). Open or reuse the branch's PR against `main`, and do not ask. Its base is
`main` and its title is the commit's subject. Its body holds an In brief (`.claude/workflow/author.md`), the
rulings, what the level names, the open decisions, the checks run, and the attribution footer. If you
cannot create the PR, report the blocker and the pushed branch.
