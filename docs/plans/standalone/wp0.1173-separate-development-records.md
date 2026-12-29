# WP0.1173 — Separate the development records from the source

**Status: planned, not started, 29 December 2026.** Drafted and written by Opus 5.6 at high effort, one helper resumed with the
author's answers; the model and effort are the author's choice when they launched the package ("Launch as an np-carry
sub-session Opus Opus High."). Reviewed in a fresh context, and its 15 findings fixed by Fable 5.2 at high effort, the author's
choice for that follow-up ([`wp0.1173.md`](../../code_reviews/wp0.1173.md)). Next: `/np-carry wp 0.1173` once the author has
merged the plan.

It inherits the trimmed source archives of pull request 1132 (RUL-p1132-1, RUL-p1132-2). It has no phase plan above it: the
author's request and rulings set its scope
([RUL-0.1173-1 and RUL-0.1173-2](../../../specification/history/wp0.1173-separate-development-records.md)).
`SPECIFICATION.md` governs; every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The documentation folder will hold only documentation. The plans, code reviews, open items and design texts
that sessions write move to one new top-level folder, called records. The 344 design screenshots leave the main branch for a
branch of their own, which you can browse on GitHub. A checkout falls from 172 to about 76 megabytes. The website keeps every
page and its menu, and drops about 54 megabytes of design files that no menu showed.

**Cost.** One session, about 2 to 3 agent hours and about 5 touches, estimated from the size of the work; three small packages
carried earlier took 1.2 to 3.3 hours each. Nothing is added to the program, and no result changes.

**What could go wrong.** Links from old pull requests or bookmarks to a plan on the main branch will show "not found". A check
that looked in an old folder could pass while reading nothing; this happened in the trial, so the page counts are compared
before and after. GitHub may refuse a session's push to the new branch; the first step tests that, and the work stops there
and asks you if it does. A full download of the repository stays as large as today and still grows with each design round.

**Your call.** You settled what moves and where the pictures go. One small matter remains and holds nothing up: will you
protect the pictures' branch from deletion in GitHub's settings, which only you can do? *Recommendation:* yes, after the
merge, because the pictures of new rounds will exist nowhere else.

## The author's request

> separate the development records from the source

The author's earlier words, at pull request 1132, are in the ruling record.

## Scope

*Ruled by the author (RUL-0.1173-1, RUL-0.1173-2).*

**Delivers.**

| Moves | From | To |
|---|---|---|
| Plans and session notes | `docs/plans/` | `records/plans/` |
| Code reviews | `docs/code_reviews/` | `records/code_reviews/` |
| The two early design specs | `docs/superpowers/` | `records/superpowers/` |
| The design rounds' texts, boards, scripts and measures | each folder of `docs/design/` | `records/design/` |
| The review items and the registers | `docs/project/`: `review/`, `review-{findings,items,archive}.md`, `decisions.md`, `decisions-closed.md`, `modularity.md`, `modularity-findings.md` | `records/project/` |
| The rounds' 344 pictures | `docs/design/*/**/*.png` | the branch `design-rounds` |

**Stays, with the reason.**

- `specification/history/`: the rulings are part of the specification, which the site publishes.
- `knowledge/`, `CHANGELOG.md`, `changelog.d/`: readers of the program use them.
- `.claude/`, its `measures/` included: one folder already, where Claude Code reads it.
- `docs/design/{workbench,kernel,figures}.md` and `tokens.css`: the living design, and a file that the wheel is built from.
- `docs/{sweeps,validation,explainers,user-testing}/`: inputs that tests, benchmarks and a tester run.
- The pages of `docs/project/` that the site serves at their own address, and the data files beside them that
  `src/nanopnp_dev/` writes or a guard reads.
- The pictures of `docs/plans/sessions/` (5.3 MB) move with the notes that show them, and not to the branch.

**Completion criteria.**

1. No tracked file stands at a moved path, and `records/design/` holds no PNG file.
2. Each of the 344 pictures is on `origin/design-rounds` with the blob it has on `main` before the move.
3. The link check and the strict site build pass. The site has the same pages, and each generated record page the same number
   of lines, before and after the move.
4. The commands of D3 store a folder's pictures, read them back and push them, from a shallow clone, from a second worktree,
   after another session has pushed, and after a plain `git fetch origin`. Two `put`s at once keep both folders. A folder without
   a picture and a missing folder are refused, and an origin that cannot be read is told apart from a missing folder. With
   `core.hooksPath` set, the hook passes the pictures' branch and refuses it with any other file.
5. The checkout's tracked files are under 80,000,000 bytes, and both source archives under 15,000,000.
6. `decisions.py --check` fails where the review register's folder holds no item.

**Neither a chore nor a phase's work.** It held decisions for the author, moves about 1,500 files, and changes the workflow, the
checks and the site together. No phase's plan names it.

**Overlaps.** Pull request 1163, open at the plan, adds `docs/code_reviews/pr1163.md` and merges first. No other package is open.
`/np-plan phase 12`, `/np-plan phase 15` and the other standalone packages write under `docs/plans/`, so they start after this
package merges. A branch that is open across the merge moves its new records by hand to `records/`.

## Execution brief

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What moves, and where | The table of *Scope*: `docs/<path>` becomes `records/<path>`, at the same depth | Same depth keeps 2,455 links right as written; ruled by the author (RUL-0.1173-1) |
| D2. Where the pictures go | The branch `design-rounds` of this repository. It shares no commit with `main` and holds `<topic>/round-<n>/…` as under `docs/design/`, with a `README.md` | Ruled by the author (RUL-0.1173-2) |
| D3. How a round stores and reads its pictures | `.claude/scripts/gui/rounds.sh put`, `get` and `push`. A helper's `put` commits to the local branch, and `just land` pushes it after the session's own branch. A land whose pictures origin refuses has therefore pushed the work; it fails naming the pictures, and its second failure is the author's to settle, not a fixer's. A push never rewrites the branch: where another session has pushed, the new pictures are laid on its commit. The script keeps the tip it last synced in a ref of its own, `refs/rounds/base`, and moves the local branch only from the commit it read. The pre-push hook lets this one branch through without the push gate's stamp, where its tree holds only PNG files and the `README.md`, and still scans it for secrets. `.gitignore` names `/records/design/**/*.png` | Only the main session pushes (§8.2.56 BF11), worktrees share their branches, and any `git fetch` moves `origin/design-rounds`; decided by the plan |
| D4. The old addresses | Links are rewritten in every file, dated records included, and paths in the text of living files only, except a path that names a file at an old commit (`<sha>:docs/…`). No stub is left. A link to a picture, and a link from a page that the site serves uncopied, becomes a full GitHub address: `raw` where the picture is shown, `blob` where it is linked | A record keeps its words, and `git show` finds the old path at its commit; decided by the plan |
| D5. The checks and the site | They follow the move and check what they check today, with three changes: `records/` is closed to other contributors as a whole, a change to it alone counts as prose, and `decisions.py --check` refuses an empty register | `CONTRIBUTING.md` already closes the plans, reviews and registers to them; no test but the `records` ones reads the folder; the trial passed the check on an absent one; decided by the plan |
| D6. The two pictures that a script reads | `canvas-map-and-cut-in-two-groups-{light,dark}.png` are copied to `.claude/scripts/gui/boards/`, and are on the branch too | An input of 0.7 MB, not a record; decided by the plan |
| D7. Delivery | One pull request | Ruled by the author (RUL-p986-1) |
| D8. Lanes | Serial | Ruled by the author (RUL-p722-1) and decided by the plan: about 70 minutes serial and 60 or more with lanes, and the two halves share `land.sh`, the `/np-gui` skill and §8.4 (points 2 and 3 of *Can it be split*) |

### Grounding

Checked at `8a56000`, and what the review changed at `dc0ec9d`. **The trial** is the move of D1, D4, D5 and D6 made whole in a
scratch clone at `c415f10` and not kept.

- **D1, sizes.** The checkout holds 172.1 MB in 5,083 files, the 344 pictures 96.5 MB of it. After the trial it held 76.3 MB, and
  `git archive` gave 12.9 MB.
- **D1, links.** The trial rewrote 344 links in 118 files, 15 of them to a picture, and `links.py` then found none broken.
- **D1, stylesheets.** Six files import `docs/design/tokens.css` by a relative path that the move breaks: `choices/choices.css`,
  `mockups/mockups.css`, `mockups/fields/fields.css`, `generators/mockups/head.css` and `concepts/{tree,library}/board.css`.
  `generators/gallery/{mockups,choices}/build.py` copy it from `REPO / "tokens.css"`, and `generators/library/build.py` builds
  `HERE` and `TREE` from `ROOT / "docs" / "design" / "concepts"`. No check reads these.
- **D1, a picture that a board draws.** `concepts/library/c-trimmed-tree.html` and `d-library-suite.html` draw
  `../../molecular/round-3/shots/frame-view-layered-light.png` as a CSS background. Under `docs/design/`, no other file but
  Markdown, the rounds' JSON and the two gallery `build.py`, which copy from a render given to them, names a PNG file.
- **D2.** `ci.yml`, `tag.yml`, `conflicts.yml` and `mirror-items.yml` run on pushes to `main` alone, so a push to `design-rounds`
  starts nothing. A session's push of a branch of this name is **not tried**. A release was ruled out: `fixture.sh`'s header says
  that a cloud session's token may not write one.
- **D3.** `np-gui/publish.md` step 9 commits `picks.json`, `digest.json` and the shots to `docs/design/<topic>/round-<n>/`, the
  shots under `shots/`, where a later round's `earlier.render` finds them. `digest.py:Render` takes an `index.json` or a folder,
  which it lists with `path.glob("*.png")`, so it reads no subfolder. The commands are therefore given the `shots` folder itself,
  and a folder that `get` fills serves `Render` unchanged. `land.sh` step 6 pushes one branch.
- **D3, the refs.** This clone fetches `+refs/heads/*:refs/remotes/origin/*`. Any `git fetch origin`, and the `git fetch
  --unshallow` that `land.sh` recommends, therefore moves `refs/remotes/origin/design-rounds` and leaves the local branch, so the
  script reads neither as its record of the last sync. `git update-ref <ref> <new> <old>` refuses where the ref is no longer
  `<old>`. `git ls-remote --exit-code` exits 2 only where origin holds no such ref, as `land.sh` reads it. Two fetches at once in
  a shallow clone fail on `shallow.lock`.
- **D3, the trial.** The script under *Implementation details* passed five runs, as written, against a throwaway remote: the
  first push; a `get` in a fresh shallow clone; a `put`, a `get` and a `push` after another session's push and a plain `git fetch
  origin`; two sessions' unpushed folders pushed one after the other; a `get` of a pushed folder beside an unpushed one; six
  `put`s at once from two worktrees; a folder without a picture and a missing folder, which exit 1; an origin that cannot be
  read, which exits 2 while `put` and a `get` of a folder held here still work; and a push that origin refuses, which exits 1 and
  keeps the pictures.
- **D3, a failed land.** `np-carry/SKILL.md`, *A failed land*, lands again after a failure at `the push` and gives any other
  failure to a fresh `np-builder`. It also starts the next builder while a builder's land runs, so item 3's builder can start
  before the pictures are on origin.
- **D3, the hook.** Where a clone sets `core.hooksPath .githooks`, as `CONTRIBUTING.md` offers, `gate.sh check-push` refuses each pushed
  branch whose tree has no `push` stamp, and the pictures' tree can never have one. This cloud session's clone does not set it, so the
  trial did not meet it. A typed `git push` of the branch in a session stays refused by the agent's hook, which is right: only
  `rounds.sh` pushes it.
- **D4.** Three served pages that `generate.py` does not copy link to a moved record: `docs/design/kernel.md`,
  `docs/design/figures.md` and `docs/project/architecture-survey.md`. MkDocs passes a link to an excluded page of `docs/` and
  refuses one that leaves `docs/`. `nanopnp_dev/modularity.py:render_measurements` writes `../../project/modularity.md`, refused
  for the same reason; its copy stands beside the page, as `modularity.md`.
- **D4, a file at an old commit.** Six notes of `knowledge/` (`04-clya-geometry-and-charge/{01,02,03,08}-*.md` and
  `07-software-stack/{05,15}-*.md`) cite a plan as it stood at a commit: nine footnotes read `git show
  0ff2d619:docs/plans/wp….md`, and nine lines of their front matter `resource: git:0ff2d619:docs/plans/…`. Outside the dated
  records, no file holds a `blob/<sha>/` address of a moved path.
- **D4, a picture that is shown.** `docs/design/reviews/2026-12-13-workbench-audit.md` shows nine pictures with `![…](…)`; every
  other link to a round's picture is a plain link. The repository is public, and
  `https://github.com/willemsk/nanopnp/raw/main/<a picture's path>` answered this session with `image/png`, by a redirect,
  where `…/blob/…` serves a page about the picture. How GitHub's own page draws either inside a Markdown file is **not tried**.
  `links.py` reads no address with a scheme.
- **D4, the issues.** `mirror_items.py:blob` writes an item's path into its issue, so the mirror rewrites its issues after the merge,
  at most 400 writes a run (`WRITE_BUDGET`).
- **D5, a check that reads nothing.** `decisions.py:item_problems`, `duplicates.py` and `index_records.py` read their folders by
  `glob`, which yields nothing for an absent one. In the trial's first pass a missed path left the review register empty, and
  every check passed. `mirror_items.py` reads `FOLDER` and `PLANS` so too, and closes each issue whose item or plan is "gone
  from the register or the plans". Its dry run without a token ends `501 rows and 155 work packages; … 1289 writes planned` at
  `dc0ec9d`; `duplicates.py` prints no count.
- **D5, paths that a search for a moved folder misses.** `usage.py:RECORD_DIRS` sorts each file that a session read by
  `"/docs/"`, so a path under `records/` would count as `commands`, outside the `project` figure that each land logs.
  `pyproject.toml` names `docs/design/generators` in ruff's `extend-exclude`, with no slash after it.
- **D5, the closed paths.** `guard.yml` and `CODEOWNERS` close `docs/plans/` alone today. `SECURITY.md`, *Protected paths*,
  lists it, and `CONTRIBUTING.md` sends a contributor there for the list.
- **D5, the site.** `mkdocs.yml`'s `exclude_docs` misses 16 folders of `docs/design/`, so the site carries about 54 MB of their files.
  After the trial the site had the same 489 pages, and the six generated record pages the same line counts as before.
- **D5, the tests.** `test_layering.py` reads `modularity-findings.md` in a test marked `records`, and
  `test_written_architecture.py` loads `decisions.py`. After the trial these and `test_bibliography.py` passed (78 tests), and so did
  `mypy`; `ruff` found six docstring lines that the longer path takes over 100 characters.
- **D6.** `render_workbench.py:MAP_RENDERS` and `colab.sh` (`renders`, `picture`) read the pair in `docs/design/trial/map-renders/`.
  `colab.sh` already packs `.claude/scripts/gui/` whole.
- **The records.** RUL-p1150-19's line in `specification/history/pr1150-v1-0-after-the-new-electrolyte.holds.yaml` reads `open:
  the package that separates the development records`, and `docs/plans/current.md` lists the package under *Somebody else's* as
  the author's to start.

### Implementation details

**The branch's first commit (item 1).** Take the blobs from the tree, so that nothing is copied:

```bash
index="$(git rev-parse --path-format=absolute --git-dir)/rounds-first"
{ git ls-tree -r HEAD docs/design/ | grep '\.png$' | sed 's#\tdocs/design/#\t#'
  printf '100644 blob %s\tREADME.md\n' "$(git hash-object -w <the README's file>)"; } |
    GIT_INDEX_FILE=$index git update-index --index-info
git update-ref refs/heads/design-rounds \
    "$(git commit-tree "$(GIT_INDEX_FILE=$index git write-tree)" -m "docs: the design rounds' pictures")"
```

The README says what the branch holds, that `rounds.sh` writes it, and that it is never merged or rewritten.

**`rounds.sh` (item 1).** `<folder>` is a folder of the branch, such as `frame/round-5/shots`. The script takes only `*.png`,
subfolders included, and never deletes a picture. It exits 1 on a refusal and 2 where origin cannot be read. This is the whole
script, as the trial ran it:

```bash
#!/usr/bin/env bash
# rounds.sh put <folder> <dir> | get <folder> <dir> | push
set -uo pipefail
branch=design-rounds; local=refs/heads/$branch; base=refs/rounds/base
zero=0000000000000000000000000000000000000000
index="$(git rev-parse --path-format=absolute --git-dir)/rounds-index.$$"; trap 'rm -f "$index"' EXIT
die() { echo "rounds: $1" >&2; exit "${2:-1}"; }
tip() { git rev-parse -q --verify "$1^{commit}" 2>/dev/null; }
holds() { [[ -n $1 && $(git cat-file -t "$1:$2" 2>/dev/null) == tree ]]; } # <commit> <folder>
theirs() { # prints origin's tip, fetched; 1 where origin holds no such branch, 2 where it cannot be read
    git ls-remote --exit-code origin "$local" >/dev/null 2>&1
    case $? in 0) ;; 2) return 1 ;; *) return 2 ;; esac
    local depth=(); [[ $(git rev-parse --is-shallow-repository) == true ]] && depth=(--depth=1)
    for _ in 1 2 3 4 5; do # another helper's fetch can hold the clone's lock for a moment
        git fetch -q "${depth[@]}" --refmap= origin "$local" 2>/dev/null && git rev-parse FETCH_HEAD && return 0
        sleep 1
    done
    return 2
}
sync() { # where nothing here is unpushed, the local branch and base move to origin's tip; 2 where origin cannot be read
    local old new
    old=$(tip "$local")
    [[ -z $old || $old == "$(tip "$base")" ]] || return 0
    new=$(theirs); case $? in 0) ;; 1) return 0 ;; *) return 2 ;; esac
    printf 'update %s %s %s\nupdate %s %s\n' "$local" "$new" "${old:-$zero}" "$base" "$new" |
        git update-ref --stdin 2>/dev/null || true # another helper moved the branch
}
commit() { # <parent> <subject> <old>: the index as a commit on <parent>, onto the local branch where that still is <old>
    git update-ref "$local" "$(git commit-tree "$(GIT_INDEX_FILE=$index git write-tree)" -p "$1" -m "$2")" "$3" 2>/dev/null
}
put() {
    local folder=${1%/} dir=$2 parent picture pictures
    [[ -d $dir ]] || die "no folder $dir"
    mapfile -d '' -t pictures < <(cd "$dir" && find . -type f -name '*.png' -print0 | sort -z)
    ((${#pictures[@]} > 0)) || die "no picture under $dir"
    sync || echo "rounds: origin could not be read, so the pictures go on the local branch as it is" >&2
    for _ in 1 2 3 4 5 6 7 8 9 10; do
        parent=$(tip "$local") || die "no branch $branch here or on origin"
        GIT_INDEX_FILE=$index git read-tree "$parent"
        for picture in "${pictures[@]}"; do
            printf '100644 blob %s\t%s\n' "$(git hash-object -w --no-filters "$dir/$picture")" "$folder/${picture#./}"
        done | GIT_INDEX_FILE=$index git update-index --index-info
        if commit "$parent" "docs: the pictures of $folder" "$parent"; then
            echo "rounds: stored ${#pictures[@]} pictures under $folder"
            return 0
        fi
        sleep "0.$((RANDOM % 9))" # another helper moved the branch: store on its commit
    done
    die "the local branch moved ten times while the pictures were stored"
}
get() {
    local folder=${1%/} dir=$2 read=0 ref
    sync || read=2
    ref=$(tip "$local")
    if ! holds "$ref" "$folder"; then
        # A local branch with rounds not yet pushed lacks what another session pushed since.
        ref=""
        if ((read == 0)); then ref=$(theirs) || { (($? == 2)) && read=2; ref=""; }; fi
        holds "$ref" "$folder" || ref=""
    fi
    if [[ -z $ref ]]; then
        ((read == 0)) || die "origin could not be read, and the local branch holds no $folder" 2
        die "no pictures of $folder on $branch"
    fi
    mkdir -p "$dir" && git archive "$ref:$folder" | tar -x -C "$dir"
}
push() {
    local mine was new wait
    for wait in 0 2 4; do
        sleep "$wait"
        mine=$(tip "$local"); was=$(tip "$base")
        [[ -n $mine && $mine != "$was" ]] || return 0
        new=$(theirs); case $? in
            0) if ! git merge-base --is-ancestor "$new" "$mine" 2>/dev/null; then
                   GIT_INDEX_FILE=$index git read-tree "$new"
                   git diff-tree -r -z --name-only --diff-filter=AM "${was:-$(git hash-object -t tree /dev/null)}" "$mine" |
                       xargs -0 -r git ls-tree -r "$mine" -- | GIT_INDEX_FILE=$index git update-index --index-info
                   commit "$new" "docs: the pictures of this session's rounds" "$mine" || continue
                   mine=$(tip "$local")
               fi ;;
            1) ;; # origin holds no such branch yet: the first push
            *) die "origin could not be read" 2 ;;
        esac
        if git push -q origin "$mine:$local" 2>/dev/null; then
            git update-ref "$base" "$mine"
            echo "rounds: pushed $branch at ${mine:0:8}"
            return 0
        fi
    done
    die "the push of $branch was refused; its pictures stay on the local branch"
}
case ${1:-} in
    put | get) (($# == 3)) || die "rounds.sh $1 <folder> <dir>" 2; "$@" ;;
    push) push ;;
    *) die "rounds.sh put <folder> <dir> | get <folder> <dir> | push" 2 ;;
esac
```

- **`base`** is origin's tip as this clone last took or pushed it. The worktrees share it, and this script alone moves it, so
  the local branch holds something unpushed exactly where it differs from `base`.
- **`put`** commits on the local branch's tip and moves the branch only from that tip. Of two helpers that store at once, the
  second stores again on the first's commit.
- **`get`** reads the local branch, and origin's tip where the local branch lacks the folder.
- **`push`** lays what this clone added since `base` over origin's tip wherever that tip is not an ancestor of the local
  branch, whatever a remote-tracking ref says.

`land.sh` runs `.claude/scripts/gui/rounds.sh push` once step 6 has pushed the session's branch, before it prints `land: pushed
<sha>`, and its header says so. Where that fails, it prints `land: the branch is pushed at <sha>, and the design rounds'
pictures are not: land once more, and if this step fails again, start no fixer and tell the author`, then `land: failed at the
design rounds' pictures`, and exits 1. It prints these itself and not through `fail`, whose hint to land with `--lease` is
wrong once the branch is pushed; the land that follows is a plain one. `np-carry/SKILL.md`, *A failed land*, gains a bullet for
this step: the main session lands once more, and a second failure there is `BLOCKED`, with no fixer.

In `gate.sh check-push`, a line whose remote ref is `refs/heads/design-rounds`, and whose tree lists no path but `README.md` and
`*.png` (`git ls-tree -r --name-only`), skips the stamp and goes on to `scan_secrets`.

**The move (item 3), by a script in the scratchpad that is not committed.** In this order:

1. **Links,** over every tracked Markdown file but `docs/code_reviews/CODE_REVIEW_039/`. Resolve each relative target against the
   old tree, and leave one that names nothing there. A picture of a round becomes
   `https://github.com/willemsk/nanopnp/blob/design-rounds/<path under docs/design/>`, with `raw` in place of `blob` where the
   link starts with `!`, so that the picture is still shown. A record linked from the three pages of D4
   becomes `https://github.com/willemsk/nanopnp/blob/main/records/…`. Any other becomes the relative path between the new places,
   its anchor and a folder's trailing slash kept, and stays as written where it already is that.
2. **Files.** `git mv` by the table of *Scope*. Copy the pair of D6, then `git rm` the pictures.
3. **Paths in text,** `docs/` to `records/` before `plans`, `code_reviews`, `superpowers`, a folder of `design/`, and
   `project/review` or a register's name, in the living files. **Match `docs/project/review` also where a quotation mark, a
   backtick or a space follows it.** A path that directly follows `<sha>:` or `/blob/<sha>/` names a file at an old commit and
   is left: the 18 lines of `knowledge/` in *Grounding*. Dated files are left: `records/` but its `index.md` files,
   `plans/current.md` and `project/{decisions,decisions-closed,modularity,review-findings,review-items}.md`;
   `specification/history/*.md`; `CHANGELOG.md`; `changelog.d/wp*.md`; `knowledge/log.md` and `log.d/`; `.claude/measures/`;
   `docs/project/ground-up-review*`; `docs/user-testing/findings.md`. The history's `*.yaml` holds files are living.
4. **By hand,** what the script cannot match: the table below. Then these searches show what is left:

```bash
# Over the living files. What it prints is a page of docs/project/ that stays, or a path to move by hand,
# such as one in braces (docs/design/{concepts,style}) or one with no slash after it.
git grep -noE 'docs/(plans|code_reviews|superpowers|design|project)[^ ]*' -- <the living files> |
    grep -vE ':docs/design/(workbench\.md|kernel\.md|figures\.md|tokens\.css)'
# A path joined from quoted parts. Each line is in the table, or names a file that stays.
git grep -nE '"docs" */ *"(plans|code_reviews|superpowers|design|project)"'
# Must be empty: a file at an old commit keeps its path.
git grep -nE '[0-9a-f]{7,40}:records/'
# Must name the two boards' raw addresses and the two gallery build.py alone.
git grep -nE '\.png' -- records/design ':!*.md' ':!*.json' ':!*.jsonl'
```

| File | Edit |
|---|---|
| `clause.py:REVIEW`, `nanopnp_dev/findings.py:REVIEW_ITEMS`, `test_layering.py`, `generate.py:_copies` (`REGISTERS`) | `"docs" / "project"` becomes `"records" / "project"` for the register that each reads; `LAYERING` of `modularity.py` stays |
| `mkdocs.yml` | `exclude_docs` keeps `user-testing/`, `scripts/`, `overrides/`, `design/workbench.md` and `sweeps/README.md`; the comment above it says so |
| `land.sh` | `sources` gains `records/design/` and `records/project/`, and its second `grep` goes, so that the site is built for the changes that build it today |
| `nanopnp_dev/modularity.py:render_measurements` | The link becomes `modularity.md` |
| The six stylesheets and the two gallery `build.py` of D1 | The path to `docs/design/tokens.css` from their new place |
| `generators/library/build.py` | `HERE` and `TREE` start at `ROOT / "records"` |
| `concepts/library/{c-trimmed-tree,d-library-suite}.html` | The background becomes `https://github.com/willemsk/nanopnp/raw/design-rounds/molecular/round-3/shots/frame-view-layered-light.png` |
| `pyproject.toml` | Ruff's `extend-exclude` names `records/design/generators`; `only-include` and the wheel's `docs/design/tokens.css` stay |
| `usage.py:RECORD_DIRS` | Gains `"/records/"`, so that a plan or a review that a session reads still counts as a record |
| `render_workbench.py`, `colab.sh` | `BOARDS` in place of `MAP_RENDERS`; `renders`, `picture` and their `cp` go |
| `.gitattributes` | `/records export-ignore` replaces the lines of the plans, the code reviews and `docs/design/*/`; its comment |
| `CONTRIBUTING.md`, `.github/pull_request_template.md`, `np-adopt/SKILL.md` | Where they close `docs/project/` or `docs/plans/` to a contributor, `records/` |
| `CLAUDE.md`, *Project structure* | `records/` holds the plans, reviews, open items and design rounds, and nothing in `src/` or `docs/` is built from it but the site's record pages |

### Work items

- [ ] 1. `.claude/scripts/gui/rounds.sh`, the local branch `design-rounds` with the 344 pictures and its README, `.claude/scripts/land.sh`, `.claude/hooks/gate.sh`, and the bullet of `.claude/skills/np-carry/SKILL.md`, *A failed land*; §8.4.1 gains the branch beside the release `explainer-data`, §8.4.2's rule on `pre-push` its exception, and §8.4.4's *Screens* the script (D2, D3). Done when the code and review say so, and criterion 4 has been run against a throwaway remote. **Executor:** main
- [ ] 2. Compaction checkpoint: this lands, which pushes the session's branch and then `design-rounds`. The main session read its skill before item 1 changed it, so the builder's hand-back and note say what follows a land that ends `land: failed at the design rounds' pictures`: the work is pushed, the main session lands once more, and after a second failure it starts no fixer and stops as on a `BLOCKED`, where the author chooses again between a push of their own and a repository (RUL-0.1173-2). Item 3's builder may start while that land runs, so it checks criterion 2 on origin before it commits the move, and hands back `BLOCKED` where it does not hold. **Executor:** main
- [ ] 3. The move, in one commit: the files, the links, the paths, the edits of the table, `.gitignore`, and the clauses that name a moved path, with §7.6's NOTE on the source archives, §8.4.4 and §8.4.6 (D1, D4, D5, D6). Done when criteria 1, 3 and 5 hold, the searches of step 4 and the rows of *Verification* on the scripts and on the pictures that are shown give what they name, `uv run just docs` passes, and so do `tests/tier1/architecture/test_layering.py`, `tests/tier1/architecture/test_written_architecture.py` and `tests/tier1/validation/test_bibliography.py`. **Executor:** main
- [ ] 4. `decisions.py:item_problems` refuses a folder without an item, with its test and VER-79's text; `guard.yml`, its message, `CODEOWNERS` and `SECURITY.md`'s *Protected paths* close `records/`, with §7.6's row; `prose-only.sh` passes `records/*`, with its header, §7.6's row and §8.4.2's rule (D5). Done when `tests/tier1/architecture/test_written_architecture.py` passes. **Executor:** main
- [ ] 5. `/np-gui`: `publish.md` step 9 commits the two JSON files to `records/design/<topic>/round-<n>/` and gives the build's `shots/` folder to `rounds.sh put <topic>/round-<n>/shots`, going on only where `put` succeeds; its step 4 takes `earlier.render` from a folder that `rounds.sh get <topic>/round-<n>/shots <dir>` fills, which holds the pictures at its top level; its last paragraph, `grill.md`, `collect.md` and `render.md` name the new places; `core.md`, *Gate and push*, and `land.md` say that a land pushes `design-rounds` after the session's branch, and what a failure at that step means (D3). Done when the code and review say so. **Executor:** main
- [ ] 6. The records: `changelog.d/wp0.1173.md`; REV-p1132-1 `fixed`; the two rulings' lines in the holds file, and RUL-p1150-19's in `specification/history/pr1150-v1-0-after-the-new-electrolyte.holds.yaml`, which becomes `spent`; the package's entry in the line *Standalone, the author's to start* of `records/plans/current.md`, which goes; this plan's status and Outcome, the time measured beside D8's estimate; the hand-off. Done when the land's push gate passes. **Executor:** main

### Verification

Criteria 1 to 5 concern the repository and the workflow, outside the test scope (N1, N3), so each is a command whose output the
pull request quotes, and no test is written for them.

| What | How it is checked | Oracle |
|---|---|---|
| Criterion 1 | `git ls-files` filtered by each *From* path of *Scope*, and `git ls-files 'records/design/*.png'` | Both empty |
| Criterion 2 | `git fetch --refmap= origin refs/heads/design-rounds`, with `--depth=1` in a shallow clone, then `git ls-tree -r FETCH_HEAD` against `git ls-tree -r <item 3's parent> docs/design/` for `*.png`, by path and blob | 344 equal pairs, none left over but the README |
| Criterion 3 | `uv run just docs`; at item 3's commit and its parent, `wc -l` of the six pages of `docs/_generated/project/` that `decisions.py` and `index_records.py` write, and the list of the built `*.html` | Equal; the build is strict |
| Criterion 4 | `rounds.sh` in two shallow clones and a second worktree of a throwaway remote, the cases of *Grounding*'s trial: (a) both sessions push, and each reads the other's folder; (b) one puts, gets and pushes after the other's push and a plain `git fetch origin`; (c) six `put`s at once from two worktrees; (d) a `put` of a folder without a picture, and a `get` of a missing folder; (e) a `get` of a folder that the clone lacks, with origin's address set to a folder that does not exist; (f) a `push` that a `pre-receive` hook of the remote refuses. `gate.sh check-push` fed the ref line of the branch, and of one with a text file added | (a), (b) Every picture equal by `cmp`, and each earlier push's commit an ancestor of the branch's tip; (c) all six folders on the branch, each `put` at exit 0; (d) exit 1 each, and the branch's tip unmoved; (e) exit 2; (f) exit 1, the pictures still on the local branch, and pushed once the hook is gone. The hook: exit 0, then exit 1 |
| Criterion 5 | The byte sum of `git ls-files`; the size of `git archive --format=zip HEAD`, and CI's Tier 1 leg for both archives and the wheel built from them (§7.6) | Under 80,000,000; under 15,000,000 |
| The scripts that read a moved folder (D5) | At item 3's commit and its parent: the last line of `env -u GITHUB_TOKEN uv run .github/scripts/mirror_items.py --dry-run`, and the listing below of each path that a script, a workflow or a configuration file names and that does not exist | The mirror's line equal. The listing equal, with `records/` for `docs/` in a line that moved; at `dc0ec9d` it has three lines, `docs/design/generators/library/icons.py`, `docs/design/tokens` and the glob's prefix `docs/plans/phase-` |
| A picture that is shown (D4) | Once item 2 has pushed the branch, `curl -sIL` of one `raw` address that the moved audit shows and of the two boards' background | `content-type: image/png` for both |
| Criterion 6, VER-79 | Tier 1, `tests/tier1/architecture/test_written_architecture.py`: a new test calls `decisions.item_problems` on an empty `tmp_path` and on a folder that does not exist; the standing `--check` test reads the real register | One problem each, naming the folder; exit 0 |

`uv run pytest tests/tier1/architecture tests/tier1/validation/test_bibliography.py` runs the tests named here. The listing of
the paths that do not exist:

```bash
git grep -hoE '\b(docs|records)/(plans|code_reviews|superpowers|project|design)[A-Za-z0-9_./-]*' -- '*.py' '*.sh' '*.yml' \
    '*.yaml' '*.toml' '*.cjs' '*.css' '*.html' justfile .gitattributes .gitignore ':!docs/plans' ':!docs/code_reviews' \
    ':!docs/project/review' ':!records/plans' ':!records/code_reviews' ':!records/project/review' ':!specification/history' |
    sed 's#[./]*$##' | sort -u | while read -r path; do [[ -e $path ]] || echo "absent: $path"; done
```

### Out of scope

- **Rewriting the history,** and so a smaller full clone: the author declined it (RUL-p1132-1).
- **Protecting `design-rounds` from deletion:** the author, in GitHub's settings, after the merge.
- **The paths that dated records name in their text:** they stay as written (D4).
- **Old pull requests' links to `main`:** they stop resolving, and nobody mends them.

### Open questions

None blocks the build. Item 2 says what happens if the push of `design-rounds` is refused.
