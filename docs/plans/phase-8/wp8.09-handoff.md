# WP8.09 hand-off

**Step**: implement, item 10: the RUN's marks read, C1, C2, P2 and K3 fixed and measured again; REV-266's
points, `wp8.09.json` and K4 to come.

**Done**

- `d96e8b6` fix: a model's reads key its walk to its own last stage
- `4e7e915` fix: a view reads again a write it missed while its first read was in flight
- `58758ae` fix: a vertex pressed stays under the pointer, and choosing it reads no scene
- `a13dd79` fix: a choice's box shows its label alone
- `16c231e` chore: frames.cjs keeps the marks measured before one fails

**Measured** (the pore's whole project, Chromium 158 on SwiftShader, 1440 × 900)

- The RUN, before the fixes (`<git dir>/wp8.09/kit.json`): K1 2 of 28 runs failing (the charged tube's
  Outline, `label-content-name-mismatch` on the held *Picture*); K2 0 of 56; K3 23 of 24 in light
  (*confirm-reset*), 21 of 24 in dark (*step-vertex*, *link*, *confirm-reset*); K11 met, 3 tabs, 2
  separators, 50 to 58; P1 met, one canvas, one build, Residues' first draw 834 ms; no page error.
- Cause of C1's miss: each read keyed the walk to stage 11, whose key ingests the mesh (py-spy: 76 % of
  the workers' samples in `meshio`); a press made 5 reads at once, 3 to 8 s each. Alone, a read took
  0.16 to 0.4 s, now 0.03 s. Mol*'s load was not the cause: blocking its PDB changed nothing.
- After the fixes (`<git dir>/wp8.09/frames.json`, `kit-k3.json`, at `16c231e`'s tree): C1 2,478,
  1,503, 1,517, 1,579, 867 ms, met; C2 median 29.4 ms, p95 63.5 ms (drag 28.9/29.7, zoom 46.8/80.1),
  none unchanged, met; P2 vertex 63 (index 62), median 30.3 ms, p95 30.8 ms, none missed, met; K3 24 of
  24 in each theme, six regions in 33 presses of Tab and 36 of Shift+Tab, none unringed.
- `test_gui_meso.py` and `test_meso_charge.py`: 20 pass in 141 s (312 s before `d96e8b6`).

**Decided**

- `keyed_walk(..., upto=self.upto)` in `BuiltModel._artefacts`: a later stage's refusal no longer
  empties a model's own artefacts.
- `workbench.server.heard()` is added to the plugin interface (both `workbench-api.d.ts` copies,
  `docs/guide/plugins.md`); version stays 0, nothing broken, no CHANGELOG line.
- `meso:chosen` is the chosen vertex's topic; the form and the marks hear it, no scene does.
- K3's three misses were the server's slowness: none needed a fix of its own.
- K1 over every state runs past 7 min: its measure, with K2, K3, K11 and P1 at the fixed tree, is
  handed back as `RUN` into `<git dir>/wp8.09/kit2.json` and `kit2.log`.
- Still open from before: `render.py:_state_path` and `RenderRequest` read the record's store alone.
  Fix it with a test, or file it.

**Open**

None.

**Next**

1. Read the `RUN`'s log, `<git dir>/wp8.09/kit2.log`, and `kit2.json`: K1 (the tube's *Picture* fixed
   by `a13dd79`), K2, K3, K11 and P1 at the fixed tree; look at `kit2/shots/`. A miss is fixed and
   measured again (a browser here needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`
   and `NANOPNP_CHROMIUM_ARGS="--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader"`).
2. Check REV-266's ten points on the shots and record each. Seen so far: the overlay has a key
   (*Charge in 3D, ±0.389 e nm⁻³*), *Conservation* leads Charge map's form, Residues is a table under
   the molecule, *One subunit* draws one chain's wedge. The map's share is item 12's cards.
3. Write `docs/design/audit/wp8.09.json` in `wp8.08.json`'s form, with the misses above in
   `faults_fixed`.
4. Hand back `WORKER` for K4: an `np-reviewer` that walks WCAG 2.2 A and AA over what Meso adds, into
   `docs/design/audit/wp8.09-criteria.md`, as `wp8.08-criteria.md` does.
