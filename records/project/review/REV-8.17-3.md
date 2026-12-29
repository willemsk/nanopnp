---
id: REV-8.17-3
title: Another project with an item of the same name shows the first project's hidden series and ranges
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 31, as recommended
---

# REV-8.17-3: another project with an item of the same name shows the first project's hidden series and ranges

*Area:* interface. *Severity:* low. *Found:* WP8.17's review of part 3 ([the report](../../code_reviews/wp8.17-4.md),
finding 11), in `web/src/platform/workbench.ts`. The code is older than the package, and the finding was read, not run.

A plugin's values kept in the browser tab are named by the view alone. A tab that opens a second project folder with an
item of the same name therefore shows the first project's hidden series, ranges and sorts.

*Recommendation:* a chore that keeps each plugin's values by the project's folder, with a way for a plugin to keep a
preference across projects.

*Fixed:* WP8.19's item 31. `state.get` and `state.set` of a plugin hold its values under the project's folder, and
`state.shared` holds a preference for every project.
