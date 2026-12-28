---
id: REV-8.19-14
title: A damaged trajectory can end stage 1 in a bare error, or crash the process
area: structure
severity: medium
status: deferred
ruling: 'none; found at WP8.19''s ship, on 27 December 2026, in code older than the package. Deferred to the project''s re-plan by the main session on 27 December 2026, under the author''s delegation and open to their change. Placed in Phase 9, with the structure pipeline''s loose ends, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-14: a damaged trajectory can end stage 1 in a bare error, or crash the process

*Area:* structure. *Severity:* medium. *Found:* WP8.19's ship, on 27 December 2026, while the refusal of a trajectory was
mended (finding 5 of [`wp8.19-5.md`](../../code_reviews/wp8.19-5.md)). Both faults are older than WP8.19.

1. A NetCDF trajectory that is cut short in its header, or holds no frame, ends stage 1 in a bare `IndexError`. An
   altered TRR header can end it in `EOFError`. `structure/read.py:load_universe` turns neither into a refusal, so the
   user reads no name of the file and no cause.
2. An XTC file with an altered first frame can crash the process inside MDAnalysis (signals 6, 8 and 11). No Python
   handler catches that.

*What a user would notice.* A traceback in place of a message, or a command, a build or a run that ends with no word.
No wrong number results.

*Recommendation:* refuse `IndexError` and `EOFError` from a trajectory's reader as `OSError` is refused now, each with a
damaged file as its test. For the XTC crash, first reduce it to a file and report it to MDAnalysis; a check of the first
frame's header here, as `_check_trr_header` does for TRR, is worth it only if the crash is met in use.

*Carried* (27 December 2026). Deferred to the project's re-plan by the main session and not by the author, on the
author's delegation. Both faults are older than WP8.19 and give no wrong number. The decision is open to the author's
change, and is recorded in [WP8.19's ruling record](../../../specification/history/wp8.19-the-close.md).
