# A sub-agent item

`wp.md` beside this file sends a session here when an item's **Executor** names a sub-agent
(§8.2.16 R6, R11). Under `/np-carry`, a helper hands the start back as `WORKER` (`helper.md`).

Give the item to a new agent of the type and model its **Executor** names (Agent tool). Give it:

- the item's text and its done-criterion;
- the plan's *Implementation details* for the item;
- the clauses the item cites;
- `wp.md`'s *How the work lands*.

- The worker edits, runs the item's checks and commits. It replies with the commit and the checks it
  ran, and nothing more. This session ticks the item.
- Before the next item, run the item's check again yourself. If it fails, revert the commit and give
  the item to a new worker once, then to the next model.
- Do not read the worker's files into this session.
