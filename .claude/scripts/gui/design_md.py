"""Write DESIGN.md from docs/design/tokens.css for the impeccable plugin's checks (§8.2.34 AJ6).

    uv run python .claude/scripts/gui/design_md.py [--check]

`--check` writes nothing and exits 1 if DESIGN.md differs from what this script would write.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOKENS = ROOT / "docs" / "design" / "tokens.css"
OUT = ROOT / "DESIGN.md"

DECL = re.compile(r"^\s*(--[\w-]+):\s*([^;]+);\s*(?:/\*\s*(.*?)\s*\*/)?\s*$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

# The opening line of each block whose declarations are read.
BLOCKS = {
    "light": ":root {",
    "compact": ':root[data-density="compact"] {',
    "dark": ':root[data-theme="dark"] {',
}


def parse_block(lines: list[str], opener: str) -> dict[str, tuple[str, str]]:
    """Return name -> (value, trailing comment) for the block that opens with `opener`."""
    found: dict[str, tuple[str, str]] = {}
    inside = False
    for line in lines:
        if not inside:
            inside = line.strip() == opener
            continue
        if line.strip() == "}":
            break
        match = DECL.match(line)
        if match:
            found[match.group(1)] = (match.group(2).strip(), match.group(3) or "")
    return found


def px(value: str) -> str:
    """Return a rem value in pixels, or the value unchanged."""
    match = re.fullmatch(r"([\d.]+)rem", value)
    if not match:
        return value
    return f"{float(match.group(1)) * 16:g}px"


def build(css: str) -> str:
    """Return the text of DESIGN.md for the given tokens.css text."""
    lines = css.splitlines()
    light = parse_block(lines, BLOCKS["light"])
    compact = parse_block(lines, BLOCKS["compact"])
    dark = parse_block(lines, BLOCKS["dark"])

    colours = {n[2:]: v for n, (v, _) in light.items() if HEX.match(v)}
    sizes = {n[7:]: px(v) for n, (v, _) in light.items() if n.startswith("--text-")}
    ui_font = light["--font-ui"][0]
    num_font = light["--font-num"][0]
    display_font = light["--font-display"][0]

    out: list[str] = [
        "---",
        "name: nanopnp workbench",
        "description: Derived design tokens of the nanopnp workbench (light theme).",
        "colors:",
    ]
    out += [f'  {name}: "{value}"' for name, value in colours.items()]
    out += [
        "typography:",
        "  body:",
        f"    fontFamily: '{ui_font}'",
        f'    fontSize: "{sizes["md"]}"',
    ]
    out += ["  number:", f"    fontFamily: '{num_font}'", f'    fontSize: "{sizes["md"]}"']
    out += ["  display:", f"    fontFamily: '{display_font}'", f'    fontSize: "{sizes["lg"]}"']
    out += ["rounded:", f'  md: "{light["--radius"][0]}"', f'  compact: "{compact["--radius"][0]}"']
    out += [f'  float: "{light["--radius-float"][0]}"']
    out += [
        "spacing:",
        f'  gap: "{px(light["--gap"][0])}"',
        f'  pad: "{px(light["--pad"][0])}"',
        f'  row: "{px(light["--row"][0])}"',
    ]
    out += ["---", ""]

    out += [
        "<!-- DERIVED FILE. Generated from docs/design/tokens.css by",
        "     .claude/scripts/gui/design_md.py. Do not edit by hand;",
        "     update tokens.css and re-run the script. -->",
        "",
        "# Design System: nanopnp workbench",
        "",
        "## Overview",
        "",
        "This derived file exposes the design tokens for checks run by the",
        "`impeccable:impeccable` plugin (§8.2.34 AJ6); it is not an authority.",
        "",
        "- `docs/design/workbench.md` and `docs/design/tokens.css` are the authoritative",
        "  sources for the workbench design.",
        "- Workbench rulings (§8.2 and the WB register in `docs/design/workbench.md`)",
        "  take precedence over the plugin's rules. The required typefaces are Inter for",
        "  text, Newsreader for names and titles and JetBrains Mono for section labels",
        "  and numbers (WB-21: each bundled with the application). Answer any plugin",
        "  finding against a typeface or another ruling by citing that ruling.",
        "",
        "Light is the default theme; dark applies under `prefers-color-scheme: dark`",
        'or `data-theme="dark"`.',
        "",
        "## Colors",
        "",
        "Light values are listed in the frontmatter; tokens without a dark override",
        "keep their light value.",
        "",
        "| Token | Light | Dark | Role |",
        "|---|---|---|---|",
    ]
    for name, (value, comment) in light.items():
        if not HEX.match(value):
            continue
        dark_value = dark.get(name, ("", ""))[0] or "same"
        role = comment.replace("|", "/")
        out.append(f"| `{name}` | `{value}` | `{dark_value}` | {role} |")

    out += [
        "",
        "A single accent colour (`--accent`) marks selection, primary actions, focus,",
        "and links (WB-20). Semantic colours are always paired with a glyph and a word.",
        "",
        "## Typography",
        "",
        f"**UI font:** `{ui_font}`",
        "",
        f"**Number font:** `{num_font}`",
        "",
        f"**Display font:** `{display_font}`",
        "",
        "| Step | Size |",
        "|---|---|",
    ]
    out += [f"| `{name}` | {value} |" for name, value in sizes.items()]
    out += [
        "",
        f"At compact density, the body font size is {px(compact['--text-md'][0])}.",
        "",
        "## Layout",
        "",
        "| Token | Default | Compact |",
        "|---|---|---|",
    ]
    for name in ("--row", "--gap", "--pad", "--radius", "--radius-float"):
        out.append(f"| `{name}` | {px(light[name][0])} | {px(compact[name][0])} |")
    out += [
        f"| `--target-min` | {light['--target-min'][0]} | same |",
        "",
        "Spacing is configured independently alongside density as a user setting (WB-31).",
        "",
        "## Shapes",
        "",
        f"Corner radius is {light['--radius'][0]} by default and",
        f"{compact['--radius'][0]} at compact density.",
        "",
        "## Motion",
        "",
        f"Transition durations are `{light['--motion-fast'][0]}` (`--motion-fast`) and",
        f"`{light['--motion-base'][0]}` (`--motion-base`), using easing",
        f"`{light['--ease'][0]}`. Motion is strictly functional, stays under 200 ms,",
        "and is disabled under reduced motion (WB-23).",
        "",
        "## Focus",
        "",
        f"Focus indicators use a {light['--focus-width'][0]} `--focus` ring offset by",
        f"{light['--focus-offset'][0]} (WB-24).",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    """Write DESIGN.md, or with `--check` compare it."""
    text = build(TOKENS.read_text(encoding="utf-8"))
    if "--check" in argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            sys.stderr.write("DESIGN.md is stale: run .claude/scripts/gui/design_md.py\n")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
