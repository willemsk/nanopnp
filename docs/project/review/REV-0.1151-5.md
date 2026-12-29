---
id: REV-0.1151-5
title: "`nanopnp model updates` offers no update where the user's own library is refused, and does not say so"
area: interface
severity: low
status: open
ruling: 'none; found by the review of part 2 of WP0.1151 (finding 9), 29 December 2026. Recommended as a chore, which the author starts'
---

# REV-0.1151-5: a refused library reads as an unchanged one

Owner: a chore on `src/nanopnp/api/project/library.py` and `src/nanopnp/cli/models.py`, which the author starts.

`nanopnp model updates` lists the models of a project whose source has changed since they were taken. The listing
(`ProjectLibrary._listed`) passes over any refusal of a source. Where the user's own library is refused, as one of an earlier
release is until it is edited, the command prints "no update is offered", although it read nothing from that library.
`nanopnp model list` names the refused library since [the review of part 2](../../code_reviews/wp0.1151-3.md), which left this
command as it was because the part had not changed it.

*Recommendation:* name the refused library, as `nanopnp model list` does: in the text, and under `refused` with `--json`.
