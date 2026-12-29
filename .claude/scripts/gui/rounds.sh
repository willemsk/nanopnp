#!/usr/bin/env bash
# The pictures of the design rounds, on the branch `design-rounds` of this repository, which shares no commit
# with main and is never merged or rewritten (SPECIFICATION.md section 8.4.1; RUL-0.1173-2).
#
#   rounds.sh put <folder> <dir>   stores every *.png under <dir>, subfolders included, as <folder> on the
#                                  local branch. It deletes no picture and pushes nothing.
#   rounds.sh get <folder> <dir>   writes <folder> of the branch into <dir>: origin's, unless this clone holds
#                                  pictures of that folder that are not pushed
#   rounds.sh push                 pushes what this clone stored. `just land` runs it, and nobody else.
#
# <folder> is a folder of the branch, such as frame/round-5/shots. Exit 1 is a refusal, and 2 an origin that
# cannot be read or a wrong argument.
#
# The clone's worktrees share the local branch, and refs/rounds/base, which holds origin's tip as this script
# last took or pushed it: the local branch holds something not pushed exactly where the two differ. No
# remote-tracking ref can tell that, because any `git fetch origin` moves it. Where another session has
# pushed since, `push` lays this clone's pictures on that session's commit.
set -uo pipefail
branch=design-rounds; local=refs/heads/$branch; base=refs/rounds/base
zero=0000000000000000000000000000000000000000
top=$(git rev-parse --show-toplevel) || exit 2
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
commit() { # <parent> <subject> <old> [<base>]: the index as a commit on <parent>, onto the local branch, and base
    # to <base> with it. 1 where the local branch is no longer <old>, which is the one failure worth another try.
    local tree new
    tree=$(GIT_INDEX_FILE=$index git write-tree) && new=$(git commit-tree "$tree" -p "$1" -m "$2") ||
        die "the pictures could not be committed"
    { echo "update $local $new $3"; [[ -z ${4:-} ]] || echo "update $base $4"; } | git update-ref --stdin 2>/dev/null
}
put() {
    local folder=${1%/} dir=$2 parent picture pictures
    # Git passes over such a path with a warning, and the pictures would be lost.
    [[ ! $folder =~ (^|/)\.{0,2}(/|$) ]] || die "$1 is no folder of the branch, such as frame/round-5/shots"
    [[ -d $dir ]] || die "no folder $dir"
    mapfile -d '' -t pictures < <(cd "$dir" && find . -type f -name '*.png' -print0 | sort -z)
    ((${#pictures[@]} > 0)) || die "no picture under $dir"
    sync || echo "rounds: origin could not be read, so the pictures go on the local branch as it is" >&2
    for _ in 1 2 3 4 5 6 7 8 9 10; do
        parent=$(tip "$local") || die "no branch $branch here or on origin"
        # From an empty index the commit would drop every other picture.
        GIT_INDEX_FILE=$index git read-tree "$parent" || die "the local branch could not be read"
        for picture in "${pictures[@]}"; do
            printf '100644 blob %s\t%s\n' "$(git hash-object -w --no-filters "$dir/$picture")" "$folder/${picture#./}"
        done | GIT_INDEX_FILE=$index git update-index --index-info || die "the pictures could not be stored under $folder"
        if commit "$parent" "docs: the pictures of $folder" "$parent"; then
            echo "rounds: stored ${#pictures[@]} pictures under $folder"
            return 0
        fi
        sleep "0.$((RANDOM % 9))" # another helper moved the branch: store on its commit
    done
    die "the local branch moved ten times while the pictures were stored"
}
get() {
    local folder=${1%/} dir=$2 read=0 ref new
    sync || read=2
    ref=$(tip "$local")
    if ((read == 0)) && [[ $ref != "$(tip "$base")" ]]; then
        # Pictures not yet pushed keep the local branch from origin's tip, which another session may have moved.
        new=$(theirs) || { (($? == 2)) && read=2; new=""; }
        if holds "$new" "$folder" && { ! holds "$ref" "$folder" ||
            [[ $(git rev-parse "$ref:$folder") == "$(git rev-parse -q --verify "$base:$folder")" ]]; }; then
            ref=$new
        fi
    fi
    if ! holds "$ref" "$folder"; then
        ((read == 0)) || die "origin could not be read, and the local branch holds no $folder" 2
        die "no pictures of $folder on $branch"
    fi
    ((read == 0)) || echo "rounds: origin could not be read, so $folder is as this clone last had it" >&2
    mkdir -p "$dir" && git -C "$top" archive "$ref:$folder" | tar -x -C "$dir"
}
push() {
    local mine was new wait said=""
    cd "$top" || exit 2 # git ls-tree lists only what lies under the working directory
    for wait in 0 2 4; do
        sleep "$wait"
        mine=$(tip "$local"); was=$(tip "$base")
        [[ -n $mine && $mine != "$was" ]] || return 0
        new=$(theirs); case $? in
            # base moves to <new> either way: else a later try would take what <new> added for this clone's own.
            0) if ! git merge-base --is-ancestor "$new" "$mine" 2>/dev/null; then
                   GIT_INDEX_FILE=$index git read-tree "$new" || die "origin's commit could not be read"
                   git diff-tree -r -z --name-only --diff-filter=AM "${was:-$(git hash-object -t tree /dev/null)}" "$mine" |
                       xargs -0 -r git ls-tree -r "$mine" -- | GIT_INDEX_FILE=$index git update-index --index-info ||
                       die "the pictures could not be laid on origin's commit; they stay on the local branch"
                   commit "$new" "docs: the pictures of this session's rounds" "$mine" "$new" || continue
                   mine=$(tip "$local")
               else
                   git update-ref "$base" "$new"
               fi ;;
            1) ;; # origin holds no such branch yet: the first push
            *) die "origin could not be read" 2 ;;
        esac
        if said=$(git push -q origin "$mine:$local" 2>&1); then
            git update-ref "$base" "$mine"
            echo "rounds: pushed $branch at ${mine:0:8}"
            return 0
        fi
    done
    [[ -n $said ]] || die "the local branch moved three times while its pictures were pushed; they stay on it"
    echo "$said" >&2
    die "the push of $branch was refused; its pictures stay on the local branch"
}
case ${1:-} in
    put | get) (($# == 3)) || die "rounds.sh $1 <folder> <dir>" 2; "$@" ;;
    push) push ;;
    *) die "rounds.sh put <folder> <dir> | get <folder> <dir> | push" 2 ;;
esac
