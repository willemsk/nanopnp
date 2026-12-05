WP8.01: the kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-6; RUL-P8.2-9 to RUL-P8.2-13;
RUL-8.01-1, RUL-8.01-2). The [plan](../docs/plans/phase-8/wp8.01-the-kits-trial.md) records the work, and
[the report](../docs/design/trial/report.md) the seventeen marks.

- **Added** (development): the kit's measures under `.claude/scripts/gui/`: `kit.sh` and `kit.cjs`, which measure
  the seventeen pass marks on a served build and shoot K1's states (`--shots`), `frames.cjs`, and `colab.sh` with
  `colab_t4.py`, which run the frame measure on a Colab T4 under a stored login. Nothing a user runs changes.
- **Added** (documentation): the trial's report, its criteria's walk and [the plugin
  interface](../docs/design/trial/plugin-interface.md) as built, under `docs/design/trial/`, with the renders of
  K1's states.
