# WP0.1173 hand-off, implement

- **Step:** Implement. Item 1 is built, and item 2 is its checkpoint: the land that carries this note pushes the session's branch
  and then, for the first time, `design-rounds`.
- **Done:** `feat: store the design rounds' pictures on a branch of their own (WP0.1173 item 1)`, and the commit that holds this
  note. The local branch `design-rounds` stands at `04585ad` in the clone that the main checkout and every worktree share: one
  commit with the 344 pictures and `README.md`. It is not on origin until the land pushes it.
- **Measured:** Criterion 4 passed in full against a throwaway remote: cases (a) to (f), and `gate.sh check-push` at exit 0 for the
  pictures and exit 1 with a text file added, by a fed ref line and by a push with `core.hooksPath` set. A trial of `land.sh`, its
  gate and `uv` stubbed, on a remote that refused only `design-rounds` pushed the session's branch and ended `land: failed at the
  design rounds' pictures`, exit 1; the plain land after it pushed the pictures. The 344 paths and blobs of `design-rounds` equal
  those under `docs/design/` at `494c888`.
- **Decided:** Nothing that the plan's Outcome under `rounds.sh` does not hold. In a worktree, the harness refuses a typed `git
  update-ref` on a branch, but allows `git branch <new> <commit>`; `rounds.sh` itself is not stopped.
- **What follows a failed land,** because the main session read its skill before item 1 changed it: a land that ends `land:
  failed at the design rounds' pictures` has pushed the work. The main session lands once more, plainly and without the lease. If
  that step fails again, it starts no fixer and stops as on a `BLOCKED`; the log holds what origin said, and the author chooses
  again between a push of their own and a repository for the pictures (RUL-0.1173-2). Any other failed step is an ordinary failed
  land, and `design-rounds` has then not been pushed.
- **Open:** None.
- **Next:** Item 3 of `docs/plans/standalone/wp0.1173-separate-development-records.md`. First check criterion 2 on origin: `git
  fetch --depth=1 --refmap= origin refs/heads/design-rounds`, then compare `git ls-tree -r FETCH_HEAD` with the PNG files of `git
  ls-tree -r HEAD docs/design/`, by path and blob: 344 equal pairs. Hand back `BLOCKED` where it does not hold. Before the move,
  record at item 3's parent what *Verification* compares: the six pages' `wc -l`, the list of built `*.html`, the last line of the
  mirror's dry run, and the listing of absent paths.
