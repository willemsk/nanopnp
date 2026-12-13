# A sub-agent item

`wp.md` beside this file directs the session here when an item's **Executor** names a sub-agent (§8.2.16 R6, R11). Under `/np-carry`, a helper hands the launch back as `WORKER` (`helper.md`).

Assign the item to a new agent of the type and model named in its **Executor** using the `Agent` tool, and provide it with:

- the item's text and its done-criterion;
- the plan's *Implementation details* for the item;
- the clauses cited by the item;
- the *How the work lands* section of `wp.md`.

- The worker edits the files, runs the item's checks, commits, and replies with only the commit and the checks it ran; this session then ticks the item in the plan.
- Before starting the next item, run the item's checks again yourself; if they fail, revert the commit and retry the item once with a new worker before escalating to the next model.
- Do not read the worker's files into this session.
