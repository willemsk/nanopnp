# Spike 4 — working notes for a session that resumes

**Status:** the spike is finished, on 25 December 2026; [report.md](report.md) holds its result and no
runtime is left. These are the executing session's working notes. The [brief](brief.md) governs and [choices.md](choices.md) lists what it left open. Planning only, not
normative requirements.

## Resume here

1. Run `uv run --no-sync python scripts/drive.py reap`, then `… drive.py poll`, from this folder.
   `state.json` names the runtimes, their queues and each job's progress.
2. Do the first open step below. Commit, and land with `uv run just land <log-file>` at each poll.
3. Report to the parent session `session_01DnBK7dpkfr9jWpTdHZdTQH` (`send_message` of the Claude
   Code Remote server) when Stage 0 has passed or failed, when blocked, when a deletion fails, and
   at the end.

## Steps

- [x] Published values confirmed or flagged (`scripts/values.py`), force field, scripts, analysis
      and its self-test committed.
- [x] Pair terms of both models read back; model M's fast and file forms agree
      (`results/jobs/check.check.json`).
- [x] Stage 0's timings, on `nanopnp-s4-dev`, deleted at 23:23 UTC. The valid ones are the `again-*`
      jobs with `time-O-water`, `time-M-wall`, `time-M-stress` and `time-M-large`; the first six
      `time-*` jobs shared the GPU with a hand-run test. One job at a time, sampling included, in
      ns/day: 395 and 396 on the water of M and O, 443 and 453 at 1 mol/kg, 175 and 177 at
      0.1 mol/kg, 72 on the 8 nm box, 156 on the wall and 139 for the stress runs.
- [x] Two at a time. Without MPS a pair at 1 mol/kg makes 413 ns/day together, less than one alone.
      Under MPS it makes 617, a pair at 0.1 mol/kg 202 and a pair of walls 173.
- [x] The plan recomputed (`results/plan-single.json`, `results/plan-paired.json`). One at a time it
      takes 121 T4-hours and all three drops leave 103. In pairs under MPS it takes 103, and the
      first drop, **the 8 nm run, leaves 96. Production therefore runs in pairs** (`mps=1,slots=2`),
      and the test of the dilute box's size is not made. `results/speeds.json` holds the paired
      speeds.
- [x] Survival, first try, on `nanopnp-s4-surv`, created at 23:23 UTC on 22 December: **lost.** The
      kernel waited for the supervisor, so it was busy throughout. The poll at 23:47 UTC found 6 ns
      done and no restart. The poll at 00:32 UTC found no runtime, 45 minutes after the last
      contact. The watchdog did not do it: its limits were three hours in all and two without a
      heartbeat. Google's text on the API gives no idle limit. The author asked at about 23:57 UTC
      whether they could open the machine in a browser; whether they ended it there is not known
      yet, and they are asked. The log counts the runtime up to 00:32 UTC, which is the upper bound.
- [x] Survival, second and last try, on `nanopnp-s4-surv2`, created at 00:34 UTC on 23 December:
      **lost.** The job `survival-2` was a new run of two hours, detached from the kernel
      (`detach=1`), which is the brief's other way of holding a runtime, with a poll every
      18 minutes. That interval was fixed before the start, because the first runtime had lived
      through 18.7 minutes without contact. The poll at 00:53 UTC found 5 ns done, no restart and an
      idle kernel. The poll at 01:11 UTC found no runtime.
- [x] Retrieval: each finished job of `nanopnp-s4-dev` was copied out by `drive.py fetch`, which
      compares every file's SHA-256 with the one taken on the runtime. None differed.
- [x] By the brief G0 failed there. The parent session was told at 01:13 UTC on 23 December and
      answered with **ruling 1**, under the author's delegation: one more survival try, as a
      departure from the brief's "once", with these conditions.
      1. The same two-hour run, each poll also running one trivial line in the kernel with
         `execute_code`, at least 15 minutes apart, every poll's time and answer recorded.
      2. The polls come from a background loop in the session's container, not from a turn each.
      3. Lost again without a watchdog limit reached: stop, write the report with the verdict
         *Colab not usable unattended* and all three losses, then do the restart and watchdog
         checks if they fit in 1 T4-hour, and skip the other GPUs.
      4. Passed: G0 is judged on it, with the words "held by a kernel call at each poll" on every
         later verdict. The rest of Stage 0 follows, and the restart on a fresh runtime has to pass
         before any production run.
      5. Then G1, G2 and production under the same loop, in pairs, inside 110 T4-hours, with
         checkpoints and outputs copied off as they are written.
      6. In production, a second unexplained loss under the loop, or a projected overrun of the
         budget, stops the spike. Message the parent first.
- [x] Survival, third try, on `nanopnp-s4-surv3`, created at 01:21:45 UTC: **pass, held by a kernel
      call at each poll.** The job `survival-3` ran 7,256 s from its own start with no restart and
      made 33 ns. It was detached from the kernel and polled every 18 minutes, as the second was,
      and the kernel call was the only difference. Seven polls, all answered in 0.3 to 0.5 s
      (`results/keepalive.csv`). The runtime left the API's list within seconds of being told that
      its results were copied out, so the release at the queue's end works.

      **The loop alone does not hold here.** This session's container was restarted twice while
      `drive.py keep` ran in it, at about 01:40 and 03:19 UTC, and the loop died both times. A
      `send_later` wake-up just after each poll is due stands behind it: see whether the loop is
      alive and has polled, and start it again where it is not. It takes up from the last poll's
      time and polls at once where that is overdue.
- [x] **One GPU runtime at a time.** Google refused a second one beside a running one four times on
      23 December (03:28, 03:29, 03:39 and 03:40 UTC; the last asked for an L4), and accepted the
      same requests as soon as the first had gone. The error is "Precondition check failed". The
      brief's plan of two at a time is not possible on this account as it stands.
- [x] Restart on a fresh runtime: **pass.** `nanopnp-s4-wd2` took up the 6 ns checkpoint of
      `nanopnp-s4-surv`, with positions, velocities and box equal bit for bit, and ran one more
      nanosecond (`results/jobs/restart.json`). The first attempt, on `nanopnp-s4-wd1`, stopped
      before it read the checkpoint, because the job did not build the starting box that it needs.
      That was a fault of the test, and it is fixed.
- [x] Watchdog: **pass.** `nanopnp-s4-wd1`, with no heartbeat and a limit of ten minutes, was listed
      9.6 minutes after its creation and gone at 10.6. `nanopnp-s4-wd3`, with an empty queue, was
      gone within a minute of its creation. `surv3`, `wd2` and `gl4` left within seconds of being
      told that their results were copied out.
- [x] The L4 on the 8 nm box: 165 ns/day with sampling and 173 without, where the T4 makes 72 with
      sampling.
- [x] The A100 on the 8 nm box: 233 ns/day with sampling and 253 without. It was refused at 03:52
      UTC and accepted at 04:00 UTC, with nothing else running either time. **The G4 was refused at
      both times and is not timed.**
- [x] **G0 passes, held by a kernel call at each poll.**
- [x] **Ruling 2 of the parent session**, 23 December, under the author's delegation:
      1. Time three pairs on one L4. The L4 serves for all of production if it is at least 1.5 times
         as fast as the T4 on both the 0.1 mol/kg pair and the wall pair, and otherwise the T4 does.
      2. The budget is 110 T4-hours counted in compute units at the T4's rate, so 132 units at 1.2
         an hour. Keep the total in units too, and stop at a projected overrun.
      3. Message the parent at G1 and at G2 with the marks, and carry on without waiting.
      4. A small poller session makes the polls every 12 minutes with `scripts/poll.py`, and messages
         this session and the parent when it exits non-zero.
      5. This session wakes on those messages, and otherwise no faster than every two hours.
      6. **No production run before the parent says that the poller is live.**
- [x] The L4's gate: **pass.** In pairs under MPS the L4 makes 460 ns/day at 0.1 mol/kg and 400 on
      the wall, 2.28 and 2.30 times the T4, and 984 at 1 mol/kg, 1.59 times
      (`results/jobs/L4-mps*.json`). **All of production runs on the L4** (`gpu=L4,mps=1,slots=2`).
- [x] The plan on the L4 (`budget.py L4`, `results/plan-L4.json`): 48 hours and 100 units with what
      is spent, the 8 nm run included. The brief drops that run only where the plan is above 100
      T4-hours, which is 120 units, so it is back in the plan, as the last job.
- [x] `scripts/poll.py`, stand-alone, tested on `nanopnp-s4-l4gate`. It also touches the watchdog's
      heartbeat, so the poller's life is what the two-hour limit now watches. Its exit code 4 says
      that a queue has ended and its results wait: they are lost if the runtime goes first, after
      `grace_s`. Exit code 3 comes too late for that.
- [x] **[Ruling 3](ruling-3.md)**, 23 December: the poller is live and production may start.
      The L4's rate is assumed to be 1.94 units an hour until the author gives a second balance
      reading, some hours into production; the plan is then recounted at the measured rate. **Until
      that reading, start no job after G2 that would carry the total beyond 132 units at 4.8 units an
      hour.** If the recount projects more than 132 units, finish the running jobs, start none, and
      ask the author.
- [x] **[Ruling 4](ruling-4.md), the author's own**, 23 December: rulings 1 to 3 are confirmed, and
      **the budget is 240 compute units**. Ruling 3's cap before the second balance reading no longer
      holds. A projected overrun of 240 units stops the queue and goes to the author. **The second
      reading came at 09:12 UTC: the L4 is counted at 2.73 units an hour, and the whole plan at 138
      units** (`choices.md`). The author touched neither of the two lost runtimes. At the spike's end,
      remind the author to narrow or revoke the Google credential.
- [x] **G1: neither model fails, and both go on** (`results/analysis/`, 23 December, 08:40 UTC). Model M:
      density 996.54 ± 0.24 kg/m³ and `D` 2.316 ± 0.007 × 10⁻⁹ m²/s hold; the permittivity,
      59.4 ± 1.0 against 57 ± 3.42, is undecided. Model O: density 996.87 ± 0.35, `D`
      2.414 ± 0.005 and permittivity 76.4 ± 1.2 against 78 ± 4.68 all hold.
- [x] **G2: pass, all five marks hold** (`results/analysis/g2.json`, 23 December, 18:39 UTC). Model M
      at 1 mol/kg: density 1033.36 ± 0.54 kg/m³, first peaks at 0.21206 and 0.29304 nm, `D` of
      1.316 ± 0.006 and 1.597 ± 0.008 × 10⁻⁹ m²/s, and every pair term equal to the paper's.
- [x] **The Green–Kubo part of G1: the mark fails** (`results/analysis/stress.json`, 23 December,
      20:27 UTC). The two families agree, at 0.713 ± 0.023 and 0.669 ± 0.022 mPa·s, but their mean of
      0.691 is 19 % below 0.855, where the band is 15 %. **By the brief this voids the viscosity's
      cost and nothing else.** The analysis was not changed. What was looked at afterwards, without
      a new run: the integral is flat at 0.70 from 2 ps on, so the window of 10 ps is not the cause;
      the shortfall is in all three runs and all five components; and OpenMM 8.6.1's source gives the
      components' order, the signs and the kinetic part as `runtime/md.py` reads them. **The cause is
      not known.** The other runs do not use the stress or its barostat.
- [x] `equil-wall-W2p`: 7,508 waters, 1005.2 kg/m³ at mid-slit against 1005.8, at 0.230 mol/kg there.
- [x] **The first 20 ns of four replicas of each model at 0.1 mol/kg, and the other two wall
      equilibrations**, on `nanopnp-s4-prod1`: all 46 of its jobs are done and copied, and it released
      itself at 05:13 UTC on 24 December after 22.36 hours, at 67.9 units in all. At mid-slit `W1` has
      1007.3 kg/m³ against 1004.7, and `W2` has 1010.0 against 1005.8, both within the brief's 1 %.
      **To go on using a
      runtime whose queue has ended, copy the results without `poll` and queue the next jobs first:**
      `poll` says what is copied, and the runtime then releases itself.
- [x] **All of 0.1 mol/kg**: the last pair ended on `nanopnp-s4-prod2` at about 18:27 UTC on
      24 December, and all twenty series are copied out (commit of the poll at 18:53 UTC).
- [x] **`analyse.py bulk`, run once, after that commit** (`results/analysis/{bulk,calibration,cost}-*`).
      Both models read *not calibrated*. Model M fails its transport number at 1 mol/kg (0.432 ± 0.012
      against 0.366 ± 0.04) and `D` of Na⁺ at 0.1 mol/kg (13 % high). Model O fails both diffusivities
      and the conductivity at 1 mol/kg (26, 21 and 32 % low) and `D` of Na⁺ at 0.1 mol/kg (21 % low).
      The state point is *cheap* at 1 mol/kg (10.5 T4-hours) and *rentable* at 0.1 mol/kg (72). The
      friction is *cheap* at 1 mol/kg (42) and *rentable* at 0.1 mol/kg (192).
- [x] **The ten wall runs of `W2p` and `W1`**, on `nanopnp-s4-prod2`: all 22 of its jobs are done and
      copied, and it released itself at 00:50 UTC on 25 December after 19.62 hours, at 121.5 units in
      all.
- [x] **The five wall runs of `W2` and the 8 nm run**, on `nanopnp-s4-prod3`: all 8 of its jobs are
      done and copied, and it was gone at 07:18 UTC on 25 December after 6.46 hours. **No runtime of
      the spike is left**, at 139.1 units and 78.2 T4-hours in all.
- [x] `analyse.py wall`, run once after the commit of its data: **distorts**, +0.326 ± 0.012.
- [x] `analyse.py size`, run once after the commit of its data: the conductivity and `D` of Na⁺ agree,
      and `D` of Cl⁻ does not (2.5 % too high in the small box, 2.1 joint standard errors).
- [x] [report.md](report.md) is complete. The parent session has it checked independently.
- [ ] **For the author:** narrow or revoke the Google credential `NANOPNP_COLAB_ADC` (ruling 4).

## What was learnt about Colab

- `google.colab.runtime.unassign()` is the supported release. It posts to the address in
  `TBE_RUNTIME_ADDR`, which a child process of the kernel inherits.
- This container's proxy closes a silent connection after 300 s. The kernel that holds the
  supervisor stayed busy after that. In a second kernel, whose client had been killed, the running
  cell took a `KeyboardInterrupt` about 300 s after it began, and its child process died with it.
  The supervisor therefore has a process session of its own, the kernel only waits for it, and
  `poll` makes the kernel wait again where it finds it idle.
- The images hold `nvidia-cuda-mps-control`, and MPS works on the T4.
- A process started in the background of a tool call here dies with the call. `drive.py` starts
  its holding call in a new session for that reason.
- A checkpoint resumes bit for bit in positions, velocities and box on the same runtime.
- `S4_PS_PER_NS=300` shortens the nanosecond for a hand-run test of the pipeline, and is for
  nothing else.

## How the runtimes were lost

| Runtime | Created | Last call to a kernel ended | Last seen alive | Found gone | Kernel |
|---|---|---|---|---|---|
| `dev` | 22:36:42 | several, to 23:19 | 23:23:38 | deleted by the session | mixed |
| `surv` | 23:23:44 | 23:28:50, cut by the proxy | 23:47:31 | 00:32:28 | busy |
| `surv2` | 00:34:24 | 00:34:58, returned | 00:53:45 | 01:11:31 | idle |

- Known: neither loss is the watchdog's. Its limits were three hours in all, two hours without a
  heartbeat, and one hour after the queue's end. A busy kernel did not save the first runtime.
- Known: `surv` lived through 18.7 minutes without contact and `surv2` was gone within
  17.8 minutes of a poll. If Google took both, a timer that every contact resets does not explain
  them.
- Not known: the cause. One rule that fits all three is that a runtime goes 19 to 37 minutes after
  the last call that runs code in a kernel, and that the polls, which only read files and lists, do
  not count. The third survival run made such a call every 18 minutes and lived for its two hours,
  which fits the rule and does not prove it. An end by hand in Colab's own page would look the same
  from here, and is ruled out: the author touched neither runtime. A used-up balance of compute
  units would too, and is ruled out as well: on 23 December 2026,
  before 06:45 UTC and with nothing running, the author read a balance in Colab that covers the
  whole plan at the highest rate found.
- The hours in `results/gpu-hours.csv` run to the moment each loss was found, so they are upper
  bounds.

## Departures from the brief so far

1. **A salt box ran before G1 for longer than a two-minute timing.** On 22 December 2026, from
   22:42 to 22:55 UTC, a hand-run test of the pipeline took model M at 1 mol/kg through 1.2 ns from
   an unequilibrated start, to test the checkpoint, the hand-over between two jobs and the
   analysis's reading of a real result. Its data are discarded. The session saw the estimates (`D`
   of 1.38 and 1.90 × 10⁻⁹ m²/s, a conductivity of 7.9 ± 0.5 S/m, peaks at 0.2124 and 0.2924 nm).
   No window, band or rule of the analysis was changed after it: `scripts/analyse.py` is as
   committed at `4f057ea48` in every estimate.
2. **A third survival try**, where the brief allows two, by the parent session's ruling 1.
3. **The polls of the third try run a line in the kernel**, which the brief does not describe, by
   the same ruling.

4. **Production runs on the L4**, by ruling 2. The brief allows the L4 only where no T4 can be had
   for 30 minutes. The reason is Google's limit of one GPU runtime at a time.
5. **The heartbeat comes from the poller session**, not from this one, by ruling 2.
6. **The budget is 240 compute units**, by the author's ruling 4, where the brief gives 110 T4-hours.
