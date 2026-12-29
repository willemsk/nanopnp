---
id: REV-0.1151-4
title: "Renaming a model, or embedding an input, writes into a file of an earlier release"
area: interface
severity: low
status: declined
ruling: 'none; found by the review of part 2 of WP0.1151 (finding 8), 29 December 2026. RUL-0.1151-8: left as it is'
---

# REV-0.1151-4: two edits that a refused file still takes

Owner: none, since RUL-0.1151-8 leaves it as it is.

A case or a physics model of an earlier release is refused when it is read, and every other edit of it in a project is refused
too (§5.3.1; VER-133 (d)). Two edits still write into such a file:

- `Project.models.rename` (`src/nanopnp/api/project/models.py`) writes the new name into the model's own file and into each file
  that names the model.
- `Project.inputs.embed` (`src/nanopnp/api/project/inputs.py`) writes the copy's path into each file that names the input.

Each changes only the name or the path that it was asked to change, and keeps the file's identifier, so the file is refused
afterwards as it was before. [The review of part 2](../../code_reviews/wp0.1151-3.md) left the choice to the author.

*Recommendation:* leave it. A refusal would block a rename until every file that names the model is edited.

**Declined** (RUL-0.1151-8, 29 December 2026): the author leaves both edits as they are, as recommended. No one holds it next.
