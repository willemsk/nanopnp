---
id: REV-8.12-4
title: Analysis's maps show an empty margin at r < 0, hyphen-minus signs and pale contours in dark
area: interface
severity: low
status: fixed
ruling: 'none; found by the gui-reviewer at WP8.12''s item 5 (findings F18, F21 and F25 of its render-1 review), left by items 5 and 8 as touching the shared views and the catalogue; recommended for WP8.16, the audit and polish; the first point pinned by the author on three cards of WP8.12''s round 2 and fixed in part in WP8.12 as the author chose, the difference sampled on in r but not above and below the close-up; the second point fixed in part at WP8.12''s item 23 as the author chose (RUL-8.12-15), the true minus, raised powers of ten and raised ion charges; the rest of the first point, the record keys of *Quantities* and the third point, for WP8.16; the rest fixed in WP8.16'
---

# REV-8.12-4: Analysis's maps show an empty margin at r < 0, hyphen-minus signs and pale contours in dark

*Area:* interface. *Severity:* low. *Found:* WP8.12's item 5, the `gui-reviewer`'s review of the design round's
first render. Items 5 and 8 fixed the review's other findings on the frame; these three reach the shared views or the
catalogue, which other screens share, and no record held them until item 18.

1. **An empty margin at r < 0.** A single map in `views:map` centres its window on the pore's close-up, so it opens
   with an empty box from about −4.5 nm to 0 at 1440 px wide (−10 nm under *Lay out as tiles*), which reads as a
   missing mirrored half. A trial that anchored the window at the axis broke VER-103 (c)'s keyboard probe and was
   reverted. The change: frame a one-sided map from r = 0, or fill the margin as the canvas, keeping VER-103 (c).
   The author pinned it on three cards of WP8.12's round 2 ([the record](../../design/reviews/2026-12-16-analysis.md)):
   `tiles`, "Any space used for r<0 is useless in this case!"; `wide`, at 2560 px, "Useless whitespace!"; and
   `two-runs`, "Why does it not plot beyond r=12.5 nm ?". The cause is one: `views:map`'s `fit` centres the scene's
   `window_nm`, the pore's close-up from `gui/web/analysis.py:pore_window` (r from 0 to 12.5 nm on the charged tube),
   in a plot wider than it. A single run's map draws its whole mesh, so its right side fills; a difference of two runs
   is sampled by `post.fields.field_difference` over the window alone (`scenes.difference`), so both sides stay
   empty, r from −7.5 to 0 and from 12.5 to 20 nm. The fix therefore also samples the difference as far as the framed
   plot reaches, at the close-up's resolution, and the rule it serves ("a map on one side of the axis begins at
   r = 0") goes to `docs/design/workbench.md` and the GUI reviewer's checklist by a chore after it merges
   (RUL-p801-5).
2. **Hyphen-minus and plain ion labels.** The map's numbers, its bar's ends and the form's values write a minus as
   U+002D ("-49.97 mV", "-0.05", a tick "-2") while the plots write U+2212, and the catalogue labels ions `Cl-` and
   `Na+`, not Cl⁻ and Na⁺. Seen again at item 18's render: *Cut values* writes the potential's lowest value along
   the axis, a zero to round-off, as "-1.024e-16", because `gui/web/numbers.py:shown` writes a number with no unit
   in computer notation, not as 10⁻¹⁶ (WB-21). The minus and the notation are the shared number style's, as REV-261's
   sweep values are (WP8.16); the labels are `post/fields.py`'s catalogue.
3. **Pale contours in dark.** In the dark theme, the map's white contours over the pale reservoir fill are hard to
   see. Non-text contrast of a drawn line is not measured (REV-138), so WB-24's 3:1 is unverified.

*Recommendation:* WP8.16, the audit and polish, beside REV-261's true minus, with a render of Analysis's `map`
state light and dark and VER-103 (c) kept.

**Fixed in part** (WP8.12, 16 December 2026; item 19): the first point. Asked "When should the maps stop giving room
to the empty side of the axis?", the author chose "Fix it in WP8.12, before the merge (Recommended)": every map drawn
on one side of the axis starts at r = 0 at its left edge and uses the rest of the width to the right, and the
difference of two runs is computed as far as the plot reaches. `views:map`'s `fit` now sets a window with r ≥ 0 at
the plot's left edge, the spare width to its right; a window across the axis, as the mirrored pair's, stays centred.
`scenes.difference` samples `field_difference` over `gui/web/analysis.py:difference_grid`'s box, the close-up run on
in r to where both fluids end, at the close-up's spacing (about 600,000 cells on the charged tube, where the close-up
alone held 250,000); the head's window stays the close-up, so the map frames it as before. A plot taller than the
close-up's proportions, or one zoomed out, still shows no difference above and below it, short of WB-53's overlap of
the fluids: the whole overlap at the close-up's spacing, 1.38 million cells, read in 3.0 s against 1.8 s, and its
values are a 5.5 MB read. VER-103 (c) and (r) start their keys from the
mark's own start, which the page reports, since the camera's centre now moves as the readout's lines change the
plot's height. The second and third points stay for WP8.16.

**Second point fixed in part** (WP8.12, 16 December 2026; item 23): asked about the rest of this item, the author
chose "Pull REV-8.12-4's minus and labels in now" (RUL-8.12-15). `gui/web/numbers.py:shown` writes every minus as
U+2212 and a power of ten raised, `1.02 × 10⁻¹⁶`, in both number styles, so *Cut values*' round-off zero no longer
reads "-1.024e-16"; `science` moves there from `gui/web/meso.py`, so the conservation legs read as before. A form's
number box and a table's number cell show U+2212 and send U+002D, which every reader parses; the map's bar reads its
raised ends back. `core/quantities.py:ion_label` raises an ion's trailing charge, `Na⁺ concentration`, `Ca²⁺`, which
the catalogue's labels and `gui/web/plane.py:ion_text` use (WB-21). What stays for WP8.16: a record's keys as
*Quantities* lists them (`currents_A.Na+`, from `plot/data.py:qoi_rows`, which the command line shares), the
difference above and below the close-up, and the pale contours in dark.

**Fixed** by WP8.16 (items 11, 14 and 29), the rest of the three points. A difference of two runs is sampled over the
whole overlap of their fluids, with small cells over the pore and larger ones in the reservoirs (§5.3.5; RUL-8.16-9;
VER-125 (d)). *Quantities* raises an ion's charge, and the command line keeps the record's key. A contour is a line in
the theme's ink over a casing in the canvas's ground, so that one of the two holds 3:1 against any fill in either theme
(WB-24; VER-125 (k)).
