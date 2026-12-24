Commits are scanned for secrets.

- **Added**: for contributors, [Betterleaks](https://github.com/betterleaks/betterleaks) looks for tokens and keys in
  every commit, in CI and, once `git config core.hooksPath .githooks` is set, before git makes the commit;
  [`SECURITY.md`](../SECURITY.md) says what to do if a secret leaks.
