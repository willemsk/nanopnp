---
type: Library Behaviour
title: A browser on a Colab T4
description: How a session runs a headless Chrome on a Colab T4 through google-colab-cli, the login file it needs, what the commands upload, which GL package the card's driver wants and what a run costs, as WP8.01's run measured them.
tags:
- software
- library-behaviour
- gui
sources:
- id: colab-sh
  resource: .claude/scripts/gui/colab.sh
  title: The trial's frames on a Colab T4
- id: colab-t4
  resource: .claude/scripts/gui/colab_t4.py
  title: The VM's side of the T4 run
- id: t4-results
  resource: records/design/trial/results/t4.json
  title: The T4 run's results
- id: wp8.15-plan
  resource: records/plans/phase-8/wp8.15-the-performance-package.md
  title: WP8.15 plan, D10 and items 13 and 14
generated:
  by: claude-code/0.8.0-alpha.10
  at: '2026-12-05T00:00:00Z'
tested_with:
  google-colab-cli: 0.8.1
  chrome: 158.0.8127.107
---

## A browser on a Colab T4

A page's frame times on a graphics card are measured by a headless Chrome on a Colab T4, which a
session drives from the cloud host with Google's `colab` command (WP8.01's D8; REV-258). The kept
scripts are `.claude/scripts/gui/colab.sh`, which runs on the host, and `colab_t4.py`, which runs on
the VM. WP8.01's run of 5 December 2026 is the evidence. It measured the trial's static build by a mode of
`colab.sh` that has since been removed; `colab.sh --workbench` is the one that remains. [verified][^run]

### The tool and the login

- **The pin.** `google-colab-cli` 0.8.1, installed by `uv tool install` from its wheel, checked by
  the wheel's full sha256 `ea7cb8a6a2ec33ac02394dc7be8acd11ca1f31444e1fa529813e8298a1d0b29e`, into
  `<git common dir>/colab/`. [verified][^run]
- **The login.** `colab --auth adc` reads the file that `GOOGLE_APPLICATION_CREDENTIALS` names. The
  file must hold exactly one JSON object of type `authorized_user`, as `gcloud auth
  application-default login` with the `colaboratory` scope writes it. A secret copied from a zsh
  terminal can end in `%`, zsh's mark of a last line with no newline; the CLI then says "No valid
  default credentials found". `colab.sh` writes the secret's first JSON object alone, to a file of
  mode 600 that it deletes on exit. [verified][^run]

### The session's commands

`colab run` uploads its script and nothing else, so a job with files goes by a session's
commands: `new --gpu T4`, `upload` (the build in 3 MB parts), `exec -f <script>`, `download` of the
result, and `stop` on any exit, which `colab.sh`'s exit trap runs. `exec` takes no `--env`: its
prelude would come before the script's `from __future__` import, so the arguments travel in a file
of the upload. [verified][^run]

### The VM

- **The driver.** The T4 had driver 580.82.07 and 15,360 MiB. The GL library is
  `libnvidia-gl-<the driver's major>`, here `libnvidia-gl-580` (580.196.11-1ubuntu1), not the 525 of
  Google's guide; `colab_t4.py` reads the major from `nvidia-smi`. [verified][^run]
- **The renderer.** Google Chrome 158.0.8127.107, headless with `--use-angle=vulkan
  --enable-features=Vulkan --disable-vulkan-surface`, drew through ANGLE on Vulkan on the card:
  `ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA Tesla T4 (0x00001EB8)), NVIDIA)`. A renderer string that
  names SwiftShader would mean the frames are software's. [verified][^run]
- **The steps' times.** The driver's packages took 45 s, Chrome 21 s, and the trial's
  `frames.cjs` 177 s. [verified][^run]

### A session refused

`colab new --gpu T4` may answer "Allocation refused (precondition failed)", which its message puts down to too many
active sessions, or a temporary usage or capacity limit. On 24 December 2026 it did, with one other session of the
account active; which of the three it was is not known. The refusal comes before any upload and cost nothing that the
balance shows. `colab usage` prints the count of active assignments, so it is worth a look before a run. `colab.sh`
then writes `failed_at: "session"` and exits 0. [verified][^refused]

### The rebuilt workbench's pack

`colab.sh --workbench` sends the real server, since a click on it is a write, which a frozen page cannot answer: the
wheel, the kept scripts and two built projects, 85 MB in 29 parts. `NANOPNP_COLAB_DRY=1` runs the same pack in software
from an empty folder, in about 2 minutes. [verified][^refused] On the card it took about 5 minutes and 0.04 compute
units on 27 December 2026, with Google Chrome 159.0.8154.112. The map drew to the end. Mol\*'s context was taken after
its second drawing, and Chrome gave it no other; the run did not record why. [verified][^second]

### A wheel step's floor

In headless Chromium driven by Playwright 1.63, a page hears a wheel step 27 to 31 ms after the event's own time, and a
pointer's move 11 to 14 ms after. An empty page shows the wheel step at the next frame, 44 to 47 ms after the event, and
no page can be faster. It is the same for a passive listener and for one that may call `preventDefault`. The driver
differs between them: `mouse.wheel` returns before the page hears a passive listener's step, so a script that takes its
start from the driver's return times that step about 16 ms short. Take the start from the event's `timeStamp`, read once
the step has shown. [verified][^wheel]

### What it costs

`colab usage` and a `colab run --gpu T4` of a tiny script cost nothing that the balance shows: 7 s,
and 600.00 units before and after. The measured run took about 5 minutes and 0.03 compute units
(600.00 before, 599.97 after), and left no assignment. [verified][^run]

[^second]: WP8.19's item 50 at `1b56aeb`: REV-258.
[^wheel]: WP8.19's item 50, in software with Chromium's build 1243, 40 steps of each kind: `control` and `heard` of
    `.claude/scripts/gui/frames.cjs`; REV-258.
[^refused]: WP8.15's first attempt and its dry run, 24 December 2026: items 13 and 14 of
    `records/plans/phase-8/wp8.15-the-performance-package.md`; REV-258.
[^run]: WP8.01's T4 run of 5 December 2026 from the claude.ai cloud host: `colab.sh
    spikes/wp8.01/host/static` at `84cdc81`, exit 0, its results in
    `records/design/trial/results/t4.json` and item 9's Outcome in
    `records/plans/phase-8/wp8.01-the-kits-trial.md`. The login's error and the probe of `colab usage`
    and a tiny `colab run --gpu T4` were seen in the same session, before the run.
