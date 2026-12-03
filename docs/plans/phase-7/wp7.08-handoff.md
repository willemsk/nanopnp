# WP7.08 hand-off

## Step

Plan, second helper: the three answers are in the draft, which now plans the pore shape alone; the package's
division is with the author. No ruling record, specification edit or pull request yet exists.

## Done

- `docs: WP7.08 hand-off, plan`: `wp7.08-the-entry-points.md` rewritten for both doors and the pore's own keys
  (D1 to D5, grounded, with items and verification), and this note.

## Measured

- The draft, the shape alone: 3,504 words of 3,850; 806 in Grounding, 1,057 of 1,100 in Implementation details,
  1,641 of 1,650 outside; 273 in the In brief.
- One plan for all three doors and the reproduction: about 5,100 words, an estimate from `496f62b`'s sections.
- A cone of 2 to 3 nm handed over as a whole drawing: 1,023 elements, `G` 0.286 % from the conical form.
- An arc-walled lumen drawn with `occ.SplineApproximation`: 1,056 elements, area within 1.2 × 10⁻¹¹.

## Decided

- The author's answers, to be recorded as RUL-7.08-1 to RUL-7.08-3: "Both doors now"; "Keys of the pore
  itself"; "A form written in the case".
- For RUL-7.08-3, decided here and held by no plan: the form is a block `inputs.charge.form` (`name`,
  `quantity`, `parameters`, `origin_nm`, `spacing_nm`, `shape`, `q_net_e`, `axis_cutoff_nm`), one of `path`,
  `artefact` and `form`, on a subclass of `SuppliedArtefact` for `inputs.charge` alone. `CHARGE_FORMS` takes
  the door `charge_form` and the case path `inputs.charge.form.name` and joins `REGISTRIES`, so the solve key
  and the manifest hold it as any door's. A field document that names an outside package's form is refused,
  pointing at the case key. Facts: the case schema has no tuple field today;
  `ChargeField.source` is a `Path` that `ResolvedFields.summary` hashes; `read_fields` reaches a field through
  `_field_path`; `validation/case_leaves.py` needs a row per new leaf.
- Close calls for the report: `radius_nm` stays a declared key, since as a free key a bare `radius_nm` would
  mean the reservoir's in `field_path`; a cone's dump holds `radius_nm: null`, as `Analyte.b_nm` does; a
  drawing's sizes are not checked against the membrane's thickness.

## Open

1. "How should the entry-points package be divided? You chose the wider option on all three questions: two
   ways to hand over a pore shape, a shape's numbers as keys of the pore, and a charge form written in the
   case. Planned together they need about 5,100 words against a plan's limit of 3,850, and the workflow splits
   a plan it cannot hold. The phase plan has one package for them (WP7.08) and does not say how to divide it."
   Options: "Two packages (Recommended)"; "Three packages"; "One package, over its limits".

## Next

Read the draft, `.claude/skills/np-plan/rulings.md` and `amend.md`.

- "Two packages": finish the draft as it stands. Write `specification/history/wp7.08-the-entry-points.md` with
  its `.holds.yaml` (RUL-7.08-1 to RUL-7.08-3, and the division as the Phase 7 plan's amendment, as
  `phase-7.2-…` records WP7.18). Amend `phase-7-library-foundations.md`: WP7.08's entry, a WP7.19 entry after
  it (the form by *Decided*, the stage and the reproduction by `git show 496f62b:docs/plans/phase-7/wp7.08-the-entry-points.md`),
  the status, the counts and cost, open decision 12, the verification row, criterion 6; the old text into
  `phase-7-record.md`. Amend §5.3.1's NOTEs on `geometry.pore` and on the schema, §5.5's NOTE, IF-02's NOTE on
  generators; write VER-94's row, NOTE and traceability rows; REV-6.17-1's ruling line;
  `docs/plans/phase-7/current.md`. Then `np-plan/wp.md`'s *Finishing*: `docs: WP7.08 implementation plan`, and
  the pull request `docs: plan WP7.08: The entry points`.
- "Three packages": the same, with the form as WP7.19 and the stage with the reproduction as WP7.20.
- "One package, over its limits": restore the stage and the reproduction from `496f62b`, add the form by
  *Decided* with its grounding, and record the waiver of the caps as RUL-7.08-4.
