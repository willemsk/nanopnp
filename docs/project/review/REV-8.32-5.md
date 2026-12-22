---
id: REV-8.32-5
title: VER-103 (y)'s margin on CI is nearly all subpixel text
area: verification
severity: low
status: open
ruling: 'none; left by WP8.32''s review, finding 20'
---

# REV-8.32-5: VER-103 (y)'s margin on CI is nearly all subpixel text

*Area:* verification. *Severity:* low. *Found:* WP8.32's review
([the report](../../code_reviews/wp8.32-2.md), finding 20), in `tests/gui/views/test_gui_views_others.py`.

CI should read about 2.4 to 2.5 % of the window's pixels against VER-103 (y)'s 3 %, nearly all of it text antialiased
by subpixels, so more text on the screen can turn the case red again. The cloud host cannot show CI's share.

*Recommendation:* start the suite's browser with `--disable-lcd-text` in `BROWSER_ARGS`
(`tests/gui/gui_server.py`), in a chore. The limit then stands and measures the picture alone.
