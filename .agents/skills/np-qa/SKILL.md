---
name: np-qa
description: Run the read-only QA agent over the browser workbench - all six scenarios or the ones named - and report what it graded and filed. Use when asked for a QA pass, exploratory testing or a walk of the workbench, or on /np-qa. Not for fixing what it finds; use np-triage.
---

# QA pass

Read `tools/qa-agent/run.md` in full and follow it. The scenarios asked for are those the user's message names; none means all six.

In step 2, start the agent with `invoke_subagent`, `TypeName` `np-qa`.
