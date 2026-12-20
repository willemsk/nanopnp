# Scientific rigour and general bibliography

**Status: Approved — Waves 1, 2, 3, 4a, and 4b complete (combined Wave 4a/4b review complete; awaiting push confirmation).**

## 1. Goal

Improve the scientific rigour of `nanopnp`'s specification, knowledge base, and user documentation by
auditing all physics claims (statements, parameters, and equations) so that each claim is:

1. verified and supported by primary, peer-reviewed literature;
2. supported by an explicit mathematical derivation in `knowledge/` where no single paper supplies
   the exact form; or
3. corrected when inaccurate, or explicitly marked open/paywalled when the primary source or
   supplementary information cannot be inspected directly.

All references live in a single general bibliography (`bibliography/references.yaml`) to which all
documentation layers refer directly.

## 2. Consensus decisions

1. **Bibliography architecture and citation syntax.**
   - **Single source of truth:** `bibliography/references.yaml` (`schema: nanopnp/bibliography/v1`),
     requiring zero new dependencies (`pyyaml` is already a core dependency in `pyproject.toml`).
   - **Generated outputs (committed):**
     - `docs/reference/bibliography.md` (served under *Reference → Bibliography* on the site);
     - `bibliography/references.bib` (standard BibTeX export, also copied to
       `docs/_generated/reference/references.bib` by `docs/scripts/generate.py` so users can
       download it directly from the built site).
   - **Inline citation syntax:** CommonMark reference-style links — for example
     `[Gavish & Promislow (2016)][gavish2016]` — paired with an auto-synced bottom block delimited
     by `<!-- bibliography-refs:start -->` and `<!-- bibliography-refs:end -->`:

     ```markdown
     <!-- bibliography-refs:start -->
     [gavish2016]: ../docs/reference/bibliography.md#gavish2016
     <!-- bibliography-refs:end -->
     ```

     Each definition maps the citekey to the exact POSIX relative path from that Markdown file to
     `docs/reference/bibliography.md#<citekey>`. This works natively on GitHub, MkDocs Material, and
     Zensical with zero MkDocs hooks and zero third-party MkDocs plugins.
   - **Universal heading anchors:** Entries in `docs/reference/bibliography.md` use
     ``### `<citekey>` `` headings so the `#<citekey>` anchor matches identically across GitHub
     GFM, MkDocs/Python-Markdown `toc`, Zensical, and `.claude/scripts/links.py --anchors`.
     (`attr_list` `{#key}` syntax is avoided because GitHub renders it literally.)

2. **Corpus scope.**
   - **In scope:**
     - Specification: `specification/01-introduction.md`, `specification/04-physics.md`,
       physics/mathematics clauses of `specification/06-numerics.md`, analytic benchmarks in
       `specification/07-verification/`, `specification/12-references.md`, and
       `specification/b-comsol-settings.md`.
     - Knowledge base: theory notes in `knowledge/01-physics-epnpns/` through
       `knowledge/06-numerics-fem/`, analytic formulas in `knowledge/08-validation-benchmarks/`, and
       citation cleanup in `knowledge/09-comsol-reference-settings/`.
     - User documentation: `docs/index.md`, `docs/getting-started.md`, `docs/model/index.md`,
       `docs/guide/*.md`, `docs/reference/*.md`, `docs/project/citing.md`,
       `docs/project/physics-models.md`, `README.md`, and `examples/*/README.md` (preserving tested
       `<!-- example: ... -->` command blocks verbatim).
     - Parameter file provenance comments: `data/corrections/willems2020_nacl.yaml` (rendered
       verbatim in the reference documentation).
   - **Out of scope:**
     - Immutable dated records: `specification/history/`, `docs/plans/`, `docs/code_reviews/`, and
       `docs/project/review/`.
     - Pure software-stack notes: `knowledge/07-software-stack/`.
     - Empirical test-run logs unless they state a physical law.
     - Runtime code under `src/` (escalate immediately if an audit finds a physics bug in code or
       in the normative specification).

3. **Normative COMSOL fidelity vs corrections, and web-search policy.**
   - Fix misattributions, background-theory errors, and mathematical/derivation mistakes directly.
   - Preserve COMSOL reference parity for deliberate approximations in the validated `epnp-ns` model;
     document both the approximation and the primary theory transparently and cross-reference
     opt-in switches where they exist.
   - Escalate normative `PHY-`/`NUM-` clause changes or sign-convention changes (for example
     `D = +ε₀ ε_r ∇φ` vs `D = −ε₀ ε_r ∇φ` in `PHY-09`) for explicit author ruling before changing
     normative behaviour.
   - Relax the no-search rule in `CLAUDE.md`: the repository is the primary source for model
     equations, correction functions, and parameters; venture onto the web only afterwards when
     needed to verify primary peer-reviewed literature, DOIs, derivations, literature newer than the
     knowledge base, or library versions and APIs.

4. **Derivations and mathematical formatting.**
   - Place explicit derivations in `knowledge/` (inline or as dedicated concept notes); keep
     `SPECIFICATION.md` concise and normative; keep user guides equation-free per
     `.claude/rules/user-docs.md`.
   - Use plain-text/Unicode notation (`mkdocs.yml` does not enable `arithmatex`, so raw `$...$`
     renders literally on the site).
   - Cross-check non-trivial algebraic and calculus steps with `sympy` (already a core dependency).

5. **Verification rubric, paywall marking, and reference lookup.**
   - Every entry in `bibliography/references.yaml` carries one `verification` value:
     - `verified` — primary work (or open-access full text/preprint) inspected and bibliographic
       metadata confirmed;
     - `metadata-only-paywalled` — DOI and bibliographic metadata confirmed, full text behind a
       paywall;
     - `primary-source` — author's thesis or archival model report serving as the project's
       normative source;
     - `standard` — engineering standard or RFC specification;
     - `software` — software paper or peer-reviewed tool citation.
   - Knowledge-base claim tags:
     - `[verified]` — checked against arithmetic or a cited primary source;
     - `[tested: <test>]` — verified by an in-scope automated test;
     - `[unverified — OPN-nn / paywalled SI]` (or `[unverified — paywalled]`) — source or
       supplementary information is inaccessible or pending open-item resolution.
   - `willemsk/phdthesis-text` (`allpapers.bib` and `mypapers.bib`) may be used as a lookup index
     for metadata discovery, but every entry added to `bibliography/references.yaml` is still
     independently verified.

## 3. Bibliography architecture and tooling integration

- **Source:** `bibliography/references.yaml` (`schema: nanopnp/bibliography/v1`), organised into
  seven categories: `normative`, `electrolytes`, `electrokinetics`, `biology`, `numerics`,
  `software`, and `standards`.
- **Script:** `.claude/scripts/bibliography.py` (stdlib + `pyyaml` only, matching CI's `docs` job
  environment):
  - `--render` writes `docs/reference/bibliography.md` and `bibliography/references.bib`.
  - `--sync-refs` inserts, updates, or removes `<!-- bibliography-refs:start/end -->` blocks across
    tracked Markdown files with exact POSIX relative paths to `docs/reference/bibliography.md#<key>`.
  - `--check` validates the YAML schema, rendered `.md`/`.bib` freshness, reference-style link
    citations against `references.yaml`, absence of manual bibliography definitions outside managed
    blocks, exact relative targets and sorted keys inside managed blocks, and zero orphaned entries.
- **Docs build and checkers:**
  - `docs/scripts/generate.py` rewrites CommonMark reference-style link definitions alongside inline
    links and copies `bibliography/references.bib` to `docs/_generated/reference/references.bib`.
  - `.claude/scripts/links.py` validates CommonMark reference-style link definitions and their
    `#anchor` targets (skipping footnotes, code spans/fences, and prose lines that are not
    link definitions).
  - `.claude/scripts/user_docs_lint.py` exempts only the published citation line directly under
    each entry heading in `docs/reference/bibliography.md` from `US_SPELLING` (published titles
    stay verbatim), keeps `US_SPELLING` active on surrounding prose and metadata bullets and keeps
    `INTERNAL_ID` and `DOLLAR_MATH` active on all lines, and masks reference link definitions from
    prose linting.
- **CI, gate, and prose-only classification:**
  - `.github/scripts/prose-only.sh` classifies `bibliography/references.yaml` and
    `bibliography/references.bib` as prose-only, and `.claude/scripts/bibliography.py`,
    `.claude/scripts/links.py`, and `.claude/scripts/user_docs_lint.py` as non-prose (all three
    are loaded by `tests/tier1/validation/test_bibliography.py`).
  - `uv run .claude/scripts/bibliography.py --check` runs in `.claude/hooks/gate.sh`, `justfile`
    (`docs` and `check-records`), and `.github/workflows/ci.yml` (`docs` job with `--no-sync`).

## 4. Wave-by-wave execution roadmap

### Wave 1 — General bibliography infrastructure, tooling, and policy

**Branch:** `docs/scientific-rigour-wave-1`

- Create `bibliography/references.yaml` with the 23 seed entries with verified metadata migrated from
  `specification/12-references.md` and `docs/project/citing.md` (separating `willems2019` from
  `huang2020` and `huang2022` to fix the misattribution under Huang *et al.*).
- Implement `.claude/scripts/bibliography.py` (`--render`, `--sync-refs`, `--check`).
- Extend `docs/scripts/generate.py`, `.claude/scripts/links.py`, and
  `.claude/scripts/user_docs_lint.py` for CommonMark reference-style link definitions.
- Wire `docs/reference/bibliography.md` into `mkdocs.yml` and `docs/reference/index.md`.
- Migrate `specification/12-references.md` and `docs/project/citing.md` to reference-style
  citations and generate their managed reference blocks.
- Update `CLAUDE.md` (relaxed web-search policy and bibliography script note),
  `.claude/rules/user-docs.md`, `.claude/rules/internal-docs.md`, and
  `knowledge/00-orientation/{03,04}*.md`.
- Wire `bibliography.py --check` into `.claude/hooks/gate.sh`, `justfile`,
  `.github/workflows/ci.yml`, and `.github/scripts/prose-only.sh`.
- Add Tier 1 unit tests in `tests/tier1/validation/test_bibliography.py`.
- Pause for user review before starting Wave 2.

### Wave 2 — Core ePNP-NS physics

**Scope:** `specification/01-introduction.md`, `specification/04-physics.md`,
`specification/12-references.md`, `data/corrections/willems2020_nacl.yaml`,
`knowledge/01-physics-epnpns/`.

- Audit every `PHY-01`–`PHY-26` equation, sign convention, boundary condition, and parameter
  against primary literature.
- Fix misattributions (including `Hai-Lang 1996`, which cites the given name rather than
  Zhang & Han 1996).
- Add missing primary references to `bibliography/references.yaml`: Borukhov 1997, Kilic 2007,
  Bikerman 1942, Gavish & Promislow 2016, Buchner *et al.* 1999, Gramse *et al.* 2013,
  Fumagalli *et al.* 2018, Mills & Lobo 1989, Bianchi *et al.* 1989, Jones & Dole 1929,
  Zhang & Han 1996, Planck 1890, Henderson 1907, Simakov & Kurnikova 2010, Makarov *et al.* 1998,
  Axelsson *et al.* 2015, Rigo *et al.* 2019, Pronk *et al.* 2013, and related papers cited in
  `knowledge/01-physics-epnpns/`.
- Add explicit `sympy`-verified derivations in `knowledge/01-physics-epnpns/` for:
  - asymmetric steric factor `a_i^3 / a_0^3`;
  - Korteweg–Helmholtz dielectric body force and dielectric decrement (including `χ` and the
    wall-distance fit);
  - variable-density Navier–Stokes continuity and momentum equations;
  - Planck liquid-junction potential and Ag/AgCl electrode offset;
  - 3D-to-axisymmetric Gaussian `Ĩ₀` azimuthal kernel;
  - `erfc` per-plane identity;
  - `3δ / (32a)` exclusion-shell average.
- Escalate normative rulings for author decision before altering normative behaviour (in
  particular `PHY-09`'s `D = +ε₀ ε_r ∇φ` vs standard `D = −ε₀ ε_r ∇φ`, plus any other discrepancies
  uncovered).

### Wave 3 — Electrokinetics background

**Scope:** `knowledge/02-electrokinetics-background/` (`01`–`09` and
`plancks-limit-and-the-reversal-potential.md`).

- Audit every statement, equation, and `[std] (unverified)` marker.
- Fix known mathematical defects:
  - `03-pb-vs-pnp-equilibrium-vs-non-equilibrium.md`: Boltzmann integration
    `c_i = c_i0 exp(-z_i φ / (D_i/μ_i))` is invalid when `D_i(⟨c⟩) / μ_i(⟨c⟩)` varies spatially.
  - `08-access-resistance-and-conductance.md`: replace/reconcile `S = π z²` outside the pore with
    the hemispherical area `2π z²` and derive Hall (1975) oblate-spheroid `R_access = 1/(2σd)`.
  - `01-the-electrical-double-layer.md`: verify, derive, or correct
    `τ ~ λ_D L/D − λ_D²/D − λ_D λ_S/D` against Bazant *et al.* (2004) or primary literature.
  - `04-electro-osmosis.md`: derive the constant-`σ_s` cylindrical `I₂(κa)/I₁(κa)` factor from
    Rice & Whitehead (1965).
- Add primary electrokinetics references: Gouy 1910, Chapman 1913, Stern 1924,
  Debye & Hückel 1923, Helmholtz 1879, Smoluchowski 1903, Henry 1931, Goldman 1943,
  Hodgkin & Katz 1949, Bazant *et al.* 2004, Siwy 2006, and any others required by the audit.

### Wave 4a — Numerical methods and analytic benchmarks

**Scope:** `specification/06-numerics.md`, `specification/07-verification/`,
`knowledge/06-numerics-fem/`, `knowledge/08-validation-benchmarks/`.

- Add primary numerical literature: Taylor & Hood 1973, Boffi–Brezzi–Fortin 2013,
  Mercier & Raugel 1982, Bernardi–Dauge–Maday 1999, Slotboom 1973, Brooks & Hughes 1982,
  Do Carmo & Galeão 1991, Gummel 1964, Roache 1994/1998, Celik *et al.* 2008.
- Provide explicit `sympy`-verified derivations for:
  - axisymmetric hoop-strain weak form (`NUM-04`/`NUM-05`);
  - indicator vs reaction-flux conservation equivalence (`NUM-24`–`NUM-26`);
  - domain-form analyte force consistency identity (`NUM-28`);
  - closed-form analytic verification benchmarks in `knowledge/08-validation-benchmarks/`.

### Wave 4b — Nanopore biology, ClyA geometry/charge, analytes/forces, and COMSOL settings

**Scope:** `knowledge/03-nanopore-biology/`, `knowledge/04-clya-geometry-and-charge/`,
`knowledge/05-analyte-and-forces/`, `knowledge/09-comsol-reference-settings/`,
`specification/b-comsol-settings.md`.

- Verify structural, bilayer, and electrophysiology claims (PDB `2WCD` / Mueller *et al.* 2009,
  Soskine *et al.* 2012/2013, Van Meerveld *et al.* 2019, Montal & Mueller 1972, Hille 2001,
  PDB2PQR/PROPKA3/APBS papers, Smart *et al.* 1996 HOLE).
- Reconcile the 24 `(unverified)` markers in
  `knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md` against open-access
  `huang2022` (`PMC9541544`); tag inaccessible supplementary information or COMSOL-file items
  explicitly as `[unverified — OPN-03 / paywalled SI]`.

### Wave 5 — User documentation pass and final repository audit

**Scope:** `docs/index.md`, `docs/getting-started.md`, `docs/model/index.md`, `docs/guide/*.md`,
`docs/reference/*.md`, `docs/project/citing.md`, `docs/project/physics-models.md`, `README.md`,
`examples/*/README.md`.

- Verify every qualitative physics statement in user documentation against the audited
  specification and knowledge base.
- Add concise reference-style citations to key claims without adding equations or internal IDs.
- Preserve tested `<!-- example: ... -->` command blocks verbatim in `examples/*/README.md`.
- Run a complete repository-wide audit confirming zero unverified physics claims lacking an
  explicit tag, zero dangling citations, and zero orphaned bibliography entries.

## 5. Verification gates per wave

Run after staging each wave's changes (and run `sympy` verification scripts for any wave adding
derivations):

```bash
uv run .claude/scripts/bibliography.py --check
uv run .claude/scripts/decisions.py --check
uv run .claude/scripts/duplicates.py
uv run docs/scripts/generate.py
uv run .claude/scripts/links.py --anchors
uv run .claude/scripts/user_docs_lint.py
uv run just docs
uv run ruff check . && uv run ruff format --check .
uv run mypy src/
uv run pytest -m records
```

For waves touching scripts or tests (such as Wave 1), also run the relevant Tier 1 test files
(`uv run pytest tests/tier1/validation/test_bibliography.py tests/tier1/architecture/test_written_architecture.py`)
and verify `.github/scripts/prose-only.sh` behaviour on every new path class.
