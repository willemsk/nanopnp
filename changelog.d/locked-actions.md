The actions that CI runs are locked to commits.

- **Changed**: for contributors, every outside action that a workflow uses runs at the commit that
  `.github/workflows/actions.lock` records, and CI's `lint` job checks that file; Dependabot updates the actions once
  a month. [`SECURITY.md`](../SECURITY.md) says what this protects against.
