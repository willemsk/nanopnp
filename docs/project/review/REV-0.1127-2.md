---
id: REV-0.1127-2
title: "The reason why two factors go off together reads heavily"
area: documentation
severity: low
status: deferred
ruling: 'none; found by the screen review of WP0.1127''s part 4, 28 December 2026. Deferred to the next computation of the explainers'' data, because the text stands in the file whose digest guards the running one'
---

# REV-0.1127-2: "by the share that its like slows their diffusion"

Owner: whoever next starts the explainers' computation, the restart of run 52245171592 included, if it needs one.

`docs/explainers/equations.yaml` gives the reason why the mobility's wall factor takes the diffusivity's off with it. Its
first sentence is hard to follow: "Near the wall this factor slows the ions' drift by the share that its like slows
their diffusion." The index holds the digest of the whole file, and `take` and `check` refuse data that were computed
from another one, so a change of one word would throw away three to five hours of machine time.

*Recommendation:* change it to "Near the wall, one factor slows the ions' drift and another slows their diffusion
equally." before the next computation starts. A digest that leaves out what only a reader sees (`why:`) would allow the
change at any time, but the data of the running computation carry the present one.
