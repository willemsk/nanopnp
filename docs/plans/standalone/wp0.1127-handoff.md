# WP0.1127 hand-off

**Step.** Implement, part 4 of 5, closed. Items 16 to 19 are ticked. The digest's second round is built and committed,
and the main session publishes it.

**Done,** on part 3's reviewed head `cca9f39`:

- items 16 to 18 and the digest's first round, `93482ff` to `df8d366`;
- `7797c91` test: the late maps are awaited by their own file, not by a timer (the failed land);
- `7608b4a` fix: the explainers read right for a first-time reader (the screen review, 38 findings);
- `docs: WP0.1127 hand-off, part 4 closed`, with the digest's second round.

**Measured.** 39 component tests, none over 1.6 s. 17 screens: no page error, and no fault of the figures' own in contrast,
focus or target size.

**Decided.** The plan holds it under *As built (items 16 to 18)*, and `docs/design/explainers/round-2/findings.md` each
finding's outcome. Nothing in them asks to change a ruling. Q17 is with the author.

**The data run.** The main session dispatched run 52245171592 on `cca9f39bc958535094c702737f1329b77ddadeac` on 28
December 2026. Item 23 takes it in. Until then `docs/explainers/*.yaml` must not change: `take` compares their digest,
`Computed.study`, with the run's. If the job has to start again for any reason, change the wording of REV-0.1127-2 first.
A solve that does not converge no longer stops the export: it is a state `not converged`, with `why` and no `refusal`, and
the page has its own title and words for it.

**Changed in part 3's files.** `explainer_index.py` and `explainer_export.py` gain what the page says, all made in `joined`:
`SwitchRecord.without`, `Refusal.said`, `Index.band_nm`, `factors` and `titles`; `physics/equations.py` gives each
equation its `symbols`. A job's own part is as it was, so the run joins here. The solver's digest covers these files, so
the data give the notice until `uv run just explainer-confirm --record` has run (item 23). An index written before is
refused, and a trial's is made again.

**For item 20:**

- `mkdocs.yml` needs the host: `extra_javascript` takes `path: javascripts/explainers/host.mjs` with `type: module`.
- A page's figure is `<figure class="np-explainer" markdown="1" data-state="...">` with a link to
  `../explainers/<name>.json` and a link for each clause whose text is its identifier. All that stands in the figure is
  hidden once the viewer is drawn. The page's front matter hides `navigation` and `toc`.
- A link to a state is the query alone: `?equations.off=mobility-wall&equations.bias_V=0.15`.
- *Voltage and salt* opens at 0.05 M unless `data-state="concentration_M=0.15&bias_V=-0.15"` says otherwise.
- The page's prose says what the viewer cannot know: the label's second mesh is the program's default one, the salt is
  NaCl, what cis and trans are, on which side the voltage is applied, and that a negative current flows towards trans.
- `/home/user/nanopnp/.git/wp0.1127/trial-index/round-2/` holds both trial indexes as today's code makes them, their maps,
  the screens' manifest and the scripts of the throwaway site; `build.py` beside it makes the indexes again.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `wall/`, `trial/`, `followup/`, `voltage/`,
`screens/` and `digest/explainers/`. Copy a store before reading runs from it.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1 in every test call. After a change to the exporter: `uv run just web-answers explainers`.

**Open.** With the author: Q17, "What does a second press on the mobility's wall factor do?" Built: it gives back what the
first press took.

**Next.** The main session lands part 4, opens its pull request and publishes round 2. Then part 5, from part 4's landed
head, starts item 20 with `docs/explore/`.
