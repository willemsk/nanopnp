# Project

`nanopnp` is developed openly on
[GitHub](https://github.com/willemsk/nanopnp) against a written scientific specification. It is
currently pre-alpha and maintained by a single author.

## About and contributing

<div class="grid cards" markdown>

-   :material-account-group-outline:{ .lg .middle } **[Contributing](contributing.md)**

    ---

    Overview of setup, quality guards, and how to report verification findings or submit pull
    requests.

-   :material-format-quote-close:{ .lg .middle } **[Citing](citing.md)**

    ---

    How to cite both `nanopnp` and [Willems et al. (2020)][willems2020].

-   :material-tag-outline:{ .lg .middle } **[Release notes](../_generated/project/changelog.md)**

    ---

    Tagged releases and what each version delivered.

-   :material-scale-balance:{ .lg .middle } **[Licence](licence.md)**

    ---

    BSD-3-Clause source licence, GPL-2+ runtime obligations, and third-party notices.

</div>

## Developer guides

<div class="grid cards" markdown>

-   :material-function-variant:{ .lg .middle } **[Adding a physics model](physics-models.md)**

    ---

    Walkthrough of implementing a new physics model, using `poisson` as an example.

-   :material-package-up:{ .lg .middle } **[Updating a dependency](updating-a-dependency.md)**

    ---

    Procedure for upgrading locked dependencies with numerical stability verification.

-   :material-speedometer:{ .lg .middle } **[The reference sweep](../_generated/project/reference-sweep.md)**

    ---

    Throughput benchmark sweep and how to run it.

-   :material-swap-horizontal:{ .lg .middle } **[COMSOL export contract](../validation/comsol-export-contract.md)**

    ---

    Specification for optional field-level comparisons against COMSOL exports.

</div>

## Engineering records

These open records document the architecture, design reviews, and development history of `nanopnp`.
In the sidebar they are collapsed into three subsections under **Engineering records** so
day-to-day navigation stays focused on user and contributor guides.

| Area | Pages |
|---|---|
| **Architecture & modularity** | [Architecture](../_generated/project/architecture.md), [Architecture survey](architecture-survey.md), [Modularity report](../_generated/project/modularity.md), [measurements](../_generated/project/modularity-measurements.md), [findings log](../_generated/project/modularity-findings.md), [Workbench design](../_generated/design/workbench.md), [Kernel design](../design/kernel.md) |
| **Ground-up review** | [Ground-up review](ground-up-review.md) and its appendices (methodology, blind designs A–C, evidence, alternatives, walk, challenge) |
| **Registers & process records** | [Decisions register](../_generated/project/decisions.md) ([closed](../_generated/project/decisions-closed.md)), [Review register](../_generated/project/review-register.md), [Plans](../_generated/project/plans.md), [Code reviews](../_generated/project/code-reviews.md), [Design reviews](../_generated/project/design-reviews.md), [Carry time](carry-time.md) |

<!-- bibliography-refs:start -->
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
