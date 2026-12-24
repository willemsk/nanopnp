A project's files keep the same bytes on Windows when a value is set and set back (FR-25).

- **Fixed**: on Windows, the first change of a model or study wrote its file with Windows line ends. Setting the value back
  then left other bytes than before, so a sweep over that model could be planned into a second folder, and *Runs* could list
  it twice. The items and sweep files that an exported project rewrites are written the same way as on Linux and macOS too,
  and so is an outline that Meso saves.
  A file saved on Windows by an earlier version keeps its line ends until it is next saved, and that save can still move its
  sweep once.
