#!/usr/bin/env bash
# Scans for secrets with Betterleaks (SPECIFICATION.md section 7.6). Exit 0 if it finds none, 1 if it
# finds one, 2 if the scan did not finish.
#
#   secret_scan.sh staged          the staged change: .githooks/pre-commit
#   secret_scan.sh tree <tree>     the lines <tree> adds to HEAD: the commit gate, .claude/hooks/gate.sh
#   secret_scan.sh commits <rev>   every commit of a revision or a range A..B, its message too: the
#                                  push gate for the branch's own, CI for all that HEAD reaches
#
# The version is uv.lock's (`betterleaks-cli`, a development dependency), and the exceptions are
# .github/betterleaks.toml's alone. A finding is printed redacted, with its file and line, because CI's
# logs are public. No scan sends a found value to its provider: both checks that would are switched
# off by name, so that no environment variable turns them on.
set -uo pipefail

usage() {
    printf '%s\n' "usage: secret_scan.sh staged | tree <tree> | commits <revision or range>" >&2
    exit 2
}

cd "$(git rev-parse --show-toplevel)" || exit 2

# Findings exit 3, because a scan that could not start exits 1 in version 2.0.3.
options=(--exit-code=3 --config .github/betterleaks.toml --no-allow-signatures --redact --validate=false
    --analyze=false --no-banner --no-color)
# The form Betterleaks reads, whatever the user's git configuration says.
patch=(--no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/)

case ${1:-} in
    staged)
        (($# == 1)) || usage
        git diff --cached "${patch[@]}" | uv run betterleaks stdin --git-diff "${options[@]}"
        ;;
    tree)
        [[ $# == 2 && -n $2 ]] || usage
        git diff "${patch[@]}" HEAD "$2" | uv run betterleaks stdin --git-diff "${options[@]}"
        ;;
    commits)
        [[ $# == 2 && -n $2 ]] || usage
        uv run betterleaks git . --revision "$2" --include commit-messages "${options[@]}"
        ;;
    *) usage ;;
esac
status=$?

case $status in
    0) ;;
    3)
        status=1
        cat >&2 <<'TEXT'

Betterleaks found what looks like a secret, printed above with its value redacted.
- A real one: take it out of the change. If a commit already holds it, rewrite that commit before any
  push. If it was ever pushed, revoke it first (SECURITY.md, "If a secret leaks").
- Not a secret: add an exception to .github/betterleaks.toml, as its header says.
TEXT
        ;;
    *) printf '%s\n' "The scan for secrets did not finish (status $status)." >&2; status=2 ;;
esac
exit "$status"
