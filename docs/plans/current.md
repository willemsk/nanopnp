# Current work

Updated 29 November 2026. Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped.

## In brief

**What changes.** The second 3D check is built and waits for its review. An uncharged pore's conductance, solved
on a 3D mesh with the iterative solver, lands within a fifth of a percent of the textbook formula on both meshes.
A short trial then solved the fluid flow in 3D with no change to the program: on the larger pore a whole solve
takes two minutes and 1.6 GB. A user notices nothing.

**Cost.** This package: about 1 session carried, 3 to 4 agent hours and 5 touches. The rest of the phase: about 6
sessions, 4 to 6 agent hours and 8 touches.

**What could go wrong.** A fault that shows only on the planned mesh is caught the night after its merge.

**Your call.** None until the ship: the review runs next. After it, whether the flow in 3D is built, on its price.

## Position

- Phases 1 to 5 **closed**, `v0.2.0` to `v0.6.0` ([Phase 5's report](phase-5/phase-5-workbench.md#end-of-phase-report)).
- **Phase 6 in flight** ([the plan](phase-6/phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.15 merged**,
  tagged to `v0.7.0-alpha.15`. **The kernel's design is ruled** (§8.2.62; [the design](../design/kernel.md)).
- **WP6.16, VER-17 in 3D and the flow's price, is reviewed and delivered**
  ([the plan](phase-6/wp6.16-ver-17-on-a-3d-mesh.md); [PR #640](https://github.com/willemsk/nanopnp/pull/640)):
  VER-84 at 0.194 % on `R/6` every push and `R/12` under `slow` (§8.2.66 BP1); the flow's price is open decision 23's,
  its prototype `prototype/wp6.16-flow-3d` at `a63c036`. It builds on WP6.14's mesh ([its plan](phase-6/wp6.14-the-pores-3d-mesh.md)) and WP6.15's solver
  ([its plan](phase-6/wp6.15-the-iterative-solver.md)). **By scope:** WP6.17, the installed packages; the close.
- **Next:** the author merges PR #640; the last commit takes `v0.7.0-alpha.16`. Then decide the flow in 3D (open decision 23) and plan WP6.17. REV-304 to REV-306 are fixed in it.

## Not to be re-decided

- **Process rules** are §8.4: the reading limit is 8,000 words (AZ18); the author picks the
  planning model at each plan (BF1, BF9). **A gate asks three platforms at a phase's close; a pull request tests
  Linux** (AY4; AZ8). **No touches target** (BL10).
- **The repository enforces a rule where it can** (BQ1). **Two doors: the author's sessions run the workflow, any
  other contributor sends code, tests and one note** (BQ2). **Up to three streams, one phase each, one package at a
  time** (BQ3). **Versions count releases in merge order, and the repository tags a merge** (BQ4, BQ11). **One file
  per review item** (BQ5). **The generated pages are built with the site, on Read the Docs** (BQ6). **The author
  alone merges and rules; `main` takes a pull request only when it is up to date** (BQ7). **New names cannot clash,
  and the land repairs what is left** (BQ9). **A conflict is repaired on the author's word** (BQ10).
- **A session may restructure code while the push gate passes, its nightly walks not asked** (BA7, BA14). **The more
  modular structure comes before a held number** (BL1).
- **A VER-62 miss is reverted or re-pinned by ruling** (G10).
- **No term names the backend or a dimension** (BL6). **The wind reads every drift** (BL5). **The log branch is a case
  key** (BL7; BM1 to BM3). **An installed package registers through one registrar** (BL8).
- **3D is in benchmarks alone, before the installed packages** (BL4, BL9; N4). **NUM-22's iterative solver comes
  before VER-17 in 3D** (BN1), **both blocks** (BO1). **The 3D pore runs coarse per push, planned nightly**
  (BP1).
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

- **The ruling on the flow in 3D, on WP6.16's price** (decision 23; BL4);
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
