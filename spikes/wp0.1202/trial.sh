#!/usr/bin/env bash
# The trial of Dockview in Lumino's place (WP0.1202, D5): two worktrees of one commit outside the repository, `lumino`
# as that commit is and `dockview` with dockview.patch, beside this script, applied to it, each built and measured by
# that commit's own scripts. It leaves the tree once the author has ruled the dock.
#
#   spikes/wp0.1202/trial.sh make               save the patch, then make and build both worktrees afresh
#   spikes/wp0.1202/trial.sh save               write dockview.patch from the second worktree
#   spikes/wp0.1202/trial.sh count              U1, U3 and U4 of both
#   spikes/wp0.1202/trial.sh measure <dock>     the marks of <dock>, lumino or dockview, but K4
#   spikes/wp0.1202/trial.sh serve <dock>       the workbench of <dock>, to try
#   spikes/wp0.1202/trial.sh clean              remove both worktrees
#
# The worktrees stand in nanopnp-dock-trial/ beside the main checkout. A result is written under
# <common git folder>/wp0.1202/<dock>/<key>/, <key> naming the commit and, for Dockview, the patch's SHA-256, so a
# changed adapter or commit starts an empty folder; under the same key a mark already measured is passed over.
set -euo pipefail

# The commit both docks are built from. A fault of a script moves it to the commit that fixes the script.
BASE=b6d427c5c1a39ba7167a2224ba621029c9523e34

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
patch="$here/dockview.patch"
common="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)"
trees="$(dirname "$(dirname "$common")")/nanopnp-dock-trial"
results="$common/wp0.1202"
docks=(lumino dockview)

die() { printf 'trial: %s\n' "$*" >&2; exit 1; }
say() { printf 'trial: %s\n' "$*" >&2; }

stands() { [[ -e "$trees/$1/.git" ]]; }

dock_of() {
    [[ "${1:-}" == lumino || "${1:-}" == dockview ]] || die "name a dock: lumino or dockview"
    stands "$1" || die "no worktree $trees/$1: run make"
}

digest() { sha256sum "$1" | cut -d' ' -f1; }

save() {
    local tree="$trees/dockview" made
    stands dockview || die "no worktree $tree: run make"
    [[ -z "$(git -C "$tree" ls-files --unmerged)" ]] || die "$tree holds a conflict of the patch: settle it first"
    made="$(mktemp)"
    git -C "$tree" add -A
    git -C "$tree" -c core.abbrev=40 diff --cached --binary --full-index --no-renames HEAD > "$made"
    if [[ ! -s "$made" && -s "$patch" ]]; then
        rm -f "$made"
        die "$tree holds no change, and $patch does: remove that worktree, or the patch, by hand"
    fi
    # Written only where it differs, so that a measure of the committed patch changes no tracked file.
    if [[ -s "$made" ]] && ! cmp -s "$made" "$patch"; then cat "$made" > "$patch"; fi
    rm -f "$made"
}

remove() {
    local dock
    for dock in "${docks[@]}"; do
        if stands "$dock"; then git -C "$here" worktree remove --force "$trees/$dock"; fi
    done
    rmdir "$trees" 2> /dev/null || true
}

make() {
    local dock tree
    if stands dockview; then save; fi
    remove
    for dock in "${docks[@]}"; do
        tree="$trees/$dock"
        git -C "$here" worktree add --quiet --detach "$tree" "$BASE"
        if [[ "$dock" == dockview && -s "$patch" ]]; then git -C "$tree" apply --3way "$patch"; fi
    done
    for dock in "${docks[@]}"; do
        say "building $dock"
        (cd "$trees/$dock" && uv sync --all-extras --frozen --quiet && uv run just web && npm ci --prefix .claude/scripts/gui)
    done
}

# The lines of code of the files given on standard input, a blank line and a line of comment aside (U1).
lines_of() { xargs -d '\n' cat | grep -cvE '^\s*($|//|/\*|\*)' || true; }

names_in() {
    xargs -d '\n' grep -hoE '(^|[^-A-Za-z])(lm|dv)-[A-Za-z-]+' | sed -E 's/^[^A-Za-z]//' | sort -u || true
}

count() {
    local dock tree src assets
    for dock in "${docks[@]}"; do
        stands "$dock" || die "no worktree $trees/$dock: run make"
        tree="$trees/$dock"
        src="$tree/web/src"
        assets="$tree/src/nanopnp/gui/workbench/static/assets"
        sources() { find "$src" -type f \( -name '*.ts' -o -name '*.tsx' "$@" \) | sort; }
        echo "$dock"
        echo "  U1 lines of web/src: $(sources -o -name '*.css' | lines_of)"
        echo "     dock.ts: $(echo "$src/platform/dock.ts" | lines_of); workspace.ts: $(echo "$src/platform/workspace.ts" | lines_of)"
        echo "  U3 class names: $(sources -o -name '*.css' | names_in | wc -l), in TypeScript $(sources | names_in | wc -l)"
        sources -o -name '*.css' | names_in | sed 's/^/     /'
        echo "  U4 the host, gzip bytes: scripts $(gzipped "$assets" js), sheets $(gzipped "$assets" css)"
    done
}

gzipped() {
    local file total=0
    while IFS= read -r file; do total=$((total + $(gzip -9 -c "$file" | wc -c))); done \
        < <(find "$1" -type f -name "*.$2" | sort)
    echo "$total"
}

# One command of a mark: <name> <states file> <marks>, its JSON in <key>/<name>.json once it is whole.
mark() {
    local into="$1" name="$2" states="$3" marks="$4" status=0
    if [[ -s "$into/$name.json" ]]; then
        say "held $name"
        return 0
    fi
    say "$name, $(date -Iseconds)"
    uv run python .claude/scripts/gui/render_workbench.py --kit "$into/$name" --states "$states" --json --only "$marks" \
        > "$into/$name.part" 2> "$into/$name.log" || status=$?
    if (( status == 0 )) && jq -e .when "$into/$name.part" > /dev/null; then
        mv "$into/$name.part" "$into/$name.json"
    else
        say "$name failed with status $status: $into/$name.log"
        return 1
    fi
}

measure() {
    local dock="${1:-}" key sum=null into failed=0 name tree
    dock_of "$dock"
    tree="$trees/$dock"
    [[ "$(git -C "$tree" rev-parse HEAD)" == "$BASE" ]] || die "$tree is not at $BASE: run make"
    key="${BASE:0:12}"
    if [[ "$dock" == dockview ]]; then
        save
        [[ -s "$patch" ]] || die "$patch holds nothing: there is no Dockview to measure"
        sum="$(digest "$patch")"
        key="$key-${sum:0:12}"
        sum="\"$sum\""
    else
        [[ -z "$(git -C "$tree" status --porcelain)" ]] || die "$tree is changed: it is measured as $BASE is"
    fi
    into="$results/$dock/$key"
    mkdir -p "$into"
    printf '{"dock": "%s", "base": "%s", "patch_sha256": %s}\n' "$dock" "$BASE" "$sum" > "$into/about.json"
    cd "$tree"
    uv run just web > "$into/web.log" 2>&1 || die "the build failed: $into/web.log"
    local gui=.claude/scripts/gui
    for name in frame gallery/views analysis continuum library meso molecular physics study; do
        mark "$into" "$(basename "$name")-k1-k2-k3-k11" "$gui/$name.states.json" k1,k2,k3,k11 || failed=1
    done
    mark "$into" views-k6-p1-p3 "$gui/gallery/views.states.json" k6,p1,p3 || failed=1
    mark "$into" meso-p1 "$gui/meso.states.json" p1 || failed=1
    mark "$into" molecular-p1 "$gui/molecular.states.json" p1 || failed=1
    mark "$into" analysis-p3 "$gui/analysis.states.json" p3 || failed=1
    summary "$into"
    say "results in $into"
    return "$failed"
}

# Each mark's `met` by its file, as measured; K6's saved form beside it.
summary() {
    local file
    for file in "$1"/*-*.json; do
        [[ -e "$file" ]] || continue
        jq -r --arg name "$(basename "$file" .json)" '
            [ (.k1 // empty | "k1 \(.met) \(.failing)/\(.runs)"), (.k2 // empty | "k2 \(.met) \(.failing)/\(.runs)"),
              (.k3 // empty | "k3 light \(.light.met) dark \(.dark.met)"), (.k11 // empty | "k11 \(.met)"),
              (.k6 // empty | "k6 \(.met) form \(.form.met)"), (.p1 // empty | "p1 \(.met)"), (.p3 // empty | "p3 \(.met)"),
              (.page_errors // [] | "page errors \(length)") ] | "\($name): \(join("; "))"' "$file"
    done
}

serve() {
    dock_of "${1:-}"
    cd "$trees/$1"
    exec uv run nanopnp gui
}

clean() {
    if stands dockview && [[ -e "$patch" ]]; then save; fi
    remove
}

case "${1:-}" in
    make | save | count | clean) "$1" ;;
    measure | serve) "$1" "${2:-}" ;;
    *) sed -n '2,11p' "${BASH_SOURCE[0]}" >&2; exit 64 ;;
esac
