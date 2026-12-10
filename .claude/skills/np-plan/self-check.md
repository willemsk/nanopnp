# The self-check of a plan

A plan's writer runs it before the commit (`write.md`'s *Finishing*), and `review.md`'s *The review*
runs it as a work package's review (§8.2.56 BF3).

A fixed list, run by the session or helper that holds the plan, on the plan as committed or about to
be. Read the code it names at this head; run no tests. Each line passes, or is fixed, or is a finding
for step 3 of `review.md`'s *The review*.

1. Each claim of `### Grounding` holds at this head: the symbol exists and does what the line says.
2. Each decision agrees with `SPECIFICATION.md` and the author's rulings, and its *Why/source* says
   "ruled by the author" with the ruling, or "decided by the plan".
3. Each choice that changes what a user sees, moves the scope or trades time against quality was put
   to the author (*Putting the decisions to the author* in `wp.md`).
4. Each work item names its files, its decisions, its executor (`write.md`'s *Work items*) and a
   done-criterion, which names its test files or "the land's push gate", with the file of any `ci`
   test that checks its code, never "Tier 2" or "the carried tests" alone, or for an item outside the
   test scope "the code and review say so"; an implementer can write it without opening a file the
   plan does not name or choosing between two behaviours.
   Where the author was asked about lanes, the `Lanes` row is there; where the plan has lanes, each
   point of `.claude/workflow/lanes.md`'s *Can it be split* holds and the row's estimates meet its
   *Does it pay*.
5. Each verification row says how its test gets the object it checks; a decision that says *never*,
   *always* or *every* has one assertion per point of failure; each claimed in-scope `VER-`/`VAL-` has
   its row.
6. The sections of `wp.md`'s *What to write* are present, the counts are within *The caps* with
   their 10%, and the In brief is within 275 words, with no identifiers or backticks.
7. Each deferral in `### Out of scope` names its owner; each open question blocks the build.
8. A change of specified behaviour amends its clause in the same commit.
