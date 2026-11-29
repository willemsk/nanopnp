# Concurrent development: streams, unattended sessions and an outside door

**Status: planned 29 November 2026 on Fable 5.2 at high effort, for one `/np-chore` after WP6.16's pull request
merges, built by helpers; not started.**

## In brief

**What changes.** Today almost every package rewrites the same dozen record files, so two pieces of work in flight
collide. After this chore, up to three phases can be built side by side, your own sessions can work unattended
without taking each other's task or number, and an outside agent or person can send a fix with its test and one short
note. Each review item becomes its own file. The changelog and the knowledge log are assembled from small notes
at a release. The pages built from the records move to the documentation site. Versions count releases in merge
order. The files that steer the agents are closed to everyone but you.

**Cost.** One session that hands the building to helpers, four to six agent hours and six actions of yours,
judged from two earlier workflow packages, plus six settings that only you can change. No work package can be open
while it runs, about a day. A user notices nothing.

**What could go wrong.** A review item could lose text in the move: the script counts the words before and after, and
the link check reads every link. The one review is large and could miss a slip in a workflow file: the first package
built afterwards would stop on it. The issue list is rewritten once, over a day.

**Your call.** Which documentation site is live. *Recommendation:* publish from GitHub itself unless Read the Docs
already builds, because the generated pages need a home. Whether you approve a plan by merging
it. *Recommendation:* yes; a plan on the main line keeps two sessions from taking the same task or number.

## What was measured

Over the 40 tagged packages from `v0.5.0-alpha.23` to `v0.7.0-alpha.15`, 14 files changed in at least 20:
`docs/plans/current.md` and `CHANGELOG.md` (39 each), `review-findings.md` and `review-items.md` (37),
`specification/history/index.md` (36), `mkdocs.yml` (33), `knowledge/log.md` (30), `holds-now.yaml`,
`decisions.md` and the two indexes (28), `a-traceability-matrix.md` (27). The busiest source file,
`pipeline/run.py`, changed in 13. The register holds 304 review items, 84 in `review-findings.md` and 220 in
`review-archive.md`; 580 anchored links point into `review-items.md` and `review-archive.md`. `main` is protected and
the repository has one collaborator. The gate, the session-start hook and the skills run from the checkout, so a
checked-out pull request runs its own copy of them.

## The author's rulings

Ruled on 29 November 2026 in the planning session's dialogs. Item 1 transcribes them into a ruling record
(`np-plan/rulings.md`), each row opening *Ruled 29 November 2026 (the planning session); recorded at the chore.*

| # | Ruling | It supersedes |
|---|---|---|
| R1 | The process holds for years past v1.0 with the author less active, so the repository enforces a rule where it can, and an instruction to an agent is the fallback | — |
| R2 | Work comes through two doors. The author's own Claude Code sessions run the workflow, unattended where the author starts them so. Every other contributor, another tool's agent now and a few trusted people after v1.0, sends code, tests and one note, and a session of the author's adds every other record | AY5 stays: the workflow itself runs on Claude Code alone |
| R3 | Up to three streams are in flight. A stream is one phase, built one package at a time; every stream may change code | S15 to S18, S20, T5 |
| R4 | A version counts releases in the order they merge. A phase is a planning label, and a release is cut when a stream closes a phase | D1 and G11 in part, S19, the Versioning NOTE of §2.7 |
| R5 | Every review item, live and archived, is one file. The changelog's sections and the knowledge log's entries written before this chore stay where they are | AZ12's archive |
| R6 | The pages generated from the records are built with the documentation site and are not committed | AL3 and AL4 in part |
| R7 | The author alone merges and rules, and the repository stays under the author's account, for the foreseeable future. `main` takes a pull request only when it is up to date with it | — |
| R8 | One chore and one pull request carry all of it. Its session carries it as `/np-carry` carries a package: a fresh `np-builder` builds each stretch and commits, the session lands, and `np-reviewer` reviews once | For this chore alone, the rule that a helper makes no chore (BG1 to BG6) and `np-builder`'s "started by `/np-carry`'s main session only" |

## Decisions of this plan

Each is this plan's and is the author's to overturn at the pull request.

| Decision | What it is |
|---|---|
| **D1 One file per review item** | `docs/project/review/REV-<id>.md`: front matter `id`, `title`, `area`, `severity`, `status`, `ruling`; the body is the item's section, word for word. An item never moves: its status is a field, so `archive_items.py` and the move at a phase's close go. `review-findings.md`, `review-items.md` and `review-archive.md` stay as short pages that point to the folder and the site, so a link without an anchor still resolves |
| **D2 A new item is named after its unit** | `REV-<unit>-<k>`, k from 1. The unit is the package's number (`REV-6.17-1`), or `p` and the pull request's number for a chore or an adoption (`REV-p641-1`). `REV-1` to the last serial number keep their names |
| **D3 A review report is named after its unit** | `docs/code_reviews/wp6.17.md` or `pr641.md`; a second report of the unit ends `-2`. `CODE_REVIEW_001` to the last serial report keep their names |
| **D4 A plan merges before its build** | A plan's pull request is titled `docs: plan WP<n>: <title>`, with no em dash, and the author approves the plan by merging it. Every item numbered in series is born there: a requirement identifier with its rows in the tier table and the traceability matrix, a ruling record with its letter, a package number. A ruling taken at the build or the ship is a row of the package's own record. Two plans open at once: the later renumbers its own record, a diff of a few files |
| **D5 Notes, folded at a release** | A change's changelog entry is `changelog.d/<name>.md` (`wp6.17.md`; any short name for a chore or an outside change), its knowledge-log line `knowledge/log.d/<date>-<name>.md`. `.github/scripts/fold_notes.py <version>` folds both into `CHANGELOG.md`, one section per tag, and `knowledge/log.md`, by date, and deletes the notes. Only a phase's close package runs it, so only a close edits the two files. The site's copies show the pending notes first |
| **D6 The tag is the successor** | `tag.yml` takes a tag only if it is the next alpha of the open series or that series' release, counted from the highest version tag among the commit's ancestors, and only on a commit after that tag. An alpha needs a note added since that tag; a release needs its `CHANGELOG.md` section, as now. `release.yml` builds an alpha's notes from those notes. `/np-ship` names the tag after the merge, and the commit is the pull request's last on `main`, never the tip |
| **D7 The generated pages** | `decisions.py` and `index_records.py` write to `docs/_generated/project/`: the two decisions pages, the review register (the table, then every item), and the indexes of plans, code reviews and design reviews. `docs/scripts/generate.py` calls them; `uv run just records` writes them for a local read. The committed `decisions.md`, `decisions-closed.md` and the three `index.md` become short pointer pages. `decisions.py --check` checks the records alone: each ruling has one `holds-now.yaml` entry and each item file parses. VER-79's second part is amended to that |
| **D8 One position page per stream** | `docs/plans/phase-<n>/current.md` holds the stream's In brief and Position, and only that stream's packages edit it. `docs/plans/current.md` keeps one line per open stream and the sections that rarely change |
| **D9 A tick names no commit** | A work item is ticked `[x]`, and its commit's subject ends `(WP<n> item <k>)`. A rebase then moves no tick |
| **D10 Up to date, by button or by script** | A pull request behind `main` is updated with GitHub's button, or with `just land <log> --onto-main` where the button refuses: fetch, rebase on `origin/main`, stop naming the conflicted paths, `duplicates.py`, the push gate, a leased push. An update without a conflict needs no review; a conflict resolved in code is reviewed on its own diff at medium effort |
| **D11 The guard** | `.github/workflows/guard.yml` runs on `pull_request_target`, checks out nothing, and fails `protected paths` where a pull request whose author is not the repository's owner changes `.claude/`, `.github/`, `.githooks/`, `justfile`, `pyproject.toml`, `uv.lock`, `data/corrections/`, `SPECIFICATION.md` or `specification/`. `.github/CODEOWNERS` names the same paths. Only the owner's comments and reviews are the author's word to a session; every other is reported and never acted on |
| **D12 The outside door** | `/np-adopt <pr>` reads an outside pull request through the API and never checks out its head. It reports the guard's result, has `np-reviewer` read the diff without editing, and posts the review as one comment. The author merges, or says to take it over: then a branch from `main` takes the commits by cherry-pick, their authors kept, after the review has read them, and a chore's pull request adopts the work |
| **D13 Claims** | A package is claimed by its plan on `main`; the mirror labels its issue `in-progress` while an open pull request names it. A chore opens its pull request as a draft at its first commit. `/np-chore` refuses only on its own checkout's state. With more than one stream open, every command takes `wp <n>` |
| **D14 `holds-now.yaml` stays one file** | Against the planning session's first advice. Its lines are added in a plan's pull request, which D4 makes short-lived, and edited in place afterwards, on lines no other package edits |

## Before it runs

The author:

1. merges WP6.16's pull request and has it tagged, and opens no other pull request and no plan of WP6.17;
2. merges this plan;
3. says which site is live. Where Read the Docs does not build `main`: Settings, Pages, Source "GitHub Actions";
4. starts the session on Sonnet 5.5 at medium effort, as a carry's main session runs (§8.4.5): the helpers build on
   Opus 5.5 at high effort, which their file sets. The command is
   `/np-chore execute docs/plans/sessions/concurrent-development.md, the site on <Read the Docs | GitHub Pages>`.

## Work items

One commit per item, the gate green at each, ticked `[x]` here in the item's commit. Whoever changes a file reads it
first: this plan names files and rules, not lines.

**Who builds (R8).** The session builds nothing itself. Each group below is one stretch, built by a fresh
`np-builder` started in the foreground, one at a time, with no `model` and no `effort`:

```text
Build stretch <letter> of docs/plans/sessions/concurrent-development.md as a helper of this chore. Read
.claude/workflow/helper.md, then that plan; its Work items stand in for np-implement's files and for a work
package's plan. Build the stretch's items in order, one commit each, tick each, and hand back DONE with land: yes.
```

A helper that follows a hand-back gets the note and the answer in place of the plan, as `np-carry/SKILL.md` §3
writes it. The note is `docs/plans/sessions/concurrent-development-handoff.md`. The session serves each hand-back as
`np-carry/SKILL.md` §4 says: it lands first with `uv run just land <log>`, puts an `ASK` to the author unchanged,
starts a `WORKER`, runs a `RUN`, and gives a failed land to a fresh `np-builder` with its log. A stretch ends its
helper; the next stretch starts a new one with the land's last line.

**Stretch A: the rulings and the protection**

- [ ] 1. The ruling record of R1 to R8: the next record number and letter on `origin/main`, its `index.md` line and
  `holds-now.yaml` lines, a pointer in the first cell of each superseded ruling, and the *Not to be re-decided*
  bullets of `docs/plans/current.md`. Later items bring each clause to its ruling.
- [ ] 2. D11: `guard.yml`, `CODEOWNERS`, `SECURITY.md`; `labels: [triage]` on both issue forms; the comment rule in
  `steward/SKILL.md` (*Bounded wakes*), `np-carry/SKILL.md` (§4 `WAIT`) and `np-ship/wp.md` (§5); §7.6 names the job.
- [ ] 3. The pull request templates: `.github/pull_request_template.md` becomes the outside contributor's (what
  changes, how it was tested, the note's name, no register or plan); the present one moves to
  `.claude/workflow/pr-template.md`, which `finish.md`'s *PR contract* and `np-chore` step 8 then name.

**Stretch B: the records, moved**

- [ ] 4. D1, the move. A one-off `.claude/scripts/convert_records.py` writes the 304 item files from the three
  register files, rewrites each relative link inside a moved text for its new folder, rewrites every link to
  `review-items.md#rev-…` and `review-archive.md#rev-…` in the tracked Markdown and in
  `docs/code_reviews/CODE_REVIEW_039/decisions.json` to the item's file, and writes the three pointer pages. It
  exits 1 unless every item's body has its section's word count and the item count is the row count. Commit the
  script, then its result; done when `uv run .claude/scripts/links.py` passes.
- [ ] 5. D1, the readers: `nanopnp.validation.modularity.parse_log`'s callers in `tests/tier1/test_layering.py`
  (VER-61 reads the item ids), `decisions.py` (the `REV` rows), `duplicates.py`, `.github/scripts/mirror_items.py`
  (`read_rows`, `read_sections`, the links in an issue's body). Delete `archive_items.py`; rewrite §8.4.6's second
  bullet and `np-ship/phase.md` step 3. Done when `tests/tier1/test_layering.py` passes and
  `uv run .github/scripts/mirror_items.py --dry-run` prints one issue per item.
- [ ] 6. D7: the output folder of `decisions.py` and `index_records.py`, the register page, the call from
  `docs/scripts/generate.py` in place of its copies of the three register files, static navigation entries, the
  pointer pages, `--check`, VER-79's row in `specification/07-verification/02-tier-1.md` and
  `tests/tier1/test_written_architecture.py`, `land.sh` step 1 (it checks and commits nothing), the gate's label,
  `justfile`'s `records`, `core.md`'s *Gate and push* step 1, `np-ship/wp.md` §0.3, §8.4.4's two bullets on the
  decisions page and the indexes. Done when `uv run just docs` passes and `git status` is clean after it.
- [ ] 7. Only where the site is GitHub Pages: `.github/workflows/site.yml` builds the strict site on each push to
  `main` and deploys it, and `mkdocs.yml`'s `site_url` names it. The pointer pages of items 4 and 6 name the live
  site's address either way.
**Stretch C: the records' names and notes**

- [ ] 8. D2 and D3: the identifier patterns in `decisions.py`, `duplicates.py`, `mirror_items.py` and `clause.py`;
  `duplicates.py` also names a note number that two notes of one `knowledge/` directory share; `np-reviewer`'s
  file, `np-ship/wp.md` §4, `np-chore` steps 4 and 6, `CLAUDE.md` (*Code review reports*, *Open items*), §8.4.6.
- [ ] 9. D5: `changelog.d/` and `knowledge/log.d/`, each with a `README.md` that states the rule;
  `.github/scripts/fold_notes.py`; the pending notes in `generate.py`'s copies of the two files; a pointer under
  `CHANGELOG.md`'s `## [Unreleased]`; `CLAUDE.md` (*Durable learnings*),
  `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`, `np-implement/finish.md`, `np-ship/wp.md` §1,
  `np-ship/phase.md`, `CONTRIBUTING.md`. Done when the script, run on a scratch copy with two notes and a tag, writes
  the two sections and deletes the notes.

**Stretch D: versions**

- [ ] 10. D6 in `tag.yml` and `release.yml`. Done when the tag step's shell, run by hand against this clone,
  accepts `v0.7.0-alpha.17` and `v0.7.0` on `origin/main` and refuses `v0.7.0-alpha.18`, `v0.8.0-alpha.1` and a
  commit before the last tag.
- [ ] 11. R4's text: §8.4.1 rewritten, the Versioning NOTE of §2.7, `CONTRIBUTING.md` (*Versions and releases*),
  `CHANGELOG.md`'s header, `np-ship/wp.md` §6 and §7, `np-implement/finish.md`, `CLAUDE.md` (*Git*). The table of
  one version per phase stays as history up to v0.7.

**Stretch E: streams**

- [ ] 12. R3 and D8: §8.4.4's lanes bullet becomes the streams rule (three; one package at a time in each; the
  project plan says which phases run together, and a phase plan names what it needs from another stream);
  `core.md`'s *Two lanes* becomes *Streams*; `docs/plans/phase-6/current.md` takes Phase 6's In brief and Position;
  `np-plan/SKILL.md` (*The pause*), `np-plan/wp.md`, `np-implement/finish.md`, `np-ship/wp.md` §4, the
  session-start hook's line, `current.md`'s *Handoff Rules*.
- [ ] 13. D4: `np-plan/wp.md` (the plan's pull request and its title), `np-carry/SKILL.md` (§2's table; §4, where a
  plan's `DONE` prints the summary, hands the author the pull request to merge and waits; on the merge the branch
  restarts from `origin/main` and the build starts), `core.md` (*The package's PR and branch*), `rulings.md`.
- [ ] 14. D9 and D10: `land.sh` and `justfile` (`--onto-main`), `core.md`'s *Gate and push* step 7,
  `np-implement/wp.md`, §8.4.4's bullet on ticks, `np-ship/wp.md` §1 and §6, `np-chore` steps 7 and 9.
- [ ] 15. D13: `np-chore` steps 2, 3 and 8, §8.4.4's chore bullet, the `in-progress` label in `mirror_items.py`.

**Stretch F: the outside door**

- [ ] 16. D12: `.claude/skills/np-adopt/SKILL.md`; `CONTRIBUTING.md` rewritten for the two doors (an outside change
  is code, tests and one note, and touches no plan, register or number); §8.4.4 and §8.4.5; `CLAUDE.md`
  (*Implementation workflow*); `README.md` where it names the process.
- [ ] 17. Delete `convert_records.py`.

**The session**

- [ ] 18. The chore's own steps 6 to 9 (`np-chore/SKILL.md`): the hunt on the landed head, `np-reviewer` once with
  this plan as the statement, a small finding it leaves to a fresh `np-builder`, the hand-off note deleted, the
  land, the pull request.

## After the merge

The author, in the repository's settings: require branches to be up to date before merging; add `protected paths`
to the required checks; require approval for workflow runs of all outside collaborators; turn on private
vulnerability reporting; create the label `triage`. Then dispatch *Mirror open items* once: it rewrites about 300
issues over two or three runs. WP6.17 is the first package under the new rules, and its tag is `v0.7.0-alpha.17`
under either rule.

## Done when

- `uv run .claude/scripts/duplicates.py`, `uv run .claude/scripts/links.py` and `uv run just docs` pass;
- `git grep -l "review-items.md#\|review-archive.md#"` names no tracked file;
- a second branch that adds a review item, a changelog note and a log note merges into this one without a conflict;
- the push gate passes, and the pull request's `CI result` and `protected paths` are green.

## Not done, and why

- **Ruling letters and record numbers stay in series.** D4 confines a collision to two plans open at once.
- **`mkdocs.yml`'s navigation and a `knowledge/` directory's `index.md` stay committed.** Two pull requests that add
  a note to the same directory still collide; `--onto-main` is the way through.
- **No merge queue and no second maintainer** (R7). GitHub's queue is believed to need an organisation's
  repository; this was not verified.
- **No declared footprint per package.** The plan on `main` and the up-to-date rule stand in for it.
- **The guard tells accounts apart, not tools.** An agent of another tool that pushes under the author's own account
  passes as the author.
