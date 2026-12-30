# WP0.1201 hand-off, plan

- **Step:** Plan, its fresh-context review's findings applied. [The plan](wp0.1201-screen-items.md) waits for this
  commit's land and the author's merge of pull request 1201.
- **Done:** `4d81c27` docs: WP0.1201 plan draft; `9886898` docs: WP0.1201 implementation plan; `docs: WP0.1201
  implementation plan, review fixes`, the commit that holds this note.
- **Measured:**
  - The review reported 12 findings on `238b2b0`, 8 important and 4 nits. All hold and all are fixed; four are fixed
    otherwise than proposed ([the report](../../code_reviews/wp0.1201.md)).
  - The least contrast of a line or its casing over a map's colours: 2.43 with today's role colours over a casing in the
    ground's colour, 1.20 over one in the ink, and 3.0 with the line moved to 9:1 from the ground.
  - The In brief holds 274 words, unchanged.
- **Decided:** Nothing that the plan's *Decisions* or the report does not hold. No ruling changed.
- **Kept outside the checkout:** `<git common dir>/wp0.1201/before/`, today's screens for the digest, and
  `<git common dir>/wp8.08/pore-f41b8e14809d`, the pore's built project.
- **Open:** Nothing blocks. In pull request 1201's body, the gate's box and the *Fresh-context review* box are unticked:
  the main session ticks both once this commit has landed. Its links to the plan and the report name the branch
  `plan/screen-items`.
- **Next:** The main session lands this branch (`uv run just land <log>`), ticks the two boxes and makes pull request
  1201 ready (*Making it ready* in `.claude/workflow/pr.md`). After the author's merge, `/np-implement wp 0.1201` starts
  at item 1 of the plan, `src/nanopnp/gui/web/when.py`.
