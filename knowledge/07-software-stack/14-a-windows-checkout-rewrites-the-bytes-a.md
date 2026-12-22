---
type: Library Behaviour
title: 14. A Windows checkout rewrites the bytes a hash identifies
description: A Windows checkout rewrites the bytes a hash identifies.
tags:
- software
- library-behaviour
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
tested_with:
  pyyaml: 6.0.3
verified:
- by: process:tests/tier1/charge/test_library_behaviour.py::test_gitattributes_marks_data_binary_and_crlf_moves_file_hash
  at: '2026-10-16T00:00:00Z'
---

## 14. A Windows checkout rewrites the bytes a hash identifies **[tested: tests/tier1/charge/test_library_behaviour.py::test_gitattributes_marks_data_binary_and_crlf_moves_file_hash]** {#14-a-windows-checkout-rewrites-the-bytes-a-hash-identifies}

GitHub's Windows runners, and most Windows installs of git, check out with `core.autocrlf=true`, so
every text file in the index arrives with CRLF line endings. Any hash over a checked-out file's
bytes then differs by platform. `file_hash` is such a hash, and it is the version of a correction
file (FR-25) and part of the stage-8 materials key: on WP17's branch the VER-47 materials keys,
recorded on Linux, failed for all 13 corpus cases on Windows alone, and converting
`data/corrections/willems2020_nacl.yaml` to CRLF reproduces the same 13 failures on Linux.

A wheel is not affected — it ships the committed bytes — but a source checkout is, and that is what
CI and developers run. `.gitattributes` marks `data/**` `-text`, as it already did the vendored
renderer, so a checkout keeps the committed bytes (LF for the YAML, CRLF for the verbatim
`clya_as_radial_geometry.csv`). A new directory of files identified by their hash needs the same
line.

The same rewrite refuses a whole tree in a format check that wants LF. Biome's formatter writes LF
by default, and `just web` runs `biome ci` on `web/` and `examples/plugin/` on each OS of the tier
1-2 matrix; a checkout with `core.autocrlf=true` failed 91 of its 92 files on `windows-latest`, and
the same 91 fail in a Linux clone made with `core.autocrlf=true` **[verified]**[^crlf-biome]. A tree a
format checker reads therefore needs `text=auto eol=lf` in `.gitattributes`, and a verbatim file
within it (`web/licences/*.txt`) keeps `-text`.

A shell script is such a file too: bash on Linux refuses `.github/scripts/prose-only.sh` with CRLF at its
first `case`, so `.gitattributes` gives `*.sh` and `.githooks/*` `text eol=lf`. Git for Windows patches its
own bash to drop each CR of a script it reads, so there the CRLF alone may do no harm. A test that runs a script on Windows meets two
more traps **[verified]**[^windows-bash]. `subprocess.run(["bash", ...])` starts `System32\bash.exe`, WSL's,
because Windows searches its own folders before `PATH`; with no distribution installed it prints a hint in
UTF-16 and exits 1. And `text=True` sends each `\n` of `input` as CRLF, so the script's `read` keeps the CR.
Name Git's bash by its path, found from `git --exec-path`, and send bytes.

A file's time is not kept to the nanosecond either. NTFS stores it in 100 ns ticks and FAT its write
time in 2 s steps, so a test that moves `st_mtime_ns` by 1 ns to stand for a rewrite changes no key
on Windows **[verified]**[^file-times]: `QueuePlaces`, which keys on `run.json`'s `st_mtime_ns`,
counted nothing again there until its test moved the time by a whole second.

[^crlf-biome]: CI run 49960452393, job `tier 1-2 (windows-latest, py3.14)`, on `main` at 6a546f3,
    and a local clone with `core.autocrlf=true`, 17 December 2026 (chore PR #893).
[^windows-bash]: Microsoft, *CreateProcessW*, `lpCommandLine`,
    `learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw`; the
    stub's output in CI run 51020909043, jobs `nightly tier 1 (windows-latest, py3.12)` and `py3.13`; the
    CRLF script and the CRLF input reproduced on Linux; and the patch
    `0005-bash-4.3-msys2-fix-lineendings.patch` in `git-for-windows/MSYS2-packages`, `bash/`, read and not
    run, 22 December 2026.
[^file-times]: Microsoft, *File Times*, `learn.microsoft.com/en-us/windows/win32/sysinfo/file-times`,
    read 17 December 2026; the failure on every Windows leg of `main` from 14 to 17 December 2026
    (chore PR #893).

