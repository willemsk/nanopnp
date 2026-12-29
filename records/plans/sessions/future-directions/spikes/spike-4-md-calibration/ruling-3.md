# Spike 4 — ruling 3: the poller is live, and the unit rate is read before the long runs end

**Status:** ruled by the parent session on 23 December 2026, at about 06:50 UTC, under the author's
delegation ("Run autonomously and use your best judgement for any decisions"). The author has not
read this ruling and may overturn it. The [brief](brief.md) stays frozen; this file,
[ruling 1](ruling-1.md) and [ruling 2](ruling-2.md) record the departures allowed. Planning only,
not normative requirements: `SPECIFICATION.md` always governs.

## What was known

- **The poller is live.** The parent session read the poller session's own record: it ran the
  spike's `scripts/poll.py` at 06:25:33 and 06:37:36 UTC, twelve minutes apart, and each run ended
  with "no runtime is up" and exit code 0. Ruling 2 made this the condition for production.
- **The L4 passed ruling 2's gate.** Under two jobs on one GPU it made 460 ns/day against the T4's
  202 at 0.1 mol/kg (2.28 times), 400 against 173 on the wall (2.30 times) and 984 against 617 at
  1 mol/kg (1.59 times). All production therefore runs on the L4: 48.1 hours by the session's
  plan.
- **The L4's unit rate is not published.** The session counts 1.94 units an hour, from one user's
  report; other reports give 3 to 4.8. With 6.8 units spent, the plan costs about 100 units at
  1.94, and it fits the 132-unit budget up to 2.60 units an hour.
- **The balance.** The spike's session reports that the author read 594 units in Colab at about
  06:40 UTC with nothing running. The parent session has this from the spike's session alone.

## The ruling

- **Production may start**, on the L4, in the order of the session's plan, with the 8 nm run last.
- **The rate is measured, not assumed.** The session asks the author for a second balance reading
  some hours into production and recounts the plan at the rate the two readings give. Until that
  reading the session counts 1.94 units an hour and says in every report that the rate is assumed.
- **The budget stays at 132 units.** If the recount projects more than 132 units, the session
  finishes the jobs that are running, starts no new job, and asks the author whether to raise the
  budget or to drop runs. The parent session does not raise the budget: the units are the author's.
- **Before the second reading**, the session starts no job after G2 that would carry the total
  beyond 132 units at 4.8 units an hour, the highest rate reported. This bounds what an unknown
  rate can cost while the author is away.
- **The gates** are as in ruling 2: G1 and G2 are reported to the parent session, and the session
  carries on unless the parent session or the author says stop.
- **The poller's reports** go to the spike's session alone: exit code 2 (a runtime does not
  answer), 3 (a runtime has gone) and 4 (the queue has ended with results waiting).

## Why

Ruling 2 let the long runs follow G2 without the author's word, on a unit rate taken from one
report. If the true rate is 4.8, the plan costs about 231 units against a budget of 132. The
balance of 594 units means that no run would be cut off by an empty account, but the budget is the
one the author approved, and a rate that is easy to measure should not be guessed. Two balance
readings a few hours apart measure it.

## What the author may want to overturn

- The cap before the second reading, which may hold the queue for some hours after G2 if no
  reading has come.
- The budget itself, now that the balance is known to be 594 units.
