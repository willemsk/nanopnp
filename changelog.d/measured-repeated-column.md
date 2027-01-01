- **Fixed**
  - A measured file whose header names a column to be read more than once is refused, naming the column (FR-32).
    Earlier, the first column of that name was read with no message, so a plot and its error measures could describe
    another recording. A file that a project already holds with such a header is refused when it is next read: rename
    the extra columns in its copy in the project's `inputs/` folder.
