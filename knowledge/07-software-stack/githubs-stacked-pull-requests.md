---
type: Software
title: GitHub's stacked pull requests
description: Pull requests based on each other's branches are separate until linked as a stack. Unlinked, a merge lands in the branch below; linked, it takes every pull request below it into the trunk as one push.
tags:
- github
- claude-code
sources:
- id: stacks-rest
  resource: https://docs.github.com/en/rest/pulls/stacks
  title: GitHub REST API documentation, stacks
- id: stacks-about
  resource: https://docs.github.com/en/pull-requests/get-started/about-stacked-prs
  title: GitHub documentation, About stacked pull requests
- id: pulls-rest
  resource: https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10
  title: GitHub REST API documentation, pull requests
generated:
  by: claude-code/2.1.355
  at: '2026-12-22T00:00:00Z'
---

## GitHub's stacked pull requests

Read on 22 December 2026, in the documentation the sources name:

- A stack is two or more pull requests of one repository, each based on the head of the one below. It is
  created by `POST /repos/{owner}/{repo}/stacks` and extended by `…/stacks/{stack_number}/add`, both
  with `pull_requests` listed from the bottom and API version `2026-03-10`.
- Merging a pull request of a stack also merges those below it. Those above stay open, are retargeted
  to the trunk, and are rebased automatically.
- CI that runs for pull requests on the default branch runs for every pull request of the stack, and
  the merge requirements are those of the bottom one's base.
- Neither page labels the feature a preview. The author calls it a public preview, and a link on the
  second page carries a `public-preview` campaign tag. Read the pages again before changing a command.

Seen in this repository on 22 December 2026:

- #973, #974 and #976 to #979 formed a chain from `main`, each later one based on the branch of the one
  before, and were not linked. Merging #979 put it into #978's branch, not into `main`.
- #973, #974, #976, #977 and #978 were then linked as stack 980. One merge brought all five into
  `main` as one push, with one run of `tag.yml`.
- A linked pull request's `stack` object holds `number`, `position` and `size`; an unlinked one has
  none.
- #988 and #990 were linked as stack 992 while #990 was a draft. After the rebased branch of #988, the
  bottom one, was pushed with a lease, both kept their `stack` objects, and again after #990's was.
- `POST …/stacks/992/add` with #994, a draft, put it in position 3 of 3.

Read on 29 December 2026, in the pull requests page the sources name:

- A stack is merged by `PUT /repos/{owner}/{repo}/pulls/{pull_number}/merge-async`, which takes in every
  open pull request below the named one. The ordinary `…/merge` endpoint does not support stacks.
- The request is answered before the merge is done. `GET …/merge-async/{uuid}` reads its result.

Seen in this repository on 29 December 2026:

- The ten parts #1153, #1154, #1156 to #1162 and #1164, linked as stack 1155, were merged by that
  request on #1164, the top one, with API version `2026-03-10` and `merge_method=rebase`. All ten came
  into `main` as one push, with one run of `tag.yml`.

**Untested here:** GitHub's own rebase of the parts above a merge.

In the repository's workflows, `conflicts.yml` reads only pull requests based on `main`, so it comments
on a stack's bottom part alone. The stack's rules are `.claude/workflow/stack.md`.
