# Current work

Updated 29 November 2026. Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped.

## In brief

**What changes.** The iterative solver the specification requires before any 3D work is built and reviewed; it waits for your merge. On the 3D pore's mesh one step takes 9 seconds and 0.64 GB, against the direct solver's 47 seconds and
6 GB: the marks of 10 seconds and 4 GB are met, the answers alike to 3 parts in 10 billion. A user notices nothing.

**Cost.** This package: about 1 session carried, 3 to 4 agent hours and 4 touches. The rest of the phase: about 9
sessions, 7 to 12 agent hours and 13 times you act.

**What could go wrong.** A slower runner may come closer to the 10-second mark once the 3D benchmark runs on every
push. The flow's part is checked in 2D alone.

**Your call.** Merge the package once CI is green; one open item, a test that bounds the solver's iteration count, may be pulled in first.

## Position

- Phases 1 to 5 **closed**, `v0.2.0` to `v0.6.0` ([Phase 5's report](phase-5/phase-5-workbench.md#end-of-phase-report)).
- **Phase 6 in flight** ([the plan](phase-6/phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.14 merged**,
  tagged to `v0.7.0-alpha.14`; **WP6.15 reviewed, tagged `v0.7.0-alpha.15` after its merge**. **The kernel's design is ruled** (§8.2.62; [the design](../design/kernel.md)).
- **WP6.15, NUM-22's iterative solver, is delivered** ([the plan](phase-6/wp6.15-the-iterative-solver.md);
  [PR #423](https://github.com/willemsk/nanopnp/pull/423)): both blocks (§8.2.65 BO1), NUM-22 amended; one step on
  the 3D pore's mesh in 0.64 GiB and 9.02 s, the marks met. It builds on WP6.14's mesh and marks
  ([its plan](phase-6/wp6.14-the-pores-3d-mesh.md); BN1). **By scope:** WP6.16, VER-17 in 3D; WP6.17, the
  installed packages; the close.
- **Next:** the author merges PR #423; then `/np-ship wp 6.15` pushes the tag. Then WP6.16, VER-17 in 3D.

## Not to be re-decided

- **Process rules** are §8.4: two lanes at most (S15); the reading limit is 8,000 words (AZ18); the author picks the
  planning model at each plan (BF1, BF9). **A gate asks three platforms at a phase's close; a pull request tests
  Linux** (AY4; AZ8). **No touches target** (BL10).
- **A session may restructure code while the push gate passes, its nightly walks not asked** (BA7, BA14). **The more
  modular structure comes before a held number** (BL1).
- **A VER-62 miss is reverted or re-pinned by ruling** (G10).
- **No term names the backend or a dimension** (BL6). **The wind reads every drift** (BL5). **The log branch is a case
  key** (BL7; BM1 to BM3). **An installed package registers through one registrar** (BL8).
- **3D is in benchmarks alone, before the installed packages** (BL4, BL9; N4). **NUM-22's iterative solver comes
  before VER-17 in 3D** (BN1), **both blocks** (BO1).
- **The schema and `nanopnp.PUBLIC` may change until v1.0** (F4); **from v1.0 the case file and the run record are
  converted** (BC20).
- **The front end is NiceGUI, tried on its hardest view before the rebuild** (AF4; BC13); **the workbench's layout
  is its design document's** (BC16).
- **The phases are kernel, library, workbench with the composer's tool, mutator, sketcher, analyte forces,
  validation** (BC1, BC6, BC7; BA1, BA5). **One comparison with the paper at Phase 7's close gates nothing** (BC8).
- **The channel axis's two limits stay** (BE1). **Six guard numbers are held on Linux alone** (BI1, BI2).
- **An orchestrator carries a package; the three commands stay** (BC10; BD2). **The continuation trial adopts its
  path on a full pass of marks registered first** (BC24).

## Somebody else's

- **The ruling on the flow in 3D after its trial** (WP6.16; BL4);
  **the boundary conditions of unequal reservoirs** (BC21); **the paper's figure data**, by Phase 7's close (D6; BC8);
  **verdicts at each design round and on the kit's trial** (AJ8; BC13); **whether shapes replace the sketcher**, at
  Phase 10's round (BC14).
- E1's ensemble legs; Read the Docs; `$NANOPNP_REFERENCE_DATA` on the nightly runner; the redraw's GPU run
  (REV-258); rulings on a cycle (H6) or drift (I4).
- **OPN-04**, the mutation list; **OPN-08**, v1.0's contents (BA6); the customised PDB2PQR (BA9); the PlyAB files
  (OPN-03); a second pore's data (BC19); QR-10's observer (AW2).

## On demand

- **Specification:** `SPECIFICATION.md`; `docs/project/decisions.md`. **Amendments:** `phase-6/phase-6-record.md`.
- **Workflow:** `.claude/workflow/core.md`, `.claude/skills/np-*/`.
- **Workbench:** `docs/design/workbench.md`.
- **Code:** `docs/project/architecture-survey.md`; `docs/project/ground-up-review.md`.

## Handoff Rules

Planning or finishing a package replaces the position and live dependencies. At most 700 words;
an In brief of at most 250 (no backticks or identifiers) ending in **Your call**. Measurements
stay in their records.
