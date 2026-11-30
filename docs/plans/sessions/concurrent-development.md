# Concurrent development: streams, unattended sessions and an outside door

**Status: planned 29 November 2026 on Fable 5.2 at high effort, for one `/np-chore` before WP6.17's plan,
built by helpers, its twenty items ticked and merged. Rebased on WP6.16's merge the same day.**

## In brief

**What changes.** Today almost every package rewrites the same dozen record files, so two pieces of work in flight
collide. After this chore, up to three phases can be built side by side, your sessions can work unattended
without taking each other's task or number, and an outside agent or person can send a fix with its test and one short
note. Each review item becomes its own file. The changelog, the knowledge log and each folder's list are assembled
at a release. New rulings and notes are named so that two cannot clash. The pages built from the records move to the
documentation site. Versions count releases in merge order, and the repository tags a merge itself. The files that
steer the agents are closed to everyone but you.

**Cost.** One session that hands the building to helpers, five to seven agent hours and six actions of yours, judged
from two earlier workflow packages, plus six settings of yours. No work package can be open while it
runs, about a day. A user notices nothing.

**What could go wrong.** A review item could lose text in the move: the script counts the words, and the link
check reads every link. The one large review could miss a slip in a workflow file: the next package would
stop on it. The issue list is rewritten once.

**Your call.** Which documentation site is live. *Recommendation:* publish from GitHub itself unless Read the Docs
already builds, because the generated pages need a home. Whether you approve a plan by merging it.
*Recommendation:* yes; a plan on the main line keeps two sessions from taking the same task.

## What was measured

Over the 40 tagged packages from `v0.5.0-alpha.23` to `v0.7.0-alpha.15`, 14 files changed in at least 20:
`docs/plans/current.md` and `CHANGELOG.md` (39 each), `review-findings.md` and `review-items.md` (37),
`specification/history/index.md` (36), `mkdocs.yml` (33), `knowledge/log.md` (30), `holds-now.yaml`,
`decisions.md` and the two indexes (28), `a-traceability-matrix.md` (27). The busiest source file,
`pipeline/run.py`, changed in 13. The register holds 306 review items, 86 in `review-findings.md` and 220 in
`review-archive.md`; 584 anchored links point into `review-items.md` and `review-archive.md`, counted after
WP6.16's merge. `main` is protected and
the repository has one collaborator. The gate, the session-start hook and the skills run from the checkout, so a
checked-out pull request runs its own copy of them.

## The author's rulings

Ruled on 29 November 2026 in the planning session's dialogs. Item 1 transcribes them into a ruling record
(`np-plan/rulings.md`), the last of the lettered series, each row opening *Ruled 29 November 2026 (the planning
session); recorded at the chore.*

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
| R9 | What still collides after that is taken out twice over. New ruling records and knowledge notes are named so that two cannot clash, and a folder's list is assembled, not written by each change. The landing script repairs what is left: two additions to one list, two takers of one number | The letter series and the note numbers, for new items |
| R10 | A pull request that comes into conflict is repaired on the author's word. A workflow leaves a note on it; a session stops watching at green, as now | — |
| R11 | The repository tags a merged package itself, in the order of the merges | AI5 and AI8 in part |

## Decisions of this plan

Each is this plan's and is the author's to overturn at the pull request.

| Decision | What it is |
|---|---|
| **D1 One file per review item** | `docs/project/review/REV-<id>.md`: front matter `id`, `title`, `area`, `severity`, `status`, `ruling`; the body is the item's section, word for word. An item never moves: its status is a field, so `archive_items.py` and the move at a phase's close go. `review-findings.md`, `review-items.md` and `review-archive.md` stay as short pages that point to the folder and the site, so a link without an anchor still resolves |
| **D2 A new item is named after its unit** | `REV-<unit>-<k>`, k from 1. The unit is the package's number (`REV-6.17-1`), or `p` and the pull request's number for a chore or an adoption (`REV-p641-1`). `REV-1` to the last serial number keep their names |
| **D3 A review report is named after its unit** | `docs/code_reviews/wp6.17.md` or `pr641.md`; a second report of the unit ends `-2`. `CODE_REVIEW_001` to the last serial report keep their names |
| **D4 A plan merges before its build** | A plan's pull request is titled `docs: plan WP<n>: <title>`, with no em dash, and the author approves the plan by merging it. A new requirement identifier is born there, with its rows in the tier table and the traceability matrix, and so is the package's ruling record. A ruling taken at the build or the ship is a row of the package's own record |
| **D5 Notes, folded at a close** | A change's changelog entry is `changelog.d/<name>.md` (`wp6.17.md` for a package; any other short name for a chore or an outside change), its knowledge-log line `knowledge/log.d/<date>-<name>.md`. `.github/scripts/fold_notes.py <version>` folds both into `CHANGELOG.md`, one section per tag, and `knowledge/log.md`, by date, and deletes the notes; it also completes the lists of D16. Only a phase's close package runs it, and one close is open at a time, so the folded files have one writer |
| **D6 The repository tags a merge** | `tag.yml` runs on each push to `main`, one run at a time. A push that adds `changelog.d/wp<n>.md` gets the next alpha of the open series on its last commit; a push that sets `CITATION.cff`'s version to a release whose `CHANGELOG.md` section it carries gets that release's tag. The next tag is counted from the highest version tag among the commit's ancestors. `release.yml` builds an alpha's notes from the notes added since that tag. A dispatch stays for a repair by hand. `/np-ship` has no step after the merge |
| **D7 The generated pages** | `decisions.py` and `index_records.py` write to `docs/_generated/project/`: the two decisions pages, the review register (the table, then every item), and the indexes of plans, code reviews and design reviews. `docs/scripts/generate.py` calls them; `uv run just records` writes them for a local read. The committed `decisions.md`, `decisions-closed.md` and the three `index.md` become short pointer pages. `decisions.py --check` checks the records alone: each ruling has one `holds-now.yaml` entry and each item file parses. VER-79's second part is amended to that |
| **D8 One position page per stream** | `docs/plans/phase-<n>/current.md` holds the stream's In brief and Position, and only that stream's packages edit it. `docs/plans/current.md` keeps one line per open stream and the sections that rarely change |
| **D9 A tick names no commit** | A work item is ticked `[x]`, and its commit's subject ends `(WP<n> item <k>)`. A rebase then moves no tick |
| **D10 Up to date, by button or by script** | A pull request behind `main` is updated with GitHub's button, or with `just land <log> --onto-main` where the button refuses: fetch, rebase on `origin/main`, the repair of D17, `duplicates.py`, the push gate, a leased push. An update without a conflict, or with one D17 repaired, needs no review; a conflict resolved by hand in code is reviewed on its own diff at medium effort |
| **D11 The guard** | `.github/workflows/guard.yml` runs on `pull_request_target`, checks out nothing, and fails `protected paths` where a pull request whose author is not the repository's owner changes `.claude/`, `.github/`, `.githooks/`, `justfile`, `pyproject.toml`, `uv.lock`, `data/corrections/`, `SPECIFICATION.md` or `specification/`. `.github/CODEOWNERS` names the same paths. Widened at the pull request by the author's word of 29 November 2026 (REV-p644-1): `CLAUDE.md`, `AGENTS.md` and `docs/plans/` join the paths everywhere they are written, and `changelog.d/wp*`, a package's note, joins the guard's list alone, an outside note under any other name staying allowed. By the word's reason, the files that steer the agents, `CLAUDE.md`, `AGENTS.md` and `.claude/` are matched at any depth, since Claude Code loads a nested `CLAUDE.md` and a nested `.claude/`'s skills (the pull-in's review, [pr644](../../code_reviews/pr644.md)). Widened again by the author's word of 29 November 2026 on the same pull request (REV-p644-3): `.mcp.json`, whose servers a session may start, `CLAUDE.local.md` at any depth, loaded as `CLAUDE.md` is, and `.devcontainer/`, which builds the container a session can run in, join the paths everywhere they are written. Widened a third time by the author's word of 29 November 2026 on the same pull request (REV-p644-4): `.devcontainer.json` at the root, which Codespaces and VS Code also read, joins the paths everywhere they are written. Only the owner's comments and reviews are the author's word to a session; every other is reported and never acted on |
| **D12 The outside door** | `/np-adopt <pr>` reads an outside pull request through the API and never checks out its head. It reports the guard's result, has `np-reviewer` read the diff without editing, and posts the review as one comment. The author merges, or says to take it over: then a branch from `main` takes the commits by cherry-pick, their authors kept, after the review has read them, and a chore's pull request adopts the work |
| **D13 Claims** | A package is claimed by its plan on `main`; the mirror labels its issue `in-progress` while an open pull request names it. A chore opens its pull request as a draft at its first commit. `/np-chore` refuses only on its own checkout's state. With more than one stream open, every command takes `wp <n>` |
| **D14 `holds-now.yaml` takes no new line** | It keeps the lettered rulings, whose lines are still edited in place. A record of D15 holds its own lines in `<record>.holds.yaml` beside it, in the same form, and `decisions.py` and `clause.py` read both. Against the planning session's first advice, the old file is not split |
| **D15 A ruling record is named after its unit** | From this chore's merge a new record is `specification/history/wp7.03-<slug>.md` for a package, `phase-7.<k>-<slug>.md` for the k-th plan or amendment of a phase, `pr<number>-<slug>.md` for a project plan or a chore, which opens its pull request as a draft first. Its heading is `#### 8.2 <unit>: <title>, agreed <date>`, and its rulings are `RUL-<unit>-<k>`: `RUL-7.03-1`, `RUL-P7.2-1`, `RUL-p641-1`. A citation is that name alone. The lettered records and their citations stay |
| **D16 A folder's list is assembled** | A new knowledge note is `knowledge/<folder>/<slug>.md`, with no number in its name or title and with `title` and `description` in its front matter. No change adds a line to a folder's `index.md`, in `knowledge/` or in `specification/history/`: `fold_notes.py` adds the lines of the files a list lacks, from their front matter, at a close. `nanopnp.validation.okf` gains the full listing of a folder, listed files first; `uv run just listing <folder>` prints it, and the site's pages and navigation are built from it. `generate.py` writes the navigation to an ignored `mkdocs.generated.yml`, which every build reads, and no longer rewrites `mkdocs.yml`; the fold brings `mkdocs.yml` up to date |
| **D17 The repair** | Under `--onto-main`, a conflict in a Markdown or YAML record in which both sides only added lines keeps both, `main`'s first; a conflict in `uv.lock` alone takes `main`'s file and runs `uv lock`; any other conflict stops and names its paths. Then `duplicates.py --renumber origin/main` gives each requirement identifier the branch adds under a number `main` holds the next free one, in the lines the branch added. `.github/workflows/conflicts.yml` runs on each push to `main` and leaves one comment on each open pull request that now conflicts, naming the command |

## Before it runs

The author:

1. opens no other pull request and no plan of WP6.17: WP6.16 is merged and tagged `v0.7.0-alpha.16`;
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

- [x] 1. The ruling record of R1 to R11, the last with a letter: the next record number and letter on
  `origin/main`, its `index.md` line and `holds-now.yaml` lines, a pointer in the first cell of each superseded
  ruling, and the *Not to be re-decided* bullets of `docs/plans/current.md`. Later items bring each clause to its
  ruling.
- [x] 2. D11: `guard.yml`, `CODEOWNERS`, `SECURITY.md`; `labels: [triage]` on both issue forms; the comment rule in
  `steward/SKILL.md` (*Bounded wakes*), `np-carry/SKILL.md` (§4 `WAIT`) and `np-ship/wp.md` (§5); §7.6 names the job.
- [x] 3. The pull request templates: `.github/pull_request_template.md` becomes the outside contributor's (what
  changes, how it was tested, the note's name, no register or plan); the present one moves to
  `.claude/workflow/pr-template.md`, which `finish.md`'s *PR contract* and `np-chore` step 8 then name.

**Stretch B: the records, moved**

- [x] 4. D1, the move. A one-off `.claude/scripts/convert_records.py` writes the 306 item files from the three
  register files, rewrites each relative link inside a moved text for its new folder, rewrites every link to
  `review-items.md#rev-…` and `review-archive.md#rev-…` in the tracked Markdown and in
  `docs/code_reviews/CODE_REVIEW_039/decisions.json` to the item's file, and writes the three pointer pages. It
  exits 1 unless every item's body has its section's word count and the item count is the row count. Commit the
  script, then its result; done when `uv run .claude/scripts/links.py` passes.
- [x] 5. D1, the readers: `nanopnp.validation.modularity.parse_log`'s callers in `tests/tier1/test_layering.py`
  (VER-61 reads the item ids), `decisions.py` (the `REV` rows), `duplicates.py`, `.github/scripts/mirror_items.py`
  (`read_rows`, `read_sections`, the links in an issue's body). Delete `archive_items.py`; rewrite §8.4.6's second
  bullet and `np-ship/phase.md` step 3. Done when `tests/tier1/test_layering.py` passes and
  `uv run .github/scripts/mirror_items.py --dry-run` prints one issue per item.
- [x] 6. D7: the output folder of `decisions.py` and `index_records.py`, the register page, the call from
  `docs/scripts/generate.py` in place of its copies of the three register files, static navigation entries, the
  pointer pages, `--check`, VER-79's row in `specification/07-verification/02-tier-1.md` and
  `tests/tier1/test_written_architecture.py`, `land.sh` step 1 (it checks and commits nothing), the gate's label,
  `justfile`'s `records`, `core.md`'s *Gate and push* step 1, `np-ship/wp.md` §0.3, §8.4.4's two bullets on the
  decisions page and the indexes. Done when `uv run just docs` passes and `git status` is clean after it.
- [x] 7. Only where the site is GitHub Pages: `.github/workflows/site.yml` builds the strict site on each push to
  `main` and deploys it, and `mkdocs.yml`'s `site_url` names it. The pointer pages of items 4 and 6 name the live
  site's address either way. *Not built: the author named Read the Docs, which builds `main` and each pull
  request (BQ6); `site_url` already names it, and the pointer pages name https://nanopnp.readthedocs.io/.*
**Stretch C: names, notes and lists**

- [x] 8. D2 and D3: the identifier patterns in `decisions.py`, `duplicates.py`, `mirror_items.py` and `clause.py`;
  `np-reviewer`'s file, `np-ship/wp.md` §4, `np-chore` steps 4 and 6, `CLAUDE.md` (*Code review reports*,
  *Open items*), §8.4.6.
- [x] 9. D14 and D15: the record's name, heading and ruling names in `np-plan/rulings.md`; the patterns and the
  holds files in `decisions.py`, `clause.py` and `duplicates.py`; `.github/scripts/prose-only.sh` takes
  `specification/history/*.holds.yaml` for prose; VER-79's row and its test read both kinds of holds file; §8.4's
  opening paragraph and `specification/history/index.md`'s say how a ruling is cited. Done when
  `uv run .claude/scripts/clause.py RUL-0.00-1` finds a scratch record with its holds line, and the scratch record is
  removed.
- [x] 10. D5: `changelog.d/` and `knowledge/log.d/`, each with a `README.md` that states the rule;
  `.github/scripts/fold_notes.py`; the pending notes in `generate.py`'s copies of the two files; a pointer under
  `CHANGELOG.md`'s `## [Unreleased]`; `CLAUDE.md` (*Durable learnings*), `np-implement/finish.md`,
  `np-ship/wp.md` §1, `np-ship/phase.md`, `CONTRIBUTING.md`. Done when the script, run on a scratch copy with two
  notes and a tag, writes the two sections and deletes the notes.
- [x] 11. D16: the listing in `src/nanopnp/validation/okf.py`; `generate.py` (the copies of each `index.md`, the
  navigation into `mkdocs.generated.yml`, nothing written to `mkdocs.yml`); `.gitignore`; the build commands of
  `justfile`, `ci.yml`, `land.sh` step 3, `.readthedocs.yaml` and `CONTRIBUTING.md`, which read the generated
  configuration; `justfile`'s `listing`; the fold's two steps in `fold_notes.py`;
  `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`, `knowledge/index.md`'s opening line,
  `CLAUDE.md` (*Durable learnings*), `core.md`'s *Gate and push* step 3, `np-ship/wp.md` §0.3. Where Read the Docs
  refuses a configuration that `pre_build` writes, its build runs the same commands under `build.commands`. Done
  when `uv run just docs` passes with one scratch note that no `index.md` lists, the note shows in the built
  folder's page, and `git status` is clean after it.

**Stretch D: versions**

- [x] 12. D6 in `tag.yml` and `release.yml`. Done when the tag step's shell, run by hand against this clone, gives
  `v0.7.0-alpha.17` for a push that adds `changelog.d/wp6.17.md`, gives `v0.7.0` for a push that sets that version
  with its section, gives nothing for a push that adds `changelog.d/a-fix.md`, and refuses a commit before the last
  tag.
- [x] 13. R4's and R11's text: §8.4.1 rewritten, the Versioning NOTE of §2.7, `CONTRIBUTING.md` (*Versions and
  releases*), `CHANGELOG.md`'s header, `np-ship/wp.md` §6 and §7 (no step after the merge; a later `/np-ship`
  reports the tag the repository gave), `np-ship/phase.md` step 5, `np-implement/finish.md`, `CLAUDE.md` (*Git*).
  The table of one version per phase stays as history up to v0.7.

**Stretch E: streams**

- [x] 14. R3 and D8: §8.4.4's lanes bullet becomes the streams rule (three; one package at a time in each; one
  close open at a time; the project plan says which phases run together, and a phase plan names what it needs from
  another stream); `core.md`'s *Two lanes* becomes *Streams*; `docs/plans/phase-6/current.md` takes Phase 6's In
  brief and Position; `np-plan/SKILL.md` (*The pause*), `np-plan/wp.md`, `np-implement/finish.md`, `np-ship/wp.md`
  §4, the session-start hook's line, `current.md`'s *Handoff Rules*.
- [x] 15. D4: `np-plan/wp.md` (the plan's pull request and its title), `np-carry/SKILL.md` (§2's table; §4, where a
  plan's `DONE` prints the summary, hands the author the pull request to merge and waits; on the merge the branch
  restarts from `origin/main` and the build starts), `core.md` (*The package's PR and branch*).
- [x] 16. D9, D10 and D17: `land.sh` and `justfile` (`--onto-main` with the repair), `duplicates.py --renumber`,
  `.github/workflows/conflicts.yml`; `core.md`'s *Gate and push* step 7, `np-implement/wp.md`, §8.4.4's bullet on
  ticks, `np-ship/wp.md` §1 and §6, `np-chore` steps 7 and 9, `steward/SKILL.md` (the workflow's comment tells the
  author and starts nothing). Done when the rehearsals of *Done when* pass in a scratch clone.
- [x] 17. D13: `np-chore` steps 2, 3 and 8, §8.4.4's chore bullet, the `in-progress` label in `mirror_items.py`.

**Stretch F: the outside door**

- [x] 18. D12: `.claude/skills/np-adopt/SKILL.md`; `CONTRIBUTING.md` rewritten for the two doors (an outside change
  is code, tests and one note, and touches no plan, register or number); §8.4.4 and §8.4.5; `CLAUDE.md`
  (*Implementation workflow*); `README.md` where it names the process.
- [x] 19. Delete `convert_records.py`.

**The session**

- [x] 20. The chore's own steps 6 to 9 (`np-chore/SKILL.md`): the hunt on the landed head, `np-reviewer` once with
  this plan as the statement, a small finding it leaves to a fresh `np-builder`, the hand-off note deleted, the
  land, the pull request.

## After the merge

The author, in the repository's settings: require branches to be up to date before merging; add `protected paths`
to the required checks; require approval for workflow runs of all outside collaborators; turn on private
vulnerability reporting; create the label `triage`. Then dispatch *Mirror open items* once: it rewrites about 300
issues over two or three runs. WP6.17 is the first package under the new rules: its merge is tagged
`v0.7.0-alpha.17` by the repository, the number it would have had.

## Done when

- `uv run .claude/scripts/duplicates.py`, `uv run .claude/scripts/links.py` and `uv run just docs` pass;
- no tracked file links to `review-items.md#…` or `review-archive.md#…`: `links.py` passes, and what
  `git grep -l "review-items.md#\|review-archive.md#"` still names is code spans in older plans and in this line,
  and truncated probe text in `docs/code_reviews/CODE_REVIEW_039/raw/probes.md` (the review of PR #644,
  [pr644](../../code_reviews/pr644.md));
- rehearsed in a scratch clone: two branches that each add a review item, a changelog note, a log note, a ruling
  record and a note in one knowledge folder merge one after the other without a conflict;
- rehearsed there too: two branches that each add a requirement under the same next number, with its two table
  rows; `just land <log> --onto-main` on the second ends with both rows and two numbers, and stops on a third branch
  that changes a line the first changed;
- the push gate passes, and the pull request's `CI result` is green. `protected paths` runs on
  `pull_request_target`, from `main`'s copy of `guard.yml`, so it first runs on the pull request after this
  one's merge, and passes an owner's pull request unread; it is checked there (the review of PR #644).

## Not done, and why

- **A new requirement still meets another at the end of the same tables.** The specification's tables are not split
  into files; D17 repairs the meeting.
- **A real overlap still stops.** Two changes to one clause, one line of code or one stored number are the check
  working, and a session resolves them.
- **A repair waits for the author's word** (R10): no session watches a pull request after its checks are green.
- **No merge queue and no second maintainer** (R7). GitHub's queue is believed to need an organisation's
  repository; this was not verified.
- **No declared footprint per package.** The plan on `main` and the up-to-date rule stand in for it.
- **The guard tells accounts apart, not tools.** An agent of another tool that pushes under the author's own account
  passes as the author.
