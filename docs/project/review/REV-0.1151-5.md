---
id: REV-0.1151-5
title: "`nanopnp model updates` offers no update where the user's own library is refused, and does not say so"
area: interface
severity: low
status: fixed
ruling: 'none; found by the review of part 2 of WP0.1151 (finding 9), 29 December 2026. RUL-0.1151-9: the command names the library; WP0.1151''s item 55'
---

# REV-0.1151-5: a refused library reads as an unchanged one

Owner: WP0.1151, item 55 (RUL-0.1151-9).

`nanopnp model updates` lists the models of a project whose source has changed since they were taken. The listing
(`ProjectLibrary._listed`) passes over any refusal of a source. Where the user's own library is refused, as one of an earlier
release is until it is edited, the command prints "no update is offered", although it read nothing from that library.
`nanopnp model list` names the refused library since [the review of part 2](../../code_reviews/wp0.1151-3.md), which left this
command as it was because the part had not changed it.

*Recommendation:* name the refused library, as `nanopnp model list` does: in the text, and under `refused` with `--json`.

**Ruled** (RUL-0.1151-9, 29 December 2026): it is fixed in this stack. WP0.1151's part 10 does it (item 55).

**Fixed** on 29 December 2026 (WP0.1151, item 55). The command names each refused library, and each model that is refused
itself or whose source is, which the listing passed over too. "no update is offered" stands only where everything was read.
