# Library

The **Library** suite lets you browse, reuse, copy, and tidy the molecular, continuum, and physics
models available to your studies. It gathers models from three sources: *This project*, *My
library* (your personal collection shared across projects), and *Built-in* (presets that come with
`nanopnp`).

Under those sources, three filters group your project's models by status: *In use*, *Unused*, and
*Updates* (models whose library source has changed since you copied them). The *Models* table
summarises each model's key parameters, linked studies, state (*in use*, *unused*, *update
offered*, or *copied*), and source; the *Matrix* tab
maps studies against models—click any empty cell to assign that model to that study.

![The Library suite: the tree of sources, and the table of the project's and the built-in molecular, continuum and physics models, each with a description, the studies that use it, its state and its source](../img/workbench-library.png)

## Managing, sharing, and tidying models

- **Create, copy, and edit:** Select *This project* to create a new molecular, continuum, or
  physics model. Select any existing model to open it in its suite, assign it to a study,
  duplicate, rename, delete, or save it to your personal library. *Duplicate* makes an independent
  second model. *Make linked copy* makes a model that inherits unchanged fields from its source;
  *Move changes to …* merges the copy's overrides back into its source after previewing the
  affected studies and runs.
- **Copy from a library:** Click *Copy into the project* to copy a model and its input files from
  *My library* or *Built-in* into the active project so the project stays self-contained. When a
  library source is updated later, *Updates* compares the value you originally copied, your current
  project value, and the library's new value—tick whichever changes you want to adopt.
- **Tidy unused models:** Open *Unused* to see the models not referenced by any study, each ticked.
  *Tidy unused* deletes the ticked ones after asking. Existing runs retain their recorded values,
  and `Ctrl+Z` restores deleted models.
- **Your personal library:** Stored in `library/` inside your `nanopnp` configuration directory
  (override via *Settings → Runs and storage → Your library's folder* or `$NANOPNP_LIBRARY`). Click
  *Open my library* to edit your library directly as a project. Undoing *Save to my library*
  reverts only the active project, leaving the library copy intact. A library made with version
  0.10.0-alpha.1 or earlier is left out, and unchanged, until you
  [bring it up to date](../case-files.md#files-from-earlier-versions). Until then,
  `nanopnp model updates` names it instead of reporting that no update is offered.

## Swapping a study's model

Clicking *Change…* in the project tree, on the project map, or in **Study setup** opens a
three-column picker: sources on the left, available models in the middle, and a diff of parameters
that differ from the current model on the right. Click *Use* (or *Copy and use* for an external
library model) to switch the study to the selected model.

For scripted equivalents (`project.library` and `nanopnp model`), see
[Managing a project's library of models](../python.md#a-projects-library-of-models).
