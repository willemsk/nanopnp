# `nanopnp` brand identity and workbench unification guide

**Companion to:** [Master design specification](./gui-next-design-spec.md) and [vision report](./vision-report.md).
**Status:** Codebase-grounded design and migration blueprint (no production files edited until PRs 1 to 3).
**Target surfaces:** Browser workbench (`web/` and `src/nanopnp/gui/`), Monograph perspective (`web/plugins/monograph/`), documentation site (`mkdocs.yml` and `docs/stylesheets/brand.css`), brand assets (`docs/scripts/brand.py` → `docs/assets/`), and publication figure exports (`src/nanopnp/plot/style.py`).
**Normative grounding:** Reconciles [`docs/design/tokens.css`](../docs/design/tokens.css), [`DESIGN.md`](../DESIGN.md), [`docs/design/workbench.md`](../docs/design/workbench.md) (`WB-01` to `WB-161`), and [`SPECIFICATION.md`](../SPECIFICATION.md) (`CON-07` to `CON-15`, `FR-25`, `FR-28`, `FR-49`, `FR-56`, `FR-57`, `QR-13`, `QR-16`, `VER-60`).

---

## Executive summary

Today, `nanopnp` carries two visual languages:

1. **Current workbench and documentation:** Cool blue-grey chrome (`#f6f7f9` light, `#14171c` dark) with a violet accent (`#5b3fd6` light, `#b4a2ff` dark) across `docs/design/tokens.css`, `docs/stylesheets/brand.css`, `docs/scripts/brand.py`, and `docs/javascripts/explainers/explainers.css`.
2. **Monograph perspective (*Warm Editorial Precision*):** *Smoked Titanium* dark (`#101114`) and *Warm Alabaster* light (`#f3f1ec`) architectural surfaces paired with one warm-amber instrument accent (`#e2a04f` dark, `#9e4808` light) and restrained cobalt (`+`) and terracotta (`−`) physics colours.

Running two visual dialects inside one workbench creates unnecessary friction every time a user switches between the Monograph perspective and the Classic engineering suites, reads the documentation, or exports a figure.

This guide defines **one unified visual, typographic, asset, and functional system** across every `nanopnp` surface and lays out a low-risk, file-by-file migration in **three incremental PRs** with mathematically verified **WCAG 2.2 AA** contrast (`QR-16`, `WB-24`).

---

## 1. Brand identity and asset guidelines (*Warm Editorial Precision*)

### 1.1 Visual philosophy

`nanopnp` should read like a **precision optical and scientific instrument** (Zeiss, Leica, or Braun industrial restraint paired with a *Nature* computational monograph):

- **Neutral architectural surfaces, vivid physics.** Every frame, rail, toolbar, tab bar, card, and documentation chrome surface uses quiet, low-chroma warm neutrals (*Smoked Titanium* in dark mode; *Warm Alabaster* in light mode). **Only the physics carries vivid chroma** — electrostatic potential maps, charge surfaces, ionic flux streamlines, active-site residues, and epistemic status badges.
- **One precision accent (`WB-20`).** Warm precision amber marks active focus, primary actions, selection indicators, and measurement needles. It never competes with secondary decorative accents.
- **Explicit anti-patterns:**
  - **No neon glow or bloom.** Never apply outer neon `box-shadow` halos, saturated gradient title bars, or glowing dark-mode borders around panels or cards.
  - **No mixed accent competition.** Once PR 1 lands, legacy violet (`#5b3fd6` / `#b4a2ff`) is retired everywhere except as a distinct syntax-highlighting keyword plum (`--code-keyword`, `WB-124`) and Matplotlib sequential `viridis` maps.
  - **No colour-only semantics (`WB-20`, `WB-28`, `WB-42`).** Every status or epistemic state pairs colour with a shape or glyph and an explicit plain-language label (`✓`, `●`, `✕`, `◆`, `◇`, `↻`).
  - **No frosted-glass clutter in dense engineering panes.** Translucent frosted glass (`backdrop-filter: blur(16px)`) is reserved strictly for floating overlays over a full-bleed 3D stage (Monograph top bar, *Experiment Tape*, detachable mini-widgets) and floating modals or command palettes. Docked workbench panes (`Rail`, `Properties`, `BottomPanel`) stay opaque (`--panel`, `--bg`) to keep dense forms and tables crisp.

### 1.2 Master colour system (WCAG 2.2 AA verified)

Every text foreground token below has been verified via sRGB relative luminance (WCAG 2.2 §1.4.3 and §1.4.11) against **all three host surfaces** (`--panel`, `--bg`, and `--sel`) so no token drops below threshold inside a panel, on the outer frame, or inside a selected tree or table row.

#### A. Dark theme — *Smoked Titanium* (`[data-theme="dark"]` / `prefers-color-scheme: dark`)

| Role | Token | Hex | vs `--panel` (`#181a1f`) | vs `--bg` (`#101114`) | vs `--sel` (`#2a2319`) | Notes |
|---|---|---|---:|---:|---:|---|
| Outer frame / 3D backdrop | `--bg` | `#101114` | — | — | — | Unified with `--canvas-3d` and Monograph stage |
| Panel / card / plot canvas | `--panel` | `#181a1f` | — | — | — | Solid equivalent of Monograph `--glass-strong` |
| Selected row / active tab fill | `--sel` | `#2a2319` | — | — | — | Smoked warm-amber tint; always paired with `--accent` edge |
| Structural hairline divider | `--line` | `#2b2d34` | 1.27:1 | 1.37:1 | — | Dividers only; **never** control borders (`WB-24`) |
| Control edge (inputs, buttons) | `--control-edge` | `#6e717a` | **3.57:1** | **3.87:1** | **3.18:1** | Clears WCAG 2.2 AA `≥ 3.0:1` on all 3 surfaces |
| Primary ink | `--ink` | `#eceae4` | **14.47:1** | **15.69:1** | **12.90:1** | Warm editorial ivory |
| Secondary text / units | `--muted` | `#a3a098` | **6.66:1** | **7.23:1** | **5.94:1** | Lifted from prototype `#9a9890` (`5.37:1` on `--sel`) so `--sel` clears `5.9:1` |
| **Single precision accent** | `--accent` | `#e2a04f` | **7.77:1** | **8.43:1** | **6.93:1** | Precision amber needle and primary action |
| Ink on solid `--accent` fill | `--accent-ink` | `#18140d` | — | — | — | **8.19:1** on `#e2a04f` (deep warm espresso) |
| Focus ring (`2 px`, `2 px` offset) | `--focus` | `#e2a04f` | **7.77:1** | **8.43:1** | **6.93:1** | Clears `≥ 3.0:1` everywhere (`WB-24`) |
| Semantic: validated / built `✓` | `--ok` | `#62b892` | **7.29:1** | **7.90:1** | **6.50:1** | Derived from sage `#5ea98b` (`6.24:1` on `--panel`) |
| Semantic: non-blocking warning `●` | `--warn` | `#e8c454` | **10.32:1** | **11.20:1** | **9.21:1** | Marigold-gold, hue-separated from copper `--accent` (see §1.2.D) |
| Semantic: blocking error / refused `✕` | `--err` | `#e56e65` | **5.60:1** | **6.07:1** | **4.99:1** | Lifted from terracotta `#d45b52` (`4.49:1` on `--panel`) to clear `≥ 4.5:1` on `--sel` |
| Semantic: informational / building `●` | `--info` | `#69a4f0` | **6.77:1** | **7.34:1** | **6.04:1** | Lifted from cobalt `#4a8fe7` (`5.28:1` on `--panel`) for `≥ 6.0:1` on `--sel` |
| Semantic: changed default `◆` / `◇` | `--changed` | `#5cc9d1` | **8.89:1** | **9.65:1** | **7.93:1** | Mineral teal (`WB-28`: distinct from `--accent`) |
| Isolevel contour line | `--canvas-plot-isolevel` | `#f479b0` | **6.80:1** | **7.38:1** | **6.07:1** | Rose-pink contour distinct from amber outline and charge maps |

#### B. Light theme — *Warm Alabaster* (`:root` default / `[data-theme="light"]`)

| Role | Token | Hex | vs `--panel` (`#faf9f5`) | vs `--bg` (`#f3f1ec`) | vs `--sel` (`#f5ebda`) | Notes |
|---|---|---|---:|---:|---:|---|
| Outer frame / backdrop | `--bg` | `#f3f1ec` | — | — | — | *Warm Alabaster* daylight ground |
| Panel / card / plot canvas | `--panel` | `#faf9f5` | — | — | — | Warm cotton paper |
| Selected row / active tab fill | `--sel` | `#f5ebda` | — | — | — | Soft warm-amber paper tint; paired with `--accent` edge |
| Structural hairline divider | `--line` | `#dcd7cc` | 1.36:1 | 1.27:1 | — | Dividers only; **never** control borders (`WB-24`) |
| Control edge (inputs, buttons) | `--control-edge` | `#736e65` | **4.81:1** | **4.49:1** | **4.29:1** | Warm stone edge; exceeds `3.0:1` with wide margin |
| Primary ink | `--ink` | `#1a1917` | **16.68:1** | **15.56:1** | **14.87:1** | Warm editorial charcoal |
| Secondary text / units | `--muted` | `#5c5951` | **6.64:1** | **6.20:1** | **5.92:1** | Darkened slightly from `#646159` (`5.24:1` on `--sel`) for crispness |
| **Single precision accent** | `--accent` | `#9e4808` | **5.89:1** | **5.50:1** | **5.25:1** | AA-universal burnt amber (see reconciliation note below) |
| Ink on solid `--accent` fill | `--accent-ink` | `#ffffff` | — | — | — | **6.21:1** on `#9e4808` |
| Focus ring (`2 px`, `2 px` offset) | `--focus` | `#9e4808` | **5.89:1** | **5.50:1** | **5.25:1** | Exceeds `3.0:1` on every surface (`WB-24`) |
| Semantic: validated / built `✓` | `--ok` | `#1b6e4c` | **5.90:1** | **5.50:1** | **5.26:1** | Deepened from sage `#1e7a56` (`4.47:1` on `--sel`) |
| Semantic: non-blocking warning `●` | `--warn` | `#7a5400` | **6.44:1** | **6.01:1** | **5.74:1** | Warm ochre-gold (separated from burnt-copper `--accent`) |
| Semantic: blocking error / refused `✕` | `--err` | `#b53129` | **5.80:1** | **5.41:1** | **5.17:1** | Deepened from terracotta `#c24138` (`4.33:1` on `--sel`) |
| Semantic: informational / building `●` | `--info` | `#2156c9` | **6.15:1** | **5.74:1** | **5.49:1** | Deepened from cobalt `#2563eb` (`4.38:1` on `--sel`) |
| Semantic: changed default `◆` / `◇` | `--changed` | `#0e6770` | **6.24:1** | **5.83:1** | **5.57:1** | Mineral teal (`WB-28`: distinct from `--accent`) |
| Isolevel contour line | `--canvas-plot-isolevel` | `#a8245d` | **6.48:1** | **6.05:1** | **5.78:1** | Deep rose-crimson contour distinct from amber and charge maps |

> **WCAG reconciliation note (`#b45309` versus `#9e4808` in daylight mode).**
> The Monograph prototype uses `#b45309` for daylight amber. That value reaches `5.02:1` on `#ffffff` and `4.77:1` on `#faf9f5`, **but falls to `4.45:1` on `#f3f1ec` (`--bg`) and `4.25:1` on `#f5ebda` (`--sel`)**. Because the workbench renders small `12` to `13.5 px` links and text directly over `--bg` and `--sel` and enforces automated contrast audits (`.claude/scripts/gui/shoot.cjs`), the canonical light `--accent` in `docs/design/tokens.css` is calibrated slightly darker to **`#9e4808`** (`≥ 5.25:1` across all three surfaces, `6.21:1` with white ink). Non-text 3D graphical accents (analyte highlight, needle stroke, axial-spine bead) may retain `#b45309` (`≥ 4.25:1`, well above the `3.0:1` graphical threshold), while all text labels use `var(--accent)` (`#9e4808`).

#### C. Dedicated semantic physics palette (data-only chroma)

Physics encodings remain strictly separated from UI chrome (`WB-20`, `WB-39`, `VER-60`):

| Physical concept | Dark canvas (`#101114`) | Light canvas (`#faf9f5`) | Print / export (`#ffffff`) | Usage and invariants |
|---|---|---|---|---|
| **Positive charge / potential / cation (`+`, `Na⁺`, `cis`)** | `#4a8fe7` (5.73:1) | `#2563eb` (4.91:1) | `#1f5fae` (6.35:1) | Biochemistry convention: **blue = positive** (`WB-39`), user-flippable in Settings |
| **Negative charge / potential / anion (`−`, `Cl⁻`, `trans`)** | `#d45b52` (4.87:1) | `#c24138` (4.85:1) | `#b53129` (6.11:1) | Restrained terracotta **red = negative** (`WB-39`), never garish `#ff0000` |
| **Diverging LUT zero midpoint (`--lut-zero`)** | `#17191f` (3D) / `#1c1e24` (2D) | `#f1efe9` | `#f4f3ef` | Dark theme passes through a **dark neutral midpoint** (`WB-49`), never a white slab |
| **Validated FEM / blocked / wall (`--sage`)** | `#5ea98b` (6.76:1) | `#1e7a56` (5.02:1) | `#1b6e4c` (6.21:1) | Solid hairline on *Experiment Tape*; wall boundary markers |
| **Analyte / preview / unsolved (`--amber`)** | `#e2a04f` (8.43:1) | `#b45309` (4.77:1) | `#9e4808` (6.21:1) | DHFR ceramic surface; **dashed** border for preview or extrapolated states |
| **Sequential scalar default** | `viridis` (`cividis` CVD) | `viridis` (`cividis` CVD) | `viridis` (`cividis` CVD) | Per `WB-20`; every colour bar carries a `≥ 3:1` outline (`--colourbar-outline`) |
| **Protein / membrane neutral scaffold** | `#4c5059` / `#2c323b` | `#c8c4ba` / `#d8e2dc` | `#ccc8be` / `#dce6e0` | Low-chroma architectural materials so overlaid fields dominate |

#### D. Keeping `--accent`, `--warn`, and `--changed` unambiguous (`WB-20`, `WB-28`, `WB-42`, `WB-124`)

Moving `--accent` from cool violet (`#5b3fd6`) to warm amber (`#e2a04f` / `#9e4808`) brings it near the previous amber warning tone. Four rules remove ambiguity:

1. **Hue separation.** `--accent` sits in **burnt copper-amber** (`26°` to `33°` HSL), while `--warn` shifts to **ochre / marigold-gold** (`41°` to `45°` HSL: `#e8c454` dark, `#7a5400` light).
2. **Never colour alone (`WB-20`, `WB-42`).** `--warn` *always* carries a filled dot `●` or stale arrow `↻` plus a status word (*warning*, *stale*, *out of date*, *extrapolated*), and uses a **dashed border** on Monograph preview badges. `--accent` marks interactive chrome (solid primary button fill, `3 px` left selection rail, `2 px` focus ring, active tab top rule).
3. **Changed-from-default stays mineral teal (`WB-28`).** `--changed` (`#5cc9d1` dark, `#0e6770` light) remains cool mineral teal with `◆` (modified default) and `◇` (study override), satisfying `WB-28`'s rule that it is *"never the accent"*.
4. **Syntax highlighting isolation (`WB-124`).** Every `--code-*` token uses a distinct hex that never duplicates `--ok`, `--warn`, `--err`, `--info`, or `--changed`, while holding `≥ 5.38:1` across `--panel`, `--bg`, and `--sel`.

### 1.3 Typography and scientific notation rules

| Role | CSS token | Stack | Permitted scope |
|---|---|---|---|
| **UI and body sans** | `--font-ui` | `"Inter", system-ui, "Segoe UI", Roboto, sans-serif` | All workbench chrome, menus, forms, tables, labels, docs body, and Matplotlib/Plotly figure text (`WB-21`). Bundled locally with no Google Fonts runtime requests (`CON-15`). |
| **Monospace and data** | `--font-num` | `"JetBrains Mono", ui-monospace, Menlo, Consolas, monospace` | Case paths, YAML/Python console, keyboard chords (`<kbd>`), Monograph telemetry readouts, *Experiment Tape* micro-glyphs, and run hashes (`@a3f8c210`). |
| **Editorial display serif** *(scoped)* | `--font-display` | `"Newsreader", "Iowan Old Style", "Palatino Linotype", Georgia, serif` | **Restricted strictly** to: (1) the Monograph specimen masthead (`ClyA-AS · WT`), (2) the Monograph's two `28` to `30 px` hero numerals (`tabular-nums`, weight `400`), and (3) the documentation landing-page hero title and monograph section mastheads. **Never used** inside Classic workbench forms, tables, trees, dialogs, or dense plots — preserving `WB-21`'s sans-serif and monospace engineering frame. |

> **Offline font packaging note (`CON-07`, `CON-15`).** The repository currently bundles `Inter` OTF files under `docs/scripts/_figures/fonts/` for deterministic Matplotlib rendering; CSS references `"Inter"` and `"JetBrains Mono"` via font stacks. For strict offline parity on the web front end, either bundle OFL-1.1 WOFF2 subsets of `Inter`, `JetBrains Mono`, and optionally `Newsreader` (about `35 KB` Latin plus Greek/math subset in `web/plugins/monograph/`) — all permissible under `CON-09` — or rely on the system fallbacks with zero external CDN fetches.

**Numeric, SI unit, and scientific notation rules (`WB-21`):**

1. **Tabular figures everywhere.** All numbers in tables, forms, KPIs, telemetry rows, and hero readouts MUST set `font-variant-numeric: tabular-nums;` so live sweeps and split-wipe comparisons do not jitter horizontally.
2. **Minimum legible floors.** Classic workbench DOM maintains a **`12 px`** floor (`--text-xs: 0.75rem`, `WB-21`); Monograph micro-glyphs and Canvas annotations enforce a **`10 px`** hard floor.
3. **Never uppercase SI units or physical symbols.** Never apply `text-transform: uppercase` to any string containing SI prefixes, units, or Greek/Roman symbols (`mV` ≠ `MV`, `nm` ≠ `NM`, `pA` ≠ `PA`, `φ` ≠ `Φ`). `web/src/frame/frame.css:280` already enforces `.np-SubHead .np-Symbol { text-transform: none; }`; extend the same rule to `.np-Unit`, `[data-unit]`, and every Monograph eyebrow or chip.
4. **True Unicode typography and HTML sub/superscripts.** Always use mathematical minus **`−` (`U+2212`)**, never hyphen-minus `-` (number inputs display `−` and submit ASCII `-` per `RUL-8.12-15`). Separate value and unit with a narrow no-break space **`\u202F`** (`--unit-gap: "\202F"`, e.g. `1.234 nS`, `−100 mV`), with **no space before degree symbols** (`22.9°`). Set real HTML `<sub>`/`<sup>` (`Na<sup>+</sup>`, `Cl<sup>−</sup>`, `Q<sub>EOF</sub>`, `k<sub>B</sub>T`, `E<sub>rev</sub>`, `10<sup>−16</sup>`) with `font-size: 0.72em; line-height: 0;` so line boxes stay even. Preserve trailing zeros on computed or recorded values (`48.00 pA` beside `47.99 pA`, `RUL-0.1151-14`), never pad user-typed inputs or round axis ticks, and mark Debye–Hückel preview estimates with honest modest precision (`~−3.3 pN`).

### 1.4 Brand assets and cross-surface consistency

#### A. Logo and mark system (`docs/scripts/brand.py` → `docs/assets/`)

[`docs/scripts/brand.py`](../docs/scripts/brand.py) generates all 10 committed SVGs (`logo.svg`, `logo-light.svg`, `logo-dark.svg`, `logo-header.svg`, `logo-animated-{light,dark}.svg`, `banner-{light,dark}.svg`, `banner-animated-{light,dark}.svg`) from one parametric ClyA-inspired axisymmetric pore cross-section. Currently it hardcodes the violet palette (`#5b3fd6` / `#b4a2ff` / `#0f6b75`). Update the `LIGHT`, `DARK`, and `HEADER` `Palette` constants in `brand.py` (and optionally add a `MONO` variant using `currentColor` for print stamps), then run `uv run docs/scripts/brand.py`:

| `brand.py` field | Current `LIGHT` | Unified `LIGHT` | Current `DARK` | Unified `DARK` | Unified `HEADER` (dark bar) |
|---|---|---|---|---|---|
| `ink` | `#16181d` | **`#1a1917`** | `#e8eaef` | **`#eceae4`** | `#eceae4` |
| `muted` | `#4f5563` | **`#5c5951`** | `#a9afbd` | **`#a3a098`** | `#a3a098` |
| `accent` | `#5b3fd6` | **`#9e4808`** | `#b4a2ff` | **`#e2a04f`** | `#e2a04f` |
| `accent_soft` | `#4a31b8` | **`#7c3706`** | `#9780ff` | **`#c48636`** | `#c48636` |
| `teal` | `#0f6b75` | **`#0e6770`** | `#5fd0d9` | **`#5cc9d1`** | `#5cc9d1` |
| `ion_pos` | `#1f5fae` | **`#2156c9`** | `#8cb8ff` | **`#4a8fe7`** | `#69a4f0` |
| `ion_neg` | `#b4231a` | **`#c24138`** | `#ff8b80` | **`#d45b52`** | `#e56e65` |
| `membrane_fill` | `#6b7280` | **`#78736a`** | `#94a3b8` | **`#8e8b82`** | `#8e8b82` |
| `membrane_stroke` | `#687080` | **`#6d685f`** | `#7c879b` | **`#76736b`** | `#76736b` |
| `wall_fill_top` | `#5b3fd6` | **`#9e4808`** | `#b4a2ff` | **`#e2a04f`** | `#e2a04f` |
| `wall_fill_bottom` | `#3d2ca8` | **`#7c3706`** | `#7d68e8` | **`#b4752a`** | `#b4752a` |
| `wall_mesh` | `#5b3fd6` | **`#9e4808`** | `#c6b8ff` | **`#e2a04f`** | `#eceae4` |

**Asset usage rules:**

- **Favicon (`docs/assets/logo.svg`).** Uses `ADAPTIVE` CSS custom properties with `@media (prefers-color-scheme: dark)` so browser tabs flip cleanly between `#9e4808` and `#e2a04f`.
- **Workbench title bar (`logo-header.svg`, plus optional `logo-mono.svg`).** Render the `128 × 128` geometric cutaway mark at `20 × 20 px` beside the lowercase `nanopnp` wordmark (`Inter` weight `600` in Classic; `Newsreader` weight `500` in Monograph), keeping `≥ 4 px` clearspace and preserving aspect ratio.
- **README and social preview card.** Regenerate `banner-{light,dark}.svg` and `banner-animated-{light,dark}.svg` via `brand.py`. An optional `1280 × 640` GitHub social card (`docs/assets/social-card.png`) sits on `#101114` with `#eceae4` masthead, `#e2a04f` pore-cutaway mark, and subtle cobalt/terracotta ion streamlines.
- **Drift gate.** `uv run just docs` already runs `uv run docs/scripts/brand.py --check` (`justfile:66`), so committed SVGs cannot drift from the generator.

#### B. MkDocs documentation theme alignment (`mkdocs.yml` and `docs/stylesheets/brand.css`)

[`mkdocs.yml`](../mkdocs.yml) uses `theme.name: material` with `primary: custom`, `accent: custom`, `logo: assets/logo-header.svg`, `favicon: assets/logo.svg`, and `extra_css: [stylesheets/brand.css, stylesheets/import-graph.css]` — staying Zensical-compatible with no build hooks.

1. **Font pairing.** Add `font: { text: Inter, code: JetBrains Mono }` under `theme:` in `mkdocs.yml` (or serve local `@font-face` rules inside `brand.css` for strict offline builds).
2. **Calm architectural header.** Replace the saturated violet header (`#5b3fd6` / `#4a31b8`) with `#1a1917` charcoal + `#eceae4` ivory text in light mode (`14.60:1`) and `#181a1f` *Smoked Titanium* + `#eceae4` ivory text in dark mode (`14.47:1`). That keeps `logo-header.svg` high-contrast in both schemes with zero saturated chrome.
3. **`docs/stylesheets/brand.css` token migration:**

| Selector / property | Current value | Unified value | Verified contrast |
|---|---|---|---|
| **`[data-md-color-scheme="default"]`** | | | |
| `--md-default-bg-color` | *(Material `#ffffff`)* | `#faf9f5` | — |
| `--md-default-fg-color` | *(Material)* | `#1a1917` | 16.68:1 on `#faf9f5` |
| `--md-default-fg-color--light` | *(Material)* | `#5c5951` | 6.64:1 on `#faf9f5` |
| `--md-code-bg-color` | *(Material)* | `#f3f1ec` | — |
| `--md-primary-fg-color` / `--md-primary-bg-color` | `#5b3fd6` / `#ffffff` | `#1a1917` / `#eceae4` | **14.60:1** |
| `--md-accent-fg-color` | `#5b3fd6` | `#9e4808` | 5.89:1 on `#faf9f5` |
| `--md-accent-fg-color--transparent` | `rgba(91, 63, 214, 0.1)` | `rgba(158, 72, 8, 0.10)` | — |
| `--md-typeset-a-color` | `#5b3fd6` | `#9e4808` | 5.89:1 on `#faf9f5` |
| `--np-badge-bg` / `--np-badge-fg` | `#ece7ff` / `#4a31b8` | `#f5ebda` / `#8c3e06` | **6.33:1** |
| `--np-surface` / `--np-border` / `--np-muted` | `#f6f7f9` / `#d9dce3` / `#646a76` | `#f3f1ec` / `#dcd7cc` / `#5c5951` | 6.20:1 muted on surface |
| **`[data-md-color-scheme="slate"]`** | | | |
| `--md-default-bg-color` | `#14171c` | `#101114` | — |
| `--md-default-fg-color` | *(Material)* | `#eceae4` | 15.69:1 on `#101114` |
| `--md-default-fg-color--light` | *(Material)* | `#a3a098` | 7.23:1 on `#101114` |
| `--md-code-bg-color` | `#1c2027` | `#181a1f` | — |
| `--md-primary-fg-color` / `--md-primary-bg-color` | `#4a31b8` / `#ffffff` | `#181a1f` / `#eceae4` | **14.47:1** |
| `--md-accent-fg-color` | `#b4a2ff` | `#e2a04f` | 8.43:1 on `#101114` |
| `--md-accent-fg-color--transparent` | `rgba(180, 162, 255, 0.12)` | `rgba(226, 160, 79, 0.14)` | — |
| `--md-typeset-a-color` | `#b4a2ff` | `#e2a04f` | 8.43:1 on `#101114` |
| `--np-badge-bg` / `--np-badge-fg` | `#2e2752` / `#d5ccff` | `#2a2319` / `#f0be7a` | **9.13:1** |
| `--np-surface` / `--np-border` / `--np-muted` | `#1c2027` / `#2f3440` / `#a9afbd` | `#181a1f` / `#2b2d34` / `#a3a098` | 6.66:1 muted on surface |
| Dark `.md-button--primary` | `#5b3fd6` / `#ffffff` | `#e2a04f` / `#18140d` | **8.19:1** |
| Dark `.md-button` outline | `#b4a2ff` | `#e2a04f` | 8.43:1 on `#101114` |

4. **Interactive explainer palette.** Also update [`docs/javascripts/explainers/explainers.css`](../docs/javascripts/explainers/explainers.css) (lines 19 and 36, plus its paper/box/tint tokens) in PR 1 so inline explainer diagrams do not keep the retired violet accent (`#5b3fd6` / `#b4a2ff`).
5. **Scoped serif on the landing-page hero.** Apply `font-family: var(--font-display)` *only* to `.np-hero h1` / `.np-hero-title` while keeping prose and API docs in `Inter` and `JetBrains Mono`.

#### C. Publication figure export style sheet (`src/nanopnp/plot/style.py`)

[`src/nanopnp/plot/style.py`](../src/nanopnp/plot/style.py) already enforces `Inter`, detached range frames (`range_axes`), direct curve labels (`label`, `leader`), dimension arrows (`dimension`), deterministic outlined SVGs (`svg.fonttype: "path"`, `svg.hashsalt: "nanopnp"`), and `LIGHT` / `DARK` `Palette` dataclasses. Update its palette constants so exported journal figures, docs SVGs (`docs/scripts/figures.py`), and Monograph *Lab Card* exports share the same palette:

| `style.py` `Palette` field | Current `LIGHT` | Unified `LIGHT` (print / white) | Current `DARK` | Unified `DARK` (*Smoked Titanium*) | Purpose |
|---|---|---|---|---|---|
| `ink` | `#16181d` | **`#1a1917`** | `#e8eaef` | **`#eceae4`** | Warm editorial ink |
| `muted` | `#646a76` | **`#5c5951`** | `#a9afbd` | **`#a3a098`** | Warm stone axis labels |
| `scaffold` | `#b3b7bf` | **`#c8c3b8`** | `#5a606c` | **`#4c4e56`** | Subtle reference guides |
| `paper` | `#ffffff` | **`#ffffff`** *(`WB-26` print)* | `#1e2129` | **`#181a1f`** | Print white / dark panel |
| `cis` / `cation` | `#2f7ed8` / `#1f6fb4` | **`#2563eb`** / **`#2156c9`** | `#6db1ff` / `#74b3ee` | **`#4a8fe7`** / **`#69a4f0`** | Unified cobalt (`+`) |
| `trans` / `anion` | `#d62728` / `#c8322b` | **`#c24138`** / **`#b53129`** | `#ff7b72` / `#ff857c` | **`#d45b52`** / **`#e56e65`** | Unified terracotta (`−`) |
| `wall` | `#2e8b45` | **`#1b6e4c`** | `#5cc47a` | **`#62b892`** | Validated sage |
| `protein` / `protein_edge` | `#c6c8cc` / `#6b707b` | **`#cbc7bd`** / **`#6d685f`** | `#4b505b` / `#a9afbd` | **`#464952`** / **`#a3a098`** | Warm pore body |
| `membrane` / `fluid` | `#cfe8da` / `#f1f7f7` | **`#d8e5de`** / **`#f3f5f4`** | `#24402f` / `#232a31` | **`#243830`** / **`#1d2228`** | Muted architectural domains |
| `second` | `#8b909b` | **`#736e65`** | `#858b98` | **`#6e717a`** | Matches `--control-edge` (`≥ 3.57:1` dark, `5.06:1` light) |
| `flag` | `#a85c00` | **`#9e4808`** | `#e0a040` | **`#e2a04f`** | Warm-amber callouts and operating points |

Also add an optional **`LIGHT_ALABASTER`** preset (`paper="#f3f1ec"`) strictly for slide decks and web explainers — **default journal figure export (`WB-26`) always writes on `#ffffff`** — plus an optional provenance footer stamp (`nanopnp <ver> · <study>@<hash8> · <FR-49 trust class>`) in `7.5 pt` `JetBrains Mono` `#5c5951` for *Lab Card* and `FR-28` exports. Note that [`docs/design/figures.md`](../docs/design/figures.md) also documents the `paper` dark value (`#14171c` on line 96) and should be updated alongside `style.py`.

---

## 2. Classic workbench visual unification (`docs/design/tokens.css` and `web/`)

### 2.1 Complete token-by-token migration table (`docs/design/tokens.css`)

Every custom property in [`docs/design/tokens.css`](../docs/design/tokens.css) keeps its exact name — preserving full compatibility with `web/src/frame/frame.css`, `web/src/host.css`, `web/plugins/**`, `src/nanopnp/gui/web/theme.py` (`THEME_SCHEMA = "nanopnp/workbench-theme/v0.6"`), and user-saved YAML themes:

| Token | Current light | **Unified light** | Current dark | **Unified dark** | Reconciled `WB-*` ruling |
|---|---|---|---|---|---|
| `--bg` | `#f6f7f9` | **`#f3f1ec`** | `#14171c` | **`#101114`** | `WB-19`, `WB-27` |
| `--panel` | `#ffffff` | **`#faf9f5`** | `#1c2027` | **`#181a1f`** | `WB-19`, `WB-27` |
| `--sel` | `#ece7ff` | **`#f5ebda`** | `#2e2752` | **`#2a2319`** | `WB-20`, `WB-41` (paired with `--accent` bar) |
| `--line` | `#d9dce3` | **`#dcd7cc`** | `#2f3440` | **`#2b2d34`** | `WB-24` (dividers only) |
| `--control-edge` | `#7c8290` | **`#736e65`** | `#6f7685` | **`#6e717a`** | `WB-24`, `WB-47` (`≥ 3.18:1` on all 3 surfaces) |
| `--ink` | `#16181d` | **`#1a1917`** | `#e8eaef` | **`#eceae4`** | `WB-24` (16.68:1 light / 14.47:1 dark on panel) |
| `--muted` | `#4f5563` | **`#5c5951`** | `#a9afbd` | **`#a3a098`** | `WB-24` (6.64:1 light / 6.66:1 dark on panel) |
| `--accent` | `#5b3fd6` | **`#9e4808`** | `#b4a2ff` | **`#e2a04f`** | `WB-20` (single accent) |
| `--accent-ink` | `#ffffff` | **`#ffffff`** | `#1a1240` | **`#18140d`** | `WB-20`, `WB-24` (6.21:1 light / 8.19:1 dark) |
| `--focus` | `#5b3fd6` | **`#9e4808`** | `#b4a2ff` | **`#e2a04f`** | `WB-24` (`2 px` ring, `2 px` offset, `≥ 5.25:1`) |
| `--ok` | `#1b7043` | **`#1b6e4c`** | `#79d6a0` | **`#62b892`** | `WB-20` (`✓` built / passed / validated) |
| `--warn` | `#8a5200` | **`#7a5400`** | `#f2bd5e` | **`#e8c454`** | `WB-20`, `WB-42` (`●` warning / stale) |
| `--err` | `#b4231a` | **`#b53129`** | `#ff8b80` | **`#e56e65`** | `WB-12`, `WB-40`, `WB-42` (`✕` blocked / refused) |
| `--info` | `#1f5fae` | **`#2156c9`** | `#8cb8ff` | **`#69a4f0`** | `WB-42` (`●` informational / building) |
| `--changed` | `#0f6b75` | **`#0e6770`** | `#5fd0d9` | **`#5cc9d1`** | `WB-28` (`◆` modified / `◇` override) |
| `--canvas-3d` | `#0d0f13` | **`#101114`** | *(same)* | **`#101114`** | `WB-26`, `WB-30`, `WB-92` |
| `--canvas-3d-ink` | `#e8eaef` | **`#eceae4`** | *(same)* | **`#eceae4`** | `WB-26` (15.69:1 on `#101114`) |
| `--canvas-plot` | `#ffffff` | **`#faf9f5`** | `#1c2027` | **`#181a1f`** | `WB-26` (follows theme; exports `#ffffff`) |
| `--canvas-plot-ink` | `#16181d` | **`#1a1917`** | `#e8eaef` | **`#eceae4`** | `WB-26` (16.68:1 light / 14.47:1 dark) |
| `--canvas-plot-isolevel` | `#c2185b` | **`#a8245d`** | `#ff7ab6` | **`#f479b0`** | `WB-128` (6.48:1 light / 6.80:1 dark) |
| `--colourbar-outline` | `var(--ink)` | `var(--ink)` *(unchanged)* | *(same)* | `var(--ink)` | `WB-26`, `WB-30` |
| `--code-keyword` | `#a3229d` | **`#8b2478`** | `#e591e3` | **`#d98ad4`** | `WB-124` (7.60:1 light / 7.08:1 dark) |
| `--code-string` | `#1d7536` | **`#246c36`** | `#9ad48a` | **`#89cc93`** | `WB-124` (6.09:1 light / 9.22:1 dark) |
| `--code-number` | `#985000` | **`#8e4a12`** | `#f0b46b` | **`#ebb470`** | `WB-124` (6.35:1 light / 9.36:1 dark) |
| `--code-comment` | `#5f6a72` | **`#635f57`** | `#9aa3ae` | **`#9b9890`** | `WB-124` (6.03:1 light / 6.04:1 dark, italic) |
| `--code-builtin` | `#0a6680` | **`#125f7a`** | `#6fcbe0` | **`#6ec2d9`** | `WB-124` (6.77:1 light / 8.61:1 dark) |
| `--code-name` | `#1f55c2` | **`#2b4eb5`** | `#8fb5ff` | **`#87b3f5`** | `WB-124` (6.97:1 light / 8.12:1 dark) |

#### Non-colour tokens preserved and additive extensions

- **Typography (`WB-21`).** Keep `--font-ui`, `--font-num`, `--text-xs` (`12 px`) through `--text-2xl` (`28 px`), and `--unit-gap: "\202F"`. Add optional `--font-display` (consumed only by Monograph and the docs hero).
- **Density and spacing (`WB-18`, `WB-31`).** Keep `--row` (`30 px`, compact `26 px`), `--gap`, `--pad`, `--target-min: 24px`, and `:root[data-spacing="tight"]` unchanged.
- **Radii and elevation (additive).** Keep `--radius: 6px` (`3 px` compact) for inline controls and rows. Add `--radius-float: 12px` (`8 px` compact) and `--shadow-float` (`0 12px 32px rgb(26 25 23 / 0.14)` light, `0 16px 44px rgb(0 0 0 / 0.52)` dark) for floating overlays.
- **Focus and motion (`WB-23`, `WB-24`).** Keep `--focus-width: 2px`, `--focus-offset: 2px`, `--motion-fast: 120ms`, `--motion-base: 180ms`, `--ease: cubic-bezier(0.2, 0, 0, 1)`, and `prefers-reduced-motion` overrides unchanged.
- **Monograph surface aliases (non-hex).** Expose `--glass`, `--glass-strong`, `--glass-soft`, and `--lut-zero` using `rgba(...)` or `color-mix(...)`. Because [`src/nanopnp/gui/web/theme.py`](../src/nanopnp/gui/web/theme.py) (`_TOKEN = re.compile(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\s*;")`) and [`.claude/scripts/gui/design_md.py`](../.claude/scripts/gui/design_md.py) (`HEX = re.compile(r"^#[0-9a-fA-F]{6}$")`) only parse `#rrggbb` tokens, `rgba()` and `color-mix()` aliases do not pollute the Settings colour editor or break `design_md.py --check`.

#### Derived-file and hardcoded-hex cleanups

1. **Regenerate `DESIGN.md`.** Run `uv run python .claude/scripts/gui/design_md.py` (never hand-edit `DESIGN.md`) and verify with `--check`. Keep the `:root {`, `:root[data-density="compact"] {`, and `:root[data-theme="dark"] {` block openers verbatim, as `design_md.py` parses them directly.
2. **Amend `docs/design/workbench.md` (`WB-27`).** Record that the default palette moved from cool-violet to *Warm Editorial Precision* (*Warm Alabaster* light, *Smoked Titanium* dark, precision amber accent).
3. **Update hardcoded `#5b3fd6` examples and test fixtures:**
   - [`web/src/frame/FormControl.tsx:357`](../web/src/frame/FormControl.tsx#L357): `such as #5b3fd6.` → `such as #9e4808.`
   - [`web/src/frame/Settings.tsx:213`](../web/src/frame/Settings.tsx#L213): `#5b3fd6.` → `#9e4808.`
   - [`src/nanopnp/gui/web/forms.py:187`](../src/nanopnp/gui/web/forms.py#L187): `such as #5b3fd6.` → `such as #9e4808.`
   - [`src/nanopnp/gui/web/layers.py:351`](../src/nanopnp/gui/web/layers.py#L351): `such as #5b3fd6, not {value}.` → `such as #9e4808, not {value}.`
   - [`tests/tier1/gui/test_gui_molecular_side.py:441,448`](../tests/tier1/gui/test_gui_molecular_side.py#L441): optional update if aligning test tint fixtures to `#9e4808` (no functional dependency on `#5b3fd6`).
4. **Wheel packaging copy.** `pyproject.toml:168` maps `docs/design/tokens.css` to `nanopnp/gui/web/tokens.css` inside built wheels, and `theme.py` reads `_BESIDE` first before falling back to `docs/design/tokens.css`. Updating the single source file updates both checkouts and wheels, and existing `~/.config/nanopnp/themes/*.yaml` files remain valid because no token key is renamed.

### 2.2 Look-and-feel refinements across `web/src/frame/`, `web/src/host.css`, and `web/plugins/views/`

#### A. Outer frame and dock chrome (`web/src/frame/frame.css`, `web/src/host.css`)

1. **Quieter borders and separators.** In `web/src/host.css`, `#workspace` sits `inset: var(--gap)` inside `.np-ViewArea`, and `.lm-DockPanel-widget` draws a three-sided `1px solid var(--line)` border above `.np-views-strip`'s bottom hairline. Keep `.lm-DockPanel-widget` and the `2px solid var(--accent)` active tab top bar on `.lm-TabBar-tab.lm-mod-current`. In `web/src/frame/frame.css:296`, draw `.np-Separator` as a `1 px` centred hairline via `linear-gradient` while keeping its `4 px` grid slot and `12 px` pointer hit target (`::before { inset: 0 -4px; }`), turning `var(--accent)` on hover and keyboard focus.
2. **Harmonised floating overlay radii and elevation.** Upgrade `.np-Palette`, `.np-Sheet`, `.np-Ask` (`frame.css:910–919`), `.np-Popover` (`frame.css:1046–1052`), and `.np-views-menu` (`web/plugins/views/views.css:147–158`) to `border-radius: var(--radius-float)` (`12 px`, `8 px` compact) and `box-shadow: var(--shadow-float)`. Keep `border: 1px solid var(--control-edge)` on floating overlays so the outer edge stays well above WCAG 2.2 AA `3.0:1` across both themes *(blending 70 % `--control-edge` into `--line` drops to `2.64:1` in dark mode)*. Keep inline buttons, inputs, tabs, and rows at `var(--radius)` (`6 px` / `3 px` compact).
3. **Title bar brand mark and rail transitions.** Place the `20 × 20 px` pore-cutaway SVG mark beside `.np-Brand` in [`web/src/frame/TitleBar.tsx:107`](../web/src/frame/TitleBar.tsx#L107). Keep `.np-ActivityBar` (`52 px`) on `--bg` so active `.np-Suite[aria-current="page"]` buttons read cleanly with `--sel` fill and their `3px solid var(--accent)` left detent. Add functional `transition` rules using `--motion-fast` and `--ease` on `.np-Button`, `.np-Suite`, `.np-Tab`, and `.np-MenuButton` (zeroed automatically under `prefers-reduced-motion`, `WB-23`).

#### B. 2D plot, `(r, z)` map, and 3D renderer harmonisation

| Renderer | File | Current mismatch | Unified change |
|---|---|---|---|
| **Plotly 1D plots** | [`web/plugins/views/plot/axes.ts:23,133-135`](../web/plugins/views/plot/axes.ts#L23) | Hardcodes `SAVED_COLOURS = { background: "#ffffff", ink: "#16181d", grid: "#d9dce3" }` and identical fallbacks in `colours()` | Update `SAVED_COLOURS` to `{ background: "#ffffff", ink: "#1a1917", grid: "#dcd7cc" }` (white print background per `WB-26`); update `colours()` fallbacks to `#faf9f5`, `#1a1917`, `#dcd7cc`. Live rendering already reads `--canvas-plot`, `--canvas-plot-ink`, and `--line`. |
| **vtk.js 2D `(r, z)` maps** | [`web/plugins/views/map/words.ts:200-214`](../web/plugins/views/map/words.ts#L200), [`src/nanopnp/gui/geometry.py:76-92`](../src/nanopnp/gui/geometry.py#L76) | `lookOf()` already reads `--canvas-plot` tokens, **but** `_DIVERGING` midpoint is `(221, 221, 221)` and `_DIVERGING_DARK` midpoint is cool slate `(44, 46, 50)` | Warm `_DIVERGING` midpoint to `(241, 239, 233)` (`#f1efe9`) and `_DIVERGING_DARK` midpoint to `(28, 30, 36)` (`#1c1e24`, a subtle step above `--canvas-plot` `#181a1f` so zero stays dark without a bright band, `WB-49`). |
| **vtk.js 3D revolved views** | [`web/plugins/views/revolved/view.ts:34,321`](../web/plugins/views/revolved/view.ts#L34) | Hardcodes cool `GREY = { light: "#b4b4b4", dark: "#6e727b" }` and `#ffffff` fallback | Shift `GREY` to warm stone/titanium `{ light: "#bcb8ae", dark: "#6d7078" }` and fallback to `#faf9f5`. |
| **Mol* 3D molecular viewport** | [`src/nanopnp/gui/workbench/suites/molecular/read.py:21`](../src/nanopnp/gui/workbench/suites/molecular/read.py#L21), [`src/nanopnp/gui/web/molview/drawing.py:23`](../src/nanopnp/gui/web/molview/drawing.py#L23) | `BACKGROUNDS["near-black"]` is `#0d0f13`; `AXIS_COLOUR` is yellow `#f2c744` | Update `BACKGROUNDS["near-black"]` to **`#101114`** (exact match to `--canvas-3d`) and `AXIS_COLOUR` to **`#e2a04f`** (precision amber). Keep `"theme"` and `"white"` options (`WB-30`, `WB-92`). |
| **View menus and colour bars** | [`web/plugins/views/views.css:147-158`](../web/plugins/views/views.css#L147), [`web/plugins/views/molecule/canvas.ts:28,33`](../web/plugins/views/molecule/canvas.ts#L28) | `.np-views-menu` uses `var(--radius)` and `rgb(0 0 0 / 0.18)` shadow | Switch `.np-views-menu` to `--radius-float` and `--shadow-float`. Colour-bar ramps already carry `1px solid var(--canvas-plot-ink)` (`≥ 14:1`). |

---

## 3. Functional unification between Classic workbench and the Monograph plugin (`web/plugins/monograph/`)

As specified in [Master design specification](./gui-next-design-spec.md), **Monograph is not a separate SPA**: it is a workbench perspective plugin (`web/plugins/monograph/`) loaded by [`web/src/platform/loader.ts`](../web/src/platform/loader.ts) and served by [`src/nanopnp/gui/workbench/app.py`](../src/nanopnp/gui/workbench/app.py) over the shared `Opened` project state (`src/nanopnp/gui/workbench/opened.py`), `X-Nanopnp-Tab` tab isolation, and binary `ARRAYS_MEDIA_TYPE` channel.

Six shared seams let users move between `Monograph` and `Classic` suites without losing context, undo history, trust provenance, or keyboard muscle memory.

### Seam 1: top-bar perspective switcher (`Monograph | Classic`)

- **Placement.** Mounted in [`web/src/frame/TitleBar.tsx`](../web/src/frame/TitleBar.tsx) immediately right of the brand and project breadcrumb (`.np-Where`), rendered as a compact segmented pill (`role="tablist"` or `role="radiogroup"`, `24 px` minimum target, `Ctrl+Alt+M` / `⌘⌥M`).
- **Host layout hook ([`web/src/frame/App.tsx`](../web/src/frame/App.tsx)).** Add `perspective: "classic" | "monograph"` to `FrameState` in [`web/src/frame/store.ts:291`](../web/src/frame/store.ts#L291), persisted under `nanopnp-project.yaml`'s `workspace` key (already in `WINDOW_KEYS` in `src/nanopnp/gui/workbench/history.py:71`, so toggling views never pollutes undo history).
  - `"classic"` renders the full `.np-Frame` grid (`ActivityBar`, `Rail`, `Properties`, Lumino `ViewArea`, `BottomPanel`).
  - `"monograph"` keeps `TitleBar`, `Palette`, `Settings`, `Notices`, and `Dialogs` mounted as the shared shell and gives the full viewport below the title bar to the Monograph perspective root (`Specimen`, `Causality`, `Landscape`).
  - Drill-down actions (*Open in Workbench Suites*, *Edit Mesh*, *Inspect Manifest*, *Edit Charge in Molecular*) call `commands.execute("app:perspective-classic", { suite, item, tool, field })` on the active project with zero page reload.

### Seam 2: unified `⌘K` command palette (`Palette.tsx` layer A + opt-in `FR-57` layer B)

[`web/src/frame/Palette.tsx`](../web/src/frame/Palette.tsx) already implements a zero-network, accessible command palette grouped by `AREAS` (`Project`, `Edit`, `View and layout`, `Go to a suite`, `Help`, `Plugins`, `Settings`).

- **Layer A — always-on deterministic commands (zero LLM, zero network, `CON-15`).** `web/plugins/monograph/` registers commands matching `/^monograph:/` under a `"Monograph"` area group (lens switches, surface modes, split-wipe toggle, `Presentation` mode, copy deep link, export *Lab Card*, import Clampfit CSV, switch perspective). Existing Classic commands remain searchable from either perspective.
- **Layer B — opt-in per-project `FR-57` assistant.** Disabled by default (`settings.assistant.enabled === false`), exposing zero AI UI and making zero network calls (`CON-15`). When explicitly enabled for a project, proposed edits execute through `History` / `Holder` (undoable with `Ctrl+Z`), proposed solves display an `FR-56` budget card (`nanopnp project forecast` + explicit **Approve** button), actions log to `agent/actions.jsonl` (`src/nanopnp/io/project.py:44`), and any figure not read verbatim from a `FR-25` run manifest carries a non-dismissible amber *Derived — unverified* badge.

### Seam 3: shared `Holder` undo and redo (`src/nanopnp/gui/workbench/history.py`)

[`src/nanopnp/gui/workbench/history.py`](../src/nanopnp/gui/workbench/history.py) records project mutations as steps (`LIMIT = 1000`, `BYTES_LIMIT = 10**9`, publishing `frame:history`). Every state-changing Monograph gesture — radial mutation wheel, adding or promoting a ghost variant on the *Experiment Tape*, dragging an analyte position, editing bias/salt/pH, or importing a Clampfit CSV — MUST route through a write endpoint wrapped in `history.recording(...)` (or a registered `Holder` for uncommitted preview drafts). Applying `E18K` in Monograph, switching to `Classic › Molecular`, and pressing `Ctrl+Z` reverts the mutation cleanly across both perspectives.

### Seam 4: shared epistemic trust badges (`FR-49` and multi-fidelity states)

Add one shared badge component (`web/src/frame/TrustBadge.tsx` + `.np-TrustBadge[data-tier="..."]` in `frame.css`) used across Monograph's condition strip and *Experiment Tape*, Classic's `Study › Overview`, `Runs`, and `Analysis` headers, and exported figures:

| State | Visual style | Glyph + plain word (`WB-20`, `WB-52`) | Where used |
|---|---|---|---|
| **`validated`** | Solid `1 px var(--ok)`, `13 %` tint, `var(--ok)` ink | `✓ Validated` *(or `✓ FEM · Blocked`)* | Converged run within validated bounds (`FR-49`) |
| **`extrapolated`** | Solid `1 px var(--warn)`, `14 %` tint, `var(--warn)` ink | `● Extrapolated` | Converged FEM outside fitted range or with non-default switches (`FR-25`) |
| **`preview`** | **Dashed** `1 px var(--accent)`, `13 %` tint, `var(--accent)` ink | `◌ Preview` *(names method)* | WebGPU Debye–Hückel preview, `FR-47` adjoint estimate, or `POD-DEIM` ROM |
| **`outside`** / **`blocked`** | Solid `1 px var(--err)`, `13 %` tint, `var(--err)` ink | `✕ Outside range` / `✕ Blocked` | Outside physical validity domain or halted by a check (`WB-40`) |
| **`solving`** | Solid `1 px var(--info)`, progress hairline | `● Solving` *(rung `k` of `N`, `WB-23`)* | Active background solve streamed over SSE |
| **`outdated`** | Solid `1 px var(--warn)`, subtle tint | `↻ Out of date` | Model changed since run finished (`WB-139`) |

### Seam 5: canonical deep links (`np://study/<name>@<hash8>?view=...`)

One provenance-backed URI grammar is parsed identically by Classic and Monograph (`FR-25`, `IF-03`):

```text
np://study/<study_name>@<run_hash8>?perspective=<monograph|classic>&lens=<specimen|causality|landscape>&compare=<study_b@hash8>&slice=<s_nm>&field=<phi|uz|rho>&theme=<light|dark>
```

A single read endpoint (`frame:resolve-link`) resolves `<study_name>@<run_hash8>` against the open project's run manifest (`nanopnp/case/v0.10`), returning either the view state or an actionable plain-language refusal (*"Run `a3f8c210` is not in this project. Import its case file to reproduce it."*). Users can paste any `np://` URI directly into `⌘K` (`Palette.tsx`).

### Seam 6: shared figure and *Lab Card* export pipeline (`FR-28`, `WB-112`)

Classic's *Export* menu (`web/plugins/views/chrome.ts:34–38`) and Monograph's *Lab Card* share one contract:

1. **Default palette.** Interactive exports (`PNG` / `SVG` from Plotly `axes.ts`, vtk.js, and Mol*) default to **print white (`#ffffff` background, `#1a1917` ink, `#dcd7cc` grid, `WB-26`)**, with an explicit *Match current theme* toggle (`#101114` or `#f3f1ec`).
2. **Publication vector export.** Multi-panel figures and *Lab Card* exports invoke a server endpoint backed by [`src/nanopnp/plot/style.py`](../src/nanopnp/plot/style.py) (`house_style(LIGHT)` + `save_svg`) for identical range-frame axes, outlined `Inter` paths, cobalt/terracotta hues, and an embedded `FR-25` provenance footer.
3. **One menu.** Both surfaces expose the same presets: *Publication SVG (white)*, *High-DPI PNG (2×)*, *Slide PNG (current theme)*, and *Data CSV + Manifest YAML*.

---

## 4. Phased migration checklist (three PRs)

Each PR is independently shippable and keeps CSS token changes separate from new perspective features so regressions remain easy to isolate.

### PR 1: tokens, `DESIGN.md`, brand assets, and documentation unification

**Risk:** very low (colour values and generated SVGs only — zero layout or JavaScript logic changes).

- [ ] Update [`docs/design/tokens.css`](../docs/design/tokens.css) with the verified *Warm Alabaster* and *Smoked Titanium* values from §2.1, plus `--radius-float`, `--shadow-float`, and `--font-display`. Keep all `:root` block openers, density/spacing tokens, focus width/offset, and `< 200 ms` motion rules unchanged.
- [ ] Regenerate [`DESIGN.md`](../DESIGN.md) via `uv run python .claude/scripts/gui/design_md.py` and verify with `--check`.
- [ ] Amend `WB-27` in [`docs/design/workbench.md`](../docs/design/workbench.md) (cross-referencing `WB-20`, `WB-28`, `WB-42`).
- [ ] Replace `#5b3fd6` examples with `#9e4808` in `web/src/frame/FormControl.tsx:357`, `web/src/frame/Settings.tsx:213`, `src/nanopnp/gui/web/forms.py:187`, and `src/nanopnp/gui/web/layers.py:351` (plus optionally `tests/tier1/gui/test_gui_molecular_side.py:441,448`).
- [ ] Update [`docs/scripts/brand.py`](../docs/scripts/brand.py) (§1.4.A palettes), regenerate `docs/assets/*.svg`, and verify with `--check`.
- [ ] Update [`docs/stylesheets/brand.css`](../docs/stylesheets/brand.css), [`docs/javascripts/explainers/explainers.css`](../docs/javascripts/explainers/explainers.css), and [`mkdocs.yml`](../mkdocs.yml) (§1.4.B).
- [ ] **Verification gate:**
  - `uv run python .claude/scripts/gui/design_md.py --check`
  - `uv run docs/scripts/brand.py --check`
  - `uv run just web && uv run just web-test`
  - `uv run just docs`
  - Contrast check via `.claude/scripts/gui/shoot.cjs` in light and dark themes (`0` WCAG 2.2 AA failures).

### PR 2: plot/3D canvas harmonisation, frame polish, and shared perspective seams

**Risk:** low to medium (isolated renderer theme defaults, CSS elevation polish, additive host API hooks).

- [ ] Harmonise 2D/3D renderers (§2.2.B): `web/plugins/views/plot/axes.ts`, `web/plugins/views/revolved/view.ts`, `src/nanopnp/gui/geometry.py`, `src/nanopnp/gui/workbench/suites/molecular/read.py:21`, and `src/nanopnp/gui/web/molview/drawing.py:23`.
- [ ] Apply frame polish (§2.2.A): `1 px` visual `.np-Separator` hairline (keeping the `12 px` hit target), `--radius-float` + `--shadow-float` on floating overlays (retaining `var(--control-edge)` borders), functional `< 200 ms` hover transitions, and the `20 × 20 px` pore-cutaway mark beside `.np-Brand` in `web/src/frame/TitleBar.tsx`.
- [ ] Add `web/src/frame/TrustBadge.tsx` and `.np-TrustBadge[data-tier]` rules in `frame.css` (§3 Seam 4), wired into `Study › Overview`, `Runs`, and `Analysis` headers.
- [ ] Add `perspective` state (`"classic" | "monograph"`, defaulting to `"classic"` when no perspective plugin is registered) in `web/src/frame/store.ts`, `App.tsx`, and `TitleBar.tsx`, plus `"Monograph"` section routing and `np://` paste/resolve handling in `Palette.tsx` and `src/nanopnp/gui/workbench/app.py` (§3 Seams 1, 2, and 5).
- [ ] **Verification gate:**
  - `uv run just web && uv run just web-test`
  - Targeted Python tests covering `geometry.py`, `molecular/read.py`, `molview/drawing.py`, and `resolve-link`.
  - Visual check at `1280 × 800` and `1440 × 900` in light and dark themes showing zero clipping or focus regressions.

### PR 3: `web/plugins/monograph/` perspective shell and publication figure style sheet

**Risk:** medium (new isolated plugin under `web/plugins/monograph/`; Classic suites stay intact if disabled).

- [ ] Mount `web/plugins/monograph/` via `web/src/platform/loader.ts` (note: `loader.ts` checks `plugin.api === 0` at runtime; follow the existing `web/plugins/*/plugin.json` manifest shape with `styles` and `copy`), consuming only `docs/design/tokens.css` variables with no duplicated hex palettes, and implementing the WCAG `Spacebar` focus guard and full keyboard operability (`WB-24`).
- [ ] Wire all Monograph mutations through `server.write` wrapped in `history.recording(...)` / `Holder` (§3 Seam 3), register deterministic commands under `AREAS` (`"Monograph"`), and keep the `FR-57` assistant strictly opt-in (`CON-15`, `FR-56`).
- [ ] Update `LIGHT` and `DARK` `Palette` constants in [`src/nanopnp/plot/style.py`](../src/nanopnp/plot/style.py) (§1.4.C), update [`docs/design/figures.md`](../docs/design/figures.md), add the optional `LIGHT_ALABASTER` slide preset and provenance footer helper, regenerate `uv run docs/scripts/figures.py`, and wire Monograph's *Lab Card* and Classic's `WB-112` *Export* menu together.
- [ ] **Verification gate:**
  - `uv run just web && uv run just web-test` (including Monograph component and keyboard tests)
  - `uv run docs/scripts/figures.py --check && uv run just docs`
  - End-to-end Playwright verification in *Smoked Titanium* dark and *Warm Alabaster* light at `1280 × 800` and `1440 × 900`: zero console errors, zero overflow, `Monograph ↔ Classic` toggle and `Ctrl+Z` round-trip, `np://` deep-link round-trip, and WCAG 2.2 AA contrast pass.
