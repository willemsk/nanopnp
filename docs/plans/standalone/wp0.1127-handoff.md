# WP0.1127 hand-off

**Step.** Implement, part 4 of 5. Items 16 to 18 are ticked. Item 19 is built up to its publication: the digest is made
and committed, and the page is not published, nor has the `gui-reviewer` read the screens. Item 19 is ticked once both
are done.

**Done,** on part 3's head `1de2bcf`:

- `158b73d` docs: the author's ruling on the currents along the pore (RUL-0.1127-21)
- `85d7bca` feat: the explainers' host, state, label, table and refusal (item 16)
- `c6e1c40` feat: the explainers' equations with every part under its name (item 17)
- `444d0b5` feat: the explainers' maps, shares, currents, curves and profiles (item 18)
- `bb30d77` fix: the explainers' refusal names its case path (item 18)
- `docs: WP0.1127 hand-off, part 4's digest`, which holds the digest's round and this note.

**Measured.** 32 component tests of the explainers in 4 s, none over 1.1 s. The digest's 13 screens: no page error, and no
part of the figures under 4.5 for text, 3 for edges, or 24 px for a target.

**Decided.** The plan holds it under *As built (items 16 to 18)*. Q17 is with the author.

**Changed in part 3's files,** where items 16 to 18 needed it: `explainer_index.py` and `explainer_export.py` gain
`SwitchRecord.without` and `Index.band_nm`, both made in `joined`. A job's own part is as it was, so a run started from
part 3 still joins here. The solver's digest covers both files, so such data give the notice until
`uv run just explainer-confirm --record` has run (item 23). `test_explainers.py` gains one test and an import.

**For item 20:**

- `mkdocs.yml` needs the host: `extra_javascript` takes `path: javascripts/explainers/host.mjs` with `type: module`.
- A page's figure is `<figure class="np-explainer" markdown="1" data-state="...">` with a link to
  `../explainers/<name>.json` and a link for each clause whose text is its identifier. All that stands in the figure is
  hidden once the viewer is drawn. The page's front matter hides `navigation` and `toc`.
- A link to a state is the query alone: `?equations.off=mobility-wall&equations.bias_V=0.15`.
- *Voltage and salt* opens at 0.05 M unless `data-state="concentration_M=0.15&bias_V=-0.15"` says otherwise.
- The page's prose says that the label's second mesh is the program's default one.
- `/home/user/nanopnp/.git/wp0.1127/trial-index/` holds `build.py`, which makes both trial indexes from a copy of `wall/`
  in some three minutes, what it made, and `site.sh`, a throwaway site with both pages.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `wall/`, `trial/`, `followup/`, `voltage/`,
`screens/part1` to `part4` and `digest/explainers/`. Copy a store before reading runs from it.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1 in every test call. After a change to the exporter: `uv run just web-answers explainers`.

**Open.** With the author: Q17, "What does a second press on the mobility's wall factor do?" Built: it gives back what the
first press took.

**Next.** Fix what the `gui-reviewer` finds on `screens/part4/` in `docs/javascripts/explainers/`, then tick item 19.
After that part 5, from part 4's landed head, starts item 20 with `docs/explore/`.
