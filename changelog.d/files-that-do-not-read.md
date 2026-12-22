A file that does not read is refused by its name, and nothing is written over it
([the review](../docs/code_reviews/pr973.md), CR-51, CR-54, CR-57, CR-63 and CR-68 to CR-72).

- **Changed**: `nanopnp sweep run --index` refuses `--csv`, `--fail-fast` and `--workers` above 1, which had no effect there.
- **Changed**: the exit code is 141 where the program reading the output stops early, as `head` does. It could be 1, with a
  message about an unexpected error. A command that failed keeps its own code.
- **Fixed**: a workbench settings file with a mistake in it is kept as `workbench.yaml.bak`. The next change of a setting
  wrote over it, and every other setting was lost.
- **Fixed**: a project file with a mistake, or in an encoding other than UTF-8, gives the workbench's own message in every
  form. One study file could stop the Physics form of a sound model.
- **Fixed**: a YAML file with a value that cannot be, such as the date `2020-13-45`, is refused by its name. It was an
  internal error.
- **Fixed**: `inspect`, `run`, `sweep plan`, `sweep run` and `validate` refuse a file that does not read with exit code 3, and
  a log file that cannot be opened is a usage error. They reported an internal error.
- **Added**: `EXIT_PIPE` in `nanopnp.core.errors`.
