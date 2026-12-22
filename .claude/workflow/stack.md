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
5. Review each part against the branch below it, not against `main`, from the bottom up. The hunt's target is `origin/<branch below>...<head branch>`, and `np-reviewer`'s base and the recorded base SHA are the head of the branch below.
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

After a fix to a lower part, or when `main` moves, first fetch every open part and, before landing anything, note its pushed head (`git rev-parse origin/<branch>`). That sha is the old head below for the next part up, and the lease for the part itself. Bring each local branch up to its pushed head (`core.md`, *The package's PR and branch*, step 2; where both hold new commits, rebase on `origin/<branch>`), because the leased push overwrites any pushed commit that the local branch lacks. Then update from the bottom up:

1. Where `main` moved, run `uv run just land <log> --onto-main` on the bottom part, and on no part above it. Otherwise, land the fixed part with `uv run just land <log>`.
2. On each part above, run `git rebase --onto <new head below> <old head below> <branch>`, resolving a conflict as `land.md` step 7 does.
3. Run `uv run .claude/scripts/duplicates.py`, which this land does not. Where it names a shared number, run it with `--renumber <branch below>` and commit. Where this update printed `renumbered <old> to <new>` for any part below, make the same change in the lines this part added, because no check finds it.
4. Land with `uv run just land <log> --lease <sha last pushed>`. The link survives the push of a rebased part, but run the link check again.

### Making the stack ready

A part is made ready as *Making it ready* in `pr.md` says, from the bottom up, with its commits grouped. The bottom part lands with `--onto-main --group`. Grouping rewrites a part's commits, so take steps 2 to 4 above on each open part above it, and land a part that is itself being made ready with `uv run just land <log> --lease <sha last pushed> --group --below origin/<branch below>`. Run the link check before marking any part ready.

After the author merges a lower part, GitHub retargets the linked parts above and rebases them (untested). Fetch each one and continue from `origin`'s head, carrying over any unpushed commit with `git cherry-pick`. Where the next part was not linked, set its pull request's base to `main` and update it as the bottom part.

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

- Take §1 to §4 for each open part, from the bottom up, recording each review under that part's **Verification**. In a lower part, §1 leaves the changelog entry, the Outcomes and the identifiers of later parts to the top part. Fix a part and update those above before reviewing them.
- Each part gets its own early run in §4, and step 5's reading of it, before the next part is reviewed.
- Take §4's steps 3 and 4, and the commit of step 5, in the top part only, after every part is reviewed. Then take step 6 for each part from the bottom up (*Making the stack ready*), so that every part stays a draft until all are reviewed. A resumed ship goes to §5 only when every open part records a review and is ready.
- §5 waits for CI on every part. §6 reports every part, the link check, what merging each one does, and that the tag comes when the top part merges.
- A phase's close folds the notes in its top part and dispatches `ci.yml` on that branch.

### Under `/np-carry`

- The main session alone branches, switches parts, rebases and links. The next helper, given the number of a pull request just opened, updates the chain in each description. Before it starts a helper or reviewer, it checks out that agent's part, which the hand-off note's **Next** names.
- A helper that opens a part's pull request also writes its base branch to `np-pr-base` (`helper.md`).
- Above the bottom part a helper hands back `land: yes` or `land: ready`, never `onto-main`. The main session notes the pushed heads before it lands a lower part's commits (*Updating the stack*), and updates the parts above before the next helper or review. A rebase conflict or a renumbering goes to a fresh `np-builder` in the main checkout, as a failed land does (`np-carry/SKILL.md` §4); in the hand-off note, the text written last stays.
