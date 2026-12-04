# Reference

Everything in this section except the correction-data page is **generated** at build time from the
code it describes, so it cannot drift from it (VER-45):

| Page | Generated from |
|---|---|
| [Case file](../_generated/reference/case-file.md) | the `nanopnp/case/v0.8` schema: every editable field, its type, default, accepted values and validated default |
| [Field document](../_generated/reference/field-document.md) | the `nanopnp/field/v0.5` models: every key of a supplied field's header, its type, default and meaning |
| [Command line](../_generated/reference/cli.md) | the argument parser: every command and option |
| [Exit codes](../_generated/reference/exit-codes.md) | the exit-code enumeration: every class, and which exception maps to which |
| [Python API](../_generated/reference/api.md) | the docstrings of the public surface, `nanopnp.__all__` |
| [Terms, their cases and the verification ledger](../_generated/reference/terms.md) | the registered models and shipped corrections: each term, its clause and the analytic case that verifies it, with the error or order measured there |
| [Shipped parameter files](../_generated/reference/correction-files.md) | `data/corrections/*.yaml`, verbatim |

The pages are rendered from the live objects each time the site is built, and they are read against
their sources at review (VER-45).
