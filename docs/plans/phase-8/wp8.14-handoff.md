# WP8.14 hand-off, implement item 21

- **Step:** Implement. Items 1 to 21 are built and ticked; item 22 (the records) is next, then item 23 (the digest).
  No package PR is open yet: `finish.md` opens it after item 23.
- **Done:** `8e4e643` item 21, the measures of the new states and what they found; `0dadbb7` its tick; and this note.
- **Measured:** In `docs/design/audit/wp8.14.json`. Beyond it: the whole pore fixture (`pore.py`) builds in 190 s on
  four cores; `test_gui_molecular_side.py` 35 passed in 21 s; `test_meso_charge.py` 7 passed in 7 s;
  `test_gui_molecular.py` and `test_gui_meso.py` under `NANOPNP_REQUIRE_BROWSER=1` 36 passed in 128 s on 4 workers;
  the fast static Tier 1 checks 38 passed in 33 s. Kit runs: K1, K2 and cut over 3 to 5 states take 35 to 76 s;
  K3 over Molecular 133 s and over Meso 113 s once met (a broken K3 ran 351 s, every miss waiting its deadline).
- **Decided:**
  - `pore-frames` moves each chain of frames 2 and 3 whole and away from the axis by the size of its seeded draw:
    the old draw in any direction made PDB2PQR turn TRP 37 of chain F on the whole pore (item 9 built only the cut).
    The plan's item 9 paragraph says so.
  - *Frames' RMSD* opens its axis on a round step of 1, 2 or 5 below zero (`molecular.py:_rmsd_range`); the
    dielectric's bar names no unit (`plane.py:deployed_layer`), asserted in VER-116 (o).
  - The kit's keys: `as-booted` and `view-clipped` write `molecular/switch` for the cut, K3's `clip` presses the
    strip's *Cut*, Meso's `density-row` presses ArrowDown six times, and `protonation-row`, `edit-row` and `view-row`
    each wait for their form's field.
  - Two looks for the digest (the audit's `looks`): the mesh's edges over the protein in *Dielectric on the mesh* at
    the whole map, and *Net charge against pH*'s legend taking half its pane with the rule's label cut.
  - The browser host runs the kit with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
    after `npm ci` in `.claude/scripts/gui/`. The pore is cached at `<git common dir>/wp8.08/pore-9e4dc0b6acdb`.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, resumes with
  `/np-implement wp 8.14` at item 22 (the records): it reads the plan's item 22 and *Execution brief*, then writes
  the ledger lines 4.1-1 to 4.1-7, 4.1-9 and 4.1-10 in `docs/plans/phase-8/audit-ledger.md`, the REV files named
  there, `changelog.d/wp8.14.md`, the four guides (after reading `.claude/rules/user-docs.md`), a knowledge note
  of what the build found (the fixture's outward move and PDB2PQR's turn among it), and `current.md`. Item 23
  (`/np-gui publish`) follows, and its digest shows the audit's two looks.
