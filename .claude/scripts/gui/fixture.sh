#!/usr/bin/env bash
# The GUI trial's fixture: example 07's 2WCD case twice, `trial` (trial.case.yaml beside this script, about
# 110,000 triangles) into run/ and `coarse` (the example's own case) into coarse/, on one store in
# <git common dir>/wp8.01/fixture, which render_workbench.py and gallery/gallery.py read. It writes each run's
# fields.npz.
#
#   .claude/scripts/gui/fixture.sh [--solve] [--pack] [--publish]
#
# Solving `trial` takes about 36 minutes, so where the fixture holds no store, the script first fetches the
# archive its inputs name, trial-fixture-<key>.tar.gz, from the repository's draft release "trial fixtures"
# (RUL-p762-1) with gh. It checks the download against the SHA-256 digest GitHub records for the asset, then
# unpacks the store and the prepared structure. <key> hashes the two case files, the PDB file and prepare.py. The walk then
# reads each stage from the store, as any run does: a stage whose key the program has since moved is solved
# again, and one whose key holds is read, whichever version made it. With no archive, no gh, or a login that
# may not push, to which GitHub lists no draft release, it solves. A fixture that holds a store already is
# never fetched over; --solve never fetches. run/ and coarse/ are walked again where walked.key, written after
# a walk, names other inputs than the key, so an edited case is never served from an old run.
#
# --pack writes the store, the prepared structure and fixture.json (the key, the version that packed them) to
# <git common dir>/wp8.01/trial-fixture-<key>.tar.gz. --publish implies --solve and refuses a fixture that
# holds a store or a run, so that an archive holds one solve, made by the version it names; it packs and
# uploads the archive to the draft release, which it creates where absent, replacing an asset of the same
# name only once the new one is uploaded. It needs a token that may write releases, which a cloud session's
# is not: .github/workflows/trial-fixture.yml runs `--solve --publish` on a runner. A draft release makes no
# tag. THREADS sets the solver's thread count (default 4). NANOPNP_FIXTURE_REPO names the repository,
# owner/name (default: origin's).
set -euo pipefail

solve=0
pack=0
publish=0
for arg in "$@"; do
    case "$arg" in
        --solve) solve=1 ;;
        --pack) pack=1 ;;
        --publish) solve=1 pack=1 publish=1 ;;
        *) echo "usage: fixture.sh [--solve] [--pack] [--publish]" >&2; exit 2 ;;
    esac
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
common="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)"
fixture="$common/wp8.01/fixture"
threads="${THREADS:-4}"
release="trial fixtures"
coarse_case="examples/07-pdb-to-charged-run/2wcd.case.yaml"
pdb="tests/data/structures/2wcd.pdb.gz"
prepare="examples/06-pdb-to-mesh/prepare.py"
if (( publish )) && [[ -e "$fixture/store" || -e "$fixture/run" || -e "$fixture/coarse" ]]; then
    echo "fixture: --publish packs one solve made here, and $fixture holds a store or a run" >&2
    exit 2
fi
mkdir -p "$fixture"
cd "$root"

key="$(sha256sum "$here/trial.case.yaml" "$coarse_case" "$pdb" "$prepare" | cut -d' ' -f1 | sha256sum | cut -c1-16)"
asset="trial-fixture-$key.tar.gz"
archive="$common/wp8.01/$asset"
repo="${NANOPNP_FIXTURE_REPO:-$(git remote get-url origin | sed -E 's#\.git$##; s#.*[/:]([^/:]+/[^/:]+)$#\1#')}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

say() { printf 'fixture: %s\n' "$*" >&2; }

# The id of the draft release named $release, or nothing. Releases are listed newest first, a page at a time.
release_id() {
    local page out id count
    for page in $(seq 1 50); do
        out="$(gh api "repos/$repo/releases?per_page=100&page=$page" \
            --jq "(map(select(.draft and .name == \"$release\")) | .[0].id // \"\"), length")" || return 1
        { read -r id; read -r count; } <<< "$out"
        [[ -n "$id" ]] && { echo "$id"; return 0; }
        (( count == 100 )) || return 0
    done
}

# "<asset id> <sha256>" of release $1's asset named $2, or nothing.
asset_of() {
    gh api "repos/$repo/releases/$1/assets?per_page=100" \
        --jq ".[] | select(.name == \"$2\") | \"\(.id) \(.digest // \"\" | sub(\"^sha256:\"; \"\"))\""
}

fetch() {
    local id found aid digest got name types made
    command -v gh > /dev/null || { say "no gh; solving"; return 1; }
    id="$(release_id)" || { say "the releases of $repo do not read; solving"; return 1; }
    [[ -n "$id" ]] || { say "no draft release \"$release\" in $repo, or this login may not push; solving"; return 1; }
    found="$(asset_of "$id" "$asset")" || { say "the release's assets do not read; solving"; return 1; }
    [[ -n "$found" ]] || { say "no $asset in \"$release\"; solving"; return 1; }
    read -r aid digest <<< "$found"
    [[ -n "$digest" ]] || { say "GitHub records no digest for $asset; solving"; return 1; }
    say "fetching $asset"
    gh api -H "Accept: application/octet-stream" "repos/$repo/releases/assets/$aid" > "$work/$asset" \
        || { say "the download failed; solving"; return 1; }
    got="$(sha256sum "$work/$asset" | cut -d' ' -f1)"
    [[ "$got" == "$digest" ]] || { say "$asset's SHA-256 is $got, GitHub records $digest; solving"; return 1; }
    # Only files and folders: a link member could point the unpacked store out of the fixture.
    types="$(tar -tvzf "$work/$asset" | cut -c1 | sort -u | tr -d '\n')" || { say "$asset does not list; solving"; return 1; }
    [[ "$types" =~ ^[-d]*$ ]] || { say "$asset holds a link or a special file; solving"; return 1; }
    # Only the names --pack writes, none absolute and none climbing out.
    while IFS= read -r name; do
        [[ "$name" =~ ^(store(/.*)?|2wcd-prepared\.pdb|2wcd-prepared\.prepare\.json|fixture\.json)$ \
            && "$name" != *..* ]] || { say "$asset holds $name, which no archive holds; solving"; return 1; }
    done < <(tar -tzf "$work/$asset")
    mkdir "$work/x"
    tar -xzf "$work/$asset" -C "$work/x" --no-same-owner --no-same-permissions \
        || { say "$asset does not unpack; solving"; return 1; }
    [[ -d "$work/x/store" && -s "$work/x/2wcd-prepared.pdb" ]] || { say "$asset holds no store or structure; solving"; return 1; }
    # fetch runs under `|| true`, where errexit is off: each step that can fail is checked.
    rm -rf "$fixture/store" "$fixture/walked.key" && mv "$work/x/store" "$fixture/store" \
        || { say "the store does not move into $fixture"; return 1; }
    for name in 2wcd-prepared.pdb 2wcd-prepared.prepare.json fixture.json; do
        if [[ -e "$work/x/$name" ]]; then mv -f "$work/x/$name" "$fixture/$name" || return 1; fi
    done
    made="$(sed -nE 's/.*"nanopnp": *"([^"]*)".*/\1/p' "$fixture/fixture.json" 2> /dev/null || true)"
    say "unpacked $asset, made by nanopnp ${made:-unknown}"
}

echo "start $(date +%s) $(date -Iseconds)"
if (( ! solve )) && [[ ! -d "$fixture/store/artefacts" ]]; then
    fetch || true
fi
if [[ ! -s "$fixture/2wcd-prepared.pdb" ]]; then
    uv run --frozen python "$prepare" "$pdb" "$fixture/2wcd-prepared.pdb"
fi
# Each case reads 2wcd-prepared.pdb beside itself.
cp "$here/trial.case.yaml" "$fixture/trial.case.yaml"
cp "$coarse_case" "$fixture/coarse.case.yaml"
if [[ "$(cat "$fixture/walked.key" 2> /dev/null || true)" != "$key" ]]; then
    rm -rf "$fixture/run" "$fixture/coarse"
fi

for pair in "coarse.case.yaml coarse" "trial.case.yaml run"; do
    read -r case run <<< "$pair"
    if [[ -s "$fixture/$run/fields.npz" ]]; then
        echo "held $run"
        continue
    fi
    echo "walk $case into $run, $(date -Iseconds)"
    uv run --frozen nanopnp run "$fixture/$case" --store "$fixture/store" \
        --run-dir "$fixture/$run" --threads "$threads" --progress
done

uv run --frozen python - "$fixture" <<'PY'
import sys
from pathlib import Path

from nanopnp.api.results import RunData
from nanopnp.post.fields import field_values

fixture = Path(sys.argv[1])
for run in ("coarse", "run"):
    data = RunData.open(fixture / run)
    fields = data.fields(write=True)
    if fields is None:
        sys.exit(f"{run}: no fields file")
    points, cells, _ = field_values(fields, "potential")
    solved = any(s.name == "solve" and not s.cached for s in data.record.stages)
    note = "solved here" if solved else "read from the store"
    print(f"{run}: fields.npz written, {len(cells)} triangles, {len(points)} nodes, {note}")
PY
echo "$key" > "$fixture/walked.key"

if (( pack )); then
    version="$(uv run --frozen python -c 'import importlib.metadata as m; print(m.version("nanopnp"))')"
    printf '{"key": "%s", "nanopnp": "%s", "made": "%s"}\n' "$key" "$version" "$(date -Iseconds)" > "$fixture/fixture.json"
    tar -czf "$archive" -C "$fixture" --exclude=store/tmp --sort=name --owner=0 --group=0 --numeric-owner \
        store 2wcd-prepared.pdb 2wcd-prepared.prepare.json fixture.json
    echo "packed $archive, $(du -h "$archive" | cut -f1)"
fi
if (( publish )); then
    id="$(release_id)"
    if [[ -z "$id" ]]; then
        id="$(gh api -X POST "repos/$repo/releases" -f tag_name=trial-fixtures -f name="$release" -F draft=true \
            -f body="The GUI trial's solved fixture, which .claude/scripts/gui/fixture.sh fetches. A draft: it makes no tag." \
            --jq .id)"
        say "created the draft release \"$release\""
    fi
    # Uploaded under a second name and renamed: a failed upload leaves the asset it would replace.
    part="$asset.part"
    found="$(asset_of "$id" "$part")"
    if [[ -n "$found" ]]; then gh api -X DELETE "repos/$repo/releases/assets/${found%% *}"; fi
    new="$(gh api -X POST "https://uploads.github.com/repos/$repo/releases/$id/assets?name=$part" \
        -H "Content-Type: application/gzip" --input "$archive" --jq .id)"
    found="$(asset_of "$id" "$asset")"
    if [[ -n "$found" ]]; then gh api -X DELETE "repos/$repo/releases/assets/${found%% *}"; fi
    gh api -X PATCH "repos/$repo/releases/assets/$new" -f name="$asset" --jq '"uploaded \(.name), sha256 \(.digest)"'
fi
echo "end $(date +%s) $(date -Iseconds)"
