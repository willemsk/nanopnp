---
id: REV-0.1151-6
title: "A test of a worker's early end names the wrong test as the one it ended on, on a busy machine"
area: tests
severity: low
status: fixed
ruling: 'none; found while part 6 of WP0.1151 was built, 29 December 2026. RUL-0.1151-12: it is fixed in the stack; WP0.1151''s item 56'
---

# REV-0.1151-6: which test an ended worker is blamed for depends on the machine's load

Owner: WP0.1151, item 56 (RUL-0.1151-12).

`test_a_worker_that_ends_as_tests_are_asked_back_leaves_no_other_test_unrun` failed once among 470 tests on four
workers, and passed alone straight afterwards and in an earlier run of its folder. The inner run did what the test is
about: it ended with one failure and nine passes, so no other test was left unrun. The assertion that failed is the one on
the name of the test that the worker ended on, which it expects to be `test_waits`. That test stops waiting once the
replacement worker has started, so on a busy machine the first worker can be past it when it is ended.

*Recommendation:* have `test_waits` wait for the ask itself, by a file that `ENDS_AT_A_STEAL` writes before it ends the
worker, so that the worker is always ended inside it. Keep both assertions.

**Ruled** (RUL-0.1151-12, 29 December 2026): it is fixed in this stack. WP0.1151's part 10 does it (item 56).

**Fixed** on 29 December 2026 (WP0.1151, item 56), with another cause than the one given above. On a busy machine the first
worker was ended before it was heard to have started `test_waits`, so that test ran again elsewhere and a second ask ended
another worker inside another test. The worker is now ended only once `test_waits` runs in it, and no second worker is. Both
assertions stay.
