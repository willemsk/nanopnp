# WP8.21 hand-off

**Step:** implement, at the fan-out of item 5. Items 1 to 4 are ticked; lanes A (items 5 and 6) and B (items 7 to 9)
are handed back as `LANES` on the base `57fcb1ed0f2061027a38001ee91c8e673e5f0606`. No leftover lane worktree was
found (`git worktree list` held only the main checkout and this helper's own). No package pull request is open yet:
the finish writes it.

**Done:**
- `0d1f090e` feat: colour scales, hover and table values in the scenes (WP8.21 item 1)
- `880bab2b` feat: the value under the pointer, the ruler and chosen colours on the server (WP8.21 item 2)
- `d2fb4536` feat: the views' shared copies, saves, icons and camera store (WP8.21 item 3)
- The ticks of items 1 to 4, and this note.

**Measured:**
- `test_gui_views_map.py`, `test_gui_views_others.py`, `test_gui_views_linked.py` and `test_gui_frame.py` on the
  item 3 tree: 96 passed in 142 s on 4 workers (`--dist loadfile`). The three views files with `test_gui_meso.py`
  on the item 2 tree: 49 passed in 149 s.
- The lanes' estimates (D12): 780 minutes serial, 585 in lanes.

**Decided:**
- A log scale with no typed ends runs from the least value above zero to the largest, a decade above the low end
  where not above it. A plane's cells or picture takes the layer's own `scale` as its typed ends, so a log bar's
  high end is the layer's. A symmetric log over two zero ends takes a width of 1.
- `colours_of` treats an empty parameter as the scene's own and refuses one end without the other; a table's value
  that is not finite is sent as null.
- Continuum's hover by material answers the key's name with a null value; Meso's answers "No value here." on the
  deployed charge, which draws no picture.
- Molecular's `framing` is the structure text's stamp; Meso's is `scene_key`, plus `-alone` for one subunit. The
  empty sentence is `molecular.EMPTY_MOLECULE`.
- The gallery: `table` gains an *Order* column, (7k + 3) mod (n + 1), groups *First* and *Second* split at half,
  and a last row `$q$` whose meaning is `a, "b" _^~\{}`; `molecule` takes `representation` and `empty`, and
  `molecule-look` a `representation`; the commands `gallery:scales` and `gallery:molecule-empty` open the new
  scenes. `test_ver103_m_the_filter_…` now counts `tbody tr:not(.np-views-group)`.
- The strip's tool gets its button in `run(button)`, takes `disabled` and `separator`, and the strip's `able(id, on)`
  enables one tool. `copyText(text, button)` says *Copied* in the button's tooltip and resolves to whether it copied;
  `fileName(title, ext)` names a saved file; `csv` ends each line in CR LF. Beyond the plan's nine icons, `icons.ts`
  names `front` (eye), `top`, `bottom` (arrows to a line), `orthographic` (box) and `focus` for lane B's
  molecule. `cameras.ts` exports `pin`, `moved`, `unpin` and `isPinned`; a pinned view takes its kind's last camera.
- `app:show-property {field}` focuses `[data-field=<field>]`: lane A names each bar's boxes and gives the end's
  button that id.
- No screen changed visibly in items 1 to 3, so no `/np-gui render` ran; the lanes render theirs.

**Open:** none.

**Next:** perform the join, item 10 of `docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`, following
`.claude/workflow/lanes-build.md`, *The join*, with the two lane replies from the prompt: `git cherry-pick
<base>..<lane A branch>` then the same for lane B, run `tests/tier1/test_gui_views_map.py`,
`tests/tier1/test_gui_views_others.py` and `tests/tier1/test_gui_frame.py` together with
`NANOPNP_CHROMIUM=/usr/bin/google-chrome NANOPNP_REQUIRE_BROWSER=1` after `uv run just web`, tick items 5 to 10 in
`docs: join lanes A and B (WP8.21 item 10)`, and add the lanes' measured build time to **Measured**. If the prompt
holds no replies, or a reply that is neither `LANE` nor `NO WORKTREE`, restart the fan-out at `lanes-build.md` step 1.
