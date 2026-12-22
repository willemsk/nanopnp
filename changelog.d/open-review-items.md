The review items that pull requests 957 and 961 left open are resolved: REV-p957-1 to REV-p957-3 and REV-p961-1 to
REV-p961-3 (RUL-p957-7).

- **Added**: a run keeps its own copy of each correction file its case names by path, in `corrections/` in its folder. Its
  fields and section currents, a reproduction and a rebuild use the copy, so you can edit, move or delete your file, and
  exports take the copies along. A run made before this has no copy, and is refused as before if its file changed.
- **Added**: the workbench marks a run whose models changed since it was solved as *out of date*, with the first value that
  changed, in Study and in Analysis. Study's *Case* and forms and the project map now follow a model changed while they are open.
- **Added**: *Zoom to* on a result's map lists the whole region and the pore. *Cut values* says what each section's average
  covers, and `SectionValues` gains `solids`.
- **Added**, in the plugin interface (version 0): a view's `share`; the tool state `stale` with an optional `tip`; a tree
  node's `stale`; `tool` for `app:show-field`; `stale` on a scene's head, `outline` on a label, `mirrored` on a cut's
  mark, `outdated` on a table's rows, `also` on a filled region and `banded` on a plot. A tree's
  `empty` note shows in the view area while no view is open, the tree giving its title alone.
- **Changed**: *Run study* is held, with the reason and a link to the field, while a check refuses the study. A
  run that a check refused reads *blocked* everywhere, and one that was dropped or cancelled reads *stopped*.
- **Changed**: a model or a study that cannot be read or resolved is *blocked* wherever the workbench names it, and a value
  that must be positive says so shortly, as *It must be > 0 nm.*
- **Changed**: one notice stands for the last undo or redo, with the value it went from and to. *Convergence* opens taller,
  with the rung numbers above its plot, and areas side by side keep their shares when the window or the bottom panel
  changes size.
- **Changed**: a sweep axis that holds one number twice, such as `1` and `1.0`, is refused, and so is a structure download
  over 1 GiB.
- **Changed**: `nanopnp.pipeline.case.resolve` takes `corrections=`, `nanopnp.api.project.transfer.importing` takes staged
  copies, and `nanopnp.api.reproduce.check_inputs` returns the copies to read.
- **Fixed**: importing, embedding or taking a large input file, and adopting runs from another disk, no longer stop another
  program from saving to the project. An import, or a save to your library, that fails at its end leaves nothing behind,
  and no longer keeps another program from saving to the library.
- **Fixed**: a library folder that is a link can no longer take a model from itself or save one to itself.
- **Fixed**: a YAML file whose aliases expand without end, or that contains itself, is refused; it stopped the program. A
  date that does not exist, in a correction, field or reference file, is refused by the file's name.
- **Fixed**: `nanopnp gui` and *Open in Marimo* no longer end in a traceback when another program answers on their port, and
  a broken download of a structure is refused in words.
- **Fixed**: a power cut leaves no empty store entry, project file, model, study, copied input or run record, and an empty
  entry that an earlier version left is made again.
- **Fixed**: an export without fluid fields removes the fluid files of an earlier export in the same folder.
- **Fixed**, in the workbench's maps: a cut along z stands on both halves of a mirrored map; labels of near cuts are not
  drawn over one another; colour bars have numbers between their ends, and their note gives the range of the whole field;
  and names stay inside the frame. A cut that an earlier version stored at a negative radius is read at its radius.
- **Fixed**: a study or a model whose file holds two refused values can be corrected one value at a time.
- **Fixed**, in the workbench's Study: a model file outside the project is named by its path, where the project's model of
  the same name was shown and opened; and a problem with a value the study sets itself links to *Study setup*.
- **Fixed**, in the workbench's molecule view: a click made while the view still reads what it drew picks its residue. It
  picked nothing, now and then or, on a slow computer, each time.
- **Fixed**, in the workbench's frame: a problem's link brings its field into view; a wrong word in a model file is shown as
  it is, where the default was shown; *Runs* and *Rungs* no longer cut off columns; and the tree breaks no name inside a
  word.
