# WP8.09 hand-off

**Step**: plan. The draft is committed with `### Decisions`, `### Grounding` and a drafted `### Implementation
details`; three decisions are with the author.

**Done**

- `5f3758e` docs: WP8.09 plan draft

**Measured**

- The draft's words: 2,469; outside `### Grounding` and `### Implementation details` 992 of at most 1,650;
  `### Grounding` 1,134; `### Implementation details` 343 of at most 1,100.
- The fixture's lattice under a square-root colour scale on the 99th percentile: 61 % of the charged cells draw
  under a tenth of the scale (linear: 80 %; linear on the 90th: 65 %).

**Decided**

- Lanes where they pay, by the author at the plan's start. The draft's model: Fable 5.2 at high.
- Three questions of five candidates. The charge map's default share is not asked: no percentile moves the
  numbers above much, so D9 keeps the ruled 99th and puts a pair of cards to the author on the digest. The solver
  is decided under the author's ruling of 8 December (D8).
- One shared pair of views with a `shown` write (D3), not a map per tool: a new map would open as a tab of the
  active area, over the molecule.
- WP8.08 is on `main` at `8176eaa`; `docs/plans/phase-8/current.md` still says pull request 816 waits.

**Open**

1. "Where should Meso's lists of residues stand in the rebuilt workbench?" (D6): a table under the molecule
   (recommended), a folded table in the form, or a tab behind the map.
2. "What should the charge overlay draw while One subunit is on?" (D10): nothing, said in the form
   (recommended), the whole ring's charge with a line saying so, or the subunit's own wedge.
3. "Which of Meso's checks should the workbench say in its own words?" (D11): the outline's six (recommended), the
   outline's and the charge's, or none now.

Not verified, and no fact of the plan: which half MolViewSpec's `clip` plane keeps; whether Mol* cuts one surface
by two planes (question 2's third option); Meso's walk on the whole chains, where WP8.08 measured the protonation
alone, 86 s.

**Next**

Read `.claude/skills/np-plan/write.md`, `rulings.md`, `self-check.md` and `summary.md`, and
`.claude/workflow/in-brief.md` and `lanes.md`. Then, in `docs/plans/phase-8/wp8.09-meso.md`:

1. Record the answers as RUL-8.09-1 to RUL-8.09-3 in a new `specification/history/wp8.09-meso.md` with its
   `wp8.09-meso.holds.yaml`, each with a `WB-` row from WB-93 in `docs/design/workbench.md`; rewrite D6, D10 and
   D11 as ruled. An answer that picks the third area keeps `ViewRef.beside`'s line of *Implementation details*;
   another drops it and names where the table stands.
2. Finish *Implementation details*: each tool's form, the checks' table where D11 words them, the states file.
3. Write the In brief, the work items, *Verification* (VER-107, new, in
   `specification/07-verification/02-tier-1.md`, with Appendix A's IF-09 row and paragraph, and QR-16's NOTE, the
   vertex closed), *Out of scope* and *Open questions*. Set the status line and drop the draft's two sentences.
4. Add REV-8.05-2's `**Placed**` line and its front matter's ruling for D8.
5. Judge the lanes by `lanes.md` and write D15.
6. Replace the In brief and the Position's last lines of `docs/plans/phase-8/current.md`.
7. Run the self-check, then `uv run .claude/scripts/decisions.py --check`; commit
   `docs: WP8.09 implementation plan`; write the pull request's title and body to `np-pr-title` and `np-pr.md`
   under `$(git rev-parse --git-common-dir)`; hand back `DONE` with the manager's summary.
