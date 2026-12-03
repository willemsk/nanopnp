# WP7.08 hand-off

## Step

Implement, at the compaction checkpoint, item 4: items 1 to 3 are committed and ticked, and item 4 ticks itself in
this note's commit. No pull request is open for the package yet; the branch restarted from `origin/main`.

## Done

- `d4e2a14` feat: a pore shape's keys and its outline (WP7.08 items 1 and 2)
- `18096fb` docs: tick WP7.08 items 1 and 2
- `5df5380` feat: a pore shape handed over as a whole drawing (WP7.08 item 3)
- `751daf9` docs: tick WP7.08 item 3

## Measured

- The commit hook's Tier 1 run on item 3's tree: 1,903 passed, 146 skipped, 179 s.

## Decided

- Items 1 and 2 are one commit: `PORE_SHAPES`, built with its door, fails `test_extensions.py`'s registry guard
  until `Registrar` records `pore_shape`.
- `io/case.py:extra_annotation` reads the block's `extra_value` class variable (`Pore.extra_value = PoreNumber`),
  not `__pydantic_extra__` through `get_type_hints`: that compiles text, which
  `test_variables.py`'s no-code test refuses while a case's expressions resolve.
- `Pore` drops an unset `radius_nm` from its dump, so a cone's case and region key hold its own keys alone.
- `io/case_paths.py:schema_default` gives no default to a declared field of a block of keys whose default is
  None: the cylinder's `radius_nm` is not a change away from a default (`test_project.py`'s changed list).
- `RegionGateError` moved to `geometry/gate.py` (with `at_point`), the reservoirs' drawing to
  `geometry/shapes.py:reservoir_faces`, and the edge sampling to `shapes.edge_points` (`EDGE_SAMPLES`, was
  `plot/data.py:REGION_EDGE_SAMPLES`); `region.py` and `plot/data.py` import them.
- `IdealisedRegionRecord.shape()` of an outline's record with no `wall_nm` calls `wall_of` again; the summary
  holds `wall_nm` where set.
- A drawing's `outlines_nm` are the faces' counter-clockwise loops from their lowest point, nearest the axis
  among equals; the lumen's drops its trailing points on the axis.
- `Registrar.pore_drawing` opens as `pore_drawing` and records the kind `pore_shape`.

## Open

None.

## Next

Start item 5, the form: read `src/nanopnp/io/case.py` (`SuppliedArtefact`, `Inputs`), `charge/fields.py`
(`CHARGE_FORMS`, `FieldDocument`, `create_form`, `load_document`) and `charge/stage.py:read_fields`, then follow
the plan's item 5 in `docs/plans/phase-7/wp7.08-the-entry-points.md`; its tests go in a new
`tests/tier1/test_charge_forms.py`, and `test_extensions.py`'s `_register_through` gains `charge_form`.
