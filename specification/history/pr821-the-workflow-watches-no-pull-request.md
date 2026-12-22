---
type: Ruling Record
title: "8.2 p821: The workflow watches no pull request, and reads the rule files where they apply, agreed 10 December 2026"
description: "Records the author's rulings at the chore of pull request 821: no session watches a pull request; a session writing only workflow Markdown, and a review of a diff the rule files do not cover, read no rule file; the by-hand land steps and the automatic checkpoint and ship switches are retired."
---

#### 8.2 p821: The workflow watches no pull request, and reads the rule files where they apply, agreed 10 December 2026

The author's rulings on 10 December 2026, given in the session of `/np-chore` on branch
`claude/eager-euler-u9hzy8`, whose statement was a structural pass over the workflow's Markdown that
put the rules that may no longer be needed to the author in one round. The author's words, mid-chore:
"Can you also remove any watching of the PRs? I will notify manually on CI status and merges, or tell
you when to check." In the round, asked whether only sessions whose Markdown is about the code, the
physics or the tests read the rule files, the author took "Only code-facing Markdown
(Recommended)"; asked whether the reviewer reads only the rule files its diff touches, "Only the
rules the diff touches (Recommended)"; and asked which of three rules guarding cases that may no
longer arise should go, "By-hand land steps" and "Auto-checkpoint and auto-ship", keeping the ship's
note on another stream's open pull request.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p821-1 | *Amended by RUL-p1000-5 as to a red CI run.* **The workflow watches no pull request.** A session subscribed to its pull request's activity (`subscribe_pr_activity`) and scheduled fallback check-ins, the steward's at 1, 2, 4, 8, 12 and 24 hours; `/np-carry`'s main session held the subscription and the check-in and acted on the events RUL-p808-3 and RUL-p808-4 let through | No session subscribes to a pull request or schedules a check-in, and none asks whether to. A session that waits on CI or a merge says so and ends its turn; the author says when CI has run, when to check, or that the pull request merged, and the session reads the live state then. `/np-ship` stops after the review's land and after each fix's land or rerun, and at its report; `/np-carry`'s `WAIT` tells the author and ends the turn, and its plan's and ship's `DONE` wait on the author's word of the merge; the steward loses its fallback schedule; `/np-chore` asks nothing at its end. What a session reads on the pull request keeps the two doors' rule: only the owner's comment, review or edit of their own is the author's word | §8.4.4; `/np-carry` §4; `helper.md`; `np-ship/wp.md` §§0, 4 to 6; the steward; `np-chore` step 9, at this chore. Amends RUL-p808-3 and RUL-p808-4 as to events: their rule of whose word counts stands for what a session reads |
| RUL-p821-2 | **A session that writes only Markdown reads the rule files only where it writes what code, physics or tests must do.** `CLAUDE.md` had every such session read `.claude/rules/` explicitly, about 1,200 words, though a chore on the workflow, a ship's records and a pull request's body are governed by none of them; no ruling recorded why | A session writing a plan's decisions and items, the specification or the knowledge base reads them; one writing only workflow text, records or a pull request's body does not. Any session still gets a rule file when it opens a file the file covers | `CLAUDE.md`, *Rules by path*, at this chore |
| RUL-p821-3 | **The reviewer reads the rule files its diff touches.** `np-reviewer` read all three first, whatever the pull request changed | It reads each rule file whose `paths` cover a path the diff changes, all three where the diff changes a plan under `docs/plans/`; a diff of workflow Markdown alone is reviewed against `CLAUDE.md` and the specification | `.claude/agents/np-reviewer.md`, at this chore |
| RUL-p821-4 | **No session lands by hand.** `land.md` held steps 2 to 6 for a session that could not run `just land`; `just` is a locked development dependency, so every session can | Steps 2 to 6 are `land.sh`'s alone, and `land.md` keeps step 1, the committer's records check, and step 7, catching up with `main`; a land that fails is fixed and run again, or goes to a fresh `np-builder`, as before | `land.md`; the core's *Gate and push*, at this chore |
| RUL-p821-5 | **No switch carries `/np-implement` past its pauses.** `NANOPNP_AUTO_CHECKPOINT` and `NANOPNP_AUTO_SHIP`, from WP5.10's D10, let a direct session go on past a compaction checkpoint and into `/np-ship`, carried across the automatic compaction by `checkpoint.sh`'s hooks; §8.2.53 BC10 made `/np-carry` the unattended route | A direct `/np-implement` ends its turn at each checkpoint and before the ship; `checkpoint.sh` and its three hooks are removed. The pause's prompt still names the ship's model, and §8.2.33 AI4 stands: `/np-ship` may run in the implementing session after a compaction | §8.4.4; `np-implement/finish.md` and `wp.md`; `np-ship/wp.md` §0; `helper.md`; `.claude/settings.json`, at this chore |
