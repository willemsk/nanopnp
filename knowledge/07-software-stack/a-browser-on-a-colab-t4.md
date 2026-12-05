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
  resource: docs/design/trial/results/t4.json
  title: The T4 run's results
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
the VM. WP8.01's run of 5 December 2026 is the evidence. [verified][^run]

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

### What it costs

`colab usage` and a `colab run --gpu T4` of a tiny script cost nothing that the balance shows: 7 s,
and 600.00 units before and after. The measured run took about 5 minutes and 0.03 compute units
(600.00 before, 599.97 after), and left no assignment. [verified][^run]

[^run]: WP8.01's T4 run of 5 December 2026 from the claude.ai cloud host: `colab.sh
    spikes/wp8.01/host/static` at `84cdc81`, exit 0, its results in
    `docs/design/trial/results/t4.json` and item 9's Outcome in
    `docs/plans/phase-8/wp8.01-the-kits-trial.md`. The login's error and the probe of `colab usage`
    and a tiny `colab run --gpu T4` were seen in the same session, before the run.
