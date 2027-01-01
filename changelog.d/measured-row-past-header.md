- **Fixed**
  - A measured file's row with a value past the header's last named column is refused, naming its line (FR-32). Earlier,
    it was read by the cells' places with no message, so a row written with decimal commas gave other numbers. A row that
    is short, or whose extra cells are empty, is read as before. A file that a project already holds with such a row is
    refused when it is next read: correct the row in its copy in the project's `inputs/` folder.
