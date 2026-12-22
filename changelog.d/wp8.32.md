WP8.32: the project tree by study, the project map and the Library (FR-50, FR-31, FR-32; IF-09; QR-13; VER-120, new;
VER-78 (a), VER-102, VER-106 (h), VER-108 (b) and (f), VER-116 (q); the Phase 8 plan's criterion 24; RUL-8.32-1 to
RUL-8.32-6). The [plan](../docs/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md) records the work.

- **Added**: the suite *Library*, `Ctrl+Alt+0`: the project's models, the user's own library's and the shipped ones, in a
  table that says what each model is and in a matrix of models against studies, with every action on a model, *Tidy
  unused* and the updates a taken model's source offers.
- **Added**: the project map, a column a study and a row a stage, on which a project opens. It lights what a change of a
  model reaches.
- **Added**: *Change…*, a window that lists the models of every source and how each differs from the one in use.
- **Added**: a note over the form of a model several studies use, with *Fork for this study*; and on the map, how many
  of a study's runs are *out of date*, with the first value that changed.
- **Added**: *Back*, `Alt+Left`, over the tab's last 50 places.
- **Added**: `Project.library.differences`, `Project.studies.clone` and `ladder_off`, and `study=` on
  `Project.library.take`, which names the model taken in a study in one step.
- **Added**: the setting *library_folder*, the folder of the user's library, which `$NANOPNP_LIBRARY` overrides.
- **Added**: to the plugin interface, the commands `app:dialog` and `app:dialog-close`.
- **Changed**: the project tree lists each study with its models and their tools, in place of a heading for each kind of
  model. A model no study uses stands in it only while it is selected.
- **Changed**: a fork's values are set in Molecular's *Prepare structure*, *Ensemble* and *Protonation*, which held a
  linked variant's before, and a fork's form shows what its source gives beside each value of its own. A reset of such
  a value follows the source again, by `resets=` of `Project.models.set_values`.
- **Changed**: a study made over, or given, a physics model solved in one step takes `numerics.continuation: none`. The
  key stays when the model changes, and Study setup says that continuation is off.
- **Fixed**: what another program wrote to a project's results while the workbench read them was shown only after the
  next change; the tree of results now shows it within a second or two.
- **Removed**: Study setup's graph and its three lists of models, which the map and *Change…* replace.
