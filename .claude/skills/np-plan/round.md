# The ruling round

`phase`, `amend`, and `project` read this file first, followed by `rulings.md` in the same
directory, which specifies where rulings are recorded.

## Versions agree

Before naming a new version, verify that all of the following sources agree:

- §2.7 and its Versioning NOTE;
- §3's Release column and §8.1;
- `CHANGELOG.md` and `current.md`;
- the published tags obtained via `git ls-remote --tags origin 'v0.*'` (remembering that a hosted
  clone is shallow).

Version numbers, tags, and `CHANGELOG.md` entries follow *Versions and releases* in
`CONTRIBUTING.md`. Bring any disagreement into the ruling round.

## What a phase inherits

1. Read `knowledge/index.md`, followed by `.claude/rules/physics-numerics.md`,
   `.claude/rules/python.md`, and `.claude/rules/tests.md`. Path-scoped rules do not load
   automatically while you are editing only Markdown.
2. Read `SPECIFICATION.md` §8.1 for Phase `n`'s row and its GUI and documentation increments. Then
   read §8.4 and `specification/history/holds-now.yaml`—along with the history index for their
   records—to identify the rulings that already bind Phase `n`. Read an individual record only where
   a ruling bears on the phase. Cite rulings that have already been taken, and never re-ask them.
3. Read the previous phase plan, paying particular attention to its `## End-of-phase report`
   (especially what it **carries**), its open `## Open decisions` rows, and every **Live for later
   packages** line in its delivered summaries and WP Outcomes.
4. Check §10's open `OPN-` items and §9's `RSK-` register to see which items this phase retires or can
   close.
5. Read every input note under `docs/plans/` that names this phase. Its existing decisions bind, and
   its open questions join the ruling round.
6. Check Appendix A for requirements tagged for this phase's version that have not yet been
   discharged.

## Draft the decisions

A phase decision is any choice that more than one package depends on, or that the author must own.
Common examples include:

- the order of evidence;
- a choice inherited by every later package;
- scope boundaries and deferrals;
- a new dependency;
- a specification amendment;
- versioning and phase closure.

Every phase round must cover these three topics:

- **Pre-registered gate:** Each completion criterion names its test, its tolerance, and where that
  tolerance was argued, along with a predicted value wherever possible. It also specifies the
  **fallback on a miss**: investigate, re-argue the tolerance (as a spec amendment, never a quiet
  slackening), or waive and carry.
- **What the author supplies:** List any archive data, author-only rulings, and human observations
  (`QR-10`) needed, specifying which package requires each item and what happens if it does not
  arrive on time.
- **Merge authority:** Note that the author merges every PR and the repository tags each merge in
  merge order, with only the close PR receiving the release tag (§8.4.1; §8.2.67 BQ11). State
  explicitly whether the phase's close cuts a release.

Draft each decision as a single question with its identifiers and two to four options. For each
option, state its consequences for correctness, scope, and gate cost, as well as any clause it
amends. List the recommended option first and explain why. Also draft:

- the **work-package sequence**;
- the numbered **completion criteria**, each verifiable by a named test within the test scope of
  §8.2.13 N1, by code and review for items outside that scope, or by a named observation;
- what the phase **excludes**, and where each excluded item goes.

## Put it to the author

Present the choices using `AskUserQuestion` as described under *Putting a choice to the author* in
`.claude/workflow/author.md`, including the clause at stake and any existing rulings in each
question. Ask decisions that affect the package sequence first, then confirm the sequence itself,
and then ask the remaining decisions. Record any prose ruling in the author's own words. If
`AskUserQuestion` is unavailable, present the questions in a single numbered message and end the
turn. If the author volunteers a scope change, record it as a ruling and re-check everything it
affects.

Stop questioning once every decision is either ruled or left open with a named owner. Never write the
plan on a guess: either ask every unruled decision that affects correctness, or carry it into
`## Open decisions` assigned to the package that must settle it.

## Finishing

Run the gate and push the branch as described in the core. Open or reuse the branch's PR against
`main` without asking for confirmation, using `main` as the base and the commit's subject as the PR
title. In the PR body, include an In brief (`.claude/workflow/in-brief.md`), the rulings, the items
named by the level, the open decisions, the checks run, and the attribution footer. If you cannot
create the PR, report the blocker and the pushed branch name.
