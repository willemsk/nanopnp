#!/usr/bin/env bash
# Ask whether a set of the comparison with the paper passed on what a commit holds
# (SPECIFICATION.md section 7.6, the NOTE on the comparison).
#
# Usage: comparison_passed.sh <ref> [nightly|full]
#
# A set that passed on one commit holds for another where the two agree in everything that gives
# the verdict, the paths below. release.yml runs this before it publishes a milestone tag.
#
# Exit codes: 0, the set passed on such a commit; 1, it did not, or something here failed.
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 || ! ${2:-full} =~ ^(nightly|full)$ ]]; then
    echo "Usage: comparison_passed.sh <ref> [nightly|full]" >&2
    exit 1
fi
ref="$1" set="${2:-full}"

# The code and the data, less the shells and the range, which the comparison writes and never
# reads; then the comparison's own rules.
compared=(
    src/nanopnp
    data
    uv.lock
    src/nanopnp_dev/comparison
    src/nanopnp_dev/paper.py
    src/nanopnp_dev/reference_files.py
    src/nanopnp_dev/reference_index.py
    src/nanopnp_dev/rest.py
    docs/validation/cases/clya-0.5M-plus50mV.case.yaml
)
left_out=(
    src/nanopnp/gui
    src/nanopnp/cli
    src/nanopnp/agent
    data/validation/clya-as.yaml
)

cd "$(git rev-parse --show-toplevel)"
commit="$(git rev-parse --verify --quiet "$ref^{commit}")" || {
    echo "$ref names no commit here." >&2
    exit 1
}
# A path that was moved would otherwise agree everywhere, because it is nowhere.
for path in "${compared[@]}" "${left_out[@]}"; do
    if ! git cat-file -e "$commit:$path" 2> /dev/null; then
        echo "$ref holds no $path. Name in this script the file or folder that took its place." >&2
        exit 1
    fi
done

# ci.yml names each such dispatch by its set.
runs="$(gh run list --workflow ci.yml --event workflow_dispatch --status success --limit 1000 \
    --json headSha,displayTitle --jq '.[] | "\(.headSha) \(.displayTitle)"')"
tried=0
while read -r sha title; do
    if [[ $title != "comparison $set" ]]; then continue; fi
    tried=$((tried + 1))
    # The branch of an earlier run may be gone, and GitHub still gives its commit by name.
    if ! git cat-file -e "$sha^{commit}" 2> /dev/null &&
        ! git fetch --quiet --no-tags origin "$sha"; then
        echo "The commit $sha of a run that passed could not be fetched." >&2
        continue
    fi
    if git diff --quiet "$sha" "$commit" -- "${compared[@]}" "${left_out[@]/#/:(exclude)}"; then
        echo "The set $set passed on $sha, which agrees with $ref in all that gives the verdict."
        exit 0
    fi
done <<< "$runs"

# A dispatch takes a branch or a tag, and neither HEAD nor a commit.
name="${ref#refs/tags/}"
if [[ $name == HEAD ]] || ! git show-ref --quiet "$name"; then
    name="$(git symbolic-ref --quiet --short HEAD || echo "<branch>")"
fi
echo "No run of the set $set passed on the code, the data and the rules of $ref ($tried passed on" \
    "others). Dispatch it on $ref, and start this again once it has passed:" \
    "gh workflow run ci.yml --ref $name -f comparison=$set" >&2
exit 1
