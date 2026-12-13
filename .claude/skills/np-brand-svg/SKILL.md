---
name: np-brand-svg
description: >-
  Generate, refine, and visually verify nanopnp's code-generated SVG logo marks and README banners
  via docs/scripts/brand.py. Use when updating the nanopnp logo, README banner, MkDocs header icon,
  favicon, or animated SVG ion motion.
---

# Updating nanopnp Brand SVGs

Never hand-edit files in `docs/assets/*.svg`. All 10 static and animated SVGs are generated
deterministically by `docs/scripts/brand.py` from the palette tokens in `docs/design/tokens.css`.

## Design and engineering invariants

1. **Base dependencies only:** `docs/scripts/brand.py --check` runs in CI's minimal `docs` job
   (`uv sync --no-default-groups --group docs`), so import only stdlib, `numpy`, and `scipy`
   (never optional extras such as `shapely` or `matplotlib`).
2. **Deterministic output:** Canonicalise and sort Delaunay simplices and edges, format floats
   stably, and write files with `encoding="utf-8", newline="\n"`.
3. **Theme and accessibility:** Mirror `docs/design/tokens.css`, maintain WCAG 2.2 AA text contrast
   (`>= 4.5:1` on `#ffffff` and `#0d1117`), include `role="img"`, `<title>`, and `aria-label`, and
   keep `logo.svg` single-geometry using CSS custom properties with inline light fallback hex values.
4. **Broad vision and loopable motion:** Keep banner copy aligned with nanopnp's multiscale
   simulation and inverse-design vision. Animated SVGs use pure SMIL `<animateMotion>` with
   numerically integrated `keyPoints`/`keyTimes` (`v(z) ~ E(z)`) and a shared global loop period
   (`LOOP_SECONDS`).

## Regeneration and visual verification steps

1. Edit `docs/scripts/brand.py`, then run:
   - `uv run ruff format docs/scripts/brand.py && uv run ruff check docs/scripts/brand.py`
   - `uv run mypy --strict docs/scripts/brand.py`
   - `uv run docs/scripts/brand.py && uv run docs/scripts/brand.py --check`
2. Validate XML well-formedness across `docs/assets/*.svg` (`xml.etree.ElementTree.fromstring`).
3. Render visual checks in headless Chromium/Playwright on `#ffffff`, `#0d1117`, `#4051b5` and
   `#1e2129` (MkDocs headers), 128 px to 16 px icon scales, wide fallback font (`DejaVu Sans`)
   `getBBox()`, and 4 evenly spaced SMIL snapshots via `svg.pauseAnimations(); svg.setCurrentTime(t)`.
4. Run `uv run just docs` to verify `--check`, relative links, and the strict MkDocs build.
