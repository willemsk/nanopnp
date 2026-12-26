# Spike 4 — ruling 1: a third survival try, held by a call to the kernel

**Status:** ruled by the parent session on 23 December 2026, at about 01:20 UTC, under the author's
delegation of the evening before ("Run autonomously and use your best judgement for any
decisions"), after the spike's session stopped and asked. The author was asleep, has not read this
ruling and may overturn it. The [brief](brief.md) stays frozen; this file records the one departure
allowed. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## What happened

Stage 0's survival check failed in both of the ways the brief allows. The check is one 2-hour run
of pure water, polled no more often than every 15 minutes, and where the runtime is reclaimed the
other way of holding it is tried once.

| Runtime | How the run was held | Created (UTC) | Last seen alive | Found gone |
|---|---|---|---|---|
| `nanopnp-s4-surv` | Inside the kernel's own execution | 22 December, 23:23:44 | 23:47:31, 6 ns done | 00:32:28 |
| `nanopnp-s4-surv2` | Detached from the kernel | 23 December, 00:34:24 | 00:53:45, 5 ns done | 01:11:31 |

Neither loss was the watchdog's: none of its limits was reached, and the session deleted neither
runtime. A third runtime, `nanopnp-s4-dev`, lived 47 minutes under frequent use until the session
deleted it. By the brief, mark G0 fails and the spike stops with the verdict *Colab not usable
unattended*. The session had used 2.55 of its 110 T4-hours.

**The cause is not known.** One rule fits all three runtimes and is untested: a runtime is
reclaimed 19 to 37 minutes after the last call that runs code in a kernel, and a poll that only
reads files and lists does not count as such a call. A spent balance of compute units, or an end
by hand in Colab's own page, would look the same through the API. The author asked the session at
about 23:57 UTC whether the machine could be opened in a browser, and had not answered whether
either runtime was ended by hand.

## The ruling

**A third survival try is allowed**, the same 2-hour run, with each poll also running one trivial
line in the kernel through the API's own `execute_code`, the polls at least 15 minutes apart.

- The polls come from a background loop in the session's container and not from a model turn for
  each, which is how production would have to hold a runtime for some 48 hours.
- **Where the runtime is lost again** with no limit of the watchdog reached, the spike stops with
  the brief's verdict, and the report gives all three losses.
- **Where it survives,** G0 is judged on it, and every later verdict of the spike carries the words
  *held by a kernel call at each poll*. The rest of Stage 0 runs as the brief orders. The restart
  on a fresh runtime has to pass before any production run, so that a lost runtime costs no more
  than one checkpoint interval. The spike then carries on in the brief's order, under the same
  holding, inside the unchanged budget of 110 T4-hours.
- **In production,** a second unexplained loss of a runtime under the holding, or a projected
  overrun of the budget, stops the spike with what it has.

## Why

Whether a hosted runtime can be held by calls of the API is the pilot's main question for the
author, who asked whether Spike 4 can run on their subscription's GPU nodes. The try costs at most
2.2 T4-hours. Stopping at the brief's verdict would leave the likeliest cause untested and the
answer to that question open.

The two things the session wanted confirmed first could not be asked of a sleeping author. The
second loss came after the author's last message to the session, and the author confirmed a
balance of about 135 compute units before the launch, of which the session had used about 3. The
report still asks both questions.

## What the author may want to overturn

- The spend: production under this ruling uses the Colab compute units the author approved for
  the spike, about 98 T4-hours by the session's recomputed plan, over some 48 hours.
- The holding itself: a call every 15 to 18 minutes for two days from a cloud session's container.
  It uses the API as documented and no browser, but the author has not seen it.
- The two departures the session reported and this ruling notes without judging: 1.2 ns of model
  M at 1 mol/kg ran before G1 in a hand test of the pipeline, its data discarded; and the 8 nm run
  is dropped under the brief's own rule, so the dilute box's size is not tested.
