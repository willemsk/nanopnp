---
type: Software
title: A draft pull request in GitHub Actions
description: Marking a draft ready pushes nothing and starts no default pull_request run, and GitHub counts a skipped required check as passed, so a draft's run must never report the required check.
tags:
- github
- claude-code
sources:
- id: events
  resource: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
  title: GitHub documentation, Events that trigger workflows
- id: required-checks
  resource: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks
  title: GitHub documentation, Troubleshooting required status checks
generated:
  by: claude-code/2.1.355
  at: '2026-12-22T00:00:00Z'
---

## A draft pull request in GitHub Actions

Read on 22 December 2026, in the documentation the sources name:

- A workflow on `pull_request` that names no `types` runs when a pull request is opened, reopened or
  pushed to. `ready_for_review`, the event of a draft marked ready, is not among them and has to be named.
- A job that an `if:` skips reports "Success", and a skipped check satisfies a required one. A workflow
  that a path, a branch or a commit message skips leaves its checks pending, which blocks the merge.

So a draft whose run skips the job of the required check can be merged as soon as it is marked ready,
because the head is the same commit and the skipped check still counts until the new run reports. In
`ci.yml` a draft's last job therefore runs under another name, `draft result`.

Seen in this repository on 22 December 2026, at pull request #994:

- The push to the draft ran `changes`, `lint` and `docs`, and skipped the test matrix.
- A dispatch of `ci.yml` on the draft's branch, with an input that only the branch's copy of the file
  defines, was accepted and ran that copy. Its checks show on the pull request, because they are on the
  same commit.

Seen in this repository on 29 December 2026, making the ten parts of stack 1155 ready straight after
their last pushes:

- On six parts the `ready_for_review` run was created one or two seconds before the run of the push that
  preceded it. That later run carried the draft payload, shared `ci.yml`'s concurrency group, and
  cancelled the full run. On the other four the order was the reverse, and the draft run was cancelled.
- Running the cancelled full run again passed, which left a passing `CI result` from the older run beside
  the newer run's `draft result`. GitHub still refused the merge with `Required status check "CI result"
  is expected`. A concurrency group of its own for drafts would therefore stop the cancellation but
  probably not the refusal (an inference; not tried).
- Converting the pull request to draft and marking it ready again started a newer full run, and the merge
  was then accepted.

The rules are §7.6's NOTE on a draft and `.claude/workflow/pr.md`, *Making it ready*.
