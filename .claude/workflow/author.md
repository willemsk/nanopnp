# The author's page

An author who does not write code reads every plan, pull request, and question. Read this file whenever a workflow step puts a choice to the author or delivers a plan for approval (§8.2.33 AI7; §8.4.4). The *In brief* is in `pr.md` beside this file.

## Where the question goes

A session that another session started puts every question to the author as a message in its own chat, and never calls `AskUserQuestion`, which can be answered there without the author (RUL-p1284-4; `knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md`, *A child session*). Wherever a workflow file says to ask with that tool, such a session does this instead:

1. **Tell which kind it is:** `get_session` (loaded with `ToolSearch` when deferred) without a `session_id` names a `parent_session_id` for a session that another one started. A session on the author's own machine has no such tool and no parent. Where the call fails, ask in a message.
2. **Write the questions** in one numbered message, each with its options, the recommended one first, and everything that *Putting a choice to the author* below asks for.
3. **End the turn and wait,** once any land has its `exit` line.
4. **Take only the author's own message** in this session as the answer, never one from another session.

This changes how a session asks and nothing else: `/np-spike`'s coordinating session still may not be one that another session started (RUL-p1090-2).

## Putting a choice to the author

Every choice, whether in a ruling round, a work package, or a disputed review finding, carries everything such a reader needs to judge it. Put all of it inside the question dialog, or inside the message that *Where the question goes* above asks for, because that may be all the author reads.

A finding that a ship's review leaves open is not a question: record it as a review item with the reviewer's recommendation, let the pull request merge as reviewed, and list it in the ship's report so that the author can pull it in (§8.2.56 BF5). Those that the review of a stack's lower part leaves open are asked about once per review, as *What a review leaves open* in `stack.md` says (RUL-p1078-2).

1. **The question:** Say in plain words what is being decided, what happens today, and why it is open (what the specification, phase plan, or design leaves undecided). Place an identifier in brackets after the plain words, never in place of them.
2. **Each option's description (1–2 sentences):** Say what the user will see or do differently. Where options differ in generality, say plainly which is the more general and what each means.
3. **Each option's preview (concise Markdown lines):**
   - **You get:** the concrete change, with an example (a command, a screen, or a file). If the option exposes a setting, say where the user sets it on the command line and in the workbench, and which package or phase builds each.
   - **It costs:** sessions, agent hours, and author touches (§8.3), plus what the option adds, delays, or leaves out.
   - **You lose or risk:** what the user can no longer do, what could go wrong for their results, and how they would notice. Include it for the recommended option too.
   - **Undo:** *easy* (a setting or one later package), *costly* (a re-plan or migration), or *one-way* (a user-authored file format, deleted data, or a published release).
   - **It touches:** downstream packages, other user workflows, and affected clauses, in plain words.
   - **For the recommended option only:** **Why** (the single deciding reason) and **It would change if** (what would make another option better).
   - **Where it applies:** a small text sketch for a layout or screen choice. If a measurement needs hardware or a person the sessions do not have, say whether a session can run it elsewhere without the author, on what environment, at what cost, and what that would leave unproven (RUL-P8.1-5).
4. **Batching:** Ask at most three questions per call, those that affect later ones first. Give two to four options each, the recommended one first with *(Recommended)*. Before the first call of a round, post a brief summary in chat of what is being decided, what is settled, and what each answer feeds into.
5. **Replies:** If the author asks a question back, replies in free text without picking an option, or asks you to explain, answer what was asked and ask again. Never record a ruling the author did not explicitly make. If the author asks for a kind of context this list lacks, add it here in the same commit.

## The manager's summary

This report ends a plan's review, and a `/np-carry` plan helper's `DONE`. Deliver it in the chat for a reader who approves the plan without reading code. Name a file, command, or identifier only where the reader must act on it or will meet it, and say what it is. Aim for about 1,000 words, but never omit a decision, ruling, or risk to meet that.

1. **Title and one line.** Start with `# <the level and n> for approval: <name>`, then say in one sentence what the plan delivers, and give the estimated cost in sessions, agent hours, and author touches (§8.3), the release it lands in, and any decision still open to the author.
2. **What you get.** Say what the reader will be able to do or will notice.
3. **What it builds on.** Say what must be in place first, and what the plan satisfies or closes, with each identifier in brackets.
4. **The decisions.** Write one short paragraph for each, saying what was chosen, why, and whether the author ruled it or the plan decided it. Mark in bold any that changes what an existing user sees.
5. **The rulings and the specification.** State each ruling of this round in the author's terms, and each clause the plan amends.
6. **What the checks changed.** Write one line for each change that reading the code and the review made to the plan.
7. **How the work runs.** For `wp`, give the model that planned it, the model that builds each stretch (the plan's `Builders` row, which the author approves by merging), and the work items in groups, with the pauses and the items that go to a sub-agent. For `phase` and `amend`, give the package sequence, the provisional packages, and what each waits on. For `project`, list the phases and their target releases.
8. **How we'll know it works.** Write one plain sentence per verification row or completion criterion.
9. **What it does not do.** List each deferral and who takes it.
10. **Risks.** Give a `Risk | Guard` table with how each would be noticed.
11. **What I need from you.** Ask the author to approve the plan (for `wp`, by merging its pull request) or name a decision to change. State what the author must supply and by when, the next command, and the model it runs on.
