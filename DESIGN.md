---
name: nanopnp workbench
description: Derived design tokens of the nanopnp workbench (light theme).
colors:
  bg: "#f3f1ec"
  panel: "#faf9f5"
  sel: "#ece7ff"
  line: "#dcd7cc"
  control-edge: "#736e65"
  ink: "#1a1917"
  muted: "#5c5951"
  accent: "#5b3fd6"
  accent-ink: "#ffffff"
  focus: "#5b3fd6"
  ok: "#1b7043"
  warn: "#8a5200"
  err: "#b4231a"
  info: "#1f5fae"
  changed: "#0f6b75"
  canvas-3d: "#101114"
  canvas-3d-ink: "#eceae4"
  canvas-plot: "#f3f1ec"
  canvas-plot-ink: "#1a1917"
  canvas-plot-isolevel: "#c2185b"
  code-keyword: "#a3229d"
  code-string: "#1d7536"
  code-number: "#985000"
  code-comment: "#5f6a72"
  code-builtin: "#0a6680"
  code-name: "#1f55c2"
typography:
  body:
    fontFamily: '"Inter", system-ui, "Segoe UI", Roboto, sans-serif'
    fontSize: "13.5px"
  number:
    fontFamily: '"JetBrains Mono", "Inter", ui-monospace, Menlo, Consolas, monospace'
    fontSize: "13.5px"
  display:
    fontFamily: '"Newsreader", "Iowan Old Style", Georgia, serif'
    fontSize: "16px"
rounded:
  md: "8px"
  compact: "4px"
  float: "12px"
spacing:
  gap: "6px"
  pad: "8px"
  row: "30px"
---

<!-- DERIVED FILE. Generated from docs/design/tokens.css by
     .claude/scripts/gui/design_md.py. Do not edit by hand;
     update tokens.css and re-run the script. -->

# Design System: nanopnp workbench

## Overview

This derived file exposes the design tokens for checks run by the
`impeccable:impeccable` plugin (§8.2.34 AJ6); it is not an authority.

- `docs/design/workbench.md` and `docs/design/tokens.css` are the authoritative
  sources for the workbench design.
- Workbench rulings (§8.2 and the WB register in `docs/design/workbench.md`)
  take precedence over the plugin's rules. The required typefaces are Inter for
  text, Newsreader for names and titles and JetBrains Mono for section labels
  and numbers (WB-21: each bundled with the application). Answer any plugin
  finding against a typeface or another ruling by citing that ruling.

Light is the default theme; dark applies under `prefers-color-scheme: dark`
or `data-theme="dark"`.

## Colors

Light values are listed in the frontmatter; tokens without a dark override
keep their light value.

| Token | Light | Dark | Role |
|---|---|---|---|
| `--bg` | `#f3f1ec` | `#101114` | the frame behind panels |
| `--panel` | `#faf9f5` | `#181a1f` | panels, cards, menus |
| `--sel` | `#ece7ff` | `#2e2752` | a selected row or tab, always with a marker (--accent edge or weight) |
| `--line` | `#dcd7cc` | `#2b2d34` | dividers only; never the edge of a control |
| `--control-edge` | `#736e65` | `#767982` | inputs, secondary buttons, toggles: 4.8:1 on --panel, 4.5:1 on --bg, 4.2:1 on --sel |
| `--ink` | `#1a1917` | `#eceae4` | 16.7:1 on --panel |
| `--muted` | `#5c5951` | `#a3a098` | 6.6:1 on --panel; secondary text, units |
| `--accent` | `#5b3fd6` | `#b4a2ff` | 6.4:1 on --panel |
| `--accent-ink` | `#ffffff` | `#1a1240` | text on --accent, 6.7:1 |
| `--focus` | `#5b3fd6` | `#b4a2ff` | focus ring, 5.6:1 on --sel |
| `--ok` | `#1b7043` | `#79d6a0` | built, passed  ✓; 5.1:1 on --sel |
| `--warn` | `#8a5200` | `#f2bd5e` | stale, a warning: what blocks nothing  ● |
| `--err` | `#b4231a` | `#ff8b80` | refused, failed, what blocks a run  ✕ |
| `--info` | `#1f5fae` | `#8cb8ff` | information, as a stage building  ● (WB-42) |
| `--changed` | `#0f6b75` | `#5fd0d9` | a value changed from its default  ◆; an override, outlined ◇ (WB-28) |
| `--canvas-3d` | `#101114` | `same` |  |
| `--canvas-3d-ink` | `#eceae4` | `same` |  |
| `--canvas-plot` | `#f3f1ec` | `#101114` |  |
| `--canvas-plot-ink` | `#1a1917` | `#eceae4` |  |
| `--canvas-plot-isolevel` | `#c2185b` | `#ff7ab6` | the isolevel's line on a map, 5.2:1 on --canvas-plot, apart from the outline's --accent |
| `--code-keyword` | `#a3229d` | `#e591e3` | 6.1:1 on --panel |
| `--code-string` | `#1d7536` | `#9ad48a` | 5.5:1 |
| `--code-number` | `#985000` | `#f0b46b` | 5.7:1 |
| `--code-comment` | `#5f6a72` | `#9aa3ae` | 5.3:1, set in italics |
| `--code-builtin` | `#0a6680` | `#6fcbe0` | 6.2:1 |
| `--code-name` | `#1f55c2` | `#8fb5ff` | 6.4:1, the name a def or a class gives |

A single accent colour (`--accent`) marks selection, primary actions, focus,
and links (WB-20). Semantic colours are always paired with a glyph and a word.

## Typography

**UI font:** `"Inter", system-ui, "Segoe UI", Roboto, sans-serif`

**Number font:** `"JetBrains Mono", "Inter", ui-monospace, Menlo, Consolas, monospace`

**Display font:** `"Newsreader", "Iowan Old Style", Georgia, serif`

| Step | Size |
|---|---|
| `xs` | 12px |
| `sm` | 13px |
| `md` | 13.5px |
| `lg` | 16px |
| `xl` | 22px |
| `2xl` | 28px |

At compact density, the body font size is 12.5px.

## Layout

| Token | Default | Compact |
|---|---|---|
| `--row` | 30px | 26px |
| `--gap` | 6px | 4px |
| `--pad` | 8px | 6px |
| `--radius` | 8px | 4px |
| `--radius-float` | 12px | 8px |
| `--target-min` | 24px | same |

Spacing is configured independently alongside density as a user setting (WB-31).

## Shapes

Corner radius is 8px by default and
4px at compact density.

## Motion

Transition durations are `120ms` (`--motion-fast`) and
`180ms` (`--motion-base`), using easing
`cubic-bezier(0.2, 0, 0, 1)`. Motion is strictly functional, stays under 200 ms,
and is disabled under reduced motion (WB-23).

## Focus

Focus indicators use a 2px `--focus` ring offset by
2px (WB-24).
