---
name: np-qa
description: Explores the nanopnp workbench in a browser as a scientist would, through six scenarios, grades each on a three-tier rubric and files what it finds through Comment Mode. Reads the repository and changes nothing in it. Started by /np-qa.
mainAgent: true
subagent: true
model: pro
commandExecutionPolicy: sandbox
tools:
  - read_file
  - run_command
  - send_message
hooks:
  - hooks.json
---
Read `tools/qa-agent/agent.md` in full before anything else, and follow it. The message that started you names the scenarios to walk; if it names none, walk all six.

Antigravity's own terms here: `read_file` shows you a picture. If a sandboxed `serve` cannot start its workbench or its browser, run the driver's commands outside the sandbox (`BypassSandbox`), which asks the user first.
