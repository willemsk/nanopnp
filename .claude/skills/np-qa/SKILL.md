---
name: np-qa
description: Run the read-only QA agent over the browser workbench - all six scenarios or the ones named - and report what it graded and filed. Use when asked for a QA pass, exploratory testing or a walk of the workbench, or on /np-qa. Not for fixing what it finds; use np-triage.
argument-hint: "[scenario numbers, such as 03 05]"
---

# QA pass: `$ARGUMENTS`

Read `tools/qa-agent/run.md` in full and follow it. The scenarios asked for are the arguments above; none means all six.

In step 2, start the agent with the `Agent` tool, `subagent_type: "np-qa"`, in the foreground, and pass no model.
