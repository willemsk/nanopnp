# The ruling round

`phase`, `amend` and `project` read this file, then `rulings.md` beside it, which says where the
rulings are written.

## Versions agree

Before you name a new version, these agree:

- §2.7 and its Versioning NOTE;
- §3's Release column and §8.1;
- `CHANGELOG.md` and `current.md`;
- the published tags (`git ls-remote --tags origin 'v0.*'`; a hosted clone is shallow).

The rule for versions, tags and `CHANGELOG.md` entries is `CONTRIBUTING.md`, *Versions and releases*. A disagreement goes into the round.

## What a phase inherits

1. `knowledge/index.md`, then `.claude/rules/physics-numerics.md`, `.claude/rules/python.md` and
   `.claude/rules/tests.md`. A path-scoped rule does not load while you write only Markdown.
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
- **Who merges.** The author merges, and the repository tags each merge in merge order, the close's
  with the release tag alone (§8.4.1; §8.2.67 BQ11). Say whether the phase's close cuts a release.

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

## Finishing

Gate and push (the core). Open or reuse the branch's PR against `main`, and do not ask. Its base is
`main` and its title is the commit's subject. Its body holds an In brief (`.claude/workflow/in-brief.md`), the
rulings, what the level names, the open decisions, the checks run, and the attribution footer. If you
cannot create the PR, report the blocker and the pushed branch.
