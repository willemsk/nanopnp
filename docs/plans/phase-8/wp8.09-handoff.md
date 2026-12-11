# WP8.09 hand-off

**Step**: implement, items 1 to 4 done; item 5 next, before the compaction checkpoint (item 7). This helper handed
back early so that item 5, the largest, starts in a fresh context.

**Done**

- `d44628b` feat: the seam of Meso's plugin (item 1); `3f8dc20` its tick
- `1e95069` feat: the host sends a tool's shown, asks an action's confirm and opens three views in three areas
  (item 2); `af58009` its tick
- `a815d18` feat: the map chooses, inserts and removes a vertex; the molecule's switches, key and front (item 3);
  `2d2f2c9` its tick
- `dae618e` fix: the front half cut away, and one subunit's wedge (item 4); `f834220` its tick

**Measured**

- VER-106 (m) on `pore-prepared`, cut on: before the fix 5 of the 9 by 9 grid's picks lay over 1 Å in front, for
  either sign of the normal; after it 4 picks, 0 in front.
- Item 4's three files: 180 passed in 451 s with `-n 4 --dist loadfile`.

**Decided**

- `meso:look` is the topic Meso's views and forms read again on for what no file holds (tool shown, pick, probe);
  `suites/meso.py:SCENE_TOPICS` names it. `MesoSide` lists its tools and serves nothing else yet; `web/plugins/meso/
  index.ts` registers nothing yet: item 8 fills both.
- `shown` is sent by the host from `served.ts:useToolForm` each time the pane shows a tool for an item, its row
  selected or its suite shown, not from `selectItem` alone.
- `confirm` goes through `store.askFirst`: the setting *Ask before resetting or quitting* turns it off too. The
  dialog's title and button are the action's label less its `…`.
- `beside`: where the dock held one area or none, each later fresh `beside` view is opened beside the first view's
  area, `workspace.split(direction, of)`.
- The map takes the server's `chosen` where its marks name a `choose` write; a click on the outline's edge while a
  vertex is chosen moves nothing, so that a double click there inserts.
- The molecule's switches are a second strip of worded buttons (`StripTool.icon` optional); its `probe().front` is
  `{picks, ahead, cut}`, picked again only after a draw.
- Mol* 5.13.1 takes a clip normal along −y for +y: `molview.py:_cut` gives such a plane +y with `invert`. Recorded
  in item 4's Outcome and the Molecular note of `knowledge/07-software-stack/`; its log line is
  `knowledge/log.d/2026-12-11-wp8.09.md`, which later items extend.
- `molview.wedge_planes(cut_deg, chain_deg)` gives the wedge's azimuths; `overlaid(..., wedge=)` cuts each surface by
  them, the chain's side kept (`test_ver107_d_…` in `test_meso.py`).

**Open**

None.

**Next**

Item 5 of `docs/plans/phase-8/wp8.09-meso.md`. In this container Playwright's own Chromium is absent: run browser
tests with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1`. Start
with `ContourGateError` in `src/nanopnp/geometry/contour.py`: give it `numbers` as `SymmetryGateError` has them
(`core/errors.py:numbered`), then pass them at its 13 places; `ChargeFieldError` (`charge/fields.py`) takes
`criterion` and `numbers` at the 14 places on a charge map's build (`kernel.py` 3 and `check_charged`,
`deposit.py:deposit` and `check_solid_share`, `fields.py:check_deposit_conservation` 6, `stage.py:
check_water_facing` 2), the criteria the plan's table names. In `gui/web/checks.py` several cases share one
criterion: a `_Check` needs a way to match on a number only its case carries.
