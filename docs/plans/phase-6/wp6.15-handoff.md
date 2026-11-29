# WP6.15 hand-off

**Step.** Ship, §0 to §4: PR #423 resolved, preflight done, rebased on `main`; the review is next.

**Done.**

- Rebased the branch on `origin/main` (994e290, ten commits: the mirror workflows and code reviews 108 to 110;
  none touches `src/`). `duplicates.py`, `decisions.py` and `index_records.py` pass with nothing to write.
- Preflight: `CHANGELOG.md` carries `## [0.7.0-alpha.15]`; the Outcomes, the specification and `knowledge/` are
  committed.
- This commit: the hand-off.

**Measured.** Numbers only, the PR's: 212,466 unknowns, 9.02 s, 0.64 GiB, 21 GMRES iterations (item 3's Outcome).

**Decided.**

- The rebase rewrote the branch: the land is `lease 6c7ef71`. The PR's head moves, so the **Verification** head
  and base SHAs are written after the land, from `origin/main` (994e290) and the pushed head.
- The PR's `Measured` lines to carry into the Outcome (plan and implement, summed with the ship's):
  - Measured (plan): 1 session, 2 sub-agents, 1.1 agent hours, 3 touches; claude-fable-5-2 0.29 M out, 23 M cached,
    claude-opus-5-5 0.00 M out, 1 M cached
  - Measured (implement): 1 session, 2 sub-agents, 0.6 agent hours, 0 touches; claude-opus-5-5 0.08 M out, 12 M cached
  - Reading (agent-a8170a8d2a1083d87, first window): 8,949 words of project text before the first edit (instructions
    2,333; records 4,901; CLAUDE.md 1,715); code 1,994; commands 6,221; 13,274 tokens at the start, 83,782 at the edit
  - Reading (agent-a4cf71b87bbae6ce0, first window): 9,049 words (instructions 3,005; records 4,329; CLAUDE.md
    1,715); code 0; commands 317; 13,224 tokens at the start, 44,893 at the edit

**Open.** None.

**Next.** The reviewer runs on the landed head (main session: hunt, then `np-reviewer`). Then a fresh
ship helper goes on at `wp.md` §4 after the reply: write the PR's Verification head and base SHAs, fix small
findings through `WORKER`, delete this note, bring `docs/plans/current.md` and the Status lines to merged,
commit `docs: WP6.15 review recorded`, hand back `WAIT` with `land: yes`.
