---
id: REV-8.05-4
title: The map drops a plane's region fill, a mesh's picked material and quality band, and a key for the lines
area: interface
severity: medium
status: open
ruling: ''
---

# REV-8.05-4: What `from_plane` still drops from a plane's layers

*Area:* interface. *Severity:* medium. *Found:* WP8.05's review, finding 3 ([the report](../../code_reviews/wp8.05-2.md)).

`scenes.from_plane` kept a role line's `colour` after the review's fix. It still drops a domain's `fill`, a mesh's
`focus` (the picked material) and `outlined` (the quality band), and the map has no key naming each line by its
colour. No suite opens the map over such a plane yet, so no screen is wrong today; the first one that does draws
less than today's screen.

*Recommendation:* WP8.06, which first shows Conditions in the map, carries `focus` and `outlined` on `CellsLayer`,
`fill` on `RegionsLayer` and the lines' key. Until then `from_plane` refuses a mesh layer with a focus or a band,
as it refuses a picture without its grid, so that a map never drops them silently.
