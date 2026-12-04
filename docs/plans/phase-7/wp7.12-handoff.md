# WP7.12 hand-off

**Step.** Implement, after item 1; item 2 is handed to a Sonnet worker (its Executor), whose reply comes back
with the next helper's prompt.

**Done.** `b70999f` feat: the verification ledger's file, fixture, marker and recipe (WP7.12 item 1);
`8269534` docs: tick WP7.12 item 1; this note's commit. The branch restarted from `origin/main` at `d450fd1`.

**Measured.** `tests/tier1/test_ledger.py`: 6 tests, 0.06 s. A scratch test taking `ledger`, under
`NANOPNP_RECORD_LEDGER` with `-m ledger -n 2`, was selected alone of its file's two and wrote the file; compared
without the variable it passed at the stored value and failed at 1.5 times it, naming `uv run just ledger`.
This platform reads `linux-x86_64/AVX512_SPR`.

**Decided.**

- `LedgerFile.find(test, quantity)` and the constants `DRIFT_TOLERANCE`, `ROUND_OFF`, `RECORD_COMMAND` in
  `validation/ledger.py`; `compare` names `uv run just ledger` in each message.
- The fixture fails naming the file and `uv run just ledger` where `tests/data/ledger.json` is missing; it reads
  the file once a process. The summary writes the ledger on the controller alone (no `workerinput`).

**Open.** None.

**Next.** On the worker's reply: run item 2's check yourself, `uv run pytest tests/tier2/test_mms.py
tests/tier2/test_electrostatic_benchmarks.py tests/tier2/test_pnp_benchmarks.py
tests/tier2/test_access_conductance.py tests/tier2/test_stabilised_mode.py tests/tier2/test_poisson_layers.py
tests/tier1/test_corrections.py -n 4 --dist loadfile`; where it passes and `tests/data/ledger.json` is committed,
tick item 2 in `docs/plans/phase-7/wp7.12-the-verification-ledger.md` in its own commit and start item 3,
`src/nanopnp/validation/mms.py`, reading the plan's D5, D7 and *Implementation details*, item 3. Where it fails,
`git revert` the worker's commit and hand item 2 to a new worker once.
