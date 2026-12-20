# Choosing the planning and building models: the evidence

**Status: report, written 20 December 2026 at the author's request. The chore of pull request 927 applied D1 to D4,
D6 and D8 as RUL-p927-1 to RUL-p927-6 and recorded D5 and D7 as REV-p927-1 and REV-p927-2.**

The author asked which work packages should be planned on Fable 5.2 and which on Opus 5.5, and which should be built
on Opus 5.5 and which on Sonnet 5.5, using the record of past sessions. This note gathers that record, states what it
shows and what it cannot show, and closes with the proposed rule text.

## Sources

- **The plans' status lines and the ruling records** (`docs/plans/phase-{5,6,7,8}/`, `specification/history/wp*.md`)
  name the model that planned each package and each later helper.
- **The review reports** (`docs/code_reviews/CODE_REVIEW_0*.md` for Phase 5, `wp<n>*.md` from WP6.17) give the
  findings. A fresh-context review of the plan itself exists from WP8.05 (RUL-p855-1).
- **The measures** (`.claude/measures/<branch>/*.jsonl`, RUL-p771-1) give each carried package's tokens by model,
  agent hours, touches and helpers. They hold whole sessions, not steps, so the planning step's cost on Opus cannot be
  separated from the build's.
- **The sessions themselves**, read through the session service: the 1 December chore that became RUL-p683-1, and the
  carried packages WP8.12 to WP8.14, WP8.20 to WP8.25 and WP8.30 (see *What the sessions add*).
- **Prices** from the Claude API reference (cached 3 November 2026), per million tokens: Fable 5.2 $8 in, $40 out;
  Opus 5.5 $4 in, $20 out; Sonnet 5.5 $2 in, $10 out. Cache reads cost $0.20 on Fable and Opus, $0.10 on Sonnet.

## What the record shows

### Plan review decides what ships, not the planner

Over the 50 packages from WP6.08 to WP8.30, review kept 584 findings and refuted 29. The build produced 383 of them;
plans produced 142, of which 122 were caught by the plan's own review before any code was written; records produced
45, and 14 are unclear. Since plan review began at WP8.05, one plan-origin finding has reached a package review
(`wp8.25-2.md:27`, D4's single lock). Before it, between 0 and 4 escaped per package, a lower bound.

Every plan-origin finding that escaped to a package review came from a plan written on Fable 5.2 at high, and the
costliest were physics and numerics that pass their own tests: the gradient off by a factor c̃ᵢ on the log branch
(`wp7.09.md:33`), the element order that gave a P1 case the wrong error bar (`wp7.13.md:22`), the area rule that left
no membrane (`CODE_REVIEW_107.md:24`), the 2π under any measure (`CODE_REVIEW_112.md:22`). Fable did not prevent
these; review caught them. No physics package has been planned on Opus, so the record cannot compare the two there.

### Opus drafts carry more into plan review; the builds after it are no worse

Every package since WP8.05 that has a plan review, by the model that drafted the plan. Rows are kept findings; the
plan line count is the finished plan's.

| Drafted on | Packages | Plan review, findings | per 100 plan lines | Package review, findings | Whole package |
|---|---|---|---|---|---|
| Fable 5.2 at high | 8.05, 8.12, 8.14, 8.22, 8.24, 8.25 | 9.8 | 2.3 | 11.6 (8.14 not built) | 22.4 |
| Opus 5.5 at `xhigh` | 8.13, 8.20, 8.21, 8.23, 8.30 | 12.6 | 3.0 | 7.6 | 20.2 |

Opus drafts drew about 30 % more plan-review findings per line, although the author often put Opus on packages they
judged smaller. After the fixes, the packages they led to drew fewer findings in their own review, and as many in all.
The spread is wide: WP8.23, on Opus, had the cleanest plan review of the eleven (5), and WP8.20, on Opus, the worst
(20). With five or six packages a side this is a direction, not a measurement. The two plans amended in flight, WP8.12
(Fable) and WP8.30 (Opus), were amended at the author's word, not for a plan defect.

### The planning model is a small part of a package's cost

| Carried package | Planned on | Agent hours | Touches | Fable out (M) | Opus out (M) | Opus cached (M) | Cost at list price |
|---|---|---|---|---|---|---|---|
| 8.09 | Fable | 11.7 | 14 | 0.27 | 1.29 | 327 | $109 |
| 8.10 | Fable | 6.2 | 10 | 0.19 | 0.98 | 235 | $80 |
| 8.12 | Fable | 14.7 | 29 | 0.15 | 2.20 | 542 | $163 |
| 8.22 | Fable | 8.4 | 13 | 0.16 | 0.73 | 160 | $60 |
| 8.24 | Fable | 4.4 | 6 | 0.13 | 0.74 | 187 | $62 |
| 8.25 | Fable | 6.2 | 7 | 0.16 | 0.76 | 158 | $58 |
| 8.13 | Opus | 6.6 | 11 | — | 1.04 | 283 | $78 |
| 8.20 | Opus | 8.0 | 8 | — | 1.29 | 302 | $86 |
| 8.21 | Opus | 6.9 | 7 | — | 1.21 | 265 | $77 |
| 8.23 | Opus | 5.2 | 9 | — | 0.94 | 227 | $64 |
| 8.30 | Opus | 9.1 | 24 | 0.08 | 1.39 | 306 | $94 |

The cost counts output and cache reads only; the measures hold no uncached input or cache writes. A Fable plan cost
$8 to $18, a tenth to a fifth of its package. Two thirds of every package's cost is Opus reading its cache while it
builds and reviews. Planning on Opus instead saves perhaps $5 to $10 a package at list price; its real gain is Fable's
quota and the wait. The means are alike, about $80 either way, so neither model's plans made the build dearer.

### Building: Opus by judgement, Sonnet by the item

- **No clean comparison of whole builds exists.** Phase 5 built WP5.02 to WP5.09, WP5.13 and WP5.14 on Sonnet at high
  (about 11 findings a package, 4.7 per 100 plan lines) and WP5.10 to WP5.12 and WP5.15 on Opus at high (about 19,
  5.5 per 100 lines). The Opus packages were the larger suites and the specification's own text, and reviews deepened
  over the phase, so the counts do not rank the models.
- **The move to Opus was a judgement** (§8.2.36 AL29, §8.2.37 AM8, §8.2.38 AN8): a parser, a rewrite or normative text
  fails silently, and a model that fails silently is not caught by moving up after a visible failure. The Sonnet GUI
  reviewer at WP5.08 found the checkable faults and missed every design-level one (AN9).
- **Sonnet does scoped items well.** About 59 items ran on Sonnet or Haiku from WP5.01 to WP8.13: sweeps, renames,
  prose, surveys, vendoring, render scripts and some code. None is recorded as failed or redone. Its faults were in the
  briefs, a Sonnet item allowed to write a normative NOTE or acting on an assumed shape, and plan review caught each
  (`CODE_REVIEW_055.md:33`, `CODE_REVIEW_059.md:35`, `CODE_REVIEW_064.md:27`, `CODE_REVIEW_070.md:23`).
- **The build is where defects arise.** 383 of the 584 findings came from builds. The builder's model is the last
  place to save.

## What the sessions add

The transcripts did not reach the plan stage. The session service serves a carried package's events newest first, a
page covering three to thirty minutes of a six- to twenty-four-hour session, so the planning questions and the first
stretches of the build lie fifty or more pages back; two readers paged eight to thirty pages a session and stopped
there (D7). What the pages and the records give:

- **The reason recorded for an Opus plan is the quota alone**: WP8.13, WP8.20 and WP8.23 say "Fable's quota being
  spent", and WP8.21 and WP8.30 say only "the author's choice". The question offers Opus only as the quota's fallback,
  so a choice made for speed or a judged size has no words to be recorded in (D2).
- **The author mostly takes the recommendation**: WP8.24 and WP8.30 took every one, WP8.23 and WP8.25 two of three;
  the overrides were about the work, not the model. WP8.22's compaction summary records "Fable 5.2 at high
  (Recommended)" for its plan and "Opus 5.5 at high", unmarked, for its plan review's fixer.
- **After the draft, Opus at high does nearly all the later planning**: every review fixer from WP8.12 to WP8.24,
  WP8.12's two amendments and WP8.30's amendment helper; only WP8.30's amended plan's review was fixed on Fable. No
  `Agent` call in the pages read overrode the builder's, reviewer's or shipper's model.
- **No builder handed back an `ASK` for a gap in its plan** in the build stretches read (WP8.13, WP8.20 to WP8.22,
  WP8.23's last hours). The hand-backs were `DONE`, `RUN`, marks and CI diagnoses. The first stretches of each build,
  where a plan gap would surface, were not reached, so this is not evidence that none occurred.
- **No remark by the author on a model's quality, speed or verbosity** was found in the pages read. The words on
  models are in the records: the 1 December statement behind RUL-p683-1, "if Fable is doing the planning, this is very
  inefficient token-wise, as even small adjustments results in the new Fable agent investigating the repo fully
  again", and AN8 and AN9.

## The author's reasons

The author: "Sometimes I pick Opus to conserve quota, improve speed, and because I think (gut feeling think) the
problem is not too large." The records give one reason for every Opus plan, "Fable's quota being spent", so a choice
made to save quota, to go faster or on a judged size is indistinguishable from one forced by an empty quota. The
judged size did not predict a clean draft: the Opus drafts drew more plan-review findings, not fewer. The signals that
did go with a clean plan review, on either model, were a package over ground already designed and built (WP8.23's
interface, WP8.24's results, WP8.25's console), against a package that opens or reshapes an area (WP8.12's tree,
WP8.20's frame, WP8.21's views).

## Proposed rules

These are for a `/np-chore` to apply with its ruling record, `RUL-p<pr>-<k>`.

**D1. The planning model is recommended from the package, not from the quota alone.** At the plan's start the main
session, or a standalone `/np-plan`, judges from the package's entry in the phase plan and the ledger lines it
inherits, and recommends Fable 5.2 at high when any of these holds, and Opus 5.5 at `xhigh` otherwise:

- the package decides a physics, numerics, tolerance or solver question, or amends a `PHY-`, `NUM-`, `VER-` or `VAL-`
  clause;
- it designs a public interface, a schema or a file format that others will build on, rather than opening one an
  earlier package designed (WP8.23 opened WP6.17's and WP8.03's design, on Opus, with the cleanest plan review);
- it is the first package in its area, with no earlier plan or design of that area to follow;
- its entry leaves three or more decisions open.

Each option states its consequence. Fable: "the stronger first draft; spends Fable's quota and takes longer". Opus:
"saves Fable's quota and is faster; expect a larger plan review". When Fable's quota is spent, Opus is recommended
whatever the package, and the question says so.

**D2. The reason for the choice is recorded.** The plan's status line names the planning model with one reason:
`the package's signals`, `Fable's quota spent`, `to save Fable's quota`, `for speed`, or `judged small`. The question
offers the reason as a second, short question only when the author picks against the recommendation.

**D3. The plan's review stays on every package**, whichever model drafted it, because it is what made the two models'
packages alike. A plan drafted on Opus is never shipped to the build without it.

**D4. The builder stays on Opus 5.5 at high.** No option to build a whole package on Sonnet is added: the record holds
no Sonnet build since WP5.14, and the build is where most findings arise. Scoped items keep §8.4.5's rule, Sonnet 5.5
at high for an item a sub-agent takes whole with its checks, and never a normative edit or a choice.

**D5. A follow-up, not this chore:** `usage.py` gives tokens by step (plan, build, review, ship), so the cost of an
Opus plan can be read beside a Fable one. It touches `.claude/scripts/`, so it is its own reviewed change.

**D6. A trial of Haiku 5.5 for the builder's locating surveys.** Two thirds of a package's cost is Opus reading its
own cache, and a file an Opus builder reads stays in its context for every later turn. A survey that only locates,
such as every caller of a name with its file and line, the tests that cite a `VER-` clause, or the files a key appears
in, is mechanical, fully specified and well under 100,000 tokens, so §8.4.5 already allows it on Haiku, and the
record holds eight Haiku items from Phase 5, each with a count check and none failed. Builds since WP5.15 have
barely used it. On one package the author names, the plan puts each locating survey on a `general-purpose` sub-agent
on Haiku 5.5, which returns file and line and no judgement, and the builder still reads every file it edits. The
package's `usage.py --reading` and its Opus cached tokens are set beside its neighbours'. The practice becomes a rule
only if Opus's cache reads fall and the package review finds no more than its neighbours'. Haiku writes no normative
text, makes no choice, takes no GUI judgement and ships nothing.

**D7. A follow-up, not this chore:** a script beside `usage.py --pages` extracts from a past session's pages its
`AskUserQuestion` calls with their answers and its helpers' hand-backs (`ASK`, `WORKER`, `RUN`, `DONE`). This note's
reading of the sessions failed for want of it: a carried package's model questions lie fifty or more pages back, and a
model reading the pages costs more than a script and can miss one silently. It touches `.claude/scripts/`, so it is
its own reviewed change.

**D8. `/np-carry`'s main session runs on Opus 5.5 at high by default**, in place of BF1's Sonnet 5.5 at medium. The
main session runs the `/code-review` hunt itself (§8.2.61 BK1), because inside an `Agent` the skill returns no
findings, and the skill's review agents take the main session's model
(`knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md`). On Sonnet the hunt is a Sonnet hunt. The
author has run the main session on Opus at high for this reason, so the rule follows the practice, and the measures
stop recording the main session's tokens against a model the rule does not name. A standalone `/np-ship` session
also calls the hunt directly, so it runs on Opus 5.5 at high too; `np-shipper` under `/np-carry` stays on Sonnet 5.5
at medium, since the main session runs the hunt there. Two alternatives were weighed and set aside. A child session on
Opus for the hunt alone, started with `create_session`, works, since the skill ran in a child at its own model, but it
adds a child's start of about 93,000 tokens, an approval and a message back that a child does not send unasked. A
switch of the main session's model for the hunt costs two touches at every ship. The main session's share of a
package's cost is small beside the builders' and reviewers' cache reads, so neither saving is worth its parts.

### Where the text changes

| File | Change |
|---|---|
| `specification/08-implementation-plan/04-development-process.md`, §8.4.5 first bullet | "or on Opus 5.5 at `xhigh` where the author picks it when asked at the plan's start, for when Fable's quota is spent" becomes the D1 rule and D2's recorded reason |
| `.claude/skills/np-carry/planner.md`, *At the plan's start* | The first question's options and recommendation follow D1; D2's reason goes into the first helper's prompt for **Decided** |
| `.claude/skills/np-plan/SKILL.md`, step 2 | As `planner.md`, for a standalone `/np-plan` |
| `.claude/skills/np-plan/wp.md`, *Title + status* row | The status line names the planning model's reason (D2) |
| `.claude/workflow/core.md`, *Models and executors* | Its first planning bullet points to D1 instead of the quota |
| §8.4.5 first bullet; `.claude/workflow/core.md`, *Models and executors*; `.claude/skills/np-carry/SKILL.md`, its opening paragraph; `.claude/skills/np-ship/wp.md`, its opening paragraph | D8: "Sonnet 5.5 at medium effort ships and runs `/np-carry`'s main session" becomes Opus 5.5 at high for `/np-carry`'s main session and a standalone `/np-ship`, and Sonnet 5.5 at medium for `np-shipper` |
| `specification/history/pr<pr>-<slug>.md` | D6's trial is a ruling alone: §8.4.5 already allows the work on Haiku, and the trial package's plan names it in its executor lines |

## Limits

- Five or six packages a side, all in Phase 8, most of them GUI work. The direction is consistent; its size is not
  known.
- The author's own judgement chose which packages went to Opus, so the comparison is not blind.
- Finding counts weigh a nit like a blocker; the counts of findings marked important follow the same direction.
- No physics or numerics package has been planned on Opus, so D1's first signal rests on the cost of the errors found
  there, not on a comparison.
