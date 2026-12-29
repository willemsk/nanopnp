# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 3 of 8 are built, and part 3 is pull request #1156, in review. Part 4 (items 15 to 20), on
  `claude/serene-volta-6tp9jg-part4`, is at its fan-out: no item of it is built.
- **Done:** One commit, `docs: WP0.1151 hand-off, part 4 fan-out`, with two corrections to the plan that lane A reads: `study_layer`
  goes to the part **records** of `io/models/`, and `stage_sets` reads every part of `pipeline/run/`.
- **Measured:** At `539b6d1`, checked on the syntax tree: every definition of part 4's eight modules has a part, no part passes
  1,000 lines (the largest class, `ProjectResults`, is 826), and each part uses only those before it. The tests that replace a name
  on one of the eight are those that *The lanes* gives each lane, and no file is in both. No earlier fan-out left a
  worktree.
- **Decided:** By the session, none of it a ruling of the author's: the two corrections above.
- **Open:** Nothing blocks. REV-0.1151-3 waits for the author to start its chore.
- **Next:**
  1. The main session waits until the agent on part 3's review has finished, carries the review's fixes up to part 4, and starts
     the two lanes with the prompts of the hand-back. Their base is part 4's head at that moment, which must hold this commit;
     it goes into both prompts and to the builder of step 2.
  2. A fresh `np-builder` gets both replies and takes *The join* in `.claude/workflow/lanes.md`: it cherry-picks lane A, then
     lane B, and does item 19. Without both replies, each a `LANE` or a `NO WORKTREE`, it takes step 1 of *The fan-out* instead.
  3. For item 19, these live files name a split file by path or address: `specification/05-software-design/{03-2-artefacts,
     03-5-project-folder}.md`, `specification/07-verification/02-tier-1.md`,
     `specification/08-implementation-plan/01-phases-and-gates.md`, `knowledge/00-orientation/07-glossary.md`,
     `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` and `knowledge/07-software-stack/{09,11,18,25}-*.md`. An
     address such as `nanopnp.pipeline.run` still holds, and a dated record stays as it is. Take the eight entries out of
     `OVER` in `tests/tier1/architecture/test_file_sizes.py`.
  4. Then item 20 closes part 4: write `np-pr-title`, `np-pr.md` and `np-pr-base` (`claude/serene-volta-6tp9jg-part3`) to the
     common git folder, and hand back `DONE`.
