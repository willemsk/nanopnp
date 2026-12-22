WP8.31: the library of models, in the library and on the command line (FR-50, FR-25, FR-32, FR-38; QR-13; §5.3.1's NOTE
on model files; §5.3.5's NOTE on the project; VER-119, new; the Phase 8 plan's criteria 22 and 23; RUL-8.31-1 to
RUL-8.31-4). The [plan](../docs/plans/phase-8/wp8.31-the-library-of-models.md) records the work; its screens are WP8.32's.

- **Added**: `Project.models.used_by`, `built_on`, `studies_of` and `unused`, which say what uses a model and what it is
  built on, and `tidy`, which deletes the models it is given in one step or refuses them all.
- **Added**: `Project.runs.staleness` and `stale`, which say whether a finished run is out of date and what changed, and
  `Project.models.impact`, the studies and finished runs an edit reaches. A project notes each rename of a model in
  `renames.yaml`, by which a run finds its renamed model.
- **Added**: forks of every kind of model, by `Project.models.fork` and `fork_for_study`; and `send_back`, which moves a
  fork's values into the model it follows, or with `check=True` says what that changes.
- **Added**: `Project.library`, the models of three sources: the project's, the user's own library's and the shipped
  ones. `take` copies one in with its inputs, `save` writes one to the user's library, and `update` and `take_update`
  offer and write what a taken model's source changed. The user's library is `library/` in the user's nanopnp folder, or
  `$NANOPNP_LIBRARY`, which `nanopnp env` prints.
- **Added**: five shipped models in `data/library/`: the physics models `epnp-ns-nacl`, `pnp-ns-nacl` and `pnp-nacl`, and
  a starter pore, `no-structure` with `cylinder-2nm`, a toy geometry.
- **Added**: `nanopnp model`, with `list`, `users`, `stale`, `fork`, `send-back`, `tidy`, `take`, `save`, `updates` and
  `update`. `send-back`, `tidy` and `update` write only with `--yes`.
- **Added**: the public names `ProjectLibrary`, `ModelUsers`, `BuiltOn`, `Impact`, `SentBack`, `Staleness`,
  `LibraryModel`, `Update` and `Origin`.
- **Changed**: a model file may hold `version` and `origin`, and `variant_of` on a model of any kind. A linked variant
  holds any value of its kind, not `charge.edits` alone, and its source may hold `charge.edits`.
- **Changed**: a value set on a linked variant equal to its source's leaves the variant's file, and removing one makes
  the variant follow its source again. `Project.models.set_values` takes `defaults`, the paths to return to their defaults,
  which a variant then holds itself.
