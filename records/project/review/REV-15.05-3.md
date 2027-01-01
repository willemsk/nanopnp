---
id: REV-15.05-3
title: "The workbench's texts keep turning out awkward, although eight rules hold their wording"
area: interface
severity: medium
status: fixed
ruling: 'RUL-15.05-8. Fixed by the chore that began as pull request 1264, 31 December 2026'
---

# REV-15.05-3: a lasting way to write the workbench's texts well

Owner: a chore with the author, after WP15.05 (Phase 15). The author chose this on 31 December 2026, over a chore before
the package ships and over a skill without the talk (RUL-15.05-8).

The author marked the assistant's conversation `change` on 31 December 2026 ([the
record](../../design/reviews/2026-12-31-assistant-screens.md)): "In general, wording and sentence structure is awkward
again. I wonder how we can fix behaviour this permanently. Perhaps we should discuss the voice and style again in detail
(can be a chore) to build a skill?"

It is not the first such mark: WB-52, WB-89, WB-119 and WB-127 each rest on an earlier one, and each added a rule. The
rules forbid single faults, such as a clause for a title, and none says how a good sentence of the workbench sounds.
FR-35's NOTE and the fifth rule ask for ASD-STE100, whose short sentences and small vocabulary may add to the stiffness;
nobody has tested that. The texts of WP15.05 passed the rules, the render check's mark `words` and the `gui-reviewer`,
so none of these finds the fault.

*What the chore does.* The recommendation, which the author took: a chore in which the author marks about fifteen pairs
of a present and a proposed text, in several voices. From these it writes a skill that every session reads before it
writes a text: the voice in a few sentences, the approved pairs, and a list of the usual words. A reader who knows no
more than a user then reads each new text aloud, as a step of the screens' review. Last, the chore goes over the present
texts of the workbench. No skill makes the fault impossible; the marks on the next digest would show whether it helps.

*What a reader found on 1 January 2027* (WP15.06, item 15). `gui-reader` read the assistant's screens and the two
questions before a deletion. WP15.06 fixed the questions and the line on a refused value. These texts are older than
that package, so they are left to this chore, each with the reader's proposal, which is not ruled:

| Place | Present text | The reader's proposal |
|---|---|---|
| `web/src/frame/assistant/Conversations.tsx`, `Service.tsx` | It uses a model service that you choose. | It uses an AI service that you choose. *Model* already means a molecular, a continuum or a physics model |
| `Service.tsx` | For this project only. Stored in your own settings folder, not in the project. | These settings apply to this project only. They are saved in your user settings folder, not in the project. |
| `Service.tsx` | Format; Key | API format; API key |
| `Service.tsx` | The model needs a context of at least 32,000 tokens. | … a context window of at least 32,000 tokens. |
| `Service.tsx` | Optional. Never saved to disk, and forgotten when the workbench stops. | Optional. The key is not saved to disk, so you must enter it again after you restart nanopnp. |
| `Service.tsx` | Your messages, and the assistant's instructions and list of actions | Your messages, the assistant's instructions and the list of actions it can take |
| `Service.tsx` | On this computer | What happens in your project |
| `Service.tsx` | Deletions and solves need your approval. | You must approve every deletion and every simulation run. The author's pair in `np-voice`, *Deletions and solves need approval.*, goes before it |
| `gui/workbench/suites/assistant.py`, `_question` | Its file and its sweep's setup are removed. You can undo this until the workbench stops. Its run is kept. … | Done in WP15.06's review: the words and the order of the page's question (`deleteStudy` in `commands.ts`), with the undo last |
| `gui/web/numbers.py`, `shown` | A length of 0 reads *0 m*, beside a message that says *0 nm* | The same unit in both |

Two more are general. The screens say *the workbench* in some places and *nanopnp* in others, and the reader had to
guess that they are one program. The titles of the questions give a name without quotation marks (*Delete the physics
model spare?*), which the reader would add.

*At Phase 15's close,* 1 January 2027: the chore's first part has merged (pull request 1264, the voice and its reader), and
its second, the rewriting of the texts, is open as pull request 1267. So the item is deferred to that pull request, which
closes it. This was decided by the session under RUL-15.06-6. Whichever of the two merges second keeps the table above
until each of its rows has its text or its answer.

*Also found by WP15.06's review,* in texts that the package did not change: the *Deletion* row of the guide's table of
cards (`docs/guide/workbench/assistant.md`) and the form of a deletion that the model reads
(`src/nanopnp/agent/chat/offered.py`) say *until the workbench stops*, where both questions now say *until you quit
nanopnp*. The review recommends leaving both to pull request 1267. A change to `offered.py` repeats the page's half of
WP15.06's trial (*What repeats a half* in that package's plan), so it goes with a change that needs a round anyway.

*Answered by pull request 1267,* 1 January 2027, one row of the table above at a time:

| Row | Answer |
|---|---|
| A model service that you choose | Both places now say *an AI service*. |
| For this project only | *Applies to this project only. Saved in your settings folder, not in the project.* |
| Format; Key | *API format* and *API key*, in the form, in the list of the setup and in the guide. |
| A context of at least 32,000 tokens | *A context window*, on the page and in the guide. |
| Never saved to disk, and forgotten when the workbench stops | *Optional. Never saved to disk. Forgotten when you quit nanopnp.* The two lines on a pasted key end the same way. |
| Your messages, and the assistant's instructions and list of actions | *Your messages, the assistant's instructions and its list of actions.* |
| On this computer | Kept. It stands against *Sent to* the service, and says what does not leave the computer. |
| Deletions and solves need your approval | The page already has the approved pair, *Deletions and solves need approval.* |
| The question before a study is deleted | Done in WP15.06's review. |
| A length of 0 reads *0 m* | A zero now takes the field's own unit, so it reads *0 nm*. |

The guide's *Deletion* row now says *until you quit nanopnp*. The same words in `src/nanopnp/agent/chat/offered.py` are
unchanged, because the model reads them and they are not a text of the workbench.

*The two general points.* They were left to the author: whether the screens say *the workbench* or *nanopnp*, and
whether the titles of the questions put a name between quotation marks. Pull request 1267 merged before either was
asked. The author has since ruled both (RUL-p1281-1, *nanopnp*; RUL-p1281-2, quotation marks), and the chore of pull
request 1281 applies them.
