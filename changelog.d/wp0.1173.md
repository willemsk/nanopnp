WP0.1173: the development records apart from the documentation (VER-79 amended; RUL-0.1173-1, RUL-0.1173-2). The program
and its results do not change. The [plan](../records/plans/standalone/wp0.1173-separate-development-records.md) records
the work.

- **Changed**
  - The plans, code reviews, review items and design rounds that the development sessions write are in a folder of their
    own, `records/`, and `docs/` holds only documentation. The website keeps every page and its menu, and no longer
    carries about 54 MB of design files that no menu showed. A link from outside to one of these files at its old address
    on `main` stops working.
  - The design rounds' 344 screenshots are on the branch `design-rounds`, so a checkout falls from 172 MB to 76 MB. A full
    clone stays as large as it was. GitHub's "Source code" download leaves out the whole of `records/`.
