# WP0.1202 — hand-off note

**Step:** Implement. Items 1 to 10 are done. Item 11, the close, waits for the artifact that the author asked for.

**Done:** `docs: K4 is not met on Dockview, and its last round is skipped (WP0.1202 item 8)`; `docs: the author rules that Lumino
stays (WP0.1202 item 10)`; `docs: the trial's report recommends Lumino (WP0.1202 item 9)`, which holds this note.

**Measured:** Nothing new. `trial.sh count`, run again, gives the U1, U3 and U4 of the report, and `npm view` gives its U5.

**Decided:**

- The author skipped D4's second round and then ruled that Lumino stays (RUL-0.1202-4).
- The build had changed the adapter when the word came. Both files were put back, the copy was built again, and its staged
  change hashes to `8f10a795e3da…`, as the committed `dockview.patch` does. The Dockview copy is therefore the one measured.
- U2 is 10 and 12, by the worker's rows and not the builder's (item 8's Outcome).
- Five review items for a chore on Lumino: REV-0.1202-1 to REV-0.1202-5.

**Open:** The author's words, "I do want to see the key difference between them still in an artifact with 4". The main session
makes the artifact.

**Next:** Only once the main session says that the artifact is made, start item 11 of
[the plan](wp0.1202-dockview-trial.md):

1. Note the last commit that holds `spikes/wp0.1202/` (`git log -1 --format=%H -- spikes/wp0.1202`, or any later commit before
   the removal) and write it into *What was measured, and how to run it* of `records/design/dock-trial/report.md`, whose
   sentence on running either copy then describes a checkout of that commit.
2. Run `spikes/wp0.1202/trial.sh clean`, then `git rm -r spikes/wp0.1202`.
3. Change RSK-20 in `specification/09-risks.md`, ADR-004's table of alternatives, and the holds of RUL-p1150-22, RUL-0.1202-1,
   RUL-0.1202-3 and RUL-0.1202-4 to where each holds now. RUL-0.1202-4's row then names the clauses in place of *Open*.
4. Do the rest of item 11 and *Finishing* in `.claude/skills/np-implement/SKILL.md`, and write the pull request.
