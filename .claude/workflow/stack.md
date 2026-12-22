# A change that arrives as a stack of pull requests

A chore or a work package arrives as one pull request or as a stack of linked ones, as the author chooses before planning (§8.4.4; RUL-p986-1). Each pull request of a stack is a **part**. The knowledge note `knowledge/07-software-stack/githubs-stacked-pull-requests.md` records how GitHub treats a stack and what is untested.

## The question

Ask: "How should this arrive: one pull request, or a stack of linked ones?", with the options "One pull request" and "A stack of linked pull requests", as `author.md` beside this file says.

- Recommend the stack only where the change splits into parts that each pass the gate alone and that the author would want to read or merge separately. Otherwise, recommend one pull request.
- **A work package:** Ask once per plan, in the same `AskUserQuestion` call as the planning model and the lanes (`np-plan/SKILL.md` step 2). Under `/np-carry`, the main session asks as `np-carry/planner.md` says, and a helper does not ask. Where a chosen stack turns out not to split that way, put it back to the author.
- **A chore:** Ask before making the change, in one call with the lanes question where that applies (`lanes.md`), whenever the change has more than one separable part. A chore with a single part asks nothing, and neither does a request that already says which.
- Choosing a stack also permits pushing the stack's own branches.

Choosing "One pull request" ends the matter: nothing below applies, except a work package's `Delivery` row.

## What the plan writes

- A row in `### Decisions`: `D<k>. Delivery | one pull request, or a stack: part 1 (items a to b: <what>), part 2 (items c to d: <what>), …, bottom to top | the reason; ruled by the author (RUL-p986-1)`.
- For a stack, an item that ends each part below the top: `- [ ] <j>. Close part <p> (D<k>); done when it lands and its pull request is open. **Executor:** main`. It is also a compaction checkpoint.

## The rules

1. One stack holds one chore or one work package. A work package's plan keeps its own pull request, which the author merges before the build. Lanes stay inside one part.
2. Build from the bottom up. Land a part before branching the next from its landed head. The bottom part uses the branch the change would use anyway, and part `<p>` uses `<that branch>-part<p>`. Each part's base is the branch below it, and the bottom one's is `main`. Each part passes the gate alone and holds its own specification changes.
3. Title each part `<the usual title> (part <p> of <N>)`.
4. Link the parts on GitHub (*Linking*), and open each description with the chain (*The description*). **Never tell the author that a stack is ready to merge before the link check has passed.** If linking fails, say so, and say that each pull request then merges only into the branch below it.
5. Review each part against the branch below it, not against `main`, from the bottom up. The hunt's target is `origin/<branch below>...<head branch>`, and `np-reviewer`'s base and the recorded base SHA are the head of the branch below.
6. A work package's changelog note (`changelog.d/wp<n>.md`), Outcome, status lines and position page go in the top part only. The note earns the version tag, so in a lower part it would tag an unfinished package. Two packages' notes in one stack make `next_tag.sh` refuse.
7. The author merges. No session merges, approves or tags.

## Linking

Naming the branch below as the base links nothing. Link the parts as soon as the second pull request opens, from the bottom to the top:

```bash
gh api -X POST repos/{owner}/{repo}/stacks -H "X-GitHub-Api-Version: 2026-03-10" --input - <<<'{"pull_requests":[<bottom>, ..., <top>]}'
```

Add each later part, naming only the new ones (untested):

```bash
gh api -X POST repos/{owner}/{repo}/stacks/{stack_number}/add -H "X-GitHub-Api-Version: 2026-03-10" --input - <<<'{"pull_requests":[<new>]}'
```

Then read each pull request back and check `.stack.number`, `.stack.position` and `.stack.size`:

```bash
gh api repos/{owner}/{repo}/pulls/<pr> -H "X-GitHub-Api-Version: 2026-03-10" --jq .stack
```

If GitHub refuses drafts, link the parts when they are ready (linking drafts is untested).

## The description

Each description opens, above its first section, with the chain. Update every open part's when a part opens.

```markdown
**Stack, part 2 of 3**

1. #101: <what part 1 delivers>
2. #102: <what part 2 delivers> (this pull request)
3. <what part 3 delivers> (not opened yet)

Merging this pull request also merges those below it, and those above stay open. Merging the top one brings in everything.
```

Where linking failed, the last paragraph reads "Not linked: this pull request merges only into the branch below it."

## Updating the stack

After a fix to a lower part, or when `main` moves, note each part's head (`git rev-parse <branch>`) and update from the bottom up:

1. Where `main` moved, run `just land <log> --onto-main` on the bottom part, and on no part above it.
2. On each part above, run `git rebase --onto <new head below> <old head below>`, resolving a conflict as `land.md` step 7 does.
3. Run `uv run .claude/scripts/duplicates.py`, which this land does not. Where it names a shared number, run it with `--renumber <branch below>` and commit.
4. Land with `just land <log> --lease <sha last pushed>`. Pushing a rebased branch that is in a stack is untested, so run the link check again.

After the author merges a lower part, GitHub retargets the parts above and rebases them. Fetch each one and continue from `origin`'s head, carrying over any unpushed commit with `git cherry-pick`.

## By command

### `/np-chore`

- Take steps 5 to 8 for one part at a time, from the bottom: commit, land, open the draft, link it, review, land again and mark it ready. Then branch the next part.
- The chore is one unit, named after the bottom part's pull request number, so later review reports are `pr<pr>-2.md` and so on.
- Step 6 decides the review and the hunt from each part's own changed paths, and step 9 reports every part.

### Finding a work package's parts

`package.md`'s search changes: search every open pull request, whatever its base. Titles that all carry `(part <p> of <N>)` are one stack, so ask nothing. Check out the highest open part, which holds the ones below and their ticks. Where the first unticked item's part has no branch yet, branch it from the landed head below. The package is merged only once part `<N>` is.

### `/np-implement`

At each part's closing item, tick it, land, open the part's pull request, link it, branch the next part, and pause as at any checkpoint. The package-wide records and *Finishing* run in the top part.

### `/np-ship`

- Take §1 to §4 for each open part, from the bottom up, recording each review under that part's **Verification**. Fix a part and update those above before reviewing them.
- Take §4's steps 3 to 5 in the top part only, after every part is reviewed. A resumed ship goes to §5 only when every open part records a review.
- §5 waits for CI on every part. §6 reports every part, the link check, what merging each one does, and that the tag comes when the top part merges.
- A phase's close folds the notes in its top part and dispatches `ci.yml` on that branch.

### Under `/np-carry`

- The main session alone branches, switches parts, rebases and links. Before it starts a helper or reviewer, it checks out that agent's part, which the hand-off note's **Next** names.
- A helper that opens a part's pull request also writes its base branch to `np-pr-base` (`helper.md`).
- Above the bottom part a helper hands back `land: yes`, never `onto-main`. After landing a lower part's commits, the main session updates the parts above before the next helper or review.
