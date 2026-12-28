# Reference

Apart from the overview of correction data files, every page in this section is **automatically
generated** from the live codebase or from `bibliography/references.yaml`, so it stays in sync with
the implementation and cited literature.

## Schemas and interfaces

<div class="grid cards" markdown>

-   :material-file-cog-outline:{ .lg .middle } **[Case file](../_generated/reference/case-file.md)**

    ---

    Complete `nanopnp/case/v0.10` schema: every field, type, default, accepted values, and validated
    default.

-   :material-grid-large:{ .lg .middle } **[Field document](../_generated/reference/field-document.md)**

    ---

    Header keys, types, and defaults for supplied external field files (`nanopnp/field/v0.5`).

-   :material-console:{ .lg .middle } **[Command line](../_generated/reference/cli.md)**

    ---

    Every `nanopnp` subcommand and option, generated directly from the CLI parser.

-   :material-exit-run:{ .lg .middle } **[Exit codes](../_generated/reference/exit-codes.md)**

    ---

    Exit-code classes and how exceptions map to them.

-   :material-code-braces:{ .lg .middle } **[Python API](../_generated/reference/api.md)**

    ---

    Public classes and functions exported in `nanopnp.__all__`.

</div>

## Physics parameters and literature

<div class="grid cards" markdown>

-   :material-check-decagram-outline:{ .lg .middle } **[Terms, their cases and the verification ledger](../_generated/reference/terms.md)**

    ---

    Registered physics models, shipped corrections, and the analytic benchmarks verifying each term.

-   :material-database-cog-outline:{ .lg .middle } **[Correction data files](corrections.md)**

    ---

    How versioned electrolyte parameter files work, what the shipped curves look like, and how to
    select one.

-   :material-file-document-multiple-outline:{ .lg .middle } **[Shipped parameter files](../_generated/reference/correction-files.md)**

    ---

    Verbatim contents of `data/corrections/*.yaml`, including coefficient provenance.

-   :material-book-alphabet:{ .lg .middle } **[Bibliography](bibliography.md)**

    ---

    Peer-reviewed literature, normative sources, numerical methods, and standards cited across the
    documentation, with BibTeX.

</div>
