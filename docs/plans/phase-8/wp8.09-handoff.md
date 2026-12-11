# WP8.09 hand-off

**Step**: implement, item 10: the RUN's marks read and met, REV-266's points checked, `wp8.09.json` written; K4's
walk handed back as `WORKER`.

**Done**

- `a063777` fix: a probe's words wrap within the plot
- `7c450f7` fix: Meso's forms mark kernel sharpness, kernel width and deployed charge
- `15f2040` fix: the overlay's labels keep 3D's capital
- `91e88e2` docs: WP8.09's marks and REV-266's points, K4 to come (`docs/design/audit/wp8.09.json`,
  `docs/project/review/REV-8.09-1.md`)

**Measured**

- The RUN at `5cabf28` (`<git dir>/wp8.09/kit2.json`): K1 0 of 28 runs failing; K2 0 of 56; K3 24 of 24 in each
  theme, six regions in 33 presses of Tab and 36 of Shift+Tab; K11 3 tabs, 2 separators, 50 to 58; P1 met, one
  mount, build and canvas, Residues' first draw 4,666 ms (834 ms at the first run; P1 does not judge it); no page
  error.
- `test_gui_meso.py` and `test_gui_views_map.py`: 29 pass in 194 s after `a063777`; VER-107 (a) and (d), (h) pass
  after `7c450f7` and `15f2040`. VER-107 (e)'s new assertion fails without `a063777` (left edge outside the plot),
  (a)'s without `7c450f7` (only *molecular model* marked).

**Decided**

- A probe's SVG words wrap at their spaces within the room on their side, at least `LABEL_MIN_PX`, kept within the
  plot's height (`furniture.ts:wrapWithin`); VER-107 (e) and (a) are amended in `02-tier-1.md`.
- A form marks a term only in a field's `help`: Kernel sharpness, Density's *Point, r* and Charge map's *Layer*
  gained one. Meso's unused `TERMS[BUILT_OVER]` is removed (Continuum's head marks it).
- `render.py:_state_path` reading the record's store alone is filed as REV-8.09-1, deferred to WP8.12: the fix
  reaches `restore` and `RunData.write_fields`, beyond a small edit.
- Seen and left: the probe's readout says "Probe placed: the residues nearest it are listed in Residues at r = …",
  the shared views' order since WP8.05; Outline's 156 vertex squares crowd the map at 1440 × 900. K4's walk judges
  both.

**Open**

None.

**Next**

1. Hand back `WORKER` for K4: `agent: np-reviewer`, the walk of WCAG 2.2 A and AA over what Meso adds into
   `docs/design/audit/wp8.09-criteria.md`, as `wp8.08-criteria.md` does, fixing each small fault it finds and
   committing. A browser here needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` and
   `NANOPNP_CHROMIUM_ARGS="--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader"`.
2. With the walk's reply: add `K4` to `docs/design/audit/wp8.09.json`'s `marks` in `wp8.08.json`'s form, and each
   fault it fixed to `faults_fixed`; where the walk's fixes change a screen, run the test files they touch with
   `NANOPNP_REQUIRE_BROWSER=1`. Then add item 10's Outcome to the plan, tick it in its own commit, and go on at
   item 11.
