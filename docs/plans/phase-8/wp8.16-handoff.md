# WP8.16: hand-off

**Step:** Plan. The plan is reviewed and the 14 findings are fixed. The author's merge of the plan's pull request,
#1056, is next.

**Done:**

- `67069d2` docs: WP8.16 plan draft
- `606e7b5` docs: WP8.16 implementation plan
- `docs: WP8.16 implementation plan, review fixes`: the fixes, the report `docs/code_reviews/wp8.16.md` and this note

**Measured** (at `884ee9a`):

- `typed_number` reads `150 mol/m^3` at the concentration's path as 3/20 and refuses `150 K`; `parsed` leaves
  `150 mol/m^3` a text.
- `case_fields()` lists 134 paths, three of one word.
- The plan's words: 7,567 in all, 2,180 in `### Grounding`, 2,070 in `### Implementation details`, 3,317 outside
  both. The In brief has 268 words.
- No test was run.

**Decided:**

- A charge edit's value keeps e in Study's boxes too; an analyte's charge switches to aC (RUL-8.16-3, RUL-8.16-7).
- A saved difference follows the map's sampling, and the untyped colour ends of both come from the close-up
  (§5.3.5, WB-53).
- A column, an axis and a box show a charge in aC; a single number's text takes its own prefix (160 zC for one e).
- `plain` and the helpers over it take the look as a required argument, so WB-149 has no exception for a message.

**Open:**

- `Scissors` of `lucide-static` 1.89.0 is not checked against the installed package: `web/node_modules` was not
  installed at the plan. `ChartPie` and `Download` are confirmed by the library's documentation.
- The item estimates behind the lanes' judgement are estimates, not measures.
- No question is open to the author.

**Next:** The main session lands the fixes, ticks the *Fresh-context review* box of #1056, makes it ready and
delivers the summary; the author approves the plan by merging it. `/np-carry wp 8.16` then builds part 1 from item 1
of `docs/plans/phase-8/wp8.16-the-audit-and-polish.md`.
