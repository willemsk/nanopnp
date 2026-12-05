# WP7.17 hand-off

**Step.** Plan, third helper done (Opus 5.5 at high): the timing run read and its slots filled; one question with the
author. Lanes: "Lanes where they pay", by the author (RUL-p722-1); the plan's D12 says serial.

**Done.**

- `docs: WP7.17 hand-off, the first solves read and the charge's refusal asked`: [the plan](wp7.17-the-close.md)'s
  **[first solves]** slots filled (In brief's cost, D5's ladder, D7's projection, the grounding, the signs, the
  `bar` leg's `meshes=3`, `ratio=1.25`, a row's `clamp_activations`), its status and *Open questions*; this note.

**Measured.**

- `$G/first-solves.log` (`G=$(git rev-parse --absolute-git-dir)/wp7.17`): centre 669.8 s, 3.32 GiB; members 0 to 3
  302.0, 539.7, 596.4 and 77.4 s, 3.04 to 3.62 GiB; collect 0.8 s; generated 27.0 s, status 3.
- Projection 11,300 to 14,200 s, 3.1 to 3.9 machine hours, of six.
- 3,844 words in the plan, 1,647 outside *Grounding* and *Implementation details*, 788 in the latter.

**Decided.**

- The paper's signs are ours: each `PUBLISHED` factor's sign is +1 (the grounding's sign bullet).
- Point 2 (3 M, +10 mV) clamps the Na⁺ concentration correction 1,927 times; reported in its row, not asked.
- The refusal is `charge/protonation.py:_supplied` → `_residue_mismatch`: the paper's PQR frames name every
  protomer chain `P`, the trajectory's PDB A to L. Relabelled in order at each residue-number restart, frame 0 matches
  the PDB's 3,432 residues and its 12 protomer centroids within 1.5 Å (a scratch check, not kept). The program's
  per-frame registration would still refuse a wrong order.

**Open.** Handed back `ASK`, verbatim:

"The program's own pore shape cannot take the paper's charge files as they are. What does the close do at those five
points?" Options: "Relabel the paper's files (Recommended)"; "Teach the program to read them"; "Leave the five points
out".

**Next.** A fresh `np-plan` helper reads this note, [the plan](wp7.17-the-close.md) and the author's answer, then:

1. Records the answer as RUL-7.17-5 in `specification/history/wp7.17-the-close.md` and its `.holds.yaml`, as
   RUL-7.17-2 is written (question, options, the pick, against or with the recommendation).
2. Applies it to the plan. Relabel: D1's choice and *Implementation details*' `write_cases` say the bundle writes
   each frame's protomers as chains A to L, a new chain at each restart of the residue numbers, atoms, positions and
   charges unchanged; no further `RUN`. Teach: a work item for `charge/protonation.py` and §5.3.1's NOTE on
   `inputs.pqr`, with its Tier 1 test, and D12's lane arithmetic again. Leave out: drop the generated sweep from
   D1, item 2's `RUN` and the record's `generated`; the In brief and D7 lose about 4,300 s. It trims as many words
   as it adds outside *Grounding*, keeping the plan at 3,850 at most.
3. Does the old note's step 4: status **planned, not started**, the phase plan's WP7.17 entry `[Planned]`,
   `docs/plans/phase-7/current.md`, the self-check of `.claude/skills/np-plan/review.md`, the commit
   `docs: WP7.17 implementation plan`, the pull request `docs: plan WP7.17: the close of Phase 7`, and `DONE` with the
   manager's summary.
