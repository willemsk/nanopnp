# WP8.26 hand-off, plan draft

- **Step:** Plan, at *Putting the decisions to the author* of `np-plan/wp.md`. The draft holds a short *Execution
  brief*, `### Decisions` (D1 to D13) and `### Grounding`; every other section is still to write. Opus 5.5 at
  xhigh, to save Fable's quota; lanes serial, by the author.
- **Done:** `docs: WP8.26 plan draft` (this commit): the draft and this note.
- **Measured:** 2,337 words in the draft, 1,592 of them outside `### Grounding`, 1,387 in `### Decisions`
  (caps: about 3,500 and 1,500). Estimate for one package: about 3 sessions, 12 to 20 agent hours and about 6
  touches; a split adds about 1 session and 3 touches.
- **Decided:** By the plan and told in the round's brief: *Move*, *Focus picked* and Ctrl+Z are live (WP8.21,
  WP8.22), so ledger 4.2-1 and 4.2-7 close with a browser check each; smoothing is stage 4's Taubin on the
  selection; the snap to an axis is *Align r* and *Align z* (D5); the probe's density is the deposit's closed form
  in e nm⁻³ with residue shares that sum to it; the isolevel preview follows the written value, no draft; the
  deployed drawing stays off the queue with steps and *Cancel drawing*.
- **Open:**
  1. "WP8.26 is one step in the Phase 8 plan: Meso's outline editor gets a selection of several vertices,
     smoothing, snaps, a table of vertices and Zoom to, and Charge map gets a probe that names the residues adding
     charge at a point, plus four small fixes. Planned out, it needs thirteen decisions, and its plan runs past the
     length a plan is allowed (about 3,500 words, 1,500 outside the code facts). The workflow settles that by your
     ruling or by a split. Should it stay one package or become two? (Size, D1)"
  2. "The audit found that Meso's outline editor mixes the vertex tools (Insert, Delete, Undo, Redo) with Save edit
     and Discard edit in one row, and has no table of vertices. You ruled on 13 December that every audit finding
     is built, so a table now comes, which the Meso design round had left out. Where the tools and the table stand
     is not ruled. Where should they go? (Vertex tools and table, D6; WB-49)"
  3. "Charge map gets a probe: click a point of the map and the workbench says the charge density there and the
     residues that add most of it, all computed by the library. Today a click there only picks the one residue
     adding most, and Residues lists every charged residue with its charge. Where the probe's ranked residues show
     is not ruled. Where should they show? (The charge probe, D9)"
- **Next:** Read the draft, `docs/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md`. Record the three
  answers as RUL-8.26-1 to RUL-8.26-3 in `specification/history/wp8.26-mesos-outline-editor-and-charge-probe.md`
  with its `.holds.yaml` and the history index (`np-plan/rulings.md`), and set D1, D6 and D9 to what was ruled.
  An answer of two packages needs `/np-plan amend 8` first: hand back `BLOCKED` naming it. Otherwise follow
  `np-plan/write.md` from *Work items*: the In brief, the remaining sections, a new VER-117 (the library's
  `smooth_vertices`, `isolines`, `snap_to_lines`, `vertices_from_text` and `ResidueCharges.probe`, with Appendix
  A's row) and VER-107's new letters for the browser checks, WB-49's amendment and a WB row for D6 and D9, the
  design document's Outline and Charge map rows, the ledger's lines, `current.md`, the self-check, and
  `docs: WP8.26 implementation plan`.
