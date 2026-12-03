# WP7.08 hand-off

## Step

Plan, first helper: the draft is grounded on `4e19fd5`; D1, D2 and D4 are with the author.

## Done

- `docs: WP7.08 plan draft`: `wp7.08-the-entry-points.md`, whole but for the rulings, each section written for
  the recommended answers.

## Measured

- A pore drawn from a wall outline (`pnp`, classical, 1 M, 25 mV, 13 nm membrane, 50 nm reservoir): `G` of a
  cone of 2 to 3 nm is 0.286 % from `σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`, which a 2 nm cylinder misses by 30.1 %.
- A Gaussian ring of −2 e to `charge` at `maxh_nm` 1.0: `q_mesh_e` 6.8 × 10⁻⁵ from −2.
- The draft: 3,230 words; 727 in Grounding, 856 in Implementation details, 1,647 outside; 276 in the In brief.

## Decided

- Three questions: the stage's door is ruled (RUL-P7.1-2), and the reproduction follows REV-6.17-3. Eight
  decisions: three doors and a reproduction.
- Close calls for the report: the cylinder keeps `CylinderPore`'s drawing (§5.2.2's NOTE). A form's and a
  stage's registration are in the run's key and not the solve's: a run after a package with a stage is
  installed takes a new run directory and reuses every artefact. `radius_nm` stays required for every shape.
  `Pore` takes the first serialiser in `src/`. The case schema stays `v0.8`: check §5.3.1's rule.
- The finishing commit owes, beyond *Finishing*: RUL-7.08-1 to RUL-7.08-3; VER-94's row, NOTE and traceability
  rows; §5.3.1's NOTE on `geometry.pore`; §5.5; VER-35 or QR-08 for the reproduction; the Phase 7 plan's WP7.08
  entry, open decision 12 and verification row. No pull request yet.

## Open

1. "What must an outside package hand over to add a pore shape? Today the one idealised pore, a cylinder, is
   drawn inside the program; you ruled that a package may add a shape (RUL-P7.1-2) and left what it hands over
   to this plan. The outline is the narrower choice, the whole drawing the more general." Options: "The wall's
   outline (Recommended)"; "The whole drawing"; "Both doors now".
2. "Where does a case file put the numbers of an outside pore shape? Today the pore block holds a shape and one
   radius; a cone needs a second radius, and no key holds a number that only one shape reads." Options: "A
   parameters block (Recommended)"; "Keys of the pore itself".
3. "How should a run record that it used a charge form from an outside package? Today a case names a field
   file and the file names its form, so the run records the form's name and not its package (REV-6.17-1). The
   phase plan and your ruling fit both readings." Options: "Recorded from the field file (Recommended)"; "A
   form written in the case".

## Next

Read the draft, then `.claude/skills/np-plan/rulings.md`; record the answers. A recommended answer keeps the
draft. Otherwise:

- 1, "The whole drawing": the door takes a function returning the glued `netgen.occ` shape; `wall_of`,
  `outline_region` and `wall_nm` go; `record.shape()` calls the registry, so a region file needs its package
  (D3, §5.3.1, IF-02's NOTE); the region key takes the registration's summary, as `mesh/generate.py` does; D1
  loses QR-13. "Both doors now": the draft, with this as a second door and a second shape in VER-94 (a).
- 2, "Keys of the pore itself": `Pore` admits extra numeric keys, `radius_nm` the cylinder's own; the
  serialiser goes. Ground again `io/case_paths.py:field_at`, `case_json_schema` and `validation/case_leaves.py`.
- 3, "A form written in the case": ground `io/case.py:SuppliedArtefact` and `charge/stage.py:read_fields`; add
  its decision, item and case of VER-94 (b); if the caps fail, split the package.

Then finish by `np-plan/wp.md`'s *Finishing*: `docs: WP7.08 implementation plan`, and the pull request
`docs: plan WP7.08: The entry points`.
