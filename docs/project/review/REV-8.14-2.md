---
id: REV-8.14-2
title: A refusal at a field vanishes when an earlier write's reads land after it
area: gui
severity: low
status: fixed
ruling: 'fixed by WP8.27''s item 7 (D8): a field keeps its refusal until its value differs from the value it was refused at, and VER-104 (b) drops its `quiet(page)`'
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

*Fixed by WP8.27* ([the plan](../../plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md), D8, item 7's
Outcome). Traced in the page, the late read was not of the same value: VER-104 (b) typed `-2` while the form still
showed the protein's earlier value, so the read bringing the `4` just written reset the box and its refusal. `FieldRow`
keeps a refusal until the value's JSON text differs from the one it was refused at, and over the read of the field's
own last write; `TypedControl` keeps its text while it is unsent, while its commit is out, and while that commit's
refusal stands. VER-104 (b) asserts without `quiet(page)` that the refusal and `-2` still stand once the reads settle:
24 of 24 runs passed, against 6 of 8 failing before.
