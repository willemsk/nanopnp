# WP0.1127 hand-off

**Step.** Implement, part 5 of 5, the top of the stack. Items 20 and 22 are ticked, and Q17 is ruled. Item 21 is handed
back as a `WORKER`. Items 23 and 24 are left.

**Done,** on part 4's landed head `c044844`:

- `0e15c1d` docs: the explainers' two pages and their section (item 20);
- `ddc587c` docs: how an explainer is added, kept true and confirmed (item 22);
- `8d25480` docs: the author's ruling on a second press (RUL-0.1127-22);
- docs: the pages agree with part 4's review (what *Classical* keeps, the label's words).

**Measured.** The strict build of the documentation passes. The pages were looked at with their maps in light and dark at
1440 px, at 390 px, and without a script: no page error, no failed request and no sideways scroll, and each of the eight
links of the prose opens the state that it names. `test_explainers.py`: 49 pass, and its `ci` test
`test_ver132_no_index_of_a_ready_pull_request_is_a_trials` fails by design, because both committed indexes are the
trial's. Item 23 ends that, and until then this part's pull request must stay a draft.

**Decided.** The plan holds it under *As built (item 20)* and after it. In part 4's files, for item 20 alone:
`docs/javascripts/explainers/study.mjs` leads a link of the prose to the top of the figure in place of its foot, and
`explainers.css` keeps that clear of the site's bar. Part 4's fix `c1a55df` moves `read();` a line below that one, so
keep both changes where a rebase asks. The label stands in two languages, `label.mjs` and `label` of
`explainer_pages.py`: change both or neither. Nothing in `src/nanopnp/validation/` changed.

**Not done, for the main session.** `CLAUDE.md`, *Rules by path*, lists the pages that `user-docs.md` governs and lacks
`docs/explore/**`. The rule file and its checker have it.

**For item 23:**

1. `uv run just explainer-data 52245171592` writes both indexes and the label and table of both pages.
2. `uv run docs/scripts/figures.py` draws the two static figures from them. Look at both: a refused state reads
   "no result", which the trial never showed.
3. `uv run docs/scripts/explainers.py check` also reads the links of the prose against the study.
4. For the maps in a local site: `generate.py`, then `explainers.py fetch`, then `mkdocs build`.
5. Read the pages' prose once more against the numbers. The sentences that rest on them: the current at +150 mV is not
   that at −150 mV with its sign changed; more salt carries more current; it vanishes without migration and at 0 mV. The
   label then names the second mesh, which the prose explains.
6. `uv run just explainer-confirm` takes about ten minutes, so hand it back as a `RUN`.
7. Until then `docs/explainers/*.yaml` must not change: `take` compares their digest with the run's.

**For item 24:** the plan's status and summary, the pull request's text with the chain, and *Finishing* in
`np-implement/SKILL.md`. The changelog note and the knowledge log are written.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: the trial's stores, indexes, maps and
screens. The trial's maps for a local site are in `trial-index/round-2/maps/`, and go into
`site/_generated/explainers/maps/`.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1 in every test call.

**Open.** Nothing for the author.

**Next.** The main session lands these commits and starts item 21's worker. When run 52245171592 has finished and item 21
is ticked, a fresh builder starts item 23 with step 1 above.
