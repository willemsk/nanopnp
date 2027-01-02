---
type: Software
title: The characters that the shipped fonts lack (WP0.1299)
description: JetBrains Mono 2.304 has no thin space, narrow no-break space, raised minus or ohm sign, and the Latin file of Newsreader has no Greek, so the workbench's font lists name a second face.
tags:
- front-end
- fonts
sources:
- id: notice
  resource: ../../web/vendor/fonts/NOTICE.md
  title: The shipped font files, their sources and their hashes
- id: tokens
  resource: ../../docs/design/tokens.css
  title: The font lists of the workbench
generated:
  by: claude-code
  at: '2027-01-02T00:00:00Z'
---

## The characters that the shipped fonts lack

| File | Version | Lacks, of the characters that the workbench writes |
|---|---|---|
| `InterVariable.woff2` | 4.001 | None of those tried: the four in the next row, the other raised figures and signs, Greek, the arrow and the comparison signs |
| `JetBrainsMono-Regular.woff2`, `-Medium.woff2` | 2.304 | U+2009, the thin space; U+202F, the narrow no-break space; U+207B, the raised minus; U+2126, the ohm sign |
| `newsreader-latin-wght-normal.woff2` | 1.003 | All Greek, among it U+03A9, U+03BC and U+03C6; U+2009, U+202F, U+207B, U+2126, the raised figures but ¹, ² and ³, the arrow and the comparison signs |

Each row is read from the file's character map. [verified][^maps]

- A number such as `1.02 × 10⁻¹⁶` or `5.000 pm` holds U+2009, U+202F or U+207B, which the monospaced face cannot draw.
  The browser takes each such character from the next face of the list, so `--font-num` names Inter second, which has all
  of them. A change of that list can so change the width of a number without changing its face. [verified][^lists]
- A name or a title with a Greek letter is drawn in Iowan Old Style, Georgia or the system's serif, the first that the
  machine has, because `--font-display` names them in that order after Newsreader. [verified][^lists]
- JetBrains Mono has U+2212, the minus, and draws it with the outline of its hyphen: both are 320 units wide of a figure's
  600, where its plus is 470. A minus sent as U+2212 so looks like a hyphen in a number. [verified][^maps]

[^maps]: The files in `web/vendor/fonts/`, read on 2 January 2027 with `uv run --with brotli python` and fontTools'
    `TTFont(file).getBestCmap()`, and the outlines' widths with its `BoundsPen` over `getGlyphSet()`. Brotli is what
    fontTools needs to open a WOFF2 file, and the project does not depend on it.
[^lists]: `--font-num` and `--font-display` in `docs/design/tokens.css`.
