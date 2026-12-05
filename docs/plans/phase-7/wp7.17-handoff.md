# WP7.17 hand-off

**Step.** Plan, first helper done: the draft is written with its Decisions and Grounding, and three decisions are
put to the author. Planned by Fable 5.2 at high effort. Lanes: "Lanes where they pay", by the author (RUL-p722-1).

**Done.**

- `docs: WP7.17 plan draft`: [the draft](wp7.17-the-close.md) and this note.

**Measured.**

- 2 min 35 s: `nanopnp run --upto charge` of the charged ClyA-AS centre case on 24 cores (protonation 27 s, mesh
  7 s, charge 118 s). 44,316 elements; −72 e; producer leg −6 × 10⁻¹⁵, consumer leg 2 × 10⁻¹⁴.
- 3.9 × 10⁻¹⁶: the largest relative difference between the paper's and the thesis's ePNP-NS tables, 735 rows.
- 15 GiB of memory and 24 cores on this machine.
- Not measured: the centre case's solve, its time and its peak memory.

**Decided.**

- The author, by the main session's message during this step: the paper's pore is ClyA-AS, not the wild type; the
  comparison, the frozen cases and the structures are grounded on ClyA-AS. No ruling number yet.
- The author's two paths, `/home/repos/will2018-data` and `/home/repos/phdthesis-data/notebooks/transport`, do not
  exist here. The repositories of those names are under `/home/willemsk/repos/`, and were only read. The author has
  not confirmed that these are the ones he meant; the question's brief tells him.
- `G = $(git rev-parse --absolute-git-dir)/wp7.17` holds, untracked: `clya-as-0.5M-plus50mV.case.yaml` (the centre
  case, absolute paths), `clya-as-frames-50-99.pqr` (the 50 frames as models, 200 MB), `store/` (its stages up to
  the charge, cached) and `upto-charge.log`. The frames came from
  `/home/willemsk/repos/will2018-data/md_data/prod5_trajectory_last_10ns/prod5_trajectory_last_10ns.7z` by `7z x`.
- Left unsurveyed for the next helper: `validation/speedup.py` as the model of a kept comparison module and its
  `modularity-layering.yaml` rows; the command behind each number of the phase plan's *End-of-phase report*;
  `.github/scripts/fold_notes.py`; §8.4.6's reading of `accepted` against `deferred`; the fourteen `open:` lines of
  `holds-now.yaml`; whether the items split into lanes.

**Open.** The three questions of the hand-back, on D1, D4 and D9 of the draft.

**Next.** A fresh `np-plan` helper, with the author's answers:

1. Read this note and [the draft](wp7.17-the-close.md). Record the rulings as
   `.claude/skills/np-plan/rulings.md` says, in `specification/history/wp7.17-the-close.md`, the author's note on
   ClyA-AS among them.
2. If D1 keeps the reference outline with the 50 frames, hand back `RUN` to time the first solve (RUL-P7.1-7), then
   set D5's ladder and D7's workers from its numbers:

   ```bash
   G=$(git rev-parse --absolute-git-dir)/wp7.17
   uv run --frozen python -c "import resource,subprocess,sys,time; g=sys.argv[1]; t=time.time(); r=subprocess.run(['nanopnp','run',g+'/clya-as-0.5M-plus50mV.case.yaml','--store',g+'/store','--run-dir',g+'/run-centre','-v']); print('wall_s',time.time()-t,'peak_GiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/2**20,'status',r.returncode)" "$G" > "$G/first-solve.log" 2>&1
   ```

   Its `run-centre/run.json` holds the current, the conductance and the transport number; the paper's row at 0.5 M
   and +50 mV reads 243.09 pA, 4.862 nS, 0.6565 and 0.5729 nm³/ns. A refusal or a failure to converge is a finding
   for the author before the plan is written, not a work item.
3. Survey what **Decided** lists as unsurveyed, write the rest of the plan (`.claude/skills/np-plan/wp.md`, *What to
   write*), update `docs/plans/phase-7/current.md`, run the self-check of `review.md`, commit
   `docs: WP7.17 implementation plan` and open the plan's pull request.
