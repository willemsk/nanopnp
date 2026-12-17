# WP8.23 hand-off, plan

- **Step:** plan, at `np-plan/wp.md`'s *Putting the decisions to the author*. The draft is committed with
  `### Grounding` and `### Decisions` D1 to D12; D2, D5's cap and D9's code field wait on the author's three answers.
- **Done:** `c098ce7` docs: WP8.23 plan draft, writing `wp8.23-the-plugin-interface-opened.md`.
- **Measured:** the draft holds 1,750 words, the Decisions 675 and the Grounding 881. About 820 words remain for the
  sections outside Grounding and Implementation details (the cap is 1,650; the In brief at most 275); Implementation
  details may take 1,100, and the whole at most 3,850.
- **Decided:** the author chose Opus 5.5 at `xhigh` up to the draft and serial lanes. The plan keeps twelve decisions,
  not six, because the entry opens eleven separate surfaces; the report must say so. It stays one package, verifiable
  in its PR and inside the caps. Recommended answers: question 1, "Project files, like a model"; question 2, "Up to 2
  GB, with progress"; question 3, "A plain fixed-width box". The package estimate given to the author: about 2
  sessions, 12 to 18 agent hours and about 4 touches.
- **Open:** the questions, verbatim:
  1. "When a plugin adds a new kind of item to a project (for example a trajectory or a note, beside your molecular,
     continuum and physics models), what should that item be? Today only nanopnp's own kinds exist; the phase plan
     says a plugin may register one, but not what it is in your project folder (the plugin interface's item kinds,
     D2)."
  2. "How large a file may you send from your own computer into a project? Today a file chosen with From this
     computer… travels inside the request as text, which caps it at 64 MB; this package sends raw bytes written
     straight to disk, so the limit becomes a choice (uploads, D5). It matters mainly when the workbench runs on
     another machine through SSH: on the same computer, Browse… reaches a file of any size."
  3. "How should a plugin's field for code or settings text (a few lines of YAML, say) look in the properties pane?
     The phase plan opens a code field to plugins but does not say whether it is a plain box or an editor with
     colours (form fields, D9)."
- **Next:** the completion helper reads the plan draft, then `np-plan/rulings.md` and `write.md`, and:
  1. Writes `specification/history/wp8.23-the-plugin-interface-opened.md` and its `.holds.yaml` with RUL-8.23-1 to
     RUL-8.23-3 from the answers, and sets D2, D5 and D9's *Why/source* to the ruling. If question 1 takes "Not in
     this package", it amends the Phase 8 plan's criterion 19 and entry, quoting the old text in
     `phase-8-record.md`, and drops D2's grounding; if "The plugin's own list", D2 becomes a served branch with no
     library change.
  2. Writes the In brief, Implementation details, Work items, Verification and Out of scope. The items in order:
     the library's plugin kinds and VER-113's kind clauses (D2); the registration, listing and settings (D1, D6);
     the page's registry from the listing (D1); jobs and streams (D3, D4); uploads with `python-multipart` (D5);
     tabs, menus, bus, titles and `Command.group` (D7, D8); the five fields (D9); the example and VER-101 (i) to (m)
     (D10); the gallery's states and the `RUN` of the measures; the records; the digest. Each item amends its clause
     in its own commit: ADR-004's NOTE's *Plugins*, §5.5's `workbench_plugin`, §5.3.5 (the `plugins/` folder and
     `library.plugins`), VER-101, VER-113 with its Appendix A row, and the ledger's 6-1 to 6-3.
  3. Updates `docs/plans/phase-8/current.md`, runs the self-check, commits `docs: WP8.23 implementation plan`,
     writes `np-pr-title` and `np-pr.md`, and hands back `DONE` with the manager's summary.
