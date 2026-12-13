# The author's page

Plans, pull requests, and workflow questions are read by an author who does not write code. Read
this file whenever a workflow step puts a choice to the author (§8.2.33 AI7; §8.4.4). Whenever a
step writes an *In brief* summary, also read `in-brief.md` beside this file.

## Putting a choice to the author

Every choice put to the author—whether a ruling round, a work-package decision, or a disputed review
finding—must contain everything a non-coding reader needs to judge its impact (§8.2.33 AI7).

- **Do not turn out-of-session ship findings into questions.** When a shipping review leaves a
  finding for the author that outlives the session, record it as a review item with the reviewer's
  recommendation, merge the pull request as reviewed, and list the item in the ship report so the
  author can pull it in later (§8.2.56 BF5).
- **Keep all context inside the question dialog.** The dialog may be the only thing the author
  reads, so never leave essential context only in the surrounding chat.

### Structure of each question

1. **The question:** State in plain, reader-facing words what is being decided, what happens today,
   and why the choice is open (what the specification, phase plan, or design leaves undecided). Place
   any internal identifier in brackets after the plain words, never in place of them.
2. **Each option's description (1–2 sentences):** Explain what the user will see or do differently.
   When options differ in generality, state plainly which option is more general and what each means
   without jargon.
3. **Each option's preview (concise Markdown lines):**
   - **You get:** the concrete change for the user, with a specific example (a command, a screen, or
     a file). If the option exposes a setting, name where the user configures it on the command line
     and in the workbench, and which package or phase builds each surface.
   - **It costs:** estimated sessions, agent hours, and author touches (§8.3), plus what this option
     adds, delays, or leaves out.
   - **You lose or risk:** what the user can no longer do under this option, what could go wrong for
     their results, and how they would notice—always include this for the recommended option too.
   - **Undo:** classify reversibility as *easy* (a setting or one later package), *costly* (a
     re-plan or migration), or *one-way* (a user-authored file format, deleted data, or a published
     release).
   - **It touches:** downstream packages, other user workflows, and affected clauses, stated in
     plain words.
   - **For the recommended option only:** include **Why** (the single deciding reason) and **It
     would change if** (what concrete condition would make another option better).
   - **Extra context when applicable:** Include a small text sketch for any layout or screen choice.
     If a measurement requires hardware or a person the sessions do not have, state whether a
     session can run it elsewhere without the author, on what environment, at what cost, and what
     remains unproven about that alternative (RUL-P8.1-5).
4. **Batching and ordering:** Ask at most three questions per call, ordered so decisions that affect
   later ones come first. Give two to four options per question, listing the recommended option
   first with *(Recommended)*. Before the first call in a round, post a brief summary in chat
   stating what is being decided, what is already settled, and what each answer feeds into.
5. **Handling follow-up replies:** If the author asks a question back, gives a free-text reply
   without picking an option, or asks you to explain, answer what was asked (with an example,
   sketch, cost breakdown, or comparison to similar tools) and ask again. Never record a ruling the
   author did not explicitly make. If the author asks for a kind of context missing from this
   checklist, add it to this file in the same commit so future rounds include it automatically.
