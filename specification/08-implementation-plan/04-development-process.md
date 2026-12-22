---
type: Process
title: "8.4 Development process"
description: "States the rules in force on versions, the loop, the test scope, plans, agents and models, and open items, each with its ruling."
---

### 8.4 Development process

These are the author's rulings that are in force, set a standing rule and have no clause of their
own, restated in the present tense. Each rule ends in its sources: the ruling in
[the history](../history/index.md), read on demand, or the file that carries the rule. A ruling that
amends a clause lives in that clause. From §8.2.16 R3 on, a ruling with no clause to amend is written
here once. A lettered ruling is cited with its record, `§8.2.67 BQ9`. A record written after §8.2.67 is
named after its unit, a package, a phase's plan or a pull request, and its rulings after it:
`RUL-7.03-1`, `RUL-P7.2-1`, `RUL-p641-1`, each cited by that name alone. (§8.2.67 BQ9)

#### 8.4.1 Versions and releases

* A version is a git tag, never a number in `pyproject.toml` or in the package. The procedure is
  `CONTRIBUTING.md`, *Versions and releases*. (§2.7; §8.2.4 D1)
* A version counts releases in the order they merge. A phase is a planning label: a release `vX.Y.0`
  is cut when a stream closes a phase, and it takes the next minor version, whichever stream closes.
  Up to v0.7 one minor version was one phase (§2.7). An alpha `vX.Y.Z-alpha.N` counts the merged
  packages of the open series `vX.Y.Z` in the order they merge, not a package's number within its
  phase. (§8.2.4 D1 and §8.2.7 G11 in part; §8.2.67 BQ4)
* The repository tags a merge. `.github/workflows/tag.yml` runs on each push to `main`, one run at a
  time, and `.github/scripts/next_tag.sh` reads the changes since the highest version tag among the
  push's last commit's ancestors. Where they add a package's changelog note, `changelog.d/wp<n>.md`,
  the commit takes the next alpha of the open series; where they set `CITATION.cff`'s version to a
  release whose `CHANGELOG.md` section the commit carries, that release's tag alone, so a phase's close
  takes no alpha tag on the same commit; any other change takes none. A commit that the last version
  tag does not precede is refused, so versions on `main` only increase. The workflow then starts the
  release with the full matrix: a release's notes are its `CHANGELOG.md` section, an alpha's
  pre-release notes the changelog notes added since the tag before it. A dispatch of `tag.yml` with the
  tag and the commit stays for a repair by hand. `/np-ship` has no step after the merge, and a later
  one reports the tag the repository gave. (§8.2.5 E5; §8.2.33 AI5 and AI8 in part; §8.2.67 BQ11)
* A change writes its changelog entry as a note, `changelog.d/<name>.md`, never a line of
  `CHANGELOG.md`. A phase's close package folds the notes with `.github/scripts/fold_notes.py`, each
  into the section of the first tag that holds it or of the release the close cuts, and sets
  `CITATION.cff`'s version and `date-released`. (§8.2.36 AL14 in part; §8.2.67 BQ9, BQ11)

#### 8.4.2 The loop

* Before a push, `.claude/hooks/gate.sh run` passes on the tree being pushed. The session that pushes
  starts it in the background and waits for it in the same turn, and the push guard refuses a tree
  it has not passed. A pass of the commit hook, which runs no test, never stands in for it. (§7.6;
  §8.2.11 L3; RUL-p822-1, RUL-p822-2)
* A session or an agent SHALL run by hand only the tests its change can affect: the test files it changed,
  and those that cover the code it changed or a caller of it. It SHALL NOT start a whole tier, the
  whole browser suite or the default selection; the push gate and CI run those. A test that failed is
  run again alone, by its node id. Where a change's reach cannot be told, as of a shared fixture, a
  dependency or a base class, it runs the folders the change reaches. (RUL-p975-1)
* A prose-only change, one confined to Markdown, the history's holds files (`holds-now.yaml` and each
  record's `*.holds.yaml`) and the workflow under `.claude/`
  but `.claude/scripts/decisions.py`, which a test loads, skips the lock check, `mypy` and the tests
  in the commit hook, the push gate and CI alike; ruff and the records' check still run, and
  the push gate's `records` tests. `.github/scripts/prose-only.sh` is the one definition. (§7.6; §8.2.56
  BF11)
* The gate refuses with its reason on standard error and one JSON object carrying the deny
  top-level and as `hookSpecificOutput`, exit 0; failing to print it exits 2. Once a
  clone sets `core.hooksPath .githooks`, git's `pre-push` (`gate.sh check-push`) also refuses a push
  whose tree has no `push` stamp. (§8.2.25 AA5; §8.2.26 AB1)
* The session-start hook fetches `origin/main` into the primary checkout and fast-forwards a clean
  `main` that is behind it. In any other state it writes nothing and prints a warning. A failed fetch
  or a failed `uv sync` is a warning and never fails the session. (§8.2.16 R7;
  `.claude/hooks/session-start.sh`)
* Python 3.14 is the development and continuous-integration default and 3.12 the minimum. Lazy imports
  (PEP 810) are not adopted. (§8.2.10 J5, J6; §8.2.53 BC22; OPN-09)
* In-code prose follows one rule: a docstring on every public function, class and method of `src/`
  (a dunder method counts as public), a one-line docstring on every module, none on a test or private
  code, and a comment only where the code cannot say why it is so and for the source of a physical
  constant. (§8.2.11 L4, L10; `.claude/rules/python.md`)

#### 8.4.3 The test scope

The scope itself, with the tolerance rule, is the NOTE of [7.1](../07-verification/01-strategy.md)
(§8.2.13 N1, N3). The process around it:

* A test's name or first line says which silent failure it catches. The implementer writes each test
  with its work item; a plan commits none and lists only in-scope tests. (§8.2.13 N1, N5; §8.2.11 L7)
* `/np-ship` reads the pull request's added and changed tests against the scope before the review
  and deletes each one outside it, in its own `test: drop tests outside the test scope` commit. A
  review finding is never closed by an off-category test. No test checks this rule. (§8.2.13 N5)

#### 8.4.4 Plans and the workflow

* The workflow is three commands with levels: `/np-plan <project | phase n | amend n | wp n> [review]`,
  `/np-implement [wp n]` and `/np-ship [wp n | phase n]`, with no aliases. Each routes to a shared
  core and the file of its level. (§8.2.16 R5, R12; `.claude/workflow/core.md`)
* Beside them, `/np-carry wp <n>` carries one package in one session the author starts, on Opus
  5.6 at high effort (RUL-p927-6), and resumes it in a new one. It hands each step to a fresh helper with an
  empty context, the project agent of its role (§8.4.5): the plan in two helpers, one that surveys,
  grounds and asks and one that writes, checks and commits it; each stretch of the implementation
  up to a checkpoint; and the ship. A helper ends with one `HANDBACK` block, and the hand-back ends
  it: it first commits a hand-off note of at most 600 words, and the answer starts a fresh helper of
  the same agent that reads the note; no helper is resumed but a plan helper whose questions are
  answered, and whose commits are landed, within 4 minutes of its hand-back, while its prompt cache
  is warm, which the main session resumes with the answers (RUL-p808-2; `.claude/workflow/helper.md`). The main
  session asks the author, passing the questions and the answers on unchanged, starts the review and
  the agents a helper asks for, publishes by default a digest that a helper built and handed back
  as `PUBLISH`, since a helper has no artifact tool (RUL-8.06-4), reads by default a digest's marks
  for a helper that handed back `MARKS`, once the author says they are in, and passes the round's
  rows on unchanged (RUL-8.06-5), and measures. It keeps the task list, which the two share, a task
  per stage, per work item and per step it serves outside the plan, with the review, CI and merge
  after the items, and aligns it before it serves each hand-back; a helper sets its own items' tasks
  and may add tasks for steps of its stretch (RUL-p808-1; RUL-p855-2). Before a plan's pull request
  goes to the author, the main session runs `code-review` at medium on its head, in a context that
  did not write the plan, reporting only; a fresh `np-planner`, on the model the author picks for a
  plan's later helper, fixes the findings. The main session ticks the pull request's review box
  once the fixes have landed, or at once when the review finds nothing (RUL-p855-1). No session
  watches a pull request: none subscribes to its activity or schedules a check-in. A session that waits on one says what for and ends its turn, and the author
  says when CI has run, when to check, or that it merged (RUL-p821-1). On the pull request, only the
  owner's new comment or review or their edit of their own is the author's word; another person's
  new comment or review and `conflicts.yml`'s comment are told to the author and start nothing, and
  any other comment or edit goes without a word (RUL-p808-3, RUL-p808-4). A helper commits under the
  commit hook. A helper runs on the 5-minute prompt cache and the main session on the 1-hour one, so a helper waits in the
  foreground on nothing longer than about four minutes: it hands back, the main session lands each
  hand-back's commits with `just land` before it serves it, and runs a longer command a helper hands
  back; a failed land goes to a fresh `np-builder` with its log. Between two stretches of a build the
  next builder, or a worker, starts from the committed head while the land runs, and a failure of that
  land that a commit can fix goes to the builder then running (RUL-p827-1; RUL-p988-2). An agent that
  hands back no `RUN`, such as the reviewer, a lane worker or a builder outside `/np-carry`, waits in
  steps of at most four minutes (RUL-p988-1). The main session asks for each helper
  and agent in the foreground, which the cloud host does not assure, and waits on each land in the
  same turn, so that no turn of it ends on a helper's edits or on unpushed commits, which the
  environment's stop hook turns into another turn;
  it opens a pull request a helper wrote once the land has pushed, so that its first CI runs on the
  landed head, and ticks its gate box (RUL-p817-1; RUL-p855-2). Each agent it starts that may commit works in a worktree of its own,
  based on the main checkout's head, and the main session cherry-picks its commits into that
  checkout before it lands them and removes the worktree, so the checkout stays clean while an agent
  runs, in the foreground or not (RUL-p817-2). The main session edits no file of the checkout,
  only the boxes of a pull request's body named above, and commits only what `just land` commits
  itself. The stage is read from the branch's commit subjects, the plan's ticks, the note and the
  plan's review box, so the three commands stay the way back. A phase, an amendment or a
  ruling round is not carried. (§8.2.53 BC10; §8.2.54 BD2, BD6; §8.2.56 BF1, BF2, BF11; RUL-8.06-4, RUL-8.06-5;
  RUL-p808-1 to RUL-p808-4; RUL-p817-1, RUL-p817-2; RUL-p821-1; RUL-p855-1, RUL-p855-2;
  `.claude/skills/np-carry/`)
* Beside them, `/np-chore <what>` makes one change that no package owns: a branch from `origin/main`, the
  change, a review, `just land` and a `chore:` pull request, or a stack of them, that the author merges,
  and that nothing tags.
  Its content has no limit and it is no stream; a change that is not Markdown alone is reviewed once by
  `np-reviewer`, with the chore's statement for its plan, and always where it touches `.claude/settings*.json`,
  the hooks, the agents, the skills or the workflows of `.claude/` and `.github/`; where a changed path is
  under `src/`, `tests/`, `.githooks/` or `.claude/scripts/`, is a `.py`, `.sh` or `.cjs` file, or is
  `justfile`, the `/code-review` hunt runs first, as at a ship. A commit made after the review
  is reviewed on its own diff at medium effort unless it is Markdown alone outside those paths. It
  refuses only on its own checkout's state, a dirty tree or commits past `origin/main`, and a helper,
  the reviewer or a worker hands the chore back; a stream or another chore in flight stops none. It
  opens its pull request as a draft at its first commit, the chore's claim, whose number names its
  record, review items and report, and marks it ready after the review. A package is claimed by its
  plan on `main`, and while the title of an open pull request of the owner names it, the mirror labels its issue
  `in-progress` (`.github/scripts/mirror_items.py`). Of a failed land or a red CI the session fixes
  only format and lint, and `np-builder` every other failure. It runs on Sonnet 5.6 at medium effort,
  and on Opus 5.6 at high where it touches `src/` or `tests/` or its paths start the `/code-review`
  hunt (RUL-p927-8; RUL-p950-1). The author starts it with `/np-chore`, or a session acting for the
  author starts it when asked by name for a chore, never for a change mentioned in passing
  (RUL-p950-2). An open package is brought up to date
  with `main` at its ship, as below. A numbered item that a chore adds takes the next number on
  `origin/main`; CI runs `duplicates.py`, and a chore behind a `main` that moved before its land
  lands with `--onto-main`. (§8.2.57 BG1 to BG6; §8.2.58 BH1; §8.2.61 BK3 to BK5;
  §8.2.67 BQ3; RUL-p950-1, RUL-p950-2; the concurrent-development plan, D13; `.claude/skills/np-chore/`)
* Work comes through two doors. The author's own Claude Code sessions run the workflow, unattended
  where the author starts them so. Every other contributor, another tool's agent or a person, sends a
  pull request of code, its tests and one note, `changelog.d/<name>.md`, that touches no plan, register
  or number and no path of the `protected paths` check (§7.6); a session of the author's adds every
  other record. `/np-adopt <pr>` reads such a pull request through the API and never checks out its
  head: it reports the guard's result and what the pull request touches against this door, has
  `np-reviewer` read the diff without editing, and posts the review as one comment, marked with the
  head it read. The author starts it, or a session acting for the author does when asked by name to
  review that pull request (RUL-p950-2). The author merges it, or says to take it over in a comment `/np-adopt take` on the pull request, written by
  hand, with no app named on it, never edited, and posted after the review of its current head; a take reads that comment through the API and refuses without it,
  whoever started the session, the author included (RUL-p950-4). A take also runs only on the author's own
  `/np-adopt <pr> take` typed in its session, never started by another session or through the Skill
  tool, because a session that holds the owner's token can post such a comment (RUL-p950-5). It then cherry-picks
  the reviewed commits, their authors kept, onto a chore's branch from `main`, never where a protected
  path is changed, and the chore adds the records and its review fixes what it confirms. Only the
  owner's comments and reviews are the author's word to a session; another person's new comment or
  review is reported and never acted on, and a bot's comment, but `conflicts.yml`'s, or any other edit of a
  comment starts nothing and goes unreported (RUL-p808-3, RUL-p808-4). (§8.2.49 AY5; §8.2.67 BQ2; RUL-p950-2, RUL-p950-4, RUL-p950-5; the concurrent-development plan, D11, D12;
  `.claude/skills/np-adopt/`; `CONTRIBUTING.md`)
* A pull request's CI tests on Linux, and a package's `/np-ship` reads no platform leg. `/np-ship phase`
  dispatches `ci.yml` on the close's head and stops while a `platforms` leg on ubuntu, macOS or Windows is
  not `success`. A close's pull request is a draft, and its In brief asks for no merge, until every leg of
  that run is `success`; the session then marks it ready. (§7.6; §8.2.49 AY4; §8.2.50 AZ8; RUL-P7.1-5;
  `.claude/skills/np-ship/phase.md`)
* Beside them, `/np-gui <render | review | publish | collect | grill>` renders screens and mockups
  headless, has them reviewed, publishes them for the author's verdicts, collects the verdicts and
  runs a design round. A render goes to the author as a digest of cards: at most 4 feel cards, whole
  screens for the overall look, and at most 12 change cards, one per change that needs a decision, each
  a detail card, the part that changed zoomed beside the earlier round's where it has one, or a try
  card, a behaviour in steps on the page to try. The caps are lifted for the full set, a card per shot,
  only where the author asks for it, and for mockups, concept boards and choice panels, each published
  whole. Each card asks one plain question, its identifiers folded beneath it; the author's note comes
  first, with pins on a feel or detail card's picture; a card's verdict holds for the shots it stands
  for (the author, at WP5.15's collect; RUL-p782-1). A package that changes a screen uses it. Its `shell` target renders the browser
  workbench in every fixture state, and `nanopnp gui --dev` is the local live loop: it serves the
  workbench and restarts on a change to a Python module under `src/nanopnp/gui/`, which an open page says, and from a checkout builds again the part of the front end a change under `web/` reaches, onto which an open page reloads (`CONTRIBUTING.md`). A suite's package opens with its
  tools prototyped over 2WCD's artefacts (Physics, which has no molecule, over example 01's NaCl case) and rendered in their states for the author's verdicts and a
  design round, then builds them. A package that moves a suite already designed onto the rebuilt front end
  opens with no such round and ends with a comparison digest, the new screen beside today's, each card
  marked keep or change: a fault of the move is fixed before the merge, and a new design wish is a review
  item (RUL-P8.3-5). The digest asks whether the new screen is good, not whether it matches today's: a
  difference from today's is no fault of the move for that alone. A mark that states a general rule, beyond
  the screen it was made on, is fixed on that screen in the package; after the package merges, a chore folds
  the rule into the design document, as a `WB-nn` row, and into the GUI reviewer's checklist, so that a review
  catches it before the author sees a screen, and sweeps the screens and the messages the package did not
  touch (RUL-p801-5). Today's workbench is not the reference
  for the rebuild's look: the frame and a moved suite do not copy a poorly designed part of it, the
  trial's screens are the starting point, and neither binds a design round (RUL-8.04-1). From WP5.15, `impeccable`, where the host has it, is a tool inside this workflow:
  its critique a second opinion beside the GUI reviewer's, its quality floor read before a screen is
  built; the design document and the tokens stay the authority, and the author's rulings win over its
  rules. (§8.2.17 S21, S22; §8.2.30 AF4; §8.2.34 AJ6, AJ8; RUL-P8.3-5; RUL-8.04-1; RUL-p801-5; `.claude/skills/np-gui/`)
* The workflow runs on Claude Code alone, and `.claude/` is its single source; a contributor of
  another tool comes through the outside door above. (§8.2.49 AY5; §8.2.67 BQ2)
* From Phase 5, a work package is named `WP<phase>.<nn>`, numbered from 01 within its phase
  (`WP5.01`): its plan is `docs/plans/phase-5/wp5.01-<slug>.md`, its pull request `feat: WP5.01 — …`,
  and the commands take `wp 5.01`. Phase 4 keeps its flat numbers to its close. (§8.2.17 S16)
* A plan is written in its phase's folder, `docs/plans/phase-<n>/`, from the commit that adds it, and
  a standalone brief or review in `docs/plans/sessions/`; `current.md` and `index.md` stay at the
  top, and a phase close moves nothing. (§8.2.36 AL5, AL28)
* The decisions pages, the review register and the indexes of the plans, code reviews and design
  reviews are built with the documentation site, by `.claude/scripts/decisions.py` and
  `index_records.py`, and are not committed; `uv run just records` writes them to
  `docs/_generated/project/` for a local read. The committed `decisions.md`, `decisions-closed.md`
  and the three folders' `index.md` are short pages that point to the site. (§8.2.36 AL3, AL4;
  §8.2.67 BQ6)
* The gate and CI run `decisions.py --check`, which checks the records alone: each ruling of
  `specification/history/` has its one `holds-now.yaml` entry, and each review item's file parses.
  (§8.2.36 AL3; §8.2.67 BQ6)
* One work package makes one pull request, or one stack of linked ones where the author chose a stack,
  green on Tiers 1 and 2 before the next package of its stream
  starts. `/np-implement` stops at the pull request and pauses for a compaction; `/np-ship` then runs
  in a fresh session, or in the implementing session where that runs on the ship's model. Its review
  is one pass by `np-reviewer` on each pull request (§8.4.5), which fixes and commits each finding it confirms and each small
  one. Before it, the session that starts it, never a helper, calls the `/code-review` skill directly
  at `high`, report-only, on the reviewed head, and puts its findings in the reviewer's prompt; the
  reviewer judges each on its axes and fixes, leaves or refutes it in its one report, and a second
  start of the reviewer takes the same findings. A small finding it leaves in the package's own code is
  fixed by `np-builder`, any other finding it leaves is an open `REV` row, a small one in older code the
  package neither changed nor broke among them (RUL-p988-4), the pull request merges as
  reviewed, and a finding the author pulls in is fixed;
  the diff of either fix alone is reviewed at medium effort. Of a red CI the ship fixes only format and
  lint, with `ruff format` and `ruff check --fix`, and reruns a flaky runner once; `np-builder` fixes
  every other failure. (§8.2.11 L7; §8.2.16 R5; §8.2.33 AI4; §8.2.56 BF1, BF4, BF5, BF8; §8.2.58 BH1;
  §8.2.61 BK1, BK2; `.claude/workflow/finish.md`)
* `just land` runs the push's mechanics in one command: the records' check, the
  documentation build where a source changed, the rebase, the push gate and the push with retries
  (`.claude/scripts/land.sh`; `.claude/workflow/core.md`, *Gate and push*; `.claude/workflow/land.md`). A main session runs it,
  `/np-carry`'s or one that runs a command itself; a helper never does. (§8.2.56 BF1, BF11)
* `main` takes a pull request only when it is up to date with it. A pull request behind `main` is
  brought up to date with GitHub's *Update branch* button, or with `just land <log> --onto-main` where
  the button refuses: it rebases on `origin/main`; where both sides of a conflict in a Markdown or YAML
  record only added lines it keeps both, `main`'s first; it takes `main`'s `uv.lock` and runs
  `uv lock`; it stops on any other conflict, naming its paths; it gives each requirement identifier
  the branch added under a number `main` holds the next free one, in the lines the branch added
  (`duplicates.py --renumber`); then it runs the push gate and pushes with a lease. An update without
  a conflict, or with one it repaired, needs no review; a conflict resolved by hand in code is
  reviewed on its own diff at medium effort. A push to `main` that puts an open pull request in
  conflict leaves one comment on it, naming the command (`.github/workflows/conflicts.yml`); it is
  repaired on the author's word, and a session that reads the comment tells the author and starts
  nothing. (§8.2.67 BQ7, BQ9, BQ10; the concurrent-development plan, D10, D17)
* An implementing session may restructure any code it works with, beyond what its plan names, as long
  as every test of the per-push selection and the browser suite passes: Tiers 1 and 2 as a push
  selects them, without the `nightly` and `slow` tests (§7.6), with the number-stability golden's
  per-push walks (VER-62), the layering guard (VER-61) and the backend guard (VER-65), and the browser
  suite (§7.1); the push gate runs them but the suite and the `ci` tests, which CI's pull-request legs
  run (RUL-p822-2, RUL-8.30-4). The nightly run holds the other walks. A change of specified behaviour still edits
  its clause, and a break of the public surface or the case schema is still listed in `CHANGELOG.md`
  with its migration. The pull request names the restructure. A study package that its plan says
  changes no code changes none. Where a clearer structure and a held number disagree, the more modular and
  maintainable structure is taken; in the kernel's packages, WP6.10 to WP6.12, a stored number it moves is
  re-pinned once the move is explained, as VER-62 says; a dependency update that moves one is re-pinned where
  each number stays within 10⁻³ of its pin, as VER-62 says too; and elsewhere a miss of VER-62 is still reverted
  or re-pinned by ruling. (§8.2.51 BA7, BA13, BA14; §8.2.7 G10; §8.2.62 BL1, BL2; RUL-7.01-4;
  `.claude/rules/python.md`)
* Up to three streams are in flight. A stream is one phase, built one package at a time, and every
  stream may change code. One phase's close is open at a time, as its fold of the notes has one
  writer. The project plan says which phases run together, and a phase plan names what it needs from
  another stream: the clause, stage or interface, and the package that delivers it. Each stream keeps
  its position on its own page, `docs/plans/phase-<n>/current.md`, its In brief and its Position,
  which only that stream's packages edit; `docs/plans/current.md` holds one line per open stream,
  which a phase plan adds and its close removes, and the sections that rarely change. While more than
  one stream is open, `/np-implement`, `/np-ship` and `/np-carry` take `wp <n>`. A new review item,
  review report and ruling record is named after its unit, so two streams cannot take one name; a
  requirement identifier that two pull requests add under one number is renumbered in the one that
  merges second, as it is brought up to date, and `.claude/scripts/duplicates.py` checks it.
  (§8.2.17 S16; §8.2.67 BQ3, BQ9)
* A phase plan, a work-package plan and a work-package pull request open with `## In brief`, about
  250 words, up to 10% over, and readable without code or identifiers. It says what changes and why, what it costs,
  what could go wrong and how it would be noticed. Its *Your call* gives each decision that waits for
  the author, with a recommendation. The work's cost is in §8.3's units, sessions, agent hours and the
  author's touches, from measured comparable packages; a cost to a user of the program, such as
  speed or a dependency, is in its own. (§8.2.10 J9; §8.2.37 AM10; `.claude/workflow/in-brief.md`)
* A work-package plan is grounded in the code. Its `### Grounding` records, by symbol, what the code
  does today, the call path of the change, the shape of what it reads and writes, every variant of its
  input, the registry and layering rows it adds, and how each test gets the object it checks. The plan
  aims at 3,500 words outside its Outcome annotations, 1,500 of them outside its Grounding and its
  `### Implementation details`, which take 1,000 and give a smaller model the exact steps, and at about
  six decisions. These are targets, not limits: a plan that needs more is kept whole, its report gives
  the count and the reason, and no ruling is asked for; a package is split for its scope. The plan
  has no `## Design` heading; `.claude/skills/np-plan/wp.md` holds the template. (§8.2.15 Q1;
  §8.2.16 R11; §8.2.33 AI15; RUL-p988-3)
* Each work item names its executor: the main session, or a sub-agent by type and model. The plan's
  status line names the model and effort that wrote it, with its reason (RUL-p927-2), each helper's
  under `/np-carry` (RUL-p683-1); the models of the build and the ship are the agents' (§8.4.5). One commit per work item, ticked `[x]`, its commit's subject ending
  `(WP<n> item <k>)`: a tick names no commit, so a rebase moves none. A commit that an Outcome or a
  review report names is the pull request's own, which `refs/pull/<n>/head` keeps reachable, and a
  merge's rewrite of it is not corrected. (§8.2.11 L7; §8.2.16 R11; §8.2.56 BF1, BF9; the
  concurrent-development plan, D9; RUL-P6.19-4)
* A build may run in two lanes. Before a work package is planned, `/np-plan wp` and `/np-carry` ask
  the author, beside the planning model and the delivery (below), whether its build runs in parallel lanes where they pay;
  `/np-chore` asks before its change where it will touch `src/` or `tests/`. On that answer the
  planner, or the chore's session, splits the items into at most two lanes only where no file is
  written by both, neither reads what the other adds, each lane's checks run inside it and none asks
  the author, and only where its estimate from measured comparable packages saves at least 30
  minutes and a quarter of the serial build; the plan's `Lanes` row gives both estimates, or says why
  it stays serial. Each lane is built by an `np-builder` in its own worktree, both at once, which
  commits one commit per item and ticks nothing; the join cherry-picks the lanes in the plan's order
  onto the branch, ticks them and lands, and the push gate checks the joined tree. Under
  `/np-carry` a builder hands back `LANES` and the main session starts the two workers.
  (RUL-p722-1 to RUL-p722-3; `.claude/workflow/lanes.md`)
* A chore and a work package are delivered alike: as one pull request, or, where the author decides so
  before planning, as a stack of linked ones. `/np-plan wp` and `/np-carry` ask with the planning model
  and the lanes, and the plan records the answer; `/np-chore` asks before a change that has more than one
  separable part and whose request does not already say. A stack holds one chore or one package. Its
  parts are built from the bottom up, each based on the one below, passing the gate alone and reviewed
  against it, and no session calls it ready to merge before GitHub holds them as one stack. A package's
  changelog note, Outcome, status lines and position page go in the top part. The author merges.
  (RUL-p986-1; `.claude/workflow/stack.md`)
* Each level of `/np-plan` first asks the author which model plans, Fable 5.2 at high effort or Opus
  5.6 at `xhigh`, recommending one as §8.4.5 says. It pushes its plan, opens its pull request, reports and
  pauses for a compaction. `/np-plan <level> [n] review` then reviews the plan, fixes or records each
  finding, gates and pushes again, and ends with a summary for the person who approves the plan,
  written for a reader who does not code. Every level's review is `/code-review medium --fix`, run in
  a context that did not write the plan, whichever model drafted it (RUL-p927-3); a work-package plan's writer also runs a fixed self-check
  before the commit. (§8.2.33 AI2, AI3; §8.2.56 BF3, BF9; RUL-p855-1;
  `.claude/skills/np-plan/review.md`, `self-check.md`, `summary.md`)
* A work-package plan merges before its build. Its pull request is titled `docs: plan WP<n>: <title>`,
  with no em dash, and the author approves the plan by merging it; the merge claims the package on
  `main`, and the build opens the package's own pull request, or its stack, from `main`. A requirement identifier the
  package adds is born in the plan's pull request, with its rows in its tier's table and the
  traceability matrix, and so is the package's ruling record; a ruling taken at the build or the ship
  is a row of that record. (§8.2.67 BQ3, BQ9; the concurrent-development plan, D4;
  `.claude/workflow/package.md`, *The package's PR and branch*)
* A choice put to the author carries what a reader who does not code needs to judge it: what is
  decided and why it is open, and for each option what the user gets, what it costs, how hard it is
  to undo and what it touches, with the recommendation's reason and what would change it. A
  work-package plan puts to the author each decision that changes what a user sees or does, fills a
  gap in the design or the phase entry, moves the package's scope, deletes or moves a user's data, or
  trades time against quality. (§8.2.33 AI6, AI7; `.claude/workflow/author.md`)
* A compaction checkpoint is a work item. The session ticks it, gates and pushes, prints a `/compact`
  prompt that names the next item and the values it needs, and ends its turn; at the pause before
  `/np-ship` its prompt names the ship's model. No switch carries a session past either: `/np-carry`
  is the unattended route (RUL-p821-5). Under `/np-carry`, a checkpoint or a pause ends a helper
  instead, and the next step goes to a new one. (§8.2.11 L7; §8.2.16 R11; §8.2.53 BC10; §8.2.56 BF1;
  the WP5.10 plan, D10; RUL-p821-5)
* A phase plan states each package's current scope. The text of each amendment goes to the phase's
  record, read on demand. (§8.2.16 R4)
* A phase plan aims at 2,500 words without its end-of-phase report; one that needs more says why in its
  report (RUL-p988-3).
  When a package is delivered its entry becomes one line: the date, the link to its plan and the
  constraints live for later packages. Its delivered summary goes under its own plan's Status line.
  (§8.2.47 AW5; §8.2.50 AZ14)
* Every ruling lands in a current clause. One with no clause to amend is written here once, pointing
  to its ruling. (§8.2.16 R3)
* No ruling leaves the history: a spent or superseded ruling stays in its dated record.
  `clause.py` prints one that only names the identifier asked for as one line, its `holds-now.yaml`
  entry and its first bold phrase, and `--all` prints it in full. (§8.2.50 AZ11)
* The first window of an `/np-implement` session reads at most 10,000 words of
  project text before its first edit: the instruction files, the records and `CLAUDE.md`, as
  `usage.py --reading` counts them (§8.4.5). Each land logs the count, and the ship's summary names
  a bound window over it (RUL-p771-1). The number holds the standing instructions, a plan near
  its target, which the session reads whole, and room for the clauses the plan cites.
  A session's first window is the one no message precedes.
  A later window, after a compaction or not, and the plan and ship windows are logged beside it,
  not limited. Under `/np-carry`, nothing precedes a helper, so every helper that implements is
  bound by the same limit; the main session's reading is logged, not limited. (§8.2.49 AY8;
  §8.2.50 AZ9, AZ13, AZ15, AZ18; §8.2.54 BD3; RUL-P7.1-6, which set the number from the windows
  measured at Phase 6's close)

#### 8.4.5 Agents and models

* The model follows the role, fixed in the role's agent file, not proposed by a plan. Each level of
  `/np-plan` and its review run on Fable 5.2 at high effort or on Opus 5.6 at `xhigh`, as the author
  picks when asked at the plan's start. For a work package the question recommends Fable when the
  package decides a physics, numerics, tolerance or solver question or amends a `PHY-`, `NUM-`,
  `VER-` or `VAL-` clause; designs a public interface, a schema or a file format that others will
  build on, rather than opening one an earlier package designed; is the first package in its area;
  or leaves three or more decisions open. It recommends Opus otherwise, and at every level whenever
  Fable's quota is spent; the other levels recommend Fable while its quota lasts. The plan's status
  line names the planning model with one reason: `the package's signals`, `Fable's quota spent`,
  `to save Fable's quota`, `for speed`, `judged small` or `judged harder` (RUL-p927-1, RUL-p927-2,
  RUL-p927-7). Under `/np-carry`
  that model runs the plan's helpers until its draft is committed; each later one, which goes on
  from its note and writes, self-checks or changes the plan or fixes its review's findings, runs on Sonnet 5.6, Opus 5.6 or Fable 5.2
  at high, as the author picks just before it starts, on the main session's recommendation from the
  work left (RUL-p683-1; RUL-p855-1). Opus 5.6 at high effort builds and reviews, and no option
  builds a whole package on Sonnet (RUL-p927-4). Opus 5.6 at high effort also runs `/np-carry`'s
  main session and a standalone `/np-ship`, because each runs the `/code-review` hunt, whose agents
  take the session's model (RUL-p927-6); Sonnet 5.6 at medium effort runs `np-shipper`. A
  `/np-chore` runs on Sonnet 5.6 at medium effort, and on Opus 5.6 at high where it touches `src/` or `tests/`
  or its paths start the hunt (§8.2.57 BG6; RUL-p927-8); `/np-adopt` reads on Sonnet 5.6 at medium, and its take-over runs as a chore.
  Of a red CI the ship fixes only format and lint and reruns a flaky runner once; every other failure,
  the docs, a stale lock, `mypy`, a test or a numerical gate, goes to Opus with its classified log. Each session and
  agent names its effort, because the default of Opus 5.6 and Sonnet 5.6 is medium. The author picks the model when a
  session starts, and a pause's prompt names the next step's. A scoped item, one that a sub-agent
  takes whole with its checks, runs on Sonnet 5.6 at high effort; WP6.04's three blind designers are
  excepted and run on Fable 5.2 and Opus 5.5, as its plan names them. Haiku 5.5 takes only
  mechanical, repetitive work that is fully specified and whose expected context stays under 100,000
  tokens; RUL-p927-5 trials it for a builder's locating surveys on one package. An item a sub-agent
  fails goes to a new worker once, then to the next model. (§8.2.11 L6; §8.2.38 AN8; §8.2.49 AY7;
  §8.2.52 BB3; §8.2.56 BF1, BF9; RUL-p927-1 to RUL-p927-6; RUL-p950-1)
* A helper of `/np-carry` is a project agent: `np-planner` for the plan, `np-builder` for each
  stretch, each lane and its join (§8.4.4; RUL-p722-1) and a red CI's fix, `np-shipper` for the ship, each with its model, effort and tool list in
  its front matter, so the main session passes neither model nor effort, but Opus at `xhigh` for a
  plan's draft the author put on it and the model the author picks for a plan's later helper. The review is `np-reviewer`, on Opus 5.6 at high effort: one pass over
  standards, the specification and the physics and numerics, which fixes and commits what it
  confirms, the `/code-review` hunt's findings among them, and reviews a pulled-in finding's diff at
  medium; at `/np-adopt` it reads an outside pull request's diff read-only and replies with its
  review alone (§8.2.67 BQ2). A helper can start no agent, ask the author nothing, publish no page and read no marks, so the main
  session does these for it (RUL-8.06-4, RUL-8.06-5), runs the hunt, a skill that starts its own agents,
  and keeps the task list (RUL-p808-1); the helper commits under the commit gate, and the main session, on the longer prompt cache, runs the push gate and pushes
  (§8.4.4). An agent file is loaded when a session starts. The note
  `knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md` holds what was measured, and
  on which version of Claude Code. (§8.2.54 BD2; §8.2.56 BF1, BF2, BF4, BF6, BF8, BF11; §8.2.61 BK1)
* Eight agents are kept: the three helpers and the reviewer above; the physics reviewer and the GUI
  reviewer, both read-only and on Opus at high effort (§8.2.38 AN9); the QA agent `np-qa`, on Opus at high
  effort, which `/np-qa` starts and whose findings `/np-triage` sorts, both on the author's word alone
  (ADR-004's NOTE on the front end rebuilt; RUL-p941-1, RUL-p941-3); and the CI-log classifier, on
  Haiku. A plugin of the author's account is the author's to disable: a project's settings do not
  reach it, and a helper's tool list keeps its tools out (§8.2.56 BF6).
  Eight scripts are kept in `.claude/scripts/`,
  beside `/np-gui`'s own in `.claude/scripts/gui/`: `clause.py` prints a clause by identifier,
  `duplicates.py` names a number that two items of one register share (§8.4.4), `same_tree.py`
  checks that changed Python files differ only in prose (§8.2.11 L5), `decisions.py` renders the
  decisions register and with `--check` checks the records, `index_records.py` renders the review
  register and the indexes of the plans and reviews (§8.4.4), `links.py` checks every relative link of the tracked Markdown
  (§7.6), `land.sh` runs `just land` (§8.4.4), and
  `usage.py` measures a session in §8.3's units, with its tokens by model, from its Claude Code
  transcript. It takes the agent hours from the main transcript and its sub-agents' as one
  timeline and names the count of sub-agents; the sessions and touches stay the main transcript's.
  With `--reading` it gives, for each window an `/np-` command opens, in the session's transcript
  and in each sub-agent's, the words of project text read before the first edit, and with
  `--pages` it reads them from the session service's pages of past sessions. A file counts when
  it is read, or printed by a command that only prints files. Only a call of an edit tool ends the
  count, so a window whose first change a shell command makes is counted too high, never too low.
  With `--log` it appends the measure and reading of the session `$CLAUDE_CODE_SESSION_ID` names
  to that session's file of the branch's log, `.claude/measures/<branch>/<session>.jsonl`, which
  `just land` runs and commits before the push gate, and with `--summary` it sums that log, the
  running session's measure taking the place of its last line (RUL-p771-1).
  (§8.2.11 L6, L9; §8.2.16 R6; §8.2.17 S22; §8.2.36 AL3, AL4, AL28; §8.2.37 AM11; §8.2.50 AZ9,
  AZ10, AZ12, AZ16, AZ17; §8.2.54 BD3; RUL-p771-1)
* Each land logs the session's cost and reading (`usage.py --log`). At the ship, `usage.py --summary`
  gives the package's cost and reading, which the pull request's **Measured** section and the plan's
  Outcome take beside its estimate.
  (RUL-p771-1, which supersedes §8.2.37 AM11's line per level)
* A batch of independent, mechanical items, such as a sweep over many files, a rename or a per-module
  pass, goes item by item to a new sub-agent, on Sonnet or, as the first bullet allows, Haiku, given the item
  and the clauses it cites.
  The main session keeps the plan and the git log and re-runs the item's check before the next. Items
  coupled by design stay in the main session. (§8.2.16 R6, R11)

#### 8.4.6 Open items and review

* An open item of an implementation or a review is one that outlives the session that found it: a
  deferral to a later package, a doubt only the author can settle, or a finding whose fix is more than a
  small edit. It is a review item, one file `docs/project/review/<id>.md` whose front matter holds
  its `id`, `title`, `area`, `severity`, `status` and `ruling`, added in the commit that leaves it open.
  A new item is named after its unit, `REV-<unit>-<k>` with k from 1: the unit is the package's number
  (`REV-6.17-1`), or `p` and the pull request's number for a chore or an adopted change (`REV-p641-1`).
  The serial items, `REV-01` to `REV-306`, keep their names.
  The commit that resolves it sets its `status` to `fixed`. A pull request body is never its only record. A small finding in the change's
  own code, a doubt among them whose fix moves no ruling, is fixed in the session that finds it and gets
  no row; a review, a ship and a chore are not done until each is fixed. A small finding of a review in
  older code, which the change neither touched nor broke, is a review item too. (§8.2.8 H12; §8.2.58 BH1;
  RUL-p988-4)
* An item never moves: a `fixed`, `declined` or `wontfix` item keeps its file, and its `status` says
  that it is closed. No item's name is reused. (§8.2.67 BQ5, BQ9)
* A phase closes when each item it owns is `fixed`, or ruled `accepted` with its later package,
  `deferred`, `post-1.0`, `declined` or `wontfix`. A phase's own findings log then closes; the review
  register stays open. `/np-ship phase` checks it. (§8.2.37 AM4)
* Findings of a user-testing session come only from the author's sessions. An agent may dry-run a
  script to debug it and records no finding. (§8.2.7 G7; §8.2.13 N4)
* A review report is named after its unit: `docs/code_reviews/wp6.17.md` for a package, `pr641.md` for a
  chore or an adopted change; a second report of one unit ends `-2`, a third `-3`. The serial reports,
  `CODE_REVIEW_001` to `CODE_REVIEW_113`, keep their names. (§8.2.67 BQ9; `.claude/agents/np-reviewer.md`)
