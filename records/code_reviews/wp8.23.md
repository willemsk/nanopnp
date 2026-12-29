# Code review wp8.23: the plugin interface opened, the plan's review

2026-12-17 · PR #891, head `25c8487` · scope: the plan
[`docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`](../plans/phase-8/wp8.23-the-plugin-interface-opened.md) and
its amendments (VER-113, Appendix A, the ruling record), against `SPECIFICATION.md`, RUL-8.23-1 to RUL-8.23-3, the
inherited plans of WP8.03, WP8.13 and WP8.22, and `np-plan/wp.md` · reviewer: the main session of `/np-carry`,
`code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at
high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `25c8487` (`history.py:Holder` and `_named`;
`opened.py:Opened.hold`; the own sides' `opened.hold` calls; `app.py:register_own` and `install`; `core/plugins.py`;
`core/stages.py`'s `TYPE_CHECKING` imports of `io`; `docs/project/modularity-layering.yaml`'s `upward` and
`deferred_upward`; `transfer.py:_export_plan` and `_write_export`; Starlette's `MultiPartParser` spooling into a
`SpooledTemporaryFile` of 1 MB; `docs/guide/workbench.md:196`; `docs/design/audit/wp8.08-criteria.md:94`); the plan's
words counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 5 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Out of scope; D-table | WP8.22's plan sends "A plugin's own held values in the history" to WP8.23, and the Phase 8 entry says "WP8.23 adds a plugin's own"; the plan gave a plugin no holder, so a plugin tool's unsaved values would escape undo with no later owner | Fixed: D12, new (Lanes moves to D13); item 1's `PluginHolder` and `WorkbenchPlugin.holders`, `Holder.kind` a `str`; item 2's `app.py:hold_plugins`, called by `install`, registers each as `<plugin>:<name>`; VER-113 (d) undoes and redoes a held value; grounding D12, the scope, D11 and the In brief say so |
| 2 | Important | Item 1 | Refusing an own plugin's kind outside `ITEM_KINDS` in `core/plugins.py` adds a core→io import, which `upward: []` and `deferred_upward: []` forbid | Fixed: the check moves to `app.py:register_own` (item 2); item 1 says `core/plugins.py` imports nothing of `io`; grounding D2 records MOD-15's `TYPE_CHECKING` edge and the ratchet |
| 3 | Important | D2; item 1; VER-113 (c) | `_export_plan` walks only the kinds it knows, so an export with the plugin absent left indexed plugin items without files in the copy | Fixed: D2 and item 1 export and move every kind `library.plugins` names, registered or not, its files copied as they are; VER-113 (c) runs with the plugin registered and without it; grounding D2 states `_export_plan`'s walk |
| 4 | Important | VER-113 (i) | Starlette spools a part over 1 MB into an unnamed `TemporaryFile` in the server's process, so "its temporary file is gone" had no object to check | Fixed: `interface.Upload` gains `closed`; the fixture's write keeps its `Upload` and a fixture read, called after the write returns, answers that it is closed, which frees the spooled copy; (i) and the verification row say so, grounding D5 states the spooling |
| 5 | Important | Item 13 | `docs/guide/workbench.md:196` still says "browser upload up to 64 MB", which RUL-8.23-2 removes | Fixed: item 13 lists the guide's 64 MB. WP8.08's audit (`wp8.08-criteria.md:94`) is a dated record of its head and stays, as item 13 says; WP8.23's own measures replace its evidence |

The fixes are one commit; this report is part of it. Open: none.

## Checked and found true

- **The rulings.** No fix changes RUL-8.23-1 to RUL-8.23-3: an export with the plugin absent copies the files the
  ruling keeps on disk, and the holder is a plan decision under WP8.22's deferral.
- **The caps.** After the fixes the plan holds 3,657 words, 1,650 outside its Grounding and Implementation details,
  whose Implementation details hold 1,014; the In brief 275. Thirteen decisions, because the entry opens eleven
  surfaces and WP8.22 defers one more.
