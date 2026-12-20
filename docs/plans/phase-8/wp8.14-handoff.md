# WP8.14 hand-off, implement items 17 and 18

- **Step:** Implement. Items 1 to 18 are built and ticked; item 19 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `a2c32bf` item 17, Protonation's frames and *Net charge against pH*; `dc159f9` its tick; `facde4a` item
  18, the fetch by PDB ID in the workbench; `885f378` its tick; and this note.
- **Measured:** `test_gui_molecular_side.py` 35 passed in 19 s on 4 workers; `tests/tier1/gui` with
  `test_case_fields.py` and the fast static Tier 1 checks 413 passed in 72 s on 4 workers; `test_gui_molecular.py`
  19 passed in 82 s on 4 workers. VER-106 (e) at a 720 px page: 1 failure in 3 runs (8 deep points, the curve
  sharing the molecule's column); at 1,200 px: 4 passes in 4 (24 points).
- **Decided:**
  - The plan's Outcomes under *Items 15 to 17* and *Item 18* record the rows through `ProtonationView.frame`,
    `group_keys`, *Built*'s wording of the charges' source, VER-106 (e)'s taller page, `view_ids`' escaping as
    `encodeURIComponent`, the fetch's own section of Prepare's form and the download removed when refused.
  - *Net charge against pH* is the read `molecular/titration`; its markers pick through `molecular/pick`. The
    picked residue's note in Protonation's form is `picked`, with the command action `show-edit`
    (`app:show-tool`, `{item, tool: "molecular:edit"}`); `MolecularSide.shown` gives Charge edit the residue
    picked when the tool shown becomes Charge edit.
  - The setting is `fetch_structures` in the section `network`; Prepare's field is `fetch.id`, held in the look as
    `fetch`, and the action is `fetch`.
  - `/np-gui render` was not run on the changed screens; the digest (item 23) shows them.
  - The browser host has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, resumes with
  `/np-implement wp 8.14` at item 19 (the dielectric on the mesh and its width on the continuum model, D11). It
  reads `screens.md` first, then the plan's *Item 19* and the Grounding's D11, and
  `uv run .claude/scripts/clause.py VER-116` for (o). It changes `io/models.py:OWNERS`
  (`"charge.dielectric_transition_nm": "continuum"`), §5.3.1's owners sentence, `gui/web/fields.py:FIELDS`, Charge
  map's `layer()` section and its *Layer* choice *Dielectric on the mesh* in `gui/workbench/suites/meso.py`,
  `gui/render.py:render_charge_elements` (writing `chi.elements.npz` for `chi`), and `gui/web/meso.py`
  (`start_render(model, quantity)`, `_RENDERS` keyed by record and quantity, `MesoModel.elements(quantity=)`), then
  amends the design document's Meso row. It checks the item with
  `uv run pytest tests/tier1/gui/test_meso_charge.py tests/tier1/api/test_project.py`, then runs
  `uv run just web` and `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_meso.py`,
  which its code reaches. Item 20, a compaction checkpoint, follows.
