---
id: REV-8.17-2
title: A rename, a deletion or a value's change can walk the server's table of builds as another read adds to it
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 13, as recommended
---

# REV-8.17-2: a rename, a deletion or a value's change can walk the server's table of builds as another read adds to it

*Area:* interface. *Severity:* low. *Found:* WP8.17's review of part 3 ([the report](../../code_reviews/wp8.17-4.md),
finding 10), in `src/nanopnp/gui/web/builds.py`, `move_held` and `dismiss_held`. The code is older than the package, and
the finding was read, not run.

Both walk the live `_MODELS` table. A read in another thread that holds a new model meanwhile can end the call with an
internal error, the race that the review fixed in `forget_held` and its four like.

*Recommendation:* a chore that walks a copy in both.

*Fixed:* WP8.19's item 13. Both walk a copy, taken under the lock.
