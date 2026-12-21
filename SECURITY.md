# Security policy

## Reporting a vulnerability

Please report security vulnerabilities **privately** using GitHub's private vulnerability reporting
under this repository's **Security** tab (*Report a vulnerability*). Do not open a public issue or
pull request for a security concern.

When reporting, please include:

- what component or file is affected;
- clear steps to reproduce the issue; and
- the practical impact (what an attacker could achieve).

The maintainer will respond directly on the private report. Confirmed fixes are shipped in the next
release alongside a security advisory.

Only the latest release is supported. Because `nanopnp` runs locally on your machine and does not
store credentials of its own, the security issues we care most about are:

- **Untrusted input handling:** a case file, structure file, or stored result that executes
  arbitrary code or writes files outside the designated result store when loaded.
- **Workbench exposure:** the local browser workbench (`nanopnp gui`) accepting connections or
  performing actions from outside the local machine without explicit user opt-in.
  One exposure is known and accepted: `nanopnp gui` passes the workbench's address, which holds its
  secret access code, to your browser as an argument, and other users of the same computer can read it
  from the list of running programs. With the code they can open your workbench and run code as you. On
  a computer that other people use, start with `nanopnp gui --no-browser` and paste the printed address
  into your browser yourself.
- **CI workflow safety:** a GitHub Actions workflow under `.github/workflows/` executing untrusted
  pull-request code with repository credentials.
- **Supply-chain issues:** a dependency on the installed end-user path with a known security
  vulnerability.

## Repository safeguards

To protect both users and automated tooling, the repository enforces several controls:

- **Maintainer-only merges and decisions.** Only the repository owner merges pull requests and
  approves specification or policy changes.
- **Protected paths.** Pull requests from external contributors automatically fail the required
  `protected paths` check (`.github/workflows/guard.yml`, mirrored in `.github/CODEOWNERS`) if they
  modify sensitive files: agent configuration (`.claude/`, `CLAUDE.md`, `CLAUDE.local.md`,
  `AGENTS.md`, `.mcp.json`), development environments (`.devcontainer.json`, `.devcontainer/`), CI
  and automation (`.github/`, `.githooks/`, `justfile`), dependency definitions (`pyproject.toml`,
  `uv.lock`), fitted electrolyte parameters (`data/corrections/`), specifications and plans
  (`SPECIFICATION.md`, `specification/`, `docs/plans/`), or work-package changelog notes
  (`changelog.d/wp*`). This check runs strictly from the base branch without checking out untrusted
  pull-request code.
- **Restricted automation authority.** Automated coding sessions act only on instructions and
  reviews from the repository owner. Comments from other users are surfaced for human review and
  never executed automatically.
- **Issue triage.** Newly opened issues are labelled `triage` until reviewed by the maintainer.
