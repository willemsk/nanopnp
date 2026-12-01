# WP7.01 hand-off

**Step.** Plan, first helper of two: the draft holds its Decisions and Grounding; three rulings are asked.

**Done.**

- `ada5aa7` docs: WP7.01 plan draft ([the draft](wp7.01-python-312-ci-and-dependencies.md); the stream's page)

**Measured.** In the draft's Grounding too; a scratch tree at `6f1bd6e` with every update, linux-x86_64/X86_V3:

- 10 of 1,702 Tier 1 tests fail, 8 of them NGSolve 6.2.2608's; 2 are library facts (MDAnalysis 2.11, Shapely 2.2).
- 149 of 149 browser tests pass on NiceGUI 4.1.0.
- Example 01's mesh under Netgen 6.2.2608: 392 triangles, same connectivity, largest vertex move 1.3 × 10⁻¹³ nm.
- Three of the thirteen walks on that mesh: largest drift 1.3 × 10⁻¹³; ten unmeasured.
- The last full run: nine legs of Python 3.12 to 3.14, 617 job minutes, longest 101.

**Decided.**

- The author chose Fable 5.2 at high effort for the plan.
- D4 is the plan's: in the trial no update but NGSolve needs the program changed.
- The In brief's cost: 1 carried session, 5 to 8 agent hours, 5 touches; D9's run adds 10 runner hours and
  1 h 45 min of waiting.
- If D5 is "take it", VER-62 gains a pre-ruled sentence, as X4's: on all thirteen walks the mesh the reference
  environment deploys keeps the recorded element count and each quantity is within 10⁻⁸ of its old pin, the
  pull request listing each mesh and drift; one miss holds the update. §8.1's criterion 2 stands.
- D5 "take it" with D7 "keep" makes `materials/fields.py` read both array layouts. D5 "take it" without D9's
  full run leaves the macOS and Windows meshes to the first run after the merge.

**Open.** The three questions, verbatim:

1. "The solver library (NGSolve, with its mesher) has a newer version. In a trial it meshed the example pore with
   the same 392 triangles, each point within 1.3 × 10⁻¹³ nm of before, and three of the thirteen stored runs moved
   by at most 1.3 × 10⁻¹³, far inside the 10⁻⁸ they are held to. But the stored-number check fails any changed
   mesh on the reference machine by design, and your ruling has an update that moves a stored number not taken
   and brought to you (RUL-P7.1-9). Ten runs are not measured yet. What should this package do with the update?"
2. "The program declares the oldest version of each library it accepts, which decides what happens when someone
   installs it into a Python environment they already use. Today these minimums are old (NumPy 1.26, SciPy 1.11,
   from 2023), while every test runs on the newest. The phase's record reads your ruling as raising them, but
   that was never put to you. Should each minimum rise to the version this package tested?"
3. "This package changes what is installed on every platform: a new minimum Python and updates to most
   libraries. A pull request is tested on Linux alone; by your ruling of 22 November, macOS and Windows are
   tested on a branch only at a phase's close, and otherwise after the merge (AZ8). WP6.01 was the one exception.
   Should this package be run once on the three platforms before you merge it?"

**Next.** Read the answers in your prompt, then the draft. Record them as RUL-7.01-1 to RUL-7.01-3 in
`specification/history/wp7.01-python-312-ci-and-dependencies.md` with its `.holds.yaml`, as
`.claude/skills/np-plan/rulings.md` says; amend the clause each moves. In the draft, write D5, D7 and D9 as
ruled, then the sections marked unwritten and the status line; replace the stream's page. Run `review.md`'s
self-check and `uv run .claude/scripts/decisions.py --check`. Commit `docs: WP7.01 implementation plan`, open
the pull request `docs: plan WP7.01: Python 3.12, the CI pipeline and the dependencies`, hand back `DONE`.
