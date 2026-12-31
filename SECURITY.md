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
- **Assistant server exposure:** the server for AI assistants (`nanopnp agent serve`) accepting
  requests from anything but the program that started it, reaching another computer, starting a
  solve without an accepted question or beyond the user's budget, having the workbench solve a
  request that the user did not approve, letting one of its actions change that budget, or performing
  an action that leaves no line in the project's record.
  Its reach is known and accepted: the assistant's program acts with your permissions. Its actions can
  delete studies, models, and stored results for good, change the model library that your projects
  share, and read or overwrite a file outside the project folder. The server marks the actions that
  can destroy, but the assistant's program decides whether to ask you first. Keep a backup, and review
  each action in a project that you received from someone else, because text in it can mislead an
  assistant. A program that is set to answer questions for you, for example with a hook, can also
  approve a solve, which the server cannot detect. An assistant with a terminal can run any command,
  the ones that solve included. See [AI assistants](docs/guide/assistants.md).
- **Assistant in the workbench:** the assistant inside `nanopnp gui` sending anything before you switch
  it on for the project, or to any address but the one that you were shown; sending a structure file, a
  whole field map, or the path of a folder; writing your key for the model service into a file, a log,
  or an exported project, showing it on the page, or passing it to another program; making an edit that
  *Undo* does not take back exactly; or deleting an item or starting a solve without your yes.
  Its reach is known and accepted: in a project where you switch it on, your messages and what its
  actions read go to the service that you named, and a list shows all of it. The conversations stay in
  your own settings folder until you delete them.
  Two exposures are also known. On Linux, a key that you give in the environment variable
  `NANOPNP_ASSISTANT_KEY` stays readable in the running server's `/proc/<pid>/environ`, for every program
  that runs as the same user. A key that you paste into the workbench is not there. And where you type
  the path of a folder without quotation marks, the last words of a folder's name that holds a space can
  be sent. Put such a path in quotation marks, or leave it out. See
  [Assistant](docs/guide/workbench/assistant.md).
- **CI workflow safety:** a GitHub Actions workflow under `.github/workflows/` executing untrusted
  pull-request code with repository credentials.
- **Supply-chain issues:** a dependency on the installed end-user path with a known security
  vulnerability.

## Leaked secrets

Treat a password, token, or key as compromised as soon as it reaches GitHub, even in a closed pull
request or for a few minutes. Deleting the commit does not make it safe again.

1. **Revoke or replace it first,** with the service that issued it.
2. **Check that service's activity log** for use you do not recognise.
3. **Tell the maintainer** through a private report (see above) if the secret gives access to this
   repository or its releases. Name the commit and the service, and leave out the value itself.
4. **Remove it from the current files.** Rewriting the history is rarely worth it once the secret is
   revoked, because the old commit stays reachable through forks, pull requests, and GitHub's cached
   pages. The maintainer then lists the revoked value by its SHA-256 in `.github/betterleaks.toml`, so
   that the scan passes again.
5. **If it cannot be revoked,** such as personal data, follow GitHub's guide to
   [removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
   and contact GitHub Support.

## Repository safeguards

To protect both users and automated tooling, the repository enforces several controls:

- **Maintainer-only merges and decisions.** Only the repository owner merges pull requests and
  approves specification or policy changes.
- **Protected paths.** Pull requests from external contributors automatically fail the required
  `protected paths` check (`.github/workflows/guard.yml`, mirrored in `.github/CODEOWNERS`) if they
  modify sensitive files: agent configuration (`.claude/`, `CLAUDE.md`, `CLAUDE.local.md`,
  `AGENTS.md`, `.mcp.json`), development environments (`.devcontainer.json`, `.devcontainer/`), CI
  and automation (`.github/`, `.githooks/`, `justfile`), dependency definitions (`pyproject.toml`,
  `uv.lock`), fitted electrolyte parameters (`data/corrections/`), the specification and the
  development records (`SPECIFICATION.md`, `specification/`, `records/`), or work-package changelog
  notes (`changelog.d/wp*`). This check runs strictly from the base branch without checking out
  untrusted pull-request code. The one exception is Dependabot's monthly update of the locked actions
  (see below), which may change only `.github/workflows/` and `.github/actions/`.
- **Secret scanning.** [Betterleaks](https://github.com/betterleaks/betterleaks) looks for passwords,
  tokens, and keys in every commit the maintainer's tools make, before it is made, and CI checks the
  whole history again on every push. Contributors can enable the same check as a git hook
  ([`CONTRIBUTING.md`](CONTRIBUTING.md#quality-checks-and-ci)).
  It recognises most tokens and keys by their shape, but can miss a plain password, so a passing scan
  does not prove that a change holds no secret.
- **Locked CI actions.** Every outside action that a workflow uses runs only at the exact commit recorded
  in `.github/workflows/actions.lock`, so moving an action's version tag to other code does not change
  what runs here. CI checks the lockfile on every push, and the maintainer reviews and merges each update.
- **Restricted automation authority.** Automated coding sessions act only on instructions and
  reviews from the repository owner. Comments from other users are surfaced for human review and
  never executed automatically.
- **Issue triage.** Newly opened issues are labelled `triage` until reviewed by the maintainer.
