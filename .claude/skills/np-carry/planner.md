# A planner's model, the lanes and the delivery

`/np-carry` reads this file before starting each `np-planner`, and handles a planner's `ASK` as described under *A planner's `ASK`*. Where another session started this one, every `AskUserQuestion` call below is a message instead (*Where the question goes* in `.claude/workflow/author.md`).

## At the plan's start

When no `docs: WP<n> plan draft` commit exists yet, ask these three questions in a single `AskUserQuestion` call (§8.2.56 BF9; RUL-p722-1):

- Which model should plan: `"Fable 5.2 at high"`, `"Opus 5.6 at xhigh"`, or `"Opus 5.6 at high"` (this model runs every `np-planner` until the draft's commit; for Opus, pass `model: "opus"` and the option's `effort`). Recommend the *Plans* column of *Models by scope* in the core (§8.4.5), judging from the package's entry in the phase plan and the ledger lines it inherits (for a standalone package, from the author's request).

  Give each option its consequence: Fable is `"the stronger first draft; spends Fable's quota and takes longer"`, Opus at `xhigh` is `"saves Fable's quota and is faster; expect a larger plan review"`, and Opus at high is `"faster and cheaper again; for work over designs already built"`. When Fable's quota is spent, recommend Opus at `xhigh` in its place, and say so in the question.
- Whether the build should run in parallel lanes where they pay (*The question* in `.claude/workflow/lanes.md`).
- How the package should arrive (*The question* in `.claude/workflow/stack.md`).

Ask nothing about why the author picked it (RUL-p1284-6). Include all three answers in the first helper's prompt, recording lanes as `Lanes: <the answer>.` and the delivery as `Delivery: <the answer>.`, together with the model as `On <model> at <effort>, as recommended.` or `On <model> at <effort>, the author's pick.`, so that the helper can write them into its hand-off note's **Decided** section and the plan's status line.

## After the draft

Before starting each fresh `np-planner` after the draft's commit (once the answers it carries are in), ask one question via `AskUserQuestion` offering the three options below, placing your recommendation first with `(Recommended)` and a one-line reason for each option (RUL-p683-1). Judge solely from the hand-back, the hand-off note, the answers, or the author's words on the plan's PR. If Fable's quota is spent, recommend Opus in its place. A planner resumed after its `ASK` keeps its existing model, and nothing is asked.

| Option | Pass | Recommend it for |
|---|---|---|
| Sonnet 5.6 at high | `model: "sonnet"`, `effort: "high"` | Changes to an already written plan—such as wording, a count, or one decision's text—with no new survey in **Next** (RUL-p683-2). |
| Opus 5.6 at high | `model: "opus"`, `effort: "high"` | Writing the plan from its draft when the author accepted every recommendation and **Next** names no new survey, or when answers pick another offered option or rework one or two decisions without naming new code, files, or choices. |
| Fable 5.2 at high | `model: "fable"`, `effort: "high"` | Answers that move the scope, add a decision, or name code, a file, or a physics or numerics choice not offered by any option, or when **Next** is still a survey. |

Include the chosen model in the prompt as `On <model> at <effort>, chosen for this follow-up.` for **Decided** and the plan's status line. The helper that writes the plan runs its self-check on that model.

## The plan's review

When the fresh-context review of a plan (`SKILL.md` §4, `DONE`, **plan**; RUL-p855-1) reports findings, ask for the fixer's model with the question and the table under *After the draft*, judging only from the findings on the plan's own changes, because one in older text or code is recorded and not fixed (RUL-p988-4). Recommend Sonnet where there are none of those, or for findings that correct wording, a count, a citation, or one grounding fact that changes no decision; Opus when a finding corrects a decision or a work item without naming new code or choices; and Fable when a finding questions the plan's scope, names code or a file the plan never surveyed, or names a physics or numerics choice. The fixer is a fresh helper, so it reads the plan as the review left it.

## A planner's `ASK`

For an `np-planner`'s `ASK` (RUL-p808-2), record the current timestamp (`date +%s`), start its land in the background, and then ask the author. A session that asks in a message waits for the land's `exit` line first (*Where the question goes* in `.claude/workflow/author.md`). Once the answers arrive, if they came and the land pushed less than 3,000 s after the hand-back, while the planner's one-hour prompt cache is warm (RUL-p1058-3), resume that planner via `SendMessage` to its agent id—starting the message with `SKILL.md` §3's base line using the landed head as its base, followed by the answers and the land's line—and ask for no model. Otherwise, start a fresh planner as `SKILL.md` §3 specifies. The reset loses nothing because the land holds its commits, and putting its worktree on the landed head ensures that its next commits are taken cleanly and pass the check against a rebased land.
