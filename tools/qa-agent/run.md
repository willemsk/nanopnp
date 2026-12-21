# Running a QA pass

The pass is one run of the agent `np-qa` (`agent.md` beside this file). This session starts it and reports; it walks no scenario itself, because only the agent's own hook guards a walk.

1. **Check the build.** If `src/nanopnp/gui/workbench/static/index.html` or a wheel in `tools/comment-mode/dist/` is missing, or `web/`, `tools/comment-mode/` or `src/nanopnp/gui/` changed since they were built, run `uv run just web` first. Start no other work in this checkout until the pass ends: any change to the working tree fails the run.
2. **Start the agent** with the scenarios asked for, by number, and nothing else. State no expectation of what it will find, since an agent that is told a finding tends to confirm it.
3. **Read the report** it names, `SUMMARY.md` in the run's folder under the feedback root (`$NANOPNP_FEEDBACK`, else `.nanopnp/feedback/`), and look at the annotated picture of each filed bundle before you repeat its finding.
4. **Report to the user:** the status of each scenario, each finding in plain words with its bundle, and what was not walked. If the working tree changed, say that first and name the paths. If the agent stopped because its guard did not run, say so and stop: never walk the scenarios without it.
5. **Fix nothing here.** Offer `/np-triage` with the run's folder.
