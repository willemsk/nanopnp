# Code review wp7.08: the entry points

2026-12-03 · PR #710, head `e7fdb45` on base `9f77d6d` · scope: the package's diff, `git diff 9f77d6d...e7fdb45`
(44 files), against the plan
[`docs/plans/phase-7/wp7.08-the-entry-points.md`](../plans/phase-7/wp7.08-the-entry-points.md),
FR-09, FR-25, FR-27, QR-08, QR-14, IF-05, VER-36, VER-62, VER-71, VER-85, VER-94, RUL-7.08-1 to RUL-7.08-4,
REV-6.17-1, REV-6.17-3 and §8.2.13 N1, with `d584d03`'s amendment of §5.5's NOTE checked against §5.3.3 · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (8 findings) as input · status:
completed.

Tests run after the fixes: `test_extensions`, `test_pore_shapes`, `test_charge_forms`, `test_manifest`, `test_run`,
`test_stages`, `test_cli`, `test_region`, `test_idealised_pore`, `test_layering`, `test_backend_guard`,
`test_source_conventions`, `test_case_bytes_round_trip`, `test_variables`, `test_case_leaves` and `test_error_base`,
all in `tests/tier1`: 276 passed; after the drops the three changed files, 49 passed. The commit hook ran Tier 1 at each commit. No `gate.sh run`, `--nightly`,
benchmark or sweep: `tests/tier2/test_installed_package.py` (VER-94) was not run. Line numbers are from the
reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order; 9 to 12 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/reproduce.py:491` | Axes 2 and 3 (QR-08; §5.5's NOTE as `d584d03` amends it). With any extension moved, `reproduce` dropped the hash drift of every stage. The NOTE excuses only the artefacts the record keys. An installed stage's record keys nothing but its own artefact (`FunctionStage.key`: its code digest and its inputs), so a version bump of an installed stage hid a region, mesh or solve that drifted for another reason. Confirmed | Fixed (`f1ee0ee`). `_keyed_by` takes, for each moved record, the first stage whose key holds it: `region` for `pore_shape`, `mesh` for `mesher`, `charge` for `charge_form`, the stage itself for `stage`, and `solve` for every other kind (§5.3.3). It adds each stage that reads one of these, in walk order. Only those stages' hash drifts are excused, and `Reproduction.unchecked` names them. Test added: `test_qr08_a_moved_extension_excuses_only_the_hashes_its_record_keys`. §5.5's NOTE, the guide and the changelog say the same |
| 2 | Important | `src/nanopnp/geometry/shapes.py:109` | Axes 2 and 3 (§5.3.1's NOTE on `geometry.pore`: a wall that crosses itself SHALL be refused). The hunt's bow-tie is refused already: OCC glues it into two `electrolyte` faces, and `faces_of_edges` refuses that. So were 129 random walls that cross themselves. Three walls were accepted, though, and each gives a plausible wrong region. (a) A wall that runs back along itself, `[(2, −5), (3, 0), (2.5, −2.5), (2, 5)]`, glues into four faces and names the doubled-back slit inside the membrane `membrane_outer`. (b) A wall with a repeated point. (c) A wall that runs along a mouth and back. Confirmed in this degenerate form | Fixed (`f1ee0ee`). `wall_of` refuses an outline whose lumen or membrane polygon crosses, touches or runs back along itself, naming the point. It agrees with an independent crossing test on 3,000 random walls, and takes 0.6 s on a 1,000-point wall. Case (a) joins `test_fr09_an_outline_that_is_no_wall_is_refused` |
| 3 | Nit | `docs/guide/case-files.md:77` | Axis 1. The guide says `cylinder` is the default, but `Pore.shape` has no default. Confirmed | Fixed (`f1ee0ee`): "`cylinder` or an installed one" |
| 4 | Nit | `src/nanopnp/cli/running.py:67` | Axis 2 (D5; FR-27). `nanopnp stage --list` listed only the pipeline's stages. `Session.stages` lists the installed ones, and `nanopnp stage <installed> case` runs one. Confirmed | Fixed (`f1ee0ee`): it lists `walked()` after `descriptions()`. With no package installed it imports nothing new, and `test_ver32_stage_list_imports_no_stage_module` passes |
| 5 | Nit | `src/nanopnp/pipeline/registrar.py:101` | Axis 3 (RUL-7.08-2). A shape could declare `numbers`, `copy`, `json` or `model_fields`. `value_at`'s `getattr` then reads the class attribute, not the case's number (probed: `getattr(pore, "copy")` is a method). Confirmed | Fixed (`f1ee0ee`): `_shape_parameters` refuses `shape` and any name `Pore` holds as an attribute. `radius_nm` stays admitted: pydantic keeps no field as a class attribute |
| 6 | Nit | `src/nanopnp/api/reproduce.py:297` | Axis 1 (QR-12). A manifest entry with no `kind` or `name` raised a bare `KeyError`. Confirmed | Fixed (`f1ee0ee`): it raises a `ReproductionError` that names the entry |
| 7 | Nit | `src/nanopnp/io/variables.py:215` | Axis 2. The claim: a `physics.solid_permittivities` key with a unit suffix would need a dimensioned expression | Refuted. Plan item 1 decides the suffix rule for every member of a mapping. The only other numeric mapping is `physics.solid_permittivities`, whose keys `pipeline/checks.py:892` holds to the material vocabulary. No material name ends in `_e`, `_K`, `_M`, `_V`, `_nm`, `_ns` or `_C_m2` |
| 8 | Nit | `src/nanopnp/geometry/pore.py:183`, `:263`; `src/nanopnp/gui/web/plane.py:573` | Axis 1. (a) `IdealisedRegionRecord.shape` documents `name_mouths`, but a drawing keeps its own names; no caller passes `False`. (b) For a drawing, `outlines_nm` takes the lumen face's loop, and `_part_line` draws `pore_nm[1:-1]` as the wall. A drawing whose mouth is curved, which the naming table admits as `interface`, puts the mouth's samples into the workbench's `wall` line. Display only: no key or number reads it. Confirmed | (a) Fixed (`f1ee0ee`): the docstring says a drawing keeps the names its package gave. (b) Left to the author, who pulled it in as [REV-7.08-1](../project/review/REV-7.08-1.md); fixed (`c87c488`): `RegionOutlines.wall_nm` holds an idealised pore's wall as lines, a drawing's from its edges named `wall` chained by `edge_lines`, and the workbench's picked `wall` draws them. Test added: `test_fr09_a_drawn_pores_curved_mouth_is_not_drawn_as_its_wall` |
| 9 | Important | `specification/05-software-design/03-3-provenance-manifest.md:13`, `:22` | Axis 2 (FR-25; D5). §5.3.3 said that the manifest's `extensions` lists what the case selects, that "the same list keys the run's solve", and that a case that selects none has no `extensions` key and no key of its run moves. D5 lists each installed stage walked, which keys the run directory and not the solve, so a run with an installed stage and no selected extension has the key and a moved run key. The delivered behaviour is D5's; the clause was not amended. Confirmed | Fixed (`f1ee0ee`): the Inputs row lists installed stages, of kind `stage`, as keying the run directory and not the solve; the directory sentence reads "where it lists one" |
| 10 | Nit | `src/nanopnp/pipeline/run.py:1063` | Axis 2 (§5.3.3: the list is "sorted by kind and name"). `_manifest` appended installed stages after the case's sorted registrations, so a `steric_model` (or `stabilisation`) sorted before a `stage` it should follow. Run keys are unaffected: no stored run has an installed stage. Confirmed | Fixed (`f1ee0ee`): `_extension_records` sorts the joined list by kind and name |
| 11 | Nit | `specification/05-software-design/03-2-artefacts.md:133` | Axis 2 (QR-08). The reproduction NOTE compared "each reached stage's key exactly", which contradicted §5.5's amended exception. Confirmed | Fixed (`564df4b`): the NOTE excepts the stages whose keys hold a moved record, and those that read them, pointing to §5.5 |
| 12 | Nit | `tests/tier1/test_pore_shapes.py`, `test_charge_forms.py`, `test_extensions.py` | Axis 1 (§8.2.13 N1: a refusal is tested only where it is a numerical or physical gate; schema field lists and wiring are out). Several tests guard no silent failure, because each failure they would catch is loud. `test_ver71_a_shapes_keys_read_back_from_a_dump`. `test_ver71_an_unregistered_shape_is_refused_and_a_case_with_no_pore_is_checked`: stage 5's `PORE_SHAPES.get` refuses too, and a case with no pore is walked by every structure test. `test_ver62_a_cylinders_region_record_holds_no_wall`: the region key is held elsewhere, and the file's `wall_nm` keys nothing. `test_fr27_a_supplied_charge_names_exactly_one_source`. `test_fr25_a_document_naming_a_library_form_is_read`. The `bad-name`, `variadic` and `unknown-input` cases of the stage door's refusals. Confirmed | Fixed (`6eba686`, `test: drop tests outside the test scope`). The stage door keeps its refusal of a pipeline stage's name, since an installed `mesh` would stand in for the pipeline's in every walk. The plan's *Verification* rows still list the dropped ones, as delivered |

The fix commits are `f1ee0ee` (`fix: close the review gaps in WP7.08's reproduction, outline gate and records`) and
`564df4b` (`fix: close the review gaps in §5.3.2's reproduction NOTE`). The drop commit is `6eba686`. This report is
its own commit.

## `d584d03`'s amendment against §5.3.3

The amendment says that, with an extension of another version or digest, a reproduction does not compare the
artefacts' hashes, because the record keys them, and that the numbers decide. Against §5.3.3:

- **It holds for a case-selected extension.** §5.3.3 puts each selected registration, with its version and
  digest, into the solve's key; `ResolvedCase.provenance` writes it, and `solve_provenance` keeps it. A mesher's
  record enters the generated mesh's recipe (`mesh/generate.py:177`). D3 enters a drawing's registration into the
  region's key. So the hashes of those stages and every stage after them move by construction, and the exact
  comparison could only fail. The quantities, the charge group and the solve's field norms are still compared
  within the tolerance, so "the numbers decide" is true wherever the record reached the solve.
- **It did not hold for an installed stage**, the code's main case in VER-94 (e). The version keys no artefact
  of an installed stage. Its digest keys its own artefact alone. Yet the code dropped every stage's drift (finding
  1).
- **§5.3.3 contradicted the stage's manifest entry** (finding 9), and §5.3.2's reproduction NOTE contradicted the
  amendment (finding 11).

After the fixes, the four texts agree: the code, §5.5's NOTE, §5.3.2's NOTE and §5.3.3. The excuse covers the
stages whose keys hold a moved record, and the stages that read them. VER-94 (e) still exits 0 under the
scoped excuse: the cone's `case` and `materials` hold no record, and their hashes do not move with the version.
That is reasoned, not run (Tier 2 is a benchmark here).

## Checked and found true

- **The keys (VER-36, VER-62).**
  - The cylinder's case hash `951c358f…` and region key `05dc7d9c…` are asserted. `Pore`'s serializer drops an
    unset `radius_nm`, and `_wall` returns None for the cylinder, so neither key gains a field.
  - `CaseArtefact` deletes a null `inputs.charge.form`, and examples 02 and 03 keep their hashes (asserted).
- **The outline (FR-09).**
  - `outline_region` closes the wall with the axis into the lumen, and with `r = R` into the membrane, the
    cylinder's membrane rectangle generalised. Both polygons are oriented by their shoelace sign.
  - The reservoirs are `CylinderPore`'s quarter discs, moved into `reservoir_faces` verbatim.
  - The naming table names each edge: lumen to membrane `wall`, reservoir to membrane `membrane`, mouths
    `interface`, `r = 0` `axis`, `r = R` `membrane_outer`. So PHY-02's distance sources and PHY-09's `σ_s` reach
    the wall and exclude the membrane's faces, as §5.3.1 says.
  - `wall_of` snaps the ends to `±h/2` within `TOL_NM`. The record keeps the wall, and the region key holds it.
- **The drawing.** `drawn_region` checks the four faces and every edge's name against the same table, and needs
  one `wall`. A stored record drawn again is refused at 10⁻⁹ on areas or at any change in edge count. Its key
  holds the registration's summary.
- **VER-94's oracle.**
  - `G = σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹` adds a truncated cone's resistance `h/(πσab)` to Hall's access
    resistance `1/(4σa)` at each mouth, as VER-17's form does for `a = b`.
  - The 2 % tolerance is VER-17's. A 2 nm cylinder misses by 30 %, so the test cannot pass on the cylinder.
- **The charge form (IF-05; RUL-7.08-3).**
  - `case_field` builds the document a file would hold and evaluates it through `load_grid`. Stage 7 applies the
    `1/(2πr)` projection to `areal_charge_density` alone, as before.
  - The fixture ring is `q/(πw²)·exp(−ρ²/w²)`, whose `(r, z)` integral is `q`, so `q_mesh_e` against −2 checks
    the projection once.
  - A document naming an installed form is refused through `load_document`, the one reader both callers take.
- **The stage (D5).**
  - `function_stage` holds the four checks for both doors.
  - `walked()` reaches `selected_stages`, the three `_Walk` constructions and the forecast's order.
  - `ResolvedCase.extensions` holds no stage, so no solve key moves.
- **Constraints.** No `gmsh` import (CON-10) and no dependency (CON-12) is added. `physics/` is unchanged (QR-13).
  `test_layering` and `test_backend_guard` pass. `API_VERSION` stays 0 (RUL-7.07-3), and the changelog lists the
  four doors and the two widenings.
- **The variables.** A shape's key and a form's parameter read their unit from their suffix, else they are pure
  numbers. An expression in volts at a `_nm` key is refused. The tests hold both.

## Not assessed

- VER-94 itself (`tests/tier2/test_installed_package.py`): not run here, by the review's brief. The land
  runs it.
- The workbench in a browser.
- Tier 2 and the rest of Tier 1, which the land runs.
