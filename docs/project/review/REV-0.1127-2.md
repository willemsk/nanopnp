---
id: REV-0.1127-2
title: "The reason why two factors go off together reads heavily"
area: documentation
severity: low
status: deferred
ruling: 'none; found by the screen review of WP0.1127''s part 4, 28 December 2026. Deferred to the next computation of the explainers'' data, because the text stands in the file whose digest guards the present one. Phase 16, which computes the explainers'' data next, owns it (RUL-p1150-9)'
---

# REV-0.1127-2: "by the share that its like slows their diffusion"

Owner: Phase 16, figures and explainers, which next starts the explainers' computation (RUL-p1150-9).

`docs/explainers/equations.yaml` gives the reason why the mobility's wall factor takes the diffusivity's off with it. Its
first sentence is hard to follow: "Near the wall this factor slows the ions' drift by the share that its like slows
their diffusion." The index holds the digest of the whole file, and `take` and `check` refuse data that were computed
from another one, so a change of one word would ask for a new computation, three hours of machine time.

*Recommendation:* change it to "Near the wall, one factor slows the ions' drift and another slows their diffusion
equally." before the next computation starts. A digest that leaves out what only a reader sees (`why:`) would allow the
change at any time, but the pinned data carry the present one.

**The author's marks of 28 December 2026** ask that the words of these pages read as a scientific text
([review](../../design/reviews/2026-12-28-explainers.md)). The indexes hold these sentences too, so they wait for the same
computation:

- `docs/explainers/equations.yaml`, the claim: "Both reservoirs hold the same salt, so without the field's pull nothing
  moves." Change it to "Both reservoirs contain the same salt concentration, so without migration nothing drives
  a current."
- `src/nanopnp/validation/explainer_export.py`, a refusal: "The ions would take up 104.3% of the space at one place, and
  the limit is 100%." Change *take up* to *occupy* and *at one place* to *at one position*.
- `src/nanopnp/physics/registry.py`, the corrections: "It adds nothing by itself. It sets how the other terms read their
  properties." Change it to "The corrections add no term of their own. They modify the properties used in the other
  terms." The workbench shows this sentence too. Until then the page writes the old one right under the heading
  *Corrections*, without the prefix "Corrections:".
- `src/nanopnp/physics/terms.py`, the note on a force that is applied in another equation: "The solve applies this
  force here: Body force." Change it to "The body force acts in this equation."
- `src/nanopnp/physics/terms.py`, the variable density: "Each equation above that writes $\varrho$ uses it." Change it to
  "This density applies in every equation that contains $\varrho$."
