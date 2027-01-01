- **Fixed**
  - A measured file whose header names a column to be read more than once is refused, naming the column (FR-32).
    Earlier, the first column of that name was read with no message, so a plot and its error measures could describe
    another recording.
