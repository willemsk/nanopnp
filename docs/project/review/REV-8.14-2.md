---
id: REV-8.14-2
title: A refusal at a field vanishes when an earlier write's reads land after it
area: gui
severity: low
status: open
ruling: 'none; found at WP8.14''s item 14, tightening VER-104 (b)'
---

# REV-8.14-2: a refusal at a field vanishes when an earlier write's reads land after it

*Area:* gui. *Severity:* low. *Found:* WP8.14's item 14
([the plan](../../plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md), D12), on 20 December
2026.

VER-104 (b) types `4` into the protein's permittivity, waits for the file and the field's changed mark, then types
`-2`. Where `-2` is sent while the reads the first write set off are still in flight (Physics' `marks` and
`conditions` views, Analysis' `tree`, the workspace's save), the server answers 422 with *Value > 0.* and the field
shows the refusal, but in seven runs of eight the refusal was gone 8 s later and the box showed `4` again. The
field's row kept its `useId`, so it was not mounted again: `FieldRow`'s effect on `field.refusal`, `field.tone` and
`field.value`, or `TypedControl`'s on `given`, reset it, so one of those changed between reads that hold the same value.
Once the page counts no request in flight (`gui_server.quiet`), the refusal stays in each run. A person types the
second value after those reads have landed, so the fault is seen only within about a tenth of a second of a write.

*Recommendation:* the package that next changes `web/src/frame/Form.tsx` finds which member of the field changes
between the two reads and keeps a refusal until the field's value does. VER-104 (b) then drops its `quiet(page)`.
