# Security policy

## Reporting a vulnerability

Report a vulnerability privately, through the repository's **Security** tab, *Report a vulnerability*
(GitHub's private vulnerability reporting), never in a public issue or pull request. Say what is affected, how
to reproduce it, and what an attacker gains. The maintainer answers on the report; the fix is
released as the next version, with the advisory.

Only the latest release is supported. nanopnp runs on the user's machine and holds no secrets of its
own, so the reports that matter most are:

- a case file, structure file or stored result that, when read, runs code or writes outside the result store;
- the workbench (`nanopnp gui`) reachable, or acting, beyond the local machine without the user's say;
- a workflow of `.github/workflows/` that runs a pull request's code with the repository's credentials;
- a dependency with a known vulnerability on the installed path.

## How the repository protects itself

- The owner alone merges and rules (`SPECIFICATION.md` §8.2.67 BQ7).
- A pull request by anyone but the owner fails the required check `protected paths`
  (`.github/workflows/guard.yml`) where it changes `.claude/`, `CLAUDE.md`, `CLAUDE.local.md` or
  `AGENTS.md` at any depth, `.mcp.json`, `.devcontainer.json`, `.devcontainer/`, `.github/`,
  `.githooks/`, `justfile`, `pyproject.toml`, `uv.lock`, `data/corrections/`, `docs/plans/`,
  `SPECIFICATION.md` or `specification/`, the paths that steer the agents, the checks, the
  dependencies, the fitted parameters and the plans (`.github/CODEOWNERS` names the same), or a
  package's note, `changelog.d/wp*`, which earns a version tag at the merge. The job runs from the
  base branch and checks out nothing.
- The agents that work on the repository take the owner's comments and reviews as instructions, and no one
  else's: another person's new comment is reported to the owner, and no other comment, nor any edit but the owner's of their own, is acted on.
- A new issue is labelled `triage` until the owner has read it.
