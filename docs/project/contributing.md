# Contributing

The full contributor guide lives in
[`CONTRIBUTING.md`](https://github.com/willemsk/nanopnp/blob/main/CONTRIBUTING.md) in the
repository root. This page summarises the key principles and automated guards.

Because `nanopnp` is a scientific simulator, its highest priority is never returning a plausible
wrong number. **Verification findings are even more valuable than code fixes.** If you discover a
case where a benchmark disagrees with a known analytic result, or where the two current-extraction
routes diverge, please open a *Verification finding* issue on GitHub.

## Workflow summary

[`CONTRIBUTING.md`](https://github.com/willemsk/nanopnp/blob/main/CONTRIBUTING.md) covers local
setup with `uv`, the local push gate (`.claude/hooks/gate.sh run`), building the documentation, and
external pull request requirements. In brief: `SPECIFICATION.md` is the normative reference, code
changes cite the relevant requirement identifiers, and benchmark tolerances are never loosened to
make a failing test pass.

## Automated architecture and numerical guards

Two automated guards protect the codebase's structure and numerical reproducibility on every
change:

- **Import layering guard.** `docs/project/modularity-layering.yaml` records all allowed import
  edges between subpackages (documented in the
  [modularity report](../_generated/project/modularity.md)). Any commit that adds or removes a
  cross-subpackage import must update that file in the same commit, or
  `tests/tier1/architecture/test_layering.py` will fail naming the unexpected import.
- **Number-stability golden tests.** Seven representative simulation walks check ionic current,
  conductance, transport numbers, electro-osmotic flow, and deposited charge against pinned
  reference values in `tests/tier2/data/number_stability.json`, keyed by mesh content hash. On a
  previously recorded mesh, values must agree to within 10⁻⁸ relative tolerance; on a new
  platform mesh, they must stay within the recorded cross-mesh spread (capped at 10⁻³), except
  on the pinned reference environment (`linux-x86_64/X86_V3`), where an unexpected mesh change
  fails immediately.

  A stability mismatch is always investigated rather than blindly re-pinned. Only after confirming
  a deliberate numerical fix (and updating the corresponding specification clause) are new pins
  recorded, by running the walks with `NANOPNP_RECORD_STABILITY=<dir>` set and merging with
  `uv run tests/tier2/data/merge_number_stability.py <dir> --replace`. A change that moves a value by
  more than 10⁻³ needs a recorded decision by the maintainer: pass `--ruled <name of the decision>` in
  place of `--replace`. Each walk then keeps its new mesh alone, and the script prints each old and
  new value. To register a new platform mesh, pass `--entry <file>` with the record that a CI leg
  printed, and have it reviewed in the pull request.

## Adding an interactive page

The pages under [Explore the model](../explore/index.md) are not programmed one by one. Each is
described in a small study file, from which `nanopnp` plans the solves, exports the results, and
draws the figure. A further page needs a study file, a Markdown page, and its computed data, but no
Python or JavaScript.

### 1. Describe the study

Write `docs/explainers/<name>.yaml` beside the two that are there, starting from the one closest to
your idea:
[`equations.yaml`](https://github.com/willemsk/nanopnp/blob/main/docs/explainers/equations.yaml)
switches parts of the model, and
[`voltage-and-salt.yaml`](https://github.com/willemsk/nanopnp/blob/main/docs/explainers/voltage-and-salt.yaml)
varies its conditions. The keys you will change most:

| Key | What it sets |
|---|---|
| `base` | The case file of which every state is a variation. Reuse `clya.case.yaml` unless you need another pore |
| `switches` | The case keys that a reader can turn off, or a term of the model as `{term: <name>}` |
| `axes` | The case keys that take several values, such as the voltage |
| `couplings` | Switches that turn others off with them, each with the reason that the page shows |
| `claims` | Groups of states that must agree, with the reason. Only a sample of each group is solved, and a sample that disagrees stops the export |
| `budget` | The largest number of states to solve for one value of the axes. A larger study is rejected |
| `mesh_check` | The states to solve again on a second mesh, so that the page can say how far the mesh moves the current |
| `page` | The parts of the figure: `equations`, `curve`, `currents`, `shares`, `maps`, `profile`, `table` |

A term or a correction that an extension registers appears in the equations and the results once the
study names it.

Check the file and see how many states it needs with:

```bash
uv run docs/scripts/explainers.py plan
```

The same command rejects a study that a page cannot show, before anything is solved:

- Each axis gives `path` and `values`, and the values are numbers. The page writes each voltage in
  millivolts, with every digit that it has.
- A study with `switches` has at most six combinations of its axes' values, because the figure
  shown without JavaScript draws one panel for each.
- A study without `switches` has at least one axis. The figure draws the current over the last one,
  whose values must increase.

### 2. Write the page

Write `docs/explore/<name>.md`, named after the study. Copy the front matter and the
`<figure class="np-explainer">` block of an existing page, and change these things in it:

- the link to the data, `../explainers/<name>.json`;
- the four images, `explainer-<name>-light.svg` and `explainer-<name>-dark.svg` for a wide page, and
  the same with `-narrow` before the theme for a phone, with their description;
- the caption under the images;
- the links to the specification, one for each equation shown;
- `data-state`, the state at which the page opens, such as `concentration_M=0.15&bias_V=-0.15`. It
  names axes by the last part of their case key. Without it, the page opens at the first value of
  each axis with every switch on.

Keep the two comment lines `explainer:start` and `explainer:end`. The table between them is
generated, and readers without JavaScript see it in place of the figure. Never type a computed
number into the text around the figure, because it would go stale at the next computation.

Then add the page to `nav` in `mkdocs.yml` and to `docs/explore/index.md`.

### 3. Have the data computed

The solves take hours, so they run as a job on GitHub that only a maintainer starts. Say in your
pull request that the page needs its data. Until they are there the documentation does not build,
because the page links to them. The maintainer then takes the results in with:

```bash
uv run just explainer-data <run>         # the data and the page's table
uv run docs/scripts/explainers.py fetch  # the maps, for the animated figure of the README
uv run docs/scripts/figures.py           # that figure and the one without JavaScript
uv run just docs                         # builds and checks the site
```

The maps are too large for the repository. To see them in a local build, run
`uv run docs/scripts/explainers.py fetch` after `uv run docs/scripts/generate.py` and before
`mkdocs build`.

A study file must not change after its data are computed. The build compares the two and stops when
they differ, because the page would otherwise describe other results than it shows.
