#!/usr/bin/env bash
# The commit hook and the push gate of CLAUDE.md (SPECIFICATION.md section 7.6; WP44).
#
# A PreToolUse hook on Bash. It does nothing unless the command is a `git commit` or a
# `git push`; it denies the tool call when a stage fails, handing the failing output back.
# `git commit --no-verify` (or `-n`) skips the commit gate, matching git's own convention.
#
#   gate.sh        hook mode, payload on stdin. On a `git commit`: uv lock --check, the
#                  scan for secrets, ruff check, ruff format --check and the records' check
#                  (these four prose-only too) and mypy, and no test: every test waits for `run`
#                  (section 7.6). On a `git push`: goes through only when the stamp names the
#                  pushed tree with `push`, the pass of `gate.sh run`, and the scan for secrets
#                  passes the pushed commits, which a tree does not show; it runs nothing else.
#                  Text that only names a push, in a commit message or a pull request
#                  body, is no push.
#   gate.sh run    the push gate: a scan for secrets of each commit since main, which runs even
#                  where the tree already passed, since a tree does not show what an earlier
#                  commit held; the same checks, the front end's build (`uv run just web`, Node
#                  22.12 or later), the component tests (`uv run just web-test`) less those tagged
#                  `ci` where the change reaches the workbench, then `pytest` over the per-push
#                  selection (Tier 1, Tier 2 without `nightly` or `slow`) less the `ci` tests, which CI's pull-request legs run, with
#                  the Gmsh and APBS requirements set, and the server's self-test. One
#                  run at a time: a second waits for the first. It stamps the tree
#                  `push` only on a pass, and only if the tree did not change meanwhile.
#                  What a main session starts in the background before it pushes,
#                  through `just land`; a helper never waits on it (section 8.2.56 BF11).
#   gate.sh check-push
#                  git's pre-push hook (.githooks/pre-push), for pushes no agent hook sees: reads
#                  git's ref lines on stdin and refuses, exit 1, a branch whose tree lacks the
#                  `push` stamp or whose commits hold a secret. Tags and deletions go through. The
#                  branch `design-rounds` needs no stamp where it holds only pictures and its README.md
#                  (.claude/scripts/gui/rounds.sh), and is scanned like any other.
#
# A refusal in hook mode is the reason on stderr and one JSON object on stdout carrying the deny
# as `hookSpecificOutput` and top-level, with exit 0; exit 2 if it cannot be printed
# (SPECIFICATION.md section 8.2.26, AB1).
#
# Every run appends one line to <git dir>/nanopnp-gate.log: time, mode, selection, seconds,
# tree and result.
#
# What is gated is the working tree, not the index: a compound `git add -A && git commit`
# reaches this hook before the `add` has run. A tree state that already passed is not re-run:
# the stamp is the tree id of the working copy and the selection that passed, so any edit
# invalidates it, and a commit-hook pass never stands in for `run`. When every changed path is
# prose (.github/scripts/prose-only.sh, which CI uses too: Markdown, bibliography YAML/BibTeX,
# the development records in records/, and the workflow under .claude/ except the four scripts that
# tests load), only ruff, the scan for secrets and the records' check run, and in `run` the
# `records` tests.
#
# pytest runs as CI runs it: -n auto --dist loadfile, one BLAS thread per worker.
#
# The stages share one budget (NANOPNP_GATE_BUDGET_S, default 1500 s), kept below the hook
# timeout in settings.json (1800 s): an interrupted hook is not a refusal.
set -uo pipefail

mode=hook
case ${1:-} in
    "") ;;
    run) mode=run ;;
    check-push) mode=check-push ;;
    *)
        printf '%s\n' "gate.sh takes no argument (hook mode, payload on stdin), \`run\` or \`check-push\`, not \`$1\`." >&2
        exit 2
        ;;
esac
target_dir=.

refuse() {
    printf '%s\n' "$1" >&2
    jq -n --arg reason "$1" '{
        permissionDecision: "deny",
        permissionDecisionReason: $reason,
        hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "deny",
            permissionDecisionReason: $reason
        }
    }' 2>/dev/null || exit 2
    exit 0
}

# The scan for secrets, with its arguments: the script of the tree judged or, where its branch is
# older than the script, the one beside this hook.
gate_home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." 2>/dev/null && pwd)
scan_secrets() {
    local script
    script=$(git rev-parse --show-toplevel)/.github/scripts/secret_scan.sh
    [[ -x $script ]] || script=$gate_home/.github/scripts/secret_scan.sh
    "$script" "$@" 2>&1
}

# The commits up to $1 that `main` does not hold, or all of them with no origin/main fetched.
own_commits() {
    git rev-parse -q --verify origin/main >/dev/null 2>&1 && printf 'origin/main..%s' "$1" ||
        printf '%s' "$1"
}

# Whether the stamp file $1 names the tree $2 with the selection $3.
has_stamp() {
    [[ -n $2 && -f $1 ]] &&
        awk -v t="$2" -v s="$3" '$1 == t && $2 == s { f = 1 } END { exit !f }' "$1"
}

# Whether the commit $1 holds pictures and the README.md alone, as the branch `design-rounds` does.
only_pictures() {
    local paths
    paths=$(git ls-tree -r --full-tree --name-only "$1" 2>/dev/null) && [[ -n $paths ]] &&
        ! grep -qvE '^README\.md$|\.png"?$' <<<"$paths"
}

if [[ $mode == check-push ]]; then
    root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
    [[ -f $root/pyproject.toml && -d $root/src/nanopnp ]] || exit 0
    stamp_path="$(git rev-parse --absolute-git-dir)/nanopnp-gate.pass"
    zero='^0+$'
    while read -r local_ref local_sha remote_ref _ || [[ -n ${local_ref:-} ]]; do
        [[ -z ${local_sha:-} || $local_sha =~ $zero ]] && continue
        [[ $local_ref == refs/tags/* || $remote_ref == refs/tags/* ]] && continue
        tree=$(git rev-parse -q --verify "$local_sha^{tree}" 2>/dev/null) || tree=""
        if ! { [[ $remote_ref == refs/heads/design-rounds ]] && only_pictures "$local_sha"; } &&
            ! has_stamp "$stamp_path" "$tree" push; then
            printf '%s\n' "The push was not made: no passing push gate for ${local_ref}${tree:+ (tree ${tree:0:12})}." \
                "Run .claude/hooks/gate.sh run, then push. --no-verify skips this." >&2
            exit 1
        fi
        if ! found=$(scan_secrets commits "$(own_commits "$local_sha")" </dev/null); then
            printf '%s\n' "The push was not made: the scan for secrets failed on the commits of ${local_ref}." \
                "" "$found" >&2
            exit 1
        fi
    done
    exit 0
fi

if [[ $mode == hook ]]; then
    payload=$(cat)
    command=$(printf '%s' "$payload" | jq -r '.tool_input | if type == "string" then . else .command // "" end' 2>/dev/null) || exit 0

    # The directory the command runs in is the payload's `cwd`, not this hook's:
    # the hook is started from the project directory, which in a worktree
    # session is the main checkout. Gating that tree, already stamped as passed,
    # let every worktree commit through ungated (WP32, 06fd43b).
    session_dir=$(printf '%s' "$payload" | jq -r '.cwd // ""' 2>/dev/null) || session_dir=""
    if [[ -n $session_dir && -d $session_dir ]]; then
        cd "$session_dir" || exit 0
    fi

    # A `git commit` as a command word, not `git commit-graph` and not a bare
    # mention. Anything else leaves the tool call untouched.
    # The regex lives in a variable: bash parses an unquoted =~ operand as shell
    # syntax first, and a bare "(" inside it is a syntax error, not a pattern.
    #
    # Global options sit between `git` and `commit`, and the ones below take
    # their value as a *separate* token: matching only `-[^space]+` stops at
    # that value and lets `git -C /repo commit` through the gate silently. Each
    # of these therefore consumes the token after it; every other option
    # consumes nothing.
    #
    # The last group captures the commit's own arguments, up to the next
    # command separator or line break, so that a heredoc body is not part of it.
    git_opt='[[:space:]]+(-[Cc]|--git-dir|--work-tree|--namespace|--exec-path|--config-env)[[:space:]]+[^[:space:]]+|[[:space:]]+-[^[:space:]]+'
    seg="[^;&|"$'\n'"]"
    commit_re="(^|[;&|(]|[[:space:]])git(${git_opt})*[[:space:]]+commit(\$|[[:space:]]${seg}*)"
    # A push also follows a quote, a brace or a backtick (`bash -c 'git push'`) and may end at a
    # closing one (`(git push)`); what is only quoted is filtered out below.
    push_re="(^|[;&|(\`'\"{]|[[:space:]])git(${git_opt})*[[:space:]]+push(\$|[[:space:])'\"\`]${seg}*)"

    # Where a matched git command runs: sets `moved` (the last `cd` before it)
    # and `target_dir` (its `-C` or `--work-tree`), from the matched text $1,
    # the command's own arguments $2 and its verb $3.
    #
    # The tree a command acts on is the one `-C` or `--work-tree` names, not this
    # hook's cwd. Read from the global options alone: the matched text less the
    # command's own arguments, and less the verb itself, so a `-C` inside a
    # quoted message is never taken for one. A repeated option leaves the last
    # value, which is git's own reading for absolute paths.
    #
    # A `cd` earlier in the same command moves where it runs, as in
    # `cd <dir> && git commit`: the last one before it is followed, and a
    # relative `-C` then resolves against it, as git would.
    locate() {
        local matched=$1 own=$2 verb=$3 options prefix
        local option_re='(^|[[:space:]])(-C|--work-tree)(=|[[:space:]]+)([^[:space:]]+)'
        local cd_re='(^|[;&|(])[[:space:]]*cd[[:space:]]+([^[:space:];&|)]+)'
        target_dir=.
        options=${matched%"$own"}
        options=${options%"$verb"}
        while [[ $options =~ $option_re ]]; do
            target_dir=${BASH_REMATCH[4]}
            options=${options#*"${BASH_REMATCH[0]}"}
        done
        target_dir=${target_dir#[\"\']}
        target_dir=${target_dir%[\"\']}
        [[ $target_dir == "~" || $target_dir == "~/"* ]] && target_dir=$HOME${target_dir:1}
        prefix=${command%%"$matched"*}
        moved=""
        while [[ $prefix =~ $cd_re ]]; do
            moved=${BASH_REMATCH[2]}
            prefix=${prefix#*"${BASH_REMATCH[0]}"}
        done
        moved=${moved#[\"\']}
        moved=${moved%[\"\']}
        [[ $moved == "~" || $moved == "~/"* ]] && moved=$HOME${moved:1}
        return 0
    }

    # Whether a refspec's source $1 (destination $2) is a tag. A tag names a
    # commit CI gated on `main`, and the release's own run gates it again.
    is_tag() {
        [[ $2 == refs/heads/* ]] && return 1
        [[ $1 == refs/tags/* || $2 == refs/tags/* ]] && return 0
        git show-ref --verify -q "refs/heads/$1" && return 1
        git show-ref --verify -q "refs/tags/$1" && return 0
        # A release tag not yet created here fails the push itself (CONTRIBUTING.md).
        [[ $1 =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$ ]]
    }

    # Judge one `git push` in the current directory, from its own arguments $1.
    # Prints nothing when the push needs no stamp (not this repository,
    # --no-verify, a dry run, tags or deletions alone), `gated` when every tree it
    # sends is stamped `push`, and the refusal otherwise.
    push_verdict() {
        local args token tokens=() positional=() expect=false all=false tags=false deleting=false
        local root stamp_path refspec src dst rev tree what found revs=()
        root=$(git rev-parse --show-toplevel 2>/dev/null) || return 0
        [[ -f $root/pyproject.toml && -d $root/src/nanopnp ]] || return 0
        # Quotes are dropped, not the quoted text: a push carries no message, and a
        # quoted refspec is still a refspec.
        args=$(printf '%s' "$1" | tr -d "\"'")
        set -f
        tokens=($args)
        set +f
        for token in ${tokens[@]+"${tokens[@]}"}; do
            if $expect; then
                expect=false
                continue
            fi
            case $token in
                --no-verify | -n | --dry-run) return 0 ;;
                --tags) tags=true ;;
                --all | --mirror | --branches) all=true ;;
                -d | --delete) deleting=true ;;
                -o | --push-option | --repo | --receive-pack | --exec) expect=true ;;
                -*) ;;
                *) positional+=("$token") ;;
            esac
        done
        if $all; then
            printf '%s' "The push was not made: --all, --mirror and --branches send every branch, and the
push gate passes one tree. Push the branch by name. --no-verify skips this."
            return 0
        fi
        # The first positional argument is the remote; the rest are refspecs.
        if ((${#positional[@]} <= 1)); then
            # `git push --tags` with no refspec sends the tags alone.
            $tags && return 0
            revs=(HEAD)
        else
            for refspec in "${positional[@]:1}"; do
                refspec=${refspec#+}
                src=${refspec%%:*}
                dst=""
                [[ $refspec == *:* ]] && dst=${refspec#*:}
                # A deletion sends no tree.
                if $deleting || [[ -z $src ]]; then continue; fi
                is_tag "$src" "$dst" && continue
                # A source git cannot resolve fails the push itself; HEAD is judged.
                if git rev-parse -q --verify "$src^{commit}" >/dev/null 2>&1; then
                    revs+=("$src")
                else
                    revs+=(HEAD)
                fi
            done
            ((${#revs[@]} == 0)) && return 0
        fi
        stamp_path="$(git rev-parse --absolute-git-dir)/nanopnp-gate.pass"
        for rev in "${revs[@]}"; do
            tree=$(git rev-parse -q --verify "$rev^{tree}" 2>/dev/null) || tree=""
            if ! has_stamp "$stamp_path" "$tree" push; then
                what="HEAD's tree"
                [[ $rev != HEAD ]] && what="the tree of $rev"
                printf '%s' "The push was not made: no passing push gate for ${what}${tree:+ (${tree:0:12})}. Run
.claude/hooks/gate.sh run (in the background), then push. --no-verify skips this."
                return 0
            fi
            if ! found=$(scan_secrets commits "$(own_commits "$(git rev-parse "$rev^{commit}")")"); then
                printf '%s\n\n%s' "The push was not made: the scan for secrets failed on the commits of $rev." "$found"
                return 0
            fi
        done
        printf '%s' gated
    }

    # The command without what is only quoted: every character inside quotes, and every
    # line of a heredoc body, becomes "_". A `git push` that a commit message, an `echo` or
    # a pull request body merely names is a mention, and the guard must not answer it with
    # "no passing push gate" (--no-verify on a commit does not reach it, and `gh` has none).
    # Text after `eval` or a shell's `-c` is code and is kept; `$'...'` takes a backslash
    # to escape the next character, as the shell does. It is only a filter: the
    # pushes judged below are read from the command itself, quoted arguments included.
    read -r -d '' mask_awk <<'AWK' || true
function blank(text) { gsub(/./, "_", text); return text }
{
    line = $0
    if (here != "") {
        probe = line
        if (strip) sub(/^\t+/, "", probe)
        if (probe == here) { here = ""; out[NR] = line } else out[NR] = blank(line)
        next
    }
    result = ""
    size = length(line)
    for (i = 1; i <= size; i++) {
        c = substr(line, i, 1)
        if (quote == "'") {
            if (ansi && c == "\\" && i < size) {
                result = result (keep ? c substr(line, i + 1, 1) : "__"); i++
            } else if (c == "'") { quote = ""; result = result c }
            else result = result (keep ? c : "_")
        } else if (quote == "\"") {
            if (c == "\\" && i < size) {
                result = result (keep ? c substr(line, i + 1, 1) : "__"); i++
            } else if (c == "\"") { quote = ""; result = result c }
            else result = result (keep ? c : "_")
        } else if (c == "\\" && i < size) {
            result = result c substr(line, i + 1, 1); i++
        } else if (c == "'" || c == "\"") {
            before = substr(line, 1, i - 1)
            keep = (before ~ /[ \t]-[A-Za-z]*c[ \t]+$/ || before ~ /(^|[ \t;&|(])eval[ \t]+$/)
            ansi = (c == "'" && before ~ /\$$/)
            quote = c; result = result c
        } else if (substr(line, i, 3) == "<<<") { result = result "<<<"; i += 2 }
        else if (substr(line, i, 2) == "<<") {
            tail = substr(line, i + 2)
            if (match(tail, /^-?[ \t]*\\?['"]?[A-Za-z_][A-Za-z0-9_]*/)) {
                word = substr(tail, RSTART, RLENGTH)
                strip = (substr(word, 1, 1) == "-")
                sub(/^-?[ \t]*\\?['"]?/, "", word)
                here = word
            }
            result = result "<<"; i += 1
        } else result = result c
    }
    out[NR] = result
}
END { for (n = 1; n <= NR; n++) printf "%s%s", out[n], (n < NR ? "\n" : "") }
AWK
    scan=$command
    if [[ $command == *push* ]] && command -v awk >/dev/null 2>&1; then
        scan=$(printf '%s' "$command" | awk "$mask_awk") || scan=$command
    fi

    # The push guard (WP43 D7, J3). It runs no test: it reads the stamp
    # `gate.sh run` writes on a pass, and scans the commits for secrets. Each push
    # in the command is judged in the directory it runs in.
    rest=$command
    pushes=0
    [[ $scan =~ $push_re ]] || rest=""
    while [[ $rest =~ $push_re ]]; do
        matched=${BASH_REMATCH[0]}
        args=${BASH_REMATCH[${#BASH_REMATCH[@]} - 1]}
        rest=${rest#*"$matched"}
        locate "$matched" "$args" push
        verdict=$(
            if [[ -n $moved ]]; then cd "$moved" 2>/dev/null || exit 0; fi
            cd "$target_dir" 2>/dev/null || exit 0
            push_verdict "$args"
        )
        case $verdict in
            "") ;;
            gated) pushes=$((pushes + 1)) ;;
            *) refuse "$verdict" ;;
        esac
    done
    # A commit in the same command changes the tree the push then sends, which
    # no stamp read now can name: the two go in separate commands.
    if ((pushes > 0)) && [[ $scan =~ $commit_re ]]; then
        refuse "The push was not made: the command also commits, so the tree it would push is not
the one any gate passed. Commit, run .claude/hooks/gate.sh run (in the background), then
push in a separate command. --no-verify on the push skips this."
    fi

    [[ $command =~ $commit_re ]] || exit 0
    matched=${BASH_REMATCH[0]}

    # --no-verify / -n count only as options of that commit: quoted strings
    # are removed first, so `-m "document --no-verify"` is still gated.
    args=${BASH_REMATCH[${#BASH_REMATCH[@]} - 1]}
    locate "$matched" "$args" commit
    if [[ -n $moved ]]; then
        cd "$moved" 2>/dev/null || exit 0
    fi

    args=$(printf '%s' "$args" | sed -E "s/\"[^\"]*\"//g; s/'[^']*'//g")
    set -f
    for token in $args; do
        [[ $token == --no-verify || $token == -n ]] && exit 0
    done
    set +f
fi

root=$(git -C "$target_dir" rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$root" || exit 0
[[ -f pyproject.toml && -d src/nanopnp ]] || exit 0

# Match CI: a uv.lock that pyproject.toml has moved away from is a failure,
# not something `uv run` should quietly rewrite.
export UV_LOCKED=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# As CI: cap NumPy's SIMD dispatch at X86_V3, the VER-62 reference environment,
# so an AVX-512 machine deploys the mesh CI does (knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md#815-within-one-build-a-deployed-walks-quantities-repeat-bit-for-bit).
export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"

# The tree the working copy would commit as with `git add -A`, built in a
# throwaway index: content-addressed, independent of HEAD and of how the
# changes are later split into commits, so a gated tree carved into several
# commits pays for the gate once.
state_hash() {
    local index
    index=$(mktemp) || return 1
    # -p keeps the mtime: git re-reads an entry as racy only when the file is no
    # older than the index, and under core.checkStat=minimal compares only whole
    # seconds and size, so a fresh mtime would hide a same-size edit.
    cp -p "$(git rev-parse --git-path index)" "$index" 2>/dev/null
    GIT_INDEX_FILE=$index git add -A >/dev/null 2>&1 &&
        GIT_INDEX_FILE=$index git write-tree 2>/dev/null
    rm -f "$index"
}

git_dir=$(git rev-parse --absolute-git-dir)
stamp_file="$git_dir/nanopnp-gate.pass"
log_file="$git_dir/nanopnp-gate.log"
started=$SECONDS

say() { [[ $mode != hook ]] && printf '%s\n' "$*"; return 0; }

# One run at a time, across every worktree: the lock is a directory, created atomically,
# holding the owner's PID; a lock whose PID is gone is stale and taken over.
lock="$(git rev-parse --path-format=absolute --git-common-dir)/nanopnp-gate.lock"
take_lock() {
    local holder announced=false
    until mkdir "$lock" 2>/dev/null; do
        holder=$(cat "$lock/pid" 2>/dev/null) || holder=""
        if [[ -n $holder ]] && kill -0 "$holder" 2>/dev/null; then
            if ! $announced; then
                say "gate: waiting for the gate run in progress (PID $holder)."
                announced=true
            fi
            sleep 5
        elif [[ -z $holder ]] && [[ -z $(find "$lock" -maxdepth 0 -mmin +1 2>/dev/null) ]]; then
            # Created this minute and its PID not yet written: its owner is starting.
            sleep 1
        else
            rm -rf "$lock"
        fi
    done
    printf '%s\n' "$$" >"$lock/pid"
    trap 'rm -rf "$lock"' EXIT
}
[[ $mode == run ]] && take_lock

state=$(state_hash) || state=""
selection=development
[[ $mode == run ]] && selection=push

log() {
    printf '%s %s %s %s %s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$mode" "$selection" \
        "$((SECONDS - started))" "${state:--}" "$1" >>"$log_file" 2>/dev/null
    return 0
}

# The stamp holds one "<tree> <selection>" line per selection, so a commit-hook pass never
# overwrites the `push` line the push guard reads.
stamped() { has_stamp "$stamp_file" "$1" "$2"; }
stamp() {
    {
        [[ -f $stamp_file ]] && awk -v s="$selection" '$2 != s' "$stamp_file"
        printf '%s %s\n' "$state" "$selection"
    } >"$stamp_file.$$"
    mv "$stamp_file.$$" "$stamp_file"
}

# What the tree does not show, so before its stamp is read: the commits a push would send, and in
# hook mode a staged version that a later, unstaged edit hides.
if [[ $mode == run ]]; then
    if ! found=$(scan_secrets commits "$(own_commits HEAD)"); then
        log "failed"
        printf '%s\n\n%s\n' "The gate failed at \`secrets\`, on the branch's commits." "$found" >&2
        exit 1
    fi
elif ! found=$(scan_secrets staged); then
    log "failed"
    refuse "The commit was not made: the gate failed at \`secrets\`, on the staged change.

$found"
fi

if [[ -n $state ]] && { stamped "$state" push || { [[ $mode == hook ]] && stamped "$state" development; }; }; then
    say "gate: this tree state already passed; nothing to re-run."
    exit 0
fi

# The prose rule lives in one script that CI's `changes` job uses too. A commit is judged
# against HEAD, which was gated when it was committed. `run` judges the branch since its last
# commit whose tree passed `run`, or else since it left main, as CI's pull_request range
# does: against HEAD alone the clean tree the skills run it on would read as prose and the
# `push` tests would never run. A prose-only change since a pass reruns only the `records`
# tests, the few that read Markdown, so a plan, a record or a change to the workflow under
# .claude/ pushed after code is checked in seconds (section 8.2.56 BF11). With no merge base
# found the whole gate runs.
base=HEAD
if [[ $mode == run ]]; then
    base=$(git merge-base HEAD origin/main 2>/dev/null) ||
        base=$(git merge-base HEAD main 2>/dev/null) || base=""
    if [[ -n $base && -f $stamp_file ]]; then
        while read -r commit tree; do
            if stamped "$tree" push; then
                base=$commit
                break
            fi
        done < <(git log --format='%H %T' "$base..HEAD" 2>/dev/null)
    fi
fi
docs_only=false
# Whether the change reaches what the component tests draw (web/tests/; section 7.1); with no base
# found it may.
workbench=true
if [[ -n $base ]]; then
    # --no-renames: a rename names its source too, so a file moved out of src/ is not prose.
    changed_paths=$({ git diff --name-only --no-renames "$base"; git ls-files --others --exclude-standard; } 2>/dev/null)
    .github/scripts/prose-only.sh <<<"$changed_paths" && docs_only=true
    grep -qE '^(web/|src/nanopnp/gui/|docs/design/tokens\.css$|docs/javascripts/explainers/)' <<<"$changed_paths" || workbench=false
fi

if [[ $mode == run ]]; then
    lead="The gate"
    requirement="The push gate requires lint, format, types and the push selection to pass before a push."
    again="Fix this, then run .claude/hooks/gate.sh run again."
    bypass=""
    # CI requires the apbs binary where the apbs-binary wheel exists (VAL-06; pyproject.toml's
    # `apbs` group: Linux x86_64 and macOS); so does `run`. Elsewhere VAL-06 skips.
    case "$(uname -s)/$(uname -m)" in
        Darwin/* | Linux/x86_64) export NANOPNP_REQUIRE_APBS=1 ;;
    esac
    # Gmsh's tests fail rather than skip where it cannot import, as in CI. The push gate runs no
    # browser test (tests/gui/), but the variable still fails the server tests it runs where the
    # front end is not built, instead of skipping them.
    export NANOPNP_REQUIRE_GMSH=1 NANOPNP_REQUIRE_BROWSER=1
else
    lead="The commit was not made: the gate"
    requirement="CLAUDE.md requires lint, format, types and the records to pass before committing."
    again="Fix this, then commit again."
    bypass=" To commit anyway, add --no-verify."
fi

gmsh_remedy="Gmsh's wheel loads X and GL libraries at import (knowledge/07-software-stack/04-geometry-meshing-and-io.md).
On Debian or Ubuntu: apt-get install -y --no-install-recommends libglu1-mesa libxft2 libxinerama1 libxcursor1"

fail() {
    local reason=$1
    log "failed"
    if [[ $mode == run ]]; then
        printf '%s\n' "$reason" >&2
        exit 1
    fi
    refuse "$reason"
}

budget=${NANOPNP_GATE_BUDGET_S:-1500}
# A quarter over what the push selection takes on the 4-core cloud host beside the documentation build.
PYTEST_USUAL_S=180
# The most the component tests less the `ci` ones may usually take there (RUL-0.1015-4).
COMPONENTS_USUAL_S=120
deadline=$((SECONDS + budget))
have_timeout=false
command -v timeout >/dev/null 2>&1 && have_timeout=true

check() {
    local name=$1
    shift
    local remaining=$((deadline - SECONDS))
    local output status
    if ((remaining <= 0)); then
        status=124
        output="(no budget left)"
    elif $have_timeout; then
        output=$(timeout "$remaining" "$@" 2>&1)
        status=$?
    else
        output=$("$@" 2>&1)
        status=$?
    fi
    ((status == 0)) && return 0

    if ((status == 124)); then
        fail "${lead} ran out of its ${budget} s budget at \`${name}\`.

A gate that cannot finish is not a pass. Find what made \`$*\` slow (pytest
--durations=10), or raise NANOPNP_GATE_BUDGET_S together with the hook timeout
in .claude/settings.json.${bypass}

Last 40 lines:

$(printf '%s' "$output" | tail -40)"
    fi
    local remedy=""
    if [[ $output == *"NANOPNP_REQUIRE_GMSH=1 and gmsh does not import"* ]]; then
        remedy="

${gmsh_remedy}"
    fi
    if [[ $name == "component tests" && $output == *"xecutable doesn't exist"* ]]; then
        remedy="

The component tests found no browser. Install it with \`uv run playwright install chromium\`, or name one
in NANOPNP_CHROMIUM."
    fi
    fail "${lead} failed at \`${name}\`.

${requirement} ${again}${bypass}

Last 40 lines of \`$*\`:

$(printf '%s' "$output" | tail -40)${remedy}"
}

# The lock first: under UV_LOCKED a stale lock would otherwise surface as a
# confusing failure of whichever `uv run` stage came first.
$docs_only || check "uv lock --check" uv lock --check
# Before ruff, whose report quotes the line it is about, and with no word of --no-verify.
secrets=$(scan_secrets tree "$state") || fail "${lead} failed at \`secrets\`.

$secrets"
check "ruff check"          uv run ruff check .
check "ruff format --check" uv run ruff format --check .
check "records"             uv run .claude/scripts/decisions.py --check
check "bibliography"        uv run .claude/scripts/bibliography.py --check
if $docs_only; then
    # A few tests hold code to a Markdown record (the clauses a model cites, the findings an
    # accepted edge names, section 5.1's module rows); a prose edit can break them, and they
    # take seconds.
    [[ $mode == run ]] && check "pytest (records)" uv run pytest -q -rsfE -m records
    say "gate: only prose or the workflow changed; lock check, mypy and the rest of pytest skipped."
else
    check "mypy --strict"   uv run mypy src/
    if [[ $mode == run ]]; then
        # The front end is built and linted (Biome) before the tests, as in CI's tier1 and gui legs.
        check "front end" uv run just web
        # Each draws one view, or the whole page, in a headless Chromium over recorded answers. Those
        # tagged `ci`, over 3 s each, are left to CI's `web-` legs (RUL-0.1015-4).
        if $workbench; then
            before=$SECONDS
            check "component tests" uv run just web-test '--tags-filter=!ci'
            took=$((SECONDS - before))
            say "gate: the component tests passed, ${took} s."
            ((took <= COMPONENTS_USUAL_S)) || say "gate: they took over the usual \
${COMPONENTS_USUAL_S} s. If this host is not slower or busy, tag each new one that takes over 3 s \`ci\` \
(.claude/rules/tests.md, *Determinism and speed*)."
        fi
        # The per-push selection less the browser suite (tests/gui/) and the `ci` tests, the
        # slowest (tests/ci_tests.txt), which CI's pull-request legs run (SPECIFICATION.md 7.1, 7.6).
        before=$SECONDS
        check "pytest (push selection)" uv run pytest -q -rsfE -n auto --dist loadfile \
            -m "(tier1 or tier2) and not ci"
        took=$((SECONDS - before))
        ((took <= PYTEST_USUAL_S)) || say "gate: the tests took ${took} s, over the usual \
${PYTEST_USUAL_S} s. If this host is not slower or busy, \`uv run just ci-tests\` lists the slow ones again."
        check "self-test" uv run nanopnp gui --selftest
    fi
fi

if [[ $mode == run && -n $state ]]; then
    # A pass vouches for the tree it started on; an edit made while it ran, as a session may
    # make while the gate runs in the background, is not vouched for.
    if [[ $(state_hash) != "$state" ]]; then
        log "changed"
        printf '%s\n' "The gate passed, but the working tree changed while it ran, so nothing was stamped." \
            "Run .claude/hooks/gate.sh run again on the tree you mean to push." >&2
        exit 1
    fi
fi
[[ -n $state ]] && stamp
log "passed"
elapsed=$((SECONDS - started))
if [[ $mode == run ]]; then
    summary="gate: passed, ${elapsed} s"
    $docs_only && summary+=", prose only"
    say "${summary}."
else
    jq -n --arg message "gate: passed, ${elapsed} s." '{systemMessage: $message}'
fi
exit 0
