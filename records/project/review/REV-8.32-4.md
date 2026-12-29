---
id: REV-8.32-4
title: The window's picture has no classic scrollbar on a scrolled box
area: interface
severity: low
status: wontfix
ruling: 'none; left by WP8.32''s review, finding 19. Closed with no change as the reviewer advises (RUL-8.19-1)'
---

# REV-8.32-4: the window's picture has no classic scrollbar on a scrolled box

*Area:* interface. *Severity:* low. *Found:* WP8.32's review
([the report](../../code_reviews/wp8.32-2.md), finding 19), in `web/src/platform/picture.ts`.

Where the screen shows classic bars, the picture has none on a box that is scrolled, and its content fills their room.
SnapDOM 3.11.0 does this itself, and did before WP8.32's fix. VER-103 (y) runs with hidden bars, so it does not see it
([the note](../../../knowledge/07-software-stack/a-picture-of-the-window-copied-by-snapdom.md)).

*Recommendation:* keep it, and report it to SnapDOM.

*Closed* (27 December 2026). No change, as the reviewer advises, under the author's rule for the close (RUL-8.19-1).
SnapDOM hides the bars of a scrolled box itself, and did so before WP8.32's fix. No one holds it next. The reviewer also
advises a report to SnapDOM, and this item records none as sent.
