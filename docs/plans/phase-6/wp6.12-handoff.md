# WP6.12 hand-off

## Step

Implement, done: items 1 to 6 are committed and ticked, the plan's Status is `delivered`, and the pull request,
[#231](https://github.com/willemsk/nanopnp/pull/231), head `claude/clever-lamport-4y01q3`, has its body brought to
the tree. The package is ready for `/np-ship wp 6.12`.

## Done

- `3ef64e4` feat: each registered model a list of kernel terms, its declared terms derived
- `52d9ac1` feat: poisson, pb and pb-linear composed from their terms
- `6120ff2` docs: WP6.12 hand-off, implement items 1 to 3
- `4984881` refactor: physics/models.py split into interface, registry and the model modules
- `13e8996` docs: WP6.12 hand-off, implement item 4
- `2861183` docs: WP6.12 records, MOD-10 fixed (item 5's Outcome and item 6)
- This commit: this note.

## Measured

- Item 5's run (`.git/wp6.12/walks.log`, tree `13e8996`): 43 passed in 308 s, none skipped; largest relative drift
  2.898 × 10⁻¹² (`2wcd-charged`, `currents_A[Cl-]`). Each walk's figure is in item 5's Outcome.
- The strict documentation build (`uv run just docs`) on `2861183`'s tree: exit 0, `mkdocs.yml` unchanged.
- The commit hook passed on `2861183` after `ruff format` reflowed the code block of `docs/project/physics-models.md`.

## Decided

- `architecture-survey.md` is a dated survey whose reports stay unedited: its header gains a pointer from
  `physics/models.py` to the five modules, and nothing below it changes. `modularity.md`'s measured tables, dated
  `97f2b3d`, keep the old path; MOD-10's section gains a **Fixed** paragraph.
- QR-13's text drops "against NGSolve directly until the kernel's packages compose them", now past.
- `holds-now.yaml`: BC1, BC4 and BL6 lose `open: WP6.12`; BL1 names VER-56 in its place.
- The PR body's Identifiers table lists the VER-56 and VER-65 tests by name; its Cost line says about 1.5 agent
  hours and 2 touches so far.

## Open

None.

## Next

`/np-ship wp 6.12` (Sonnet 5.5, medium), within `/np-carry wp 6.12`: read `.claude/skills/np-ship/SKILL.md` and its
`wp.md`, and start at its §0 from PR #231. After the merge the author may delete `prototype/wp6.09-kernel` (BJ3).
