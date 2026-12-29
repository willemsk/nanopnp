# WP0.1151 hand-off

- **Step:** Implement, part 3 of 8. Item 12 is built and ticked. Item 13 goes to its worker, and item 14 closes the part.
- **Done:** `5b4b48f` chore: move the development tools out of the installed library (item 12)
- **Measured:**
  - `uv build` puts no file of `nanopnp_dev` in the wheel (307 files) or in the source archive.
  - The layering record loses exactly the seven rows that *Grounding*, D6, names.
  - All 4,496 tests of every tier collect. These pass: `tests/tier1/{architecture,validation,density}/`, every other Tier 1 file
    whose import changed, `test_meso_charge.py`, `test_gui_meso_side.py`, `test_val06_ring.py` and `test_mms.py`. Of the
    other changed Tier 2 files, only the imports were checked. `uv run just docs` passes.
- **Decided:** By the session, none of it a ruling of the author's.
  - `ANGSTROM_PER_NM` moved from `density/map.py` to `density/grid.py`, because `dx_text` needs it there and `map.py` already
    imports `grid.py`.
  - VER-89 (c) says that it reads both folders too, although item 12 names only VER-61, VER-70, VER-72 and VER-88, because the
    plan sets the run record's guard to do so.
  - Item 12 already gave VER-61, VER-88 and VER-89 the new module names. Item 13 still has VER-64 and VER-65 to do.
- **Open:** Nothing.
- **Next:**
  1. The main session lands this and starts item 13's worker with the prompt of the hand-back, then takes its commit.
  2. The next `np-builder` runs item 13's checks again without reading the worker's files into its session:
     `uv run pytest tests/tier1/architecture/test_written_architecture.py`, `uv run .claude/scripts/links.py` and
     `uv run just docs`. If they pass, it ticks item 13 in a commit of its own.
  3. It then takes item 14: the static Tier 1 checks (`tests/tier1/validation/test_error_base.py`,
     `tests/tier1/architecture/test_layering.py`, `tests/tier1/api/test_public_api.py`), the tick, the plan's status line, and
     the pull request in the common git folder: its title in `np-pr-title`, its body in `np-pr.md`, and
     `claude/serene-volta-6tp9jg-part2` in `np-pr-base`. Its *Stack* list names #1153, #1154 and this part of 8.
  4. Part 1's review fixes are still to be carried up into parts 2 and 3. The main session does that.
