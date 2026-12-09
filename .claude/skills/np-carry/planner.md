# A planner's model and the lanes

`/np-carry` reads this before each `np-planner` it starts.

## At the plan's start

Where no `docs: WP<n> plan draft` commit exists, ask in one `AskUserQuestion` call (§8.2.56 BF9;
RUL-p722-1):

- which model plans: "Fable 5.2 at high (Recommended)", or "Opus 5.5 at xhigh" for when Fable's
  quota is spent. It runs every `np-planner` until the draft's commit; on Opus pass
  `model: "opus"`, `effort: "xhigh"`;
- whether the build runs in parallel lanes where they pay (`.claude/workflow/lanes.md`, *The
  question*).

Name both answers in the first helper's prompt, as `Lanes: <the answer>.` and the model, for its
note's **Decided**.

## After the draft

Before each fresh `np-planner` after the draft's commit, once the answers it carries are in, ask one
question with `AskUserQuestion`, with these three options, your recommendation first with
`(Recommended)` and a one-line reason each (RUL-p683-1). Judge from the hand-back, the note, the
answers or the author's words on the plan's PR alone. Where Fable's quota is spent, recommend Opus
in its place. A planner resumed after its `ASK` keeps its model, and nothing is asked.

| Option | Pass | Recommend it for |
|---|---|---|
| Sonnet 5.5 at high | `model: "sonnet"`, `effort: "high"` | a change to a written plan: wording, a count or one decision's text, with no new survey in **Next** (RUL-p683-2) |
| Opus 5.5 at high | `model: "opus"`, `effort: "high"` | writing the plan from its draft where the author took each recommendation and **Next** names no new survey; or answers that pick another offered option, or rework one or two decisions without naming new code, files or choices |
| Fable 5.2 at high | `model: "fable"`, `effort: "high"` | answers that move the scope, add a decision, or name code, a file or a physics or numerics choice no option named; or a **Next** that is still a survey |

Name it in the prompt as `On <model> at <effort>, chosen for this follow-up.`, for **Decided** and
the plan's status line. The helper that writes the plan runs its self-check on that model.
