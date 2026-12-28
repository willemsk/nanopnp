#!/usr/bin/env bash
# Upload files to the public release "explainer-data", which holds the explainers' meshes, atoms, maps
# and the parts of their indexes (SPECIFICATION.md section 8.4.1). It is made where absent, on a tag
# without a digit, which no version is read from, and never as the newest release. A file named by its
# digest is there for good, so an earlier version of the site still builds: one that is there already
# is left alone. A file named by its run is written again where the run's job is run again.
#
# Usage, with GH_TOKEN and GH_REPO set: explainer-upload.sh <file>...
set -euo pipefail

release="explainer-data"

# The files come from hours of solves, which end with the runner, so a call that fails is made again.
again() {
    local pause
    for pause in 10 30 90; do
        "$@" && return
        sleep "$pause"
    done
    "$@"
}

# On main, whose commits this workflow's token may tag. Two jobs may meet here, so a failure to make
# the release counts only where it is still absent.
gh release view "$release" > /dev/null 2>&1 ||
    gh release create "$release" --latest=false --target main --title "Data of the documentation's explainers" \
        --notes "The maps, meshes and atoms that the documentation's interactive pages are drawn from. No version of nanopnp." ||
    gh release view "$release" > /dev/null

held="$(again gh release view "$release" --json assets --jq '.assets[].name')"
for path in "$@"; do
    name="$(basename "$path")"
    case "$name" in
        part-* | pins-*) again gh release upload "$release" "$path" --clobber ;;
        # --clobber replaces what an upload that broke off has left of the same bytes.
        *) grep -qxF -- "$name" <<< "$held" || again gh release upload "$release" "$path" --clobber ;;
    esac
    echo "$release holds $name"
done
