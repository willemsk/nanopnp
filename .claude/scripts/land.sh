#!/usr/bin/env bash
# Land the current branch: `land.md`'s steps 1 to 6, in order, stopping at the first failure
# (`.claude/workflow/land.md`, which the core's *Gate and push* points to; WP6.07 D7, §8.2.56 BF1).
#
#   land.sh [--lease <sha> | --onto-main] [--group [<file>]] [--below <ref>]
#
# 1. Checks the records (`decisions.py --check`), and commits nothing: the decisions pages, the
#    review register and the indexes are built with the site (§8.2.67 BQ6). 2. Checks that the
#    tree is clean. 3. Finds whether a documentation source changed since the last push; where one
#    did, step 5 runs the strict documentation build beside the push gate, and checks that it left
#    the tree clean: the navigation goes to the ignored `mkdocs.generated.yml` (§8.2.67 BQ9).
# 4. Rebases on `origin/<branch>` where that holds commits the checkout lacks, but refuses where the
#    checkout stands on a newer `main`: it lists the commits that a lease would drop, and names the
#    `--lease` to land with. Then logs the session's cost and reading (`usage.py --log`) to its own
#    file, `.claude/measures/<branch>/<session>.jsonl`, and commits the line as
#    `chore: log the measures`, amending a head that is such a commit not yet pushed; a failure of
#    the log is named and the land goes on (RUL-p771-1). 5. Runs the push gate, and waits for both,
#    so that one land names the failures of both. It pushes only the commit that was checked.
#    6. Pushes, retrying after 2, 4, 8 and 16 s, and then pushes the pictures that a design round stored
#    on the branch `design-rounds` (`.claude/scripts/gui/rounds.sh push`), which does nothing where none
#    waits. Where origin refuses the pictures, the session's branch is pushed all the same, and the land
#    fails at `the design rounds' pictures`.
#
# `--lease <sha>` is for a branch rewritten on `main` (`land.md`, step 7): it skips the rebase and
# pushes with `--force-with-lease=<branch>:<sha>`.
#
# `--onto-main` brings a branch behind `main` up to date (§8.4.4; the concurrent-development plan,
# D10 and D17). In place of step 4 it rebases on `origin/main` and repairs each conflict it can: a
# Markdown or YAML record in which both sides only added lines keeps both, `main`'s first
# (`keep_both.py`); `uv.lock` takes `main`'s file and runs `uv lock`; any other conflict aborts the
# rebase and names its paths. Then `duplicates.py --renumber origin/main` moves each requirement
# identifier the branch added under a number `main` holds to the next free one, committed as one
# commit, and `duplicates.py` must pass. The push is leased on the sha `origin/<branch>` held.
#
# `--group` is for the land before a pull request is marked ready (`pr.md`, *Making it ready*). After
# the push gate it joins the branch's neighbouring commits with `group_commits.py`, which leaves the
# tree as the gate passed it, and pushes with a lease on the sha `origin/<branch>` held. With a file,
# it first joins the groups the file names, before any rebase rewrites the shas in it. `--below <ref>`
# names what the commits are counted from, for a part of a stack: `origin/<the branch below>` in
# place of `origin/main`.
#
# A land that fails after it rewrote the branch leaves it rewritten, and the line before the last then
# names the arguments to land with again: `origin/<branch>` still holds the old commits. A plain
# land would rebase the new ones onto them, or refuse as step 4 says. A groups file is used up by
# then, its shas gone.
#
# The last line is `land: pushed <sha>` or `land: failed at <step>`. The push goes through this
# script, not a typed `git push`, so the gate hook does not judge it: step 5 is the push gate
# itself, run on the tree that is pushed.
set -uo pipefail

fail() {
    if [[ -n $lease ]] && ! git merge-base --is-ancestor "$lease" HEAD 2>/dev/null; then
        local again="--lease $lease"
        [[ -z $group ]] || again+=" --group"
        [[ $below == origin/main ]] || again+=" --below $below"
        echo "land: the branch is rewritten and not pushed; after the fix, land with $again"
    fi
    echo "land: failed at $1"
    exit 1
}

lease=""
onto=""
group=""
groups=""
below="origin/main"
given="$*"
while (($# > 0)); do
    case $1 in
        --lease) lease=${2:-} && [[ -n $lease ]] && shift ;;
        --onto-main) onto=1 ;;
        --group)
            group=1
            if [[ -n ${2:-} && $2 != --* ]]; then
                groups=$2
                [[ -f $groups ]] || fail "the arguments: no file $groups"
                shift
            fi
            ;;
        --below) below=${2:-} && [[ -n $below ]] && shift ;;
        *) false ;;
    esac || fail "the arguments: land.sh [--lease <sha> | --onto-main] [--group [<file>]] [--below <ref>], given: $given"
    shift
done
[[ -z $lease || -z $onto ]] || fail "the arguments: --lease and --onto-main exclude each other"
[[ $below == origin/main || (-n $group && -z $onto) ]] ||
    fail "the arguments: --below goes with --group, and not with --onto-main"

rebasing() {
    [[ -d $(git rev-parse --git-path rebase-merge) || -d $(git rev-parse --git-path rebase-apply) ]]
}

# The rebase on origin/main of `--onto-main`, with the repair of each conflict it can make.
onto_main() {
    local conflicted others lock rounds=0
    git rebase -q origin/main && return 0
    while rebasing; do
        rounds=$((rounds + 1))
        if ((rounds > 500)); then
            git rebase --abort
            fail "the repair: the rebase did not end"
        fi
        mapfile -t conflicted < <(git diff --name-only --diff-filter=U)
        if ((${#conflicted[@]} == 0)); then
            GIT_EDITOR=true git rebase --continue >/dev/null 2>&1 && continue
            rebasing || break
            git rebase --abort
            fail "the rebase on origin/main: it stopped without a conflict"
        fi
        others=()
        lock=""
        for path in "${conflicted[@]}"; do
            if [[ $path == uv.lock ]]; then lock=1; else others+=("$path"); fi
        done
        if ((${#others[@]} > 0)) && ! uv run --no-sync .claude/scripts/keep_both.py "${others[@]}"; then
            git rebase --abort
            fail "the repair: resolve by hand $(printf '%s ' "${others[@]}")"
        fi
        if [[ -n $lock ]]; then
            git checkout --ours -- uv.lock && uv lock -q && git add uv.lock || {
                git rebase --abort
                fail "the repair: uv.lock"
            }
        fi
        GIT_EDITOR=true git rebase --continue >/dev/null 2>&1 || true
    done
    return 0
}

cd "$(git rev-parse --show-toplevel)" || fail "the repository"
branch=$(git branch --show-current)
[[ -n $branch && $branch != main ]] || fail "the branch: not on a branch, or on main"

# 1. The records.
echo "land: the records"
uv run .claude/scripts/decisions.py --check || fail "the records (decisions.py --check)"

# 2. A clean tree.
[[ -z $(git status --porcelain) ]] || {
    git status --short
    fail "a clean tree: commit or remove the changes above"
}

# 3. Whether a documentation source changed since the last push (or since main).
git fetch -q origin main "$branch" 2>/dev/null || git fetch -q origin main || fail "the fetch"
# The lease of a land that rewrites the branch: the sha last pushed, which HEAD must hold.
if [[ -z $lease && (-n $onto || -n $group) ]] && pushed=$(git rev-parse -q --verify "origin/$branch"); then
    git merge-base --is-ancestor "$pushed" HEAD ||
        fail "the branch: origin/$branch holds commits this checkout lacks"
    lease=$pushed
fi
if [[ -n $group && -z $onto ]]; then
    [[ $below == origin/main ]] || git fetch -q origin "${below#origin/}" || fail "the fetch of $below"
    git merge-base --is-ancestor "$below" HEAD ||
        fail "the branch: it is behind $below, so bring it up to date first (land.md, step 7)"
fi
if [[ -n $groups ]]; then
    echo "land: the named groups"
    uv run .claude/scripts/group_commits.py "$(git merge-base "$below" HEAD)" --groups "$groups" ||
        fail "the named groups (group_commits.py)"
fi
# Under `--onto-main` the rebase on origin/main and its repair come first, so that the build and
# the gate read the repaired tree.
if [[ -n $onto ]]; then
    echo "land: rebase on origin/main, with the repair"
    onto_main
    echo "land: the numbers"
    uv run .claude/scripts/duplicates.py --renumber origin/main || fail "the renumbering"
    if [[ -n $(git status --porcelain) ]]; then
        git commit -qam "chore: renumber the requirement identifiers main took" ||
            fail "the renumbering's commit"
    fi
    uv run .claude/scripts/duplicates.py || fail "the numbers (duplicates.py)"
fi
if [[ -z $onto ]] && git rev-parse -q --verify "origin/$branch" >/dev/null; then
    since="origin/$branch"
else
    since="origin/main"
fi
sources='^(SPECIFICATION\.md|specification/|knowledge/|CHANGELOG\.md|examples/[^/]+/README\.md|data/corrections/|mkdocs\.yml|src/|docs/)'
changed=$(git diff --name-only "$since"...HEAD | grep -E "$sources" | grep -vE '^docs/(plans|code_reviews)/')

# 4. The rebase on origin/<branch>, where `--onto-main` did not rebase on origin/main.
if [[ -z $onto && -z $lease ]] && git rev-parse -q --verify "origin/$branch" >/dev/null; then
    if ! git merge-base --is-ancestor "origin/$branch" HEAD; then
        base=$(git merge-base HEAD origin/main) ||
            fail "the branch: no commit in common with origin/main here; in a shallow clone, run git fetch --unshallow and land again"
        # A newer main here than on origin/<branch> means that the checkout was rebased on main: the
        # remote's commits are the old ones, and a rebase on them would replay main's.
        if ! git merge-base --is-ancestor "$base" "origin/$branch"; then
            # Exit 2 alone says that origin holds no such branch; the fetch leaves the old ref behind.
            git ls-remote --exit-code origin "refs/heads/$branch" >/dev/null 2>&1
            [[ $? != 2 ]] ||
                fail "the branch: origin no longer holds $branch, so no lease can match: run git branch -dr origin/$branch and land again"
            held=$(git rev-parse "origin/$branch")
            newer="the branch: the checkout stands on a newer main than origin/$branch"
            lost=$(git log --oneline --cherry-pick --right-only "HEAD...origin/$branch") ||
                fail "$newer, and their commits could not be compared"
            # The lease names what was just fetched, so git protects nothing that is listed here.
            if [[ -n $lost ]]; then
                echo "land: a lease drops these commits of origin/$branch, which have no equal here:"
                echo "$lost"
                fail "$newer: first cherry-pick each commit above that this session did not write, except a merge of main, then land with --lease $held"
            fi
            fail "$newer: land with --lease $held"
        fi
        echo "land: rebase on origin/$branch"
        git rebase -q "origin/$branch" || {
            git rebase --abort
            fail "the rebase on origin/$branch: resolve it by hand"
        }
    fi
fi

# The measures: one line per land, which only the ship reads (RUL-p771-1). A land run again
# before its push, after a failure, amends the measures commit it made rather than adding one.
echo "land: the measures"
if uv run .claude/scripts/usage.py --log; then
    if [[ -n $(git status --porcelain -- .claude/measures) ]]; then
        amend=()
        if [[ $(git log -1 --format=%s) == "chore: log the measures" ]] &&
            ! git merge-base --is-ancestor HEAD "origin/$branch" 2>/dev/null; then
            amend=(--amend)
        fi
        git add .claude/measures &&
            git commit -q "${amend[@]}" -m "chore: log the measures" -m "RUL-p771-1" \
                -- .claude/measures || fail "the measures' commit"
    fi
else
    echo "land: the measures were not logged (usage.py --log failed); the land goes on"
fi

# 5. The push gate, with the documentation build beside it. The environment is synced before
# either starts: a sync while the tests import the package would take it from under them.
building=""
if [[ -n $changed ]]; then
    uv run just docs-sync || fail "the documentation build: its environment"
    build_log=$(mktemp)
    uv run --no-sync just docs-build >"$build_log" 2>&1 &
    building=$!
fi
echo "land: the push gate"
checked=$(git rev-parse HEAD)
failed=()
.claude/hooks/gate.sh run || failed+=("the push gate")
if [[ -n $building ]]; then
    # Its log only where it failed, so that it never hides the gate's failure above it.
    if wait "$building"; then
        echo "land: the documentation build passed"
    else
        echo "land: the documentation build"
        cat "$build_log"
        failed+=("the documentation build")
    fi
    rm -f "$build_log"
    [[ -z $(git status --porcelain) ]] || {
        git status --short
        failed+=("a clean tree: the gate or the documentation build left the changes above")
    }
fi
# The gate can end before the build does, and a commit made in between passed no gate.
[[ $(git rev-parse HEAD) == "$checked" ]] ||
    failed+=("the commit checked: HEAD moved from ${checked:0:8} while the checks ran")
if ((${#failed[@]} > 0)); then
    names=$(printf '%s, and ' "${failed[@]}")
    fail "${names%, and }"
fi

# Under `--group` the commits are joined once the gate has passed their tree, which stays as it is.
if [[ -n $group ]]; then
    echo "land: the groups"
    uv run .claude/scripts/group_commits.py "$below" || fail "the groups (group_commits.py)"
fi

# 6. The push.
args=(-u origin "$branch")
[[ -n $lease ]] && args=(--force-with-lease="$branch:$lease" -u origin "$branch")
for wait in 0 2 4 8 16; do
    sleep "$wait"
    if git push "${args[@]}"; then
        pushed=$(git rev-parse --short HEAD)
        .claude/scripts/gui/rounds.sh push || {
            # Not through `fail`, whose hint to land with a lease is wrong once the branch is pushed.
            echo "land: the branch is pushed at $pushed, and the design rounds' pictures are not: land once more, and if this step fails again, start no fixer and tell the author"
            echo "land: failed at the design rounds' pictures"
            exit 1
        }
        echo "land: pushed $pushed"
        exit 0
    fi
done
fail "the push"
