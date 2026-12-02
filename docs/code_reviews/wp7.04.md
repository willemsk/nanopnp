# Code review wp7.04: the fields

2026-12-02 · PR #692, head `0ee6d66` on base `3548edf` · scope: the package's diff, `git diff 3548edf...0ee6d66`
(23 files), against the plan [`docs/plans/phase-7/wp7.04-the-fields.md`](../plans/phase-7/wp7.04-the-fields.md),
VER-91, FR-30, FR-32, §3.1's NOTE on a field read between its nodes, §5.3.3's NOTE on the solved-fields file, IF-07's
NOTE, §8.2.50 AZ2 and AZ5, RUL-7.04-1, REV-270, REV-7.04-1 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high
effort, with the session's `/code-review` hunt (7 findings) as input · status: completed.

Tests run: `test_field_read`, `test_analysis`, `test_figures`, `test_gui_render`, `test_field_export` and
`test_charge_deposit`, all in `tests/tier1`, 76 passed after the fixes. No `gate.sh run`, `--nightly`, walk, benchmark
or sweep. The Tier 2 test of example 01 was not run. Line numbers are from the reviewed head.

## Findings

1 to 7 are the hunt's findings, in its order. This review adds no finding of its own: what it checked is under
*Checked and found true*.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/analysis.py:361`, `:350`, `:448` | Axis 2 (§3.1's NOTE: a value read between nodes "may leave the range of its nodal values … and SHALL NOT be clipped"; §8.2.45 AU2: viridis and the diverging map stay the defaults). `_scale` and `_palette` treated any read range that crossed zero as signed. A concentration with non-negative nodes that dips below zero between them therefore drew on a zero-centred diverging map, with half its colours unused. Measured on a two-cell field (nodes 0 and 1, the read down to −0.124): the head drew `diverging_r` on (−0.658, 0.658). Confirmed | Fixed (`e6751a5`): a scale is signed, and its map diverging, only where both the values read and the field's nodal range cross zero. `pair_maps` takes the nodal range over both runs. The same field now draws viridis on (−0.124, 0.926), with the dip inside the scale and nothing clipped. A typed range still decides by its own sign |
| 2 | Nit | `src/nanopnp/post/fields.py:418` | Axis 3 (memory of a read). `Located` kept each set's `(n, k)` basis, 6 or 10 columns, where the old read kept 3 weights. The hunt's "more than 10x" is not what the code does: the table is 2x the old one at order 2 and 3.3x at order 3. Even so, `field_difference` on two P3 runs at 10⁶ cells held about 320 MB of tables. Confirmed as a doubt | Fixed (`e6751a5`): the table keeps each point's owner and its three barycentric coordinates, and `read` builds the basis per quantity. The reads stay bit-equal to `field_at` (VER-91 (d)). 10⁶ points located and read in 0.9 s on one thread |
| 3 | Nit | `tests/tier1/test_field_read.py:304` | Axis 1 (§8.2.13 N1). The nine-triangle test checks how `plot_field` shades a ten-node cell. That is a drawing. The plan's *Verification* leaves "the nine-triangle shading" to "the code and review (§8.2.13 N1)", and VER-91 names no part for it. The hunt is right that its equal-area check passes wrong pairings | Test dropped (`270f85a`), so the weak check is gone. The split was checked by hand. With corner 0 at (0, 0), 1 at (3, 0) and 2 at (0, 3), the nodes 3 to 9 sit at (1, 0), (2, 0), (2, 1), (1, 2), (0, 2), (0, 1) and (1, 1). `_SPLIT_10` then gives the six upward and three downward lattice triangles, each counter-clockwise: a tiling |
| 4 | Nit | `src/nanopnp/post/fields.py:785`, `:133` | Axis 2 (§5.3.3's NOTE: a file the reader refuses is written again). The reader is new in this diff, so the finding is not pre-existing. It checked the array names against the header but not their shapes. A file with the right names but too few values, or cells past its points, raised `IndexError` at the first read. `AnalysisModel.fields` does not catch `IndexError`, so the error reached the page instead of the file being written again. Confirmed | Fixed (`e6751a5`): `SolutionFields` now refuses cells that name a node outside their set and a field that lacks one value per node. The reader re-raises that refusal as `InvalidValueError` naming the file, so the workbench treats the file as not written and writes it again |
| 5 | Nit | `src/nanopnp/post/fields.py:720` | Axis 2 (§5.3.3's NOTE; D5). The partial file had a fixed name, `<run>/fields.partial.npz`. Two writers of one run, the workbench's child and a user's `write_fields`, could each move the other's partial file, and the second `replace` then raised `FileNotFoundError`. A write that failed also left the partial file beside the run record. Confirmed | Fixed (`e6751a5`): each write uses its own hidden partial name, `.fields.<uuid>.partial.npz`, and removes it on any exception. A child killed outright (SIGKILL) can still leave a hidden partial file. No reader opens it |
| 6 | Nit | `tests/tier1/test_analysis.py:249` | Axis 1 (`CLAUDE.md`, *Testing*: a requirement identifier goes in a test's name only where the requirement is physics, numerics or a core mechanism). The diff gave this test a new name that cites FR-32, the project folder, for a read between nodes. Confirmed. The neighbouring `test_fr32_*` names are outside the diff and keep their identifier | Fixed (`e6751a5`): renamed `test_a_quadratic_differenced_against_zero_reads_as_itself_between_the_nodes`. FR-32's traceability row cites the test by its content, which does not change |
| 7 | Nit | `knowledge/06-numerics-fem/a-field-is-read-between-its-nodes-by-its-cells-basis.md:47`, `:56`, `:64` | Axis 1 (`CLAUDE.md`, *Durable learnings*; the provenance concept's `verified` list). Four measured claims had no mark: the 1.6 × 10⁻³ miss, the 2.6 × 10⁻³ miss, the node counts and the 1.2 s timing. The front matter also had no `verified` list for the tests that the claims name. Confirmed | Fixed (`e6751a5`): both misses are `[verified]` against the plan's *Grounding* D4 and D7, and the bound the test holds the first to is `[tested: …]`. The review recounted the node counts (273 and 208 nodes at order 2, 595 and 439 at order 3) and re-timed the read at 0.9 s; the 1.2 s came from the hand-off, which the land removes, so the concept now gives 0.9 s. The four tests are in `verified` |

The drop commit is `270f85a` (`test: drop tests outside the test scope`). The fix commit is `e6751a5`
(`fix: close the review gaps in the fields' read, file and maps`). This report is its own commit. Every other new
test is in scope:

- VER-91 (a) to (f) are the read's numerics.
- The refusal of fields that state no order, or order 3 on six-node cells, is the gate VER-91 (f) names. Without it
  a cubic is read by six nodes, or `ln c` as `c`.
- The Tier 2 test holds the read to the backend.

## Checked and found true

- **The basis (D2, D4; RUL-7.04-1).**
  - Each of the six quadratic functions is 1 at its own node and 0 at the others; likewise each of the ten cubic
    functions. Node 3 at λ = (2/3, 1/3, 0) gives (9/2)·(2/9)·1 = 1, and the centroid gives 27/27.
  - `_parents` solves `p − v0 = λ1 e1 + λ2 e2` by Cramer's rule with the cross product's sign as written.
  - `p3_nodes` puts an edge's first node at a third of the way from its lower-numbered vertex. It reverses the pair
    where the cell's edge runs from the higher vertex, so the column order is the one `SolutionFields` documents.
  - Cells are straight-sided (Grounding D2), so barycentric coordinates on the corners are the reference cell's.
- **The logarithmic branch (NUM-02).**
  - The nodes hold `s·exp(ln c)`, and the read returns `exp(Σ φₖ ln(s cₖ)) = s·exp(Σ φₖ ln cₖ)` because the basis
    sums to 1.
  - The `tiny` floor matters only where a nodal value has underflowed to zero.
  - The primitive branch is not clipped (§3.1's NOTE).
- **The layout.** `sampled_fields(own_nodes=True)` lays out each set for its own fields' highest order. A whole-domain
  field of order 2 beside a fluid field of order 3 keeps six-node cells on Ω (VER-91 (f)). `export_fields` keeps the
  P2 nodes at every order, as IF-07's NOTE and REV-7.04-1 say.
- **The file (AZ5; §5.3.3's NOTE).** The header holds each field's domain, order and branch, the bulk values and the
  wall's extent, written by `canonical` and read back through `decode_floats`. The reader refuses a file with no
  header, or of another schema, naming the file and `nanopnp/solved-fields/v0.8`. `AnalysisModel.fields` reads
  `<run>/fields.npz`, so a refused file, or one from another solve, reads as not written. The walk writes none.
- **The tests can fail.**
  - Each VER-91 part has a control that misses by more than 10⁻⁶: (b) reads `ln c` as `c`, and (f) reads the cubic
    at the P2 nodes.
  - The Tier 2 oracle evaluates at cell centroids, where no node lies, so a wrong basis or a lost `exp` shows there.
  - The tolerances are the clause's, 10⁻¹² and 10⁻¹⁰.
- **Constraints.**
  - `mesh/locate.py` and `post/fields.py` import no backend, and `mesh/__init__.py` imports nothing.
  - The move of `locate_points` adds no layering edge: `post → mesh` and `charge → mesh` are rows already.
  - `physics/` gains nothing (QR-13), and no form, flux, measure or quadrature changes.
  - `Registrar.API_VERSION` stays.

## Not assessed

- The Tier 2 test `test_ver91_a_field_read_between_its_nodes_is_the_solvers_own_value`, which the land runs. The
  review's change to `Located` is held bit-equal to `field_at` by VER-91 (d) at Tier 1.
- The workbench's maps in a browser: finding 1's palette was checked on `FieldMap`, not seen drawn.
