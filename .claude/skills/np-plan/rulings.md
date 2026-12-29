# The ruling round and its records

`phase`, `amend`, and `project` read this file first. `wp` reads *Put it to the author* and *The records of a ruling* whenever the author makes a ruling while a package is being planned, and a chore or a ship reads the second to record one.

## Versions agree

Before naming a new version, check that these sources agree, and bring any disagreement into the round: §2.7 and its Versioning NOTE; §3's Release column and §8.1; `CHANGELOG.md` and `current.md`; and the published tags from `git ls-remote --tags origin 'v0.*'` (a hosted clone is shallow). Versions, tags, and `CHANGELOG.md` entries follow *Versions and releases* in `CONTRIBUTING.md`.

## What a phase inherits

1. Read `knowledge/index.md`, `.claude/rules/physics-numerics.md`, `.claude/rules/python.md`, and `.claude/rules/tests.md`, because path-scoped rules do not load while you edit only Markdown.
2. Read §8.1 for Phase `n`'s row and its GUI and documentation increments, §8.4, and `specification/history/holds-now.yaml` with the history index, to find the rulings that already bind the phase. Read a record only where a ruling bears on the phase. Cite rulings already taken, and never ask them again.
3. Read the previous phase plan: what its `## End-of-phase report` **carries**, its open `## Open decisions` rows, and every **Live for later packages** line in its delivered summaries and Outcomes.
4. Check §10's open `OPN-` items and §9's `RSK-` register for what this phase retires or can close.
5. Read every input note under `records/plans/` that names this phase. Its decisions bind, and its open questions join the round.
6. Check Appendix A for requirements tagged for this phase's version and not yet discharged.

## Draft the decisions

A phase decision is a choice that more than one package depends on, or that the author must own: the order of evidence, a choice every later package inherits, scope and deferrals, a new dependency, a specification amendment, versioning, or the phase's closure. Where a decision rests on something that nothing has measured and a short run could settle, offer a spike (`/np-spike`) as one of the options, and say what the plan would do for each answer. The author starts it with that command, never this session (RUL-p1090-5). Every phase round covers these three:

- **Pre-registered gate:** Each completion criterion names its test, its tolerance and where that was argued, and a predicted value where possible. It also names the **fallback on a miss**: investigate, re-argue the tolerance (as a spec amendment, never a quiet slackening), or waive and carry.
- **What the author supplies:** Archive data, author-only rulings, and human observations (`QR-10`), with the package that needs each and what happens if it does not arrive.
- **Merge authority:** The author merges every PR and the repository tags each merge in merge order, with only the close PR taking the release tag (§8.4.1; §8.2.67 BQ11). Say whether the phase's close cuts a release.

Draft each decision as one question with its identifiers and two to four options, each with its consequences for correctness, scope, and gate cost and any clause it amends, the recommended one first with its reason. Also draft:

- the **work-package sequence**;
- the numbered **completion criteria**, each checked by a named test within the test scope of §8.2.13 N1, by code and review outside it, or by a named observation;
- what the phase **excludes**, and where each excluded item goes.

## Put it to the author

Ask with `AskUserQuestion` as *Putting a choice to the author* in `.claude/workflow/author.md` says, with the clause at stake and any existing ruling in each question. Ask first what affects the package sequence, then confirm the sequence, then ask the rest. If `AskUserQuestion` is unavailable, put the questions in one numbered message and end the turn. Record a prose ruling in the author's own words, and a scope change the author volunteers as a ruling, re-checking everything it affects.

Stop once every decision is ruled or left open with a named owner. Never write the plan on a guess: ask every unruled decision that affects correctness, or carry it into `## Open decisions` under the package that must settle it.

## The records of a ruling

These rules come from §8.2.16 R3, R4, R11 and R12:

- **One record per round, named after its unit** (§8.2.67 BQ9): `specification/history/phase-<p>.<k>-<slug>.md` for the `k`-th plan or amendment of Phase `p`, `wp<n>-<slug>.md` for a work package, or `pr<number>-<slug>.md` for a project plan or a chore, whose pull request is opened as a draft first to give the number. It holds front matter (`type: Ruling Record`, `title`, `description`), the heading `#### 8.2 <unit>: <title>, agreed <date>` (with `<unit>` such as `P7.2`, `7.03`, or `p641`), a paragraph on how the round was conducted, and the table `| # | Decision | Consequence | Clause changed, and when |`. Number the rulings `RUL-<unit>-<k>` from `1` (`RUL-P7.2-1`), and cite each by that identifier alone. The older lettered records stay as they are.
- **Its sidecar, `<record>.holds.yaml`,** takes one `<id>: <where it holds now>` line per ruling, in order: the ruling's clause, `open: <the package that lands it>`, `spent`, or `superseded by <id>`. Single-quote a value containing `: ` (`RUL-7.03-1: 'open: WP7.04''s spike'`). Edit a lettered ruling's line in place in `holds-now.yaml`, and add none there. Add no line to `specification/history/index.md` either: the site lists new records from their front matter, and the phase's close adds them with `uv run just listing specification/history`. Check with `uv run .claude/scripts/decisions.py --check`.
- **The clause changes in the same commit,** and the ruling's row names it. A standing process rule with no clause of its own is written in §8.4 with a pointer to the ruling (R3).
- **A ruling taken while a package is planned** is a row of the package's own record, created at the first one, that opens with *Added <date>, at WP<n>'s plan.* An earlier ruling transcribed into a later record opens with *Ruled <date> (<source>); recorded at <where>.* A superseded ruling keeps its text and gains only a pointer in its first cell, such as *Its command names are amended by R12.*
- **The phase plan states the current scope** (R4). Rewrite an amended package entry to what holds now, without an `Amended` blockquote, and append the previous entry verbatim to `records/plans/phase-<n>/phase-<n>-record.md` under `## Amended <date> (<ids>)`. Create that file, if needed, with the header of `phase-4/phase-4-record.md`: a title, a paragraph saying that the record is read on demand, and `---`.

## Finishing a round

Gate and push as the core says. Open or reuse the branch's PR against `main` as `.claude/workflow/pr.md` says, titled with the commit's subject. Its body holds an In brief, the rulings, the items the level names, the open decisions, the checks run, and the attribution footer.
