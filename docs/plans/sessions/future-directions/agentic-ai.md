# Agentic AI support — CLI skill, MCP server, and workbench co-piloting

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

`nanopnp` is unusually agent-ready by construction: declarative YAML cases (`IF-03`), dry-run
validation (`Session.check()`), a forecast of the stages and builds a sweep rebuilds (`FR-39(f)`),
deterministic exit codes
(`IF-02` NOTE), `--json` outputs, strict typed refusals (`nanopnp.api`, Pydantic,
`src/nanopnp/numerics/gates.py`) with ASD-STE100 remedies (`FR-35`, `QR-12`), and full provenance
manifests (`FR-25`).

## Layered architecture (one zero-physics tool layer over `nanopnp.api`)

1. **Layer 1 — CLI Agent Skill (`SKILL.md`):**
   Lowest cost, immediate payoff. Documents `nanopnp`'s exact physics conventions, CLI flags, exit
   codes, `--json` schemas, and verification discipline for shell-capable agents. *Security note:*
   agents with raw shell access bypass MCP-only budget caps, so CLI-level safety relies on existing
   `nanopnp` dry-run forecasts (`FR-39(f)`) and user shell-command approvals.
2. **Layer 2 — `nanopnp-mcp` Server (Model Context Protocol;[^mcp] shipped via the `nanopnp[mcp]` extra; primary programmable interface):**
   Thin wrapper over `nanopnp.api` (`Case`, `Session`, `Project`, `RunResult`, and future
   `optimise/` / multiscale orchestrators) with zero duplicated validation or physics (a thin shell, as
   `cli/` and `gui/` are):
   - **Tools:** inspect project/models/studies/runs; validate (`check`); forecast rebuild/sweep
     cost; apply validated diffs; submit, poll, and cancel asynchronous runs; query scalar QoIs,
     cutlines, probes, and top-$K$ adjoint hotspots (`SensitivityMap`); compare runs
     (`api.results.quantity_differences`, delivered by `WP8.24`); render diagnostic figures (`FR-30`/`FR-44`) on demand.
   - **Resources:** live case schema, active equations + `KernelTerm.verified_by` ledger (`FR-45`),
     and curated `knowledge/` summaries so agents never guess ePNP-NS equations.
   - **Cross-tool composability:** Connects `nanopnp` alongside external RCSB PDB, literature,
     structure-modelling, and OpenMM MCP servers.
3. **Layer 3 — Opt-in Workbench Assistant Plugin (`web/plugins/assistant/`):**
   Shipped separately (`Registrar.workbench_plugin`) so core `nanopnp` reaches no network unless
   the user opts in (`WB-109` gives the workbench a *Network* section, off by default) and sends
   no telemetry, which no clause states yet, with **first-class local/on-premise
   OpenAI-compatible endpoints**
   (Ollama, vLLM) and **enterprise API keys** alongside consumer cloud APIs.
   - Adds live visual context injection (selected Mol*[^sehnal2021] residue, active vtk.js probe/cutline, active
     refusal), one-click `WP8.22` Undo/Redo with changed-default diamonds (`FR-34`), and
     **artefact-backed value chips** binding rendered numbers directly to stored `run_id` artefacts.

## Concurrency, live co-editing, and remote compute security — [Settled 18 December 2026; see 00-overview.md]

The workbench (`ADR-004`) is a loopback-only single-user server, guarded by a token made at each
launch, a `Host` allow-list and an `HttpOnly`, `SameSite=Strict` cookie, keeping `WP8.22` undo history
and holders in memory. Direct dual-writing of project YAML files from an external
`nanopnp-mcp` process while the workbench is open would risk silent overwrites and undo-stack
desynchronisation.

- **Co-editing contract (author, 18 December 2026), "Like the console":** `nanopnp-mcp` writes a project's
  files through `nanopnp.api`, as the console and notebooks do. The open workbench follows the
  changed files by reading their stamps each second and refreshes. Such an edit is outside the
  `WP8.22` history: undo refuses over a file changed outside and empties its history, so the way back
  is git or the agent's own record. Undoable agent edits come from Layer 3 alone, which runs inside
  the page.
- **Why the first draft's contract was withdrawn:** it routed edits through the workbench's own
  HTTP/SSE session API with file-generation ETag locking,[^rfc9110] so that they entered the undo
  stack. `WP8.25`, merged on `main` (PR #911) afterwards, rules that the server takes requests from its own page
  alone (`specification/history/wp8.25-python-beside-the-workbench.md`), and no ETag or `If-Match`
  handling exists. A route into the server can be added later by a ruling that amends `WP8.25`'s.
- **Remote/HPC boundary:** Keep the workbench loopback-only until a dedicated authenticated remote
  worker specification (TLS, token/SSH auth, artefact-store synchronisation, credential isolation)
  is designed.

## High-signal reliability and lightweight decision provenance

- **Five high-signal measures (adopted):**
  1. **Hard library boundary refusals (`IF-02`'s exit codes: `3` validation, `4` a `QR-12` gate, `5`
     non-convergence)** delegated directly to
     `nanopnp.api`, Pydantic, and `numerics/gates.py` (never duplicated in MCP).
  2. **Compact machine-computed `trust` envelope (~100–150 tokens)** on every read tool: `status`
     and reasons (`FR-49`, Phase 12), `route_discrepancy` (`FR-23`), `charge_conservation_err`
     (`FR-14`), `mesh_error` (`FR-46`, `null` when unmeasured), `azimuthal_variance` (`FR-06`),
     `deviations` (`FR-25`), and `unverified_terms` (`FR-45`)—escalated visibly only when non-clean.
  3. **Manifest-first `compare_runs`:** Surface differing manifest fields (mesh scale,
     stabilisation, pH, switches) *above* quantity deltas to prevent apples-to-oranges comparisons.
  4. **Opt-in "verify winner" check (`FR-46`):** Run a two-mesh error estimate (and optional
     `pnp-ns` vs. `epnp-ns` sensitivity check) on the final selected design.
  5. **Artefact-backed value chips (Layer 3 UI):** Prevent LLM number-transcription errors.
- **Two lightweight provenance artefacts (adopted; skipping verbose checklists & raw chat dumps):**
  1. **Server-recorded JSONL action log** (machine-written: `timestamp`, `actor`, `tool`,
     `case_hash`, `run_id`, `exit_code`, `trust.status`) capturing failed runs honestly.
  2. **On-demand distillation to an executable Marimo notebook (`WP8.25`)** loading final stored
     runs from their directories (`RunData.open`) for Supplementary Information and peer review.

[^mcp]: Model Context Protocol Specification, `https://modelcontextprotocol.io/specification/2026-07-28`.
[^sehnal2021]: D. Sehnal *et al.*, *Mol\* Viewer: modern web app for 3D visualization and analysis
of large biomolecular structures*, *Nucleic Acids Res.* **49**(W1), W431–W437 (2021),
`https://doi.org/10.1093/nar/gkab314`.
[^rfc9110]: R. Fielding, M. Nottingham, and J. Reschke, eds., *HTTP Semantics*, IETF STD 97,
RFC 9110 (2022), `https://doi.org/10.17487/RFC9110`.
