# Library

The **Library** lists the models you can use in a study, from three sources: *This project*, *My
library* (your own collection, shared by all your projects), and *Shipped* with nanopnp. Under them,
*In use*, *Unused*, and *Updates* list the project's models that a study uses, that none does, and
whose source has a newer version. The *Models* table describes each model in a line written from its
values, with the studies that use it, its state, and its source. The *Matrix* tab beside it shows
which study uses which model; click an empty place to use that model in that study.

![The Library suite: the tree of sources, and the table of the project's and the shipped molecular, continuum and physics models, each with a description, the studies that use it, its state and its source](../img/workbench-library.png)

## Make, take, and tidy models

- **Make and manage models.** Select *This project* to make a new molecular, continuum, or physics
  model. Select a model to open it in its suite, use it in a study, clone, rename, or delete it, or
  save it to your library. *Fork* makes a model that follows this one, and *Send back* moves a
  fork's own values into its source, after listing the studies and runs this affects.
- **Take a model.** *Take into the project* copies a model from your library or from the shipped
  ones, together with its input files. The project then works without the source. When the source
  changes, *Updates* lists each value it would change, with the value you took, the value you have
  now, and the source's; tick the ones you want.
- **Tidy up.** *Unused* lists the models no study uses, ticked; *Tidy unused* deletes the ticked
  ones after one question. Runs keep the values they were solved with, and `Ctrl+Z` brings the
  models back.
- **Your library** is a folder of models, `library/` in your configuration directory unless you
  choose another under Settings › *Runs and storage*, *Your library's folder*, or set
  `$NANOPNP_LIBRARY`. *Open my library* opens it as a project so that you can edit its models.
  Undoing *Save to my library* restores your project only: the library keeps its copy.

## Change a study's model

*Change…*, in a model's menu in the project tree, on the map, and in **Study setup**, opens a window
with the sources on the left, their models in the middle, and, on the right, only the values that
differ from the model in use. *Use* (or *Copy in and use*, for a model from outside the project)
puts the picked model in the study.
