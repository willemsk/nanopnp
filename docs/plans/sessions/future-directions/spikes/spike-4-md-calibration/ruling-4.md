# Spike 4 — ruling 4: the author confirms, and raises the budget to 240 units

**Status:** the author's rulings of 23 December 2026, given at about 07:50 UTC to the parent
session by question dialog and recorded here by it. The [brief](brief.md) stays frozen; rulings
[1](ruling-1.md), [2](ruling-2.md) and [3](ruling-3.md) were the parent session's under the
author's delegation. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## The rulings

- **Rulings 1 to 3 are confirmed.** The question put was whether the author confirms that
  production runs on the L4, that a small session woken by five scheduled tasks polls the runtime
  every 12 minutes, and that the long runs follow G2 without waiting. The answer was "Confirm
  all".
- **The budget is 240 compute units**, in place of 132. The question gave the balance read
  (594 units) and the plan's cost at the assumed rate (about 100 units at 1.94 units an hour) and
  at the highest rate reported (about 231 at 4.8). The answer was "Raise to 240 units". The plan of
  48.1 L4-hours fits 240 units at any rate reported, so ruling 3's cap before the second balance
  reading no longer pauses the queue.
- **The rate is still measured.** The session asks the author for a second balance reading some
  hours into production and reports the rate it gives. At a projected overrun of 240 units it
  finishes the running jobs, starts no new one and asks the author.
- **The lost runtimes.** Asked whether they had opened or ended either of the two runtimes lost
  in Stage 0, the author answered "No, I touched neither". The losses are Colab's reclaim of a
  runtime with no kernel call, and not the author's doing.
- **The credential.** The author asked to be reminded, when the spike ends, to narrow or revoke
  the Google credential, whose scope is wider than Colab. No session changes it.
