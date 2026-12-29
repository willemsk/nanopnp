---
type: Ruling Record
title: "8.2 p1058: Helpers that start their own surveys, agreed 24 December 2026"
description: "Records the author's rulings at the chore of pull request 1058: the project's settings allow agents two layers below a main session, so that np-planner and np-builder start a read-only np-surveyor themselves, a planner also starts a np-researcher, a hook refuses them any other agent, and a plan helper keeps its prompt cache for an hour and may be resumed for 50 minutes after its questions."
---

#### 8.2 p1058: Helpers that start their own surveys, agreed 24 December 2026

The author asked on 24 December 2026 whether `/np-carry` would be more efficient with "subsessions instead of
subagents for (some of) the 3 parts of the workflow", and wrote: "Particularly planning may benefit from being able to
spawn lower tier subagents for mechanical tasks?" The session read the workflow, the knowledge base's probes and the
measures, and found:

- **Child sessions suit none of the three stages.** A child session starts with about 93,000 tokens of context against a
  project agent's 12,700, takes its parent's later messages as data, and answered a question meant for the author
  itself ([26. What a Claude Code helper can do](../../knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md)).
- **Surveys went almost entirely unshared.** In the 18 logged sessions that carried a package planned on Fable,
  Fable cost a median of $12 of $71 at list price, output and cache reads alone, and Sonnet and Haiku together wrote a
  median of 25,000 tokens, which the shipper alone could account for. A survey handed back as `WORKER` ends the
  planner, so a planner gained nothing by sharing one.
- **A helper could start no agent because of a setting.** Claude Code lets agents nest three layers deep by default,
  and the cloud host sets the limit to one.

The author set the variable in the cloud environment, wrote "You can set it as well and restart Claude code", and the
session found that the host's value still held there, while the project's settings raised it. The session then
recommended the four changes of RUL-p1058-1 and RUL-p1058-3, with the builder to follow if a comparison favoured it. The
author answered: "Let's extend it to np-builder as well already."

The review ([pr1058](../../records/code_reviews/pr1058.md), finding 1) left one choice open, whether to enforce which
agents a helper may start. Asked, with a block to the surveyor alone recommended, the author asked in turn: "What if the
planner wants to run a research query or something other than a code survey?" The author also asked for the cost of the
one-hour cache against the five-minute one, in per cent and for a plan run on Fable throughout. The session replayed
the 186 requests of WP8.16's planner, whose two waits of 314 s and 384 s had each expired its cache and rewritten its
whole context: against five minutes, one hour costs 15% more for a plan with no such wait, 1% more with one, and 11%
less with two. It recommended keeping the hour, a second agent for research, and a block that names both. The author
answered: "Ok, I go with your recommendations."

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1058-1 | **A plan helper starts its own surveys** (*the recommendation*). `.claude/settings.json` sets `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to 2, and `np-planner` holds the `Agent` tool for one agent, the new read-only `np-surveyor`, on Sonnet 5.6 at high, or on Haiku 5.5 where a question only locates things | The surveyor returns facts at their file and symbol and decides nothing; the planner reads the cited lines of each fact a decision rests on, so `### Grounding` stays its own. A plan's stage needs no hand-back for a survey. Claude Code ignores a list of agent types in a helper's `Agent` tool, so RUL-p1058-4's hook keeps a helper to its agents; one of another type would bring tools that the helper's own list leaves out. The setting holds for every session of the project: a `general-purpose` agent, and the `/code-review` skill's own agent, may now start agents too | §8.4.4; §8.4.5; `.claude/workflow/core.md`, *Surveys*; in this pull request |
| RUL-p1058-2 | **"Let's extend it to np-builder as well already."** Chosen over extending it after a comparison of one package (*the recommendation*) | `np-builder` starts surveys as the planner does, in a stretch, a fix, and a lane, and still reads every file it edits. Its item workers, its review and its lanes go back to the main session as before. This makes the locating surveys on Haiku that RUL-p927-5 would have tried on one package first; REV-p1058-1 holds the comparison | §8.4.4; §8.4.5; `np-builder.md`; in this pull request. Supersedes RUL-p927-5 |
| RUL-p1058-3 | *Confirmed after the cost was measured.* **A plan helper keeps its prompt cache for an hour, and is resumed for 50 minutes after its questions** (*the recommendation*, given as "most of that hour") | `np-planner`'s file sets `cacheTtl: 1h`. The author has 50 minutes to answer before a fresh planner reads the note and the draft again. A resumed planner stays on its model, so RUL-p683-1's question on a cheaper model after the draft is asked less often. A cache write for an hour costs 1.6 times one for five minutes, and Claude Code ignores the hour while the account runs on usage credits | §8.4.4; `np-planner.md`; `np-carry/planner.md`; `helper.md`; in this pull request. Amends RUL-p808-2 |
| RUL-p1058-4 | **A plan helper starts its own research, and a hook refuses a helper any other agent** (*the recommendation*). The new `np-researcher`, on Sonnet 5.6 at high, searches the literature, the web and libraries' documentation. `.claude/hooks/agents.sh` lets `np-planner` start it and `np-surveyor`, and `np-builder` `np-surveyor` alone | The researcher returns each fact with its source and the passage that states it. It can read no file and run no command, so an instruction hidden in a page can reach the repository or a shell only through a passage quoted to a planner or a main session, which treats it as data. Its search terms, and the addresses it fetches, go to outside services. The planner has no web tool, so its plan says where a decision rests on the quoted passage alone. A builder with an open research question hands back `BLOCKED`, since the answer may change the plan. Any other agent goes back to the main session as `WORKER`. The hook runs on each start of an agent, in every session, and lets every other agent's and a main session's call through, as it does any call where it is missing or fails. It does not see an agent started from a shell | §8.4.4; §8.4.5; `.claude/hooks/agents.sh`; `.claude/settings.json`; `.claude/workflow/core.md`, *Surveys*; in this pull request |
