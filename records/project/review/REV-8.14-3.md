---
id: REV-8.14-3
title: The layer list takes much of the form's height for what it holds
area: interface
severity: low
status: fixed
ruling: 'none; the author''s pin on WP8.14''s round 3, the card layered: looked into later. Deferred to the project''s re-plan (RUL-8.19-4). Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.14-3: the layer list takes much of the form's height for what it holds

*Area:* interface. *Severity:* low. *Found:* WP8.14's digest, round 3, the card `layered`
([the record](../../design/reviews/2026-12-20-molecular.md)).

The author kept the card and pinned the layer list: "The layer tooling looks very space inefficient. Something to look
into later how to make this lean, yet intuitive and feature packed." As built in WP8.14's items 10 and 11
(`gui/web/layers.py`'s `section`, drawn as the form's table rows), each layer is a block of six rows in the 230 px
form: what it draws, *Residues or chain* with its two-line hint, *Style*, *Colour*, *One colour* and *Opacity*. At
1440 × 900 two layers fill the form below View's colours, so the second layer's opacity and *Add layer* scroll out of
sight, and Meso's tools show only the first row of a second layer. The *Residues or chain* box and *One colour* stand
in every layer, even where what it draws or its colour does not read them.

*Recommendation:* the package that next changes the layer list, or one the author asks for, draws each layer as one
row (its visibility, what it draws, a swatch of its colour and its style), opened in place or in a popover for its
other values, and shows *Residues or chain* and *One colour* only where the layer reads them. Its design goes to the
author as a choice panel before it is built (`/np-gui`), since the author asks for a list that is lean yet keeps every
feature.

*Carried* (27 December 2026). The author deferred this to the project's re-plan (RUL-8.19-4). A leaner layer list opens
with a design round, so it is not built at the close. The project's re-plan holds it next.

**Fixed** by WP0.1201's item 6, as the author ruled (RUL-0.1201-2; WB-163). `gui/web/layers.py`'s `section` gives a
folding row a layer, which `web/src/frame/FormTable.tsx` draws as one line and opens in place, and a layer can be
hidden. VER-116 (i) and VER-142 (b) and (j) hold it.
