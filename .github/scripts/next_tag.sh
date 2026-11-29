#!/usr/bin/env bash
# The version tag a commit on the default branch earns (SPECIFICATION.md section
# 8.4.1; section 8.2.67 BQ4, BQ11). tag.yml runs it on each push's last commit;
# by hand,
#
#   .github/scripts/next_tag.sh <commit>
#
# prints the tag that <commit> earns, or nothing, and exits 1 where it refuses.
# It reads the changes since the last version tag, which must precede <commit>:
#
# - where they set CITATION.cff's version to a release whose CHANGELOG.md
#   section <commit> carries, the commit earns that release's tag;
# - else, where they add a package's changelog note, changelog.d/wp<n>.md, it
#   earns the next alpha of the open series;
# - else it earns none: a chore's or an outside change's note, any other change.
#
# Counted from the last tag rather than from the push, a merge whose run never
# ran is tagged at the next push, on that push's commit. Where two packages'
# notes were added since the last tag, as when a cancelled run left one merge
# untagged, it refuses rather than give two packages one alpha: each is then
# tagged on its own merge by a dispatch of tag.yml, in merge order. The series is counted
# from the highest version tag among <commit>'s ancestors, an alpha below its
# release: after vX.Y.Z-alpha.N the next alpha is vX.Y.Z-alpha.(N+1) and the
# release is vX.Y.Z; after the release vX.Y.Z the next alpha is
# vX.(Y+1).0-alpha.1. A commit that carries a version tag already, or that the
# repository's highest version tag does not precede, is refused, so versions on
# the default branch only increase.
set -euo pipefail

version_tag='^v[0-9]+\.[0-9]+\.[0-9]+(-alpha\.[0-9]+)?$'

refuse() {
  echo "::error::$1" >&2
  exit 1
}

# The highest version tag among the names on stdin, or nothing: they are sorted
# on major, minor, patch, released and alpha, so v0.7.0-alpha.16 sorts below
# v0.7.0, and v0.7.0 below v0.8.0-alpha.1.
top() {
  { grep -E "$version_tag" || true; } |
    awk '{ v = $0; sub(/^v/, "", v); n = split(v, p, /[.-]/)
           print p[1], p[2], p[3], (n == 3), (n == 5 ? p[5] : 0), $0 }' |
    sort -k1,1nr -k2,2nr -k3,3nr -k4,4nr -k5,5nr | awk 'NR == 1 { print $6 }'
}

# The highest version tag of `git tag --list "$@"`, or nothing.
highest() {
  git tag --list "$@" | top
}

# The version CITATION.cff names at a commit, or nothing.
cited() {
  { git show "$1:CITATION.cff" 2>/dev/null || true; } |
    sed -n 's/^version: *//p' | tr -d "\"' "
}

(( $# == 1 )) || refuse "usage: next_tag.sh <commit>"
after=$(git rev-parse --verify --quiet "$1^{commit}") || refuse "$1 is not a commit"

if [[ -n $(git tag --points-at "$after" | top) ]]; then
  refuse "$after carries a version tag already"
fi
last=$(highest)
reached=$(highest --merged "$after")
[[ -n $last ]] || refuse "the repository has no version tag to count from"
[[ $reached == "$last" ]] || refuse "$after is not after the last version tag, $last"
since=$(git rev-parse "$last^{commit}")

alpha=""
if [[ $last =~ ^v([0-9]+)\.([0-9]+)\.([0-9]+)(-alpha\.([0-9]+))?$ ]]; then
  major=${BASH_REMATCH[1]} minor=${BASH_REMATCH[2]} patch=${BASH_REMATCH[3]}
  alpha=${BASH_REMATCH[5]}
fi
if [[ -n $alpha ]]; then
  series=$major.$minor.$patch
  next_alpha=v$series-alpha.$((alpha + 1))
else
  series=$major.$((minor + 1)).0
  next_alpha=v$series-alpha.1
fi

released=$(cited "$after")
if [[ $released != "$(cited "$since")" && $released =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  tag=v$released
  # Captured, not piped: grep -q stops at the first match, git show then dies of
  # SIGPIPE, and pipefail would turn the match into a failure.
  changelog=$(git show "$after:CHANGELOG.md" 2>/dev/null) || changelog=""
  grep -qF "## [$released]" <<<"$changelog" ||
    refuse "CITATION.cff names $released, and CHANGELOG.md at $after has no section for it"
  if [[ -n $alpha && $released != "$series" ]]; then
    refuse "CITATION.cff names $released, but the open series after $last is $series"
  fi
  if [[ -z $alpha && $(printf '%s\n' "$tag" "$last" | top) != "$tag" ]]; then
    refuse "CITATION.cff names $released, not above the last release, $last"
  fi
elif packages=$(grep -E '^changelog\.d/wp[0-9][^/]*\.md$' \
  <<<"$(git diff --name-only --diff-filter=A "$since" "$after" -- changelog.d)"); then
  if (($(wc -l <<<"$packages") > 1)); then
    refuse "$(tr '\n' ' ' <<<"$packages")are added since $last: an alpha counts one package; tag each package's merge in order by a dispatch of tag.yml"
  fi
  tag=$next_alpha
else
  exit 0
fi

if git rev-parse --verify --quiet "refs/tags/$tag" > /dev/null; then
  refuse "$tag exists already"
fi
echo "$tag"
