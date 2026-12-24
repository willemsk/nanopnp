---
type: Ruling Record
title: "8.2 p1060: A scan for secrets before every commit and push, agreed 24 December 2026"
description: "Records the author's ruling at the chore of pull request 1060: Betterleaks scans for secrets in the commit gate, a git pre-commit hook and CI, with every exception in one protected file."
---

#### 8.2 p1060: A scan for secrets before every commit and push, agreed 24 December 2026

The author asked on 24 December 2026 how a public repository is kept from leaking secrets, was given five options with
Betterleaks recommended over Gitleaks, TruffleHog and Kingfisher, and answered "start the Betterleaks chore" to the
question whether to add it to the commit gate, a git `pre-commit` hook and CI, with the allowlist and a note in
`SECURITY.md`. The chore put no further question. Before it, Betterleaks 1.10.1 and Gitleaks 8.30.1 read every commit of
every branch and pull request, and Betterleaks the text of the issues and pull requests: each finding was a content
hash, a citation key or the storage key of a deleted spike.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1060-1 | **Betterleaks scans for secrets in the commit gate, a git `pre-commit` hook and CI, with an allowlist for the known false positives.** | `betterleaks-cli` is a development dependency, pinned by `uv.lock` and never on the end-user path (CON-07). `.github/scripts/secret_scan.sh` runs it for the hook, the gate, the push guards and CI, redacted and without validating a value with its provider. The exceptions stand in `.github/betterleaks.toml` alone, a protected path. `SECURITY.md` says what to do if a secret leaks. Not part of it: GitHub's own secret scanning and push protection, which the author switches on in the repository's settings, and the pinning of the workflows' actions | §7.6 and §8.4.2, in this pull request |
