---
id: REV-15
title: 'Example 05 quotes #SBATCH directives as shell words'
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-15 — Example 05 quotes #SBATCH directives as shell words

*Area:* interface. *Severity:* low. *Found:* PR #34 (WP16), a confirmed review finding not fixed.

**Measured.** `examples/05-clya-reference/render_slurm.py` passes the job name and working directory
through `shlex.quote` into `#SBATCH` lines. sbatch does not read a directive as a shell would, so a
value that needs quoting does not reach it as written; the review of PR #34 confirmed the finding
and left it unfixed.

**Resolved.** WP46 D6: `render_slurm.py` writes the #SBATCH values raw and refuses one holding whitespace, a quote, `#`, `%` or a control character, naming the key.
