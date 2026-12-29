# Spike 4 — ruling 2: one GPU at a time, the L4, and a separate poller

**Status:** ruled by the parent session on 23 December 2026, at about 04:10 UTC, under the author's
delegation ("Run autonomously and use your best judgement for any decisions"), after the spike's
session finished Stage 0 and asked. The author was asleep, has not read this ruling and may
overturn it. The [brief](brief.md) stays frozen; this file and [ruling 1](ruling-1.md) record the
departures allowed. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## Stage 0's outcome

**Mark G0 passes, held by a kernel call at each poll**, as ruling 1 allows it to.

| Check | Outcome |
|---|---|
| Survival | Passes at the third try. `nanopnp-s4-surv3` ran 7,256 s with no restart, 33 ns at 394 ns/day, polled seven times at 18.0 minutes, each poll running one line in the kernel. The second try differed in that one call alone and was lost |
| Restart | Passes on a fresh runtime: the first lost runtime's checkpoint was taken up with positions, velocities and box equal bit for bit |
| Retrieval | Passes, every file against its SHA-256 |
| Watchdog | Passes: a silent runtime with a ten-minute limit was listed at 9.6 minutes and gone at 10.6, and one with an empty queue was gone within a minute |

On the 8 nm box the T4 makes 72 ns/day, the L4 165 and the A100 233, sampling included. The
session had used 5.40 of 110 T4-hours.

## What the brief did not foresee

1. **Google allows one GPU runtime at a time.** A second was refused four times beside a running
   one, an L4 included, and accepted as soon as the first had gone. The brief plans two. What is
   left is about 93 T4-hours in pairs on one GPU, so about 93 hours on the T4 where the plan had 46.
2. **A background loop cannot hold a runtime.** The session's container restarts at irregular
   times and kills the loop, so each poll needs a wake-up behind it. A wake-up of the spike's own
   session re-reads about 740,000 cached tokens, and some 300 of them would weigh on the author's
   weekly usage limit, which stood at its warning level.

## The ruling

- **The GPU.** The session times three pairs of jobs on one L4, at 1 mol/kg, at 0.1 mol/kg and on
  the wall. Production runs on the L4 where it is at least 1.5 times as fast as the T4 on both the
  0.1 mol/kg pair and the wall pair, and on the T4 otherwise. Every production run, G1 and G2
  included, is on the one type chosen. The brief allows the L4 only where no T4 can be had for 30
  minutes; this departs from it.
- **The budget** is unchanged and is counted in compute units: 110 T4-hours at the T4's rate. The
  session states the L4's rate it assumes, keeps the running total in units, and stops with what
  it has at a projected overrun.
- **The gates.** The session reports G1 and G2 to the parent session and carries on into the long
  runs without waiting, unless the parent session or the author says stop.
- **The polls** come from a separate small session on a cheap model, created by the parent
  session and woken every 12 minutes by five staggered hourly scheduled tasks. It runs one script
  of the spike's, which makes one kernel call on every runtime named `nanopnp-s4-…` and reports a
  runtime that does not answer or has gone. It knows nothing of the queue. The spike's own session
  wakes on those reports and otherwise no more often than every two hours.
- **No production run starts** before the parent session confirms that the poller is live.

## Why

Whether Colab can carry the spike is the pilot's question, and Stage 0 now answers it: yes, held by
a call at each poll, one GPU at a time. On units the L4 is no dearer than the T4 if it is 1.5 times
as fast, and it halves the hours and the polls if it is 2.3 times as fast, as on the 8 nm box. The
gate at 1.5 keeps the T4 where the small boxes gain too little. No force field, protocol or band
changes.

## What the author may want to overturn

- The L4 in place of the T4, and with it the unit rate the session assumes.
- The poller: a second cloud session and five scheduled tasks on the author's account, for the
  length of production, some 40 to 90 hours. The parent session deletes the tasks when production
  ends.
- That the long runs start after G2 without the author's word.
