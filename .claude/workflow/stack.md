# A change that arrives as a stack of pull requests

A chore or a work package arrives as one pull request or as a stack of linked ones, as the author chooses before planning (§8.4.4; RUL-p986-1). Each pull request of a stack is a **part**. The knowledge note `knowledge/07-software-stack/githubs-stacked-pull-requests.md` records how GitHub treats a stack and what is untested.

## The question

Ask: "How should this arrive: one pull request, or a stack of linked ones?", with the options "One pull request" and "A stack of linked pull requests", as `author.md` beside this file says.

- Recommend the stack only where the change splits into parts that each pass the gate alone and that the author would want to read or merge separately. Otherwise, recommend one pull request.
- **A work package:** Ask once per plan, in the same `AskUserQuestion` call as the planning model and the lanes (`np-plan/SKILL.md` step 2). Under `/np-carry`, the main session asks as `np-carry/planner.md` says, and a helper does not ask. Where a chosen stack turns out not to split that way, put it back to the author.
- **A chore:** Ask before making the change, in one call with the lanes question where that applies (`lanes.md`), whenever the change has more than one separable part. A chore with a single part asks nothing, and neither does a request that already says which.
- Choosing a stack also permits pushing the stack's own branches, and no other branch.

Choosing "One pull request" ends the matter: nothing below applies, except a work package's `Delivery` row.

## What the plan writes

- A row in `### Decisions`: `D<k>. Delivery | one pull request, or a stack: part 1 (items a to b: <what>), part 2 (items c to d: <what>), …, bottom to top | the reason; ruled by the author (RUL-p986-1)`.
- For a stack, an item that ends each part below the top: `- [ ] <j>. Close part <p> (D<k>); done when it lands and its pull request is open. **Executor:** main`. It is also a compaction checkpoint.

## The rules

1. One stack holds one chore or one work package. A work package's plan keeps its own pull request, which the author merges before the build. Lanes stay inside one part.
2. Build from the bottom up. Land a part before branching the next from its landed head. The bottom part uses the branch the change would use anyway, and part `<p>` uses `<that branch>-part<p>`. Each part's base is the branch below it, and the bottom one's is `main`. Once a part has merged, the part above it is the bottom one: branch it from `origin/main` if it has no branch yet. Each part passes the gate alone and holds its own specification changes.
3. Title each part `<the usual title> (part <p> of <N>)`.
4. Link the parts on GitHub (*Linking*), and open each description with the chain (*The description*). **Never tell the author that a stack is ready to merge before the link check has passed.** If linking fails, say so, and say that each pull request then merges only into the branch below it.
5. Review each part against the branch below it, not against `main`, from the bottom up. The recorded base SHA, which the hunt and `np-reviewer` both read from, is the head of the branch below. Under `/np-carry`, a part's review runs beside the build of the part above (*Reviewing each part as it is built*).
6. A work package's changelog note (`changelog.d/wp<n>.md`), Outcome, status lines and position page go in the top part only. The note earns the version tag, so in a lower part it would tag an unfinished package. Two packages' notes in one stack make `next_tag.sh` refuse.
7. The author merges. No session merges, approves or tags.

## Linking

Naming the branch below as the base links nothing. Link the open parts as soon as two are open, from the bottom to the top:

```bash
gh api -X POST repos/{owner}/{repo}/stacks -H "X-GitHub-Api-Version: 2026-03-10" --input - <<<'{"pull_requests":[<bottom>, ..., <top>]}'
```

Add each later part, naming only the new ones:

```bash
gh api -X POST repos/{owner}/{repo}/stacks/{stack_number}/add -H "X-GitHub-Api-Version: 2026-03-10" --input - <<<'{"pull_requests":[<new>]}'
```

Then read each pull request back and check that `.stack.number` is the same on all, `.stack.position` follows the chain, and `.stack.size` counts every linked part:

```bash
gh api repos/{owner}/{repo}/pulls/<pr> -H "X-GitHub-Api-Version: 2026-03-10" --jq .stack
```

A draft can be linked.

## The description

Each description opens, above its first section, with the chain. Each line gives the part's items, where there is a plan, and its state: `being built`, `built`, `reviewed`, or `ready`. Update every open part's chain when a part opens, when a part's review closes, and when a part is made ready (RUL-p1078-6).

```markdown
**Stack, part 2 of 3**

1. #101: <what part 1 delivers> (items 1 to 8; reviewed)
2. #102: <what part 2 delivers> (items 9 to 16; built; this pull request)
3. <what part 3 delivers> (items 17 to 22; being built; not opened yet)

In the plan, each branch ticks only its own items and those of the parts below it.

Merging this pull request also merges those below it, and those above stay open. Merging the top one brings in everything.
```

Where linking failed, the last paragraph reads "Not linked: this pull request merges only into the branch below it."

## Updating the stack

After a fix to a lower part, or when `main` moves, first fetch every open part and, before landing anything, note its pushed head (`git rev-parse origin/<branch>`). That sha is the old head below for the next part up, and the lease for the part itself. Bring each local branch up to its pushed head (`core.md`, *The package's PR and branch*, step 2; where both hold new commits, rebase on `origin/<branch>`), because the leased push overwrites any pushed commit that the local branch lacks. Then update from the bottom up:

1. Where `main` moved, run `uv run just land <log> --onto-main` on the bottom part, and on no part above it. Otherwise, land the fixed part with `uv run just land <log>`.
2. On each part above, run `git rebase --onto <new head below> <old head below> <branch>`, resolving a conflict as `land.md` step 7 does.
3. Run `uv run .claude/scripts/duplicates.py`, which this land does not. Where it names a shared number, run it with `--renumber <branch below>` and commit. Where this update printed `renumbered <old> to <new>` for any part below, make the same change in the lines this part added, because no check finds it.
4. Land with `uv run just land <log> --lease <sha last pushed>`. The link survives the push of a rebased part, but run the link check again.

### Making the stack ready

A part is made ready as *Making it ready* in `pr.md` says, from the bottom up, with its commits grouped. The bottom part lands with `--onto-main --group`. Grouping rewrites a part's commits, so take steps 2 to 4 above on each open part above it, and land a part that is itself being made ready with `uv run just land <log> --lease <sha last pushed> --group --below origin/<branch below>`. Run the link check before marking any part ready.

After the author merges a lower part, GitHub retargets the linked parts above and rebases them (untested). Fetch each one and continue from `origin`'s head, carrying over any unpushed commit with `git cherry-pick`. Where the next part was not linked, set its pull request's base to `main` and update it as the bottom part.

## Merging a stack

The author merges (rule 7), so a session gives the author this command and does not run it. The ordinary merge endpoint does not support stacks, so a stack is merged through the asynchronous merge of a part, which takes in every open part below it. On the top part it brings the whole stack into `main` as one push:

```bash
gh api -X PUT repos/{owner}/{repo}/pulls/<top>/merge-async -H "X-GitHub-Api-Version: 2026-03-10" -f merge_method=rebase
```

The request returns before the merge is done. `gh api repos/{owner}/{repo}/pulls/<top>/merge-async/<uuid>`, with the `uuid` that the request returned, reads its result, which is `merged` or `failed` once it is no longer `pending`.

## Reviewing each part as it is built

Under `/np-carry`, the main session reviews each part below the top as soon as it is built, beside the build of the part above (RUL-p1078-1). It takes these steps for one part at a time, from the bottom up:

1. **Start.** Once the part's pull request is open, and linked where a part below it is open, branch the next part and start its builder first, with `run_in_background: true`, so that the call does not hold this session. Write `Part <p+1> stands on <sha>.` under this part's **Verification**. Then record this part's base and head SHAs there, start the early run, and run the hunt on those SHAs (`np-ship/SKILL.md` §4). Where the part below is still in review, hold the recording, the early run, and the hunt until that review has closed and its fixes are in this part, so that no line is reviewed twice.
2. **Wait for the early run.** `np-reviewer` starts once the hunt has returned and the early run has passed, or once the hunt has returned where the change is prose alone and has no early run. Wait with Bash `run_in_background` and `timeout: 7200000`, and serve hand-backs meanwhile; the command's completion notice wakes the session. The command first finds the run of the recorded head, so that it never reads an earlier one; GitHub finds it by the full SHA alone, and a land's log gives a short one:

   ```bash
   until id=$(gh api "repos/{owner}/{repo}/actions/workflows/ci.yml/runs?event=workflow_dispatch&head_sha=$(git rev-parse <head sha>)&per_page=1" --jq '.workflow_runs[0].id // empty') && [ -n "$id" ]; do sleep 10; done; until [ "$(gh api repos/{owner}/{repo}/actions/runs/$id --jq .status)" = completed ]; do sleep 20; done; gh api repos/{owner}/{repo}/actions/runs/$id --jq '[.id, .conclusion]'
   ```

   If it ends with no conclusion, start it again, with a new early run first where the head has none. On a red run, act as `np-ship/SKILL.md` §5 says, with any fix by a fresh `np-builder` based on this part's head. Land the fix, record the new head, and start the early run again, but not the hunt, because the reviewer reads the fix in its diff. After two such fixes, tell the author and leave this part's review until their word, while the build goes on.
3. **Review.** Start `np-reviewer` with `run_in_background: true` in a worktree based on the part's head, with the prompt of `np-ship/SKILL.md` §4. Add that the changelog note, the Outcomes, and the identifiers of later parts belong to the parts above, so that their absence is no finding; that another part is being built on this head, so that each fix keeps to the lines it needs; and the name of its report.
4. **Close the review.** Once no land is running, check out the part's branch, take the reviewer's commits, and land them. Have a small finding that it left in the package's own code fixed on that head and reviewed as `np-ship/SKILL.md` §4 step 1 says, and land the fix. Then record the review under **Verification** and follow *What a review leaves open*.
5. **Carry the fixes up** as *Updating the stack* says, with the sha of `Part <p+1> stands on <sha>.` as the old head below, and then write the new sha there. Never rebase a part while a builder works on it. Update that part once its builder has handed back and the commits have landed, and start its next builder after the update has landed, not during the land. A builder that hands back while the review still runs is followed by the next one at once, and the fixes wait for the next such break.

- **How much runs at once:** Run at most one builder on the part above and one agent on the part in review. Start no review while two lanes build, and serve a `LANES` hand-back only once the agent on the part in review has finished. Tell each agent what else runs on the machine, so that it runs its test files one at a time, and tell a fixer of the part in review to leave the hand-off note alone, because the build's own note is on the part above.
- **The one checkout:** Only one part can be checked out. Check out an agent's own part before you take its commits, and finish the cherry-pick, the land, and the update before you check out another part.
- **On resuming:** Review next the lowest part below the top whose pull request is open and whose **Verification** records no completed review. Take a leftover agent worktree on the part that its commits belong to, which their subjects show (a plan item, or a fix of a review or of CI), because a part and the one above it can share its base. Read each part's **Verification** for an answer of the author's that no plan item or review item holds yet.
- **The ship** starts once every part below the top is reviewed, its fixes are in the top part, and the author's answers are applied. It reviews the top part, as *`/np-ship`* below says.

### What a review leaves open

The author decides once per review what happens to the findings that the review of a part below the top leaves open, in older code or not (RUL-p1078-2). They are not filed without asking:

- **Ask in the report.** End the message that reports the review with one question and a numbered list: each finding in plain words, what a user would notice, whether it is in older code, and your recommendation, to fix it in the top part or to record it. Ask it in the chat, because a question dialog would hold up the builder's hand-backs until the author answers. Under `/np-ship` run directly, no build waits, so ask with `AskUserQuestion`.
- **Recommend a fix** for a finding that shows or stores a wrong number, or that this package caused. Recommend a record for one that needs a plan of its own.
- **Keep the answer:** Write the findings asked about, and then the author's answer, under the part's **Verification**, because this session may end before a helper can write them down.
- **A finding to fix** becomes an item of the top part, with the plan's next free number and a ruling. Place it before the items that measure, record, or close the package. The next builder of the top part writes the item and the ruling. Where no stretch of that part is left, start one more builder for it before the top part's review. If the top part grows too large for one review, propose a further part.
- **A finding to record** becomes a review item (`np-ship/SKILL.md` §4 step 2), which the next helper that commits on a part above adds.
- **No answer yet:** Ask again with `AskUserQuestion` before the top part's last stretch starts, or, where that has started already, before the ship. If the author has said that they are away, record the findings and list them in the next report.

A chore's stack records its open findings as `np-chore/SKILL.md` step 6 says.

## By command

### `/np-chore`

- After step 4's questions, take steps 4 to 8 for one part at a time, from the bottom: make its change, commit, land, open the draft, link it, review, land again and mark it ready. Then branch the next part.
- The chore is one unit, named after the bottom part's pull request number, so later review reports are `pr<pr>-2.md` and so on, and each reviewer's prompt names its report.
- Step 6 decides the review and the hunt from each part's own changed paths, and step 9 reports every part.

### Finding a work package's parts

The search of *The package's PR and branch* in `core.md` changes, even where it finds one match or none: search every open pull request, whatever its base. Several matches are one stack, and need no question, only where each is by the repository's owner, has its head branch in this repository, carries `(part <p> of <N>)` with the same `<N>`, and is based on the branch of the one below (the lowest open one on `main`). Otherwise, ask the author. Check out the highest unmerged part that `origin` holds, even where its pull request is not open yet, because it holds the ones below and their ticks. Where the first unticked item's part has no branch yet, branch it (rule 2). The package is merged only once part `<N>` is.

### `/np-implement`

At each part's closing item, tick it, land, open the part's pull request, link it, branch the next part, and pause as at any checkpoint. The package-wide records and *Finishing* run in the top part.

### `/np-ship`

- Take §1 to §4 for each open part whose **Verification** records no completed review, from the bottom up, and record each review there. Under `/np-carry` that is the top part alone, so its §1 checks the identifiers and the tests of every part, and its §4 has one screen review, on the diff against `origin/main`, and one digest cover the screens of the whole stack. In a lower part, §1 leaves the changelog entry, the Outcomes and the identifiers of later parts to the top part. Fix a part and update those above before reviewing them.
- Each part gets its own early run in §4, and step 5's reading of it, before the next part is reviewed.
- Take §4's steps 3 and 4, and the commit of step 5, in the top part only, after every part is reviewed. Then take step 6 for each part from the bottom up (*Making the stack ready*), so that every part stays a draft until all are reviewed. A resumed ship goes to §5 only when every open part records a review and is ready.
- §5 waits for CI on every part. §6 reports every part, the link check, what merging each one does, and that the tag comes when the top part merges.
- A phase's close folds the notes in its top part and dispatches `ci.yml` on that branch.

### Under `/np-carry`

- The main session alone branches, switches parts, rebases and links. It also updates the chain in each description and records each lower part's review there, writing each body to `.git/np-body-<pr>.md`, because a running builder may be writing `.git/np-pr.md`. Before it starts a helper or reviewer, it checks out that agent's part, which the hand-off note's **Next** names, or, where the checkout holds another part, names that part's head as the base of the agent's worktree.
- A helper that opens a part's pull request also writes its base branch to `np-pr-base` (`helper.md`).
- Above the bottom part a helper hands back `land: yes` or `land: ready`, never `onto-main`. The main session notes the pushed heads before it lands a lower part's commits (*Updating the stack*), and updates each part above as step 5 of *Reviewing each part as it is built* says. A rebase conflict or a renumbering goes to a fresh `np-builder` in the main checkout, as a failed land does (`np-carry/SKILL.md` §4); in the hand-off note, the upper part's text stays.
