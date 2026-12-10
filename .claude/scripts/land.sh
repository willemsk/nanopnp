#!/usr/bin/env bash
# Land the current branch: `land.md`'s steps 1 to 6, in order, stopping at the first failure
# (`.claude/workflow/land.md`, which the core's *Gate and push* points to; WP6.07 D7, §8.2.56 BF1).
#
#   land.sh [--lease <sha> | --onto-main]
#
# 1. Checks the records (`decisions.py --check`), and commits nothing: the decisions pages, the
#    review register and the indexes are built with the site (§8.2.67 BQ6). 2. Checks that the
#    tree is clean. 3. Runs the strict documentation build when a documentation source changed
#    since the last push, and checks that it left the tree clean: the navigation goes to the
#    ignored `mkdocs.generated.yml` (§8.2.67 BQ9).
# 4. Rebases on `origin/<branch>` where it exists. Then logs the session's cost and reading
#    (`usage.py --log`) to its own file, `.claude/measures/<branch>/<session>.jsonl`, and commits
#    the line as `chore: log the measures`, amending a head that is such a commit not yet pushed;
#    a failure of the log is named and the land goes on (RUL-p771-1). 5. Runs the push gate.
#    6. Pushes, retrying after 2, 4, 8 and 16 s.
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
# The last line is `land: pushed <sha>` or `land: failed at <step>`. The push goes through this
# script, not a typed `git push`, so the gate hook does not judge it: step 5 is the push gate
# itself, run on the tree that is pushed.
set -uo pipefail

fail() {
    echo "land: failed at $1"
    exit 1
}

lease=""
onto=""
if [[ $# -eq 2 && $1 == --lease && -n $2 ]]; then
    lease=$2
elif [[ $# -eq 1 && $1 == --onto-main ]]; then
    onto=1
elif [[ $# -ne 0 ]]; then
    fail "the arguments: land.sh [--lease <sha> | --onto-main], given: $*"
fi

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

# 3. The documentation build, when a source changed since the last push (or since main).
git fetch -q origin main "$branch" 2>/dev/null || git fetch -q origin main || fail "the fetch"
# Under `--onto-main` the rebase on origin/main and its repair come first, so that the build and
# the gate read the repaired tree.
if [[ -n $onto ]]; then
    if pushed=$(git rev-parse -q --verify "origin/$branch"); then
        git merge-base --is-ancestor "$pushed" HEAD ||
            fail "the branch: origin/$branch holds commits this checkout lacks"
        lease=$pushed
    fi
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
if [[ -n $changed ]]; then
    echo "land: the documentation build"
    uv run just docs || fail "the documentation build"
    [[ -z $(git status --porcelain) ]] || fail "the documentation build: it left changes in the tree"
fi

# 4. The rebase on origin/<branch>, where `--onto-main` did not rebase on origin/main.
if [[ -z $onto && -z $lease ]] && git rev-parse -q --verify "origin/$branch" >/dev/null; then
    if ! git merge-base --is-ancestor "origin/$branch" HEAD; then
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

# 5. The push gate.
echo "land: the push gate"
.claude/hooks/gate.sh run || fail "the push gate"

# 6. The push.
args=(-u origin "$branch")
[[ -n $lease ]] && args=(--force-with-lease="$branch:$lease" -u origin "$branch")
for wait in 0 2 4 8 16; do
    sleep "$wait"
    if git push "${args[@]}"; then
        echo "land: pushed $(git rev-parse --short HEAD)"
        exit 0
    fi
done
fail "the push"
