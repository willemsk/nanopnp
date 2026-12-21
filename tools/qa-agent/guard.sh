#!/bin/sh
# The QA agent's PreToolUse hook: `guard.sh claude|antigravity`, the tool call as JSON on stdin.
#
# guard.py decides; this wrapper makes every failure a refusal. A guard that crashes, says nothing
# or runs past its deadline is answered here with a deny, because both homes let a call through
# when its hook fails: Antigravity on any failure (https://antigravity.google/docs/hooks), Claude
# Code on any exit but 0 and 2 (https://code.claude.com/docs/en/hooks).
#
# Claude Code starts it from .claude/settings.json, for every call of every agent and session, since
# it skips the hooks of an agent's own file in a folder that is not trusted. So a call that is not
# the agent np-qa's ends here at once, whatever becomes of the guard. The payload names the agent; a
# text that quotes the name has its quotes escaped, and does not match. The settings turn any failure
# of this file into an exit of 1: a shell exits 2 for a file that is missing or cannot be parsed, as
# after a switch to another branch, and an exit of 2 would refuse every call of every session.
set -u
deadline_s=15
home=${1:-}
payload=$(cat)
if [ "$home" = claude ]; then
    case $payload in
        *'"agent_type":"np-qa"'* | *'"agent_type": "np-qa"'*) ;;
        *) exit 0 ;;
    esac
fi

deny() {
    if [ "$home" = antigravity ]; then
        printf '{"decision":"deny","reason":"%s"}\n' "$1"
    else
        printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$1"
    fi
    exit 0
}

# uv refuses --frozen beside UV_LOCKED, which the push gate, CI and a user's own shell may set. The
# flag stays: without it, uv may write uv.lock.
unset UV_LOCKED

# The deadline is shorter than the hook's own timeout.
answer=$(
    uv run --frozen --no-sync python "$(dirname "$0")/guard.py" "$home" 2>/dev/null <<PAYLOAD &
$payload
PAYLOAD
    guard=$!
    { sleep "$deadline_s"; kill "$guard"; sleep 1; kill -9 "$guard"; } >/dev/null 2>&1 &
    watch=$!
    wait "$guard"
    status=$?
    kill "$watch" 2>/dev/null
    exit "$status"
) || deny "The QA agent's guard failed, so the call is refused."
case $answer in
    '{'*'}') printf '%s\n' "$answer" ;;
    *) deny "The QA agent's guard gave no answer, so the call is refused." ;;
esac
