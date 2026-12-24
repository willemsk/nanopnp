#!/bin/sh
# Hold a helper of /np-carry to the read-only agents it may start (SPECIFICATION.md section 8.4.5;
# RUL-p1058-4).
#
# A PreToolUse hook on Agent, wired up in .claude/settings.json, the call as JSON on stdin. Claude
# Code ignores a list of agent types in a sub-agent's own `Agent(<type>)`, and an agent of any other
# type would bring tools that the helper's own list leaves out. So np-planner may start np-surveyor
# and np-researcher, and np-builder np-surveyor. A call that names no type starts a general-purpose
# agent, and is refused too. Every other agent's call, and a main session's, goes through.
#
# The patterns read the payload's own fields: a prompt that quotes one has its quotes escaped, and
# does not match. It sees the Agent tool alone, not an agent started from a shell. The settings let a
# call through where this file is missing, as after a switch to an older branch.
set -u
payload=$(cat)

# has <field> <value>: the payload holds the field with that value.
has() {
    case $payload in
        *"\"$1\":\"$2\""* | *"\"$1\": \"$2\""*) return 0 ;;
    esac
    return 1
}

if has agent_type np-planner; then
    helper=np-planner allowed="np-surveyor np-researcher"
elif has agent_type np-builder; then
    helper=np-builder allowed=np-surveyor
else
    exit 0
fi

for name in $allowed; do
    if has subagent_type "$name"; then exit 0; fi
done

printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s may start only: %s. For anything else, do what .claude/workflow/helper.md says, or lane-worker.md beside it if you are a lane worker."}}\n' "$helper" "$allowed"
