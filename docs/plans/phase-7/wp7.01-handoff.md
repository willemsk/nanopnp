# WP7.01 hand-off

**Step.** Implement, item 7 at its step 3: items 5 and 6 are ticked; item 7's steps 1 and 2 are done, and its two
runs are handed back as a `RUN`.

**Done.**

- `0a22270` feat: the fold's --update re-pins a walk on a dependency update (WP7.01 item 5)
- `83a1464` docs: tick WP7.01 item 5
- `a8f37c5` build: NumPy 2.5.5 (WP7.01 item 6)
- `c91bdd7` build: SciPy 1.18.1 (WP7.01 item 6)
- `646aa77` build: MDAnalysis 2.11.0, its mmCIF readers a new library fact (WP7.01 item 6)
- `49bad43` build: Shapely 2.2.0 (WP7.01 item 6)
- `1033595` docs: tick WP7.01 item 6
- `77d1ec8` fix: the nearest-solid guard reads Netgen's vertices, not its np field (WP7.01 item 7)
- This commit, `docs: WP7.01 hand-off, implement`.

**Measured.**

- Item 6, after each of the four updates, in the reference environment: `example-01` 1.650e-13 (`eof_m3_s`),
  `example-02-classical` ≤ 3.6e-16, `example-02-epnpns` ≤ 4.5e-16, each on its recorded mesh; the three walks and
  `test_library_behaviour.py` 18 to 22 s at `-n 4`.
- Item 7, step 1: `unit_square.GenerateMesh(quad_dominated=True, maxh=0.3)` gives `nodes` 8 wide on 6.2.2606
  (`[1 5 13 12 0 0 0 0]`) and 4 wide on 6.2.2608 (`[1 5 13 12]`, fields `nodes index type refine curved`); a
  triangle mesh on 6.2.2608 is 3 wide. The guard refuses the quads on both locks.

**Decided.**

- Item 5: `pin_drift` raises `FoldError` on an unknown walk or other quantities, and `fold(update=True)` checks the
  environment first; a held mesh's record beyond 10⁻⁸ stores the record's values without `--replace`.
- Item 6: MDAnalysis 2.11 maps `CIF` and `MMCIF` to its gemmi-backed `MMCIFParser` and `MMCIFReader`; the code
  reads mmCIF with gemmi itself and is unchanged. Item 8 rewords "which MDAnalysis 2.10 does not read" in §2.6's
  gemmi row (`specification/02-product-overview.md:72`) and stage 1's row
  (`specification/05-software-design/02-pipeline-stages.md:11`) as it moves the minimums.
- The recording tree is `/home/user/nanopnp/.git/wp7.01/tree`, detached at `77d1ec8`, its `uv.lock` NGSolve and
  Netgen 6.2.2608 and its own `.venv` synced.

**Open.** None.

**Next.** Read `.claude/workflow/helper.md`, `.claude/skills/np-implement/SKILL.md` and the plan's item 7, then
step 4 of *Implementation details*, item 7: read the `RUN`'s two logs, `/home/user/nanopnp/.git/wp7.01/before.log`
(it must pass: D5's first condition) and `after.log`, with the records in `/home/user/nanopnp/.git/wp7.01/records/`.
Then step 5: `cp /home/user/nanopnp/.git/wp7.01/tree/uv.lock /home/user/nanopnp/uv.lock`, `uv sync --all-extras`,
`uv run python tests/tier2/data/merge_number_stability.py --update /home/user/nanopnp/.git/wp7.01/records`.
