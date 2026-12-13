# Describe rendered shots and crops: the describers' briefs

`publish` hands this file to Haiku sub-agents in batches. The first brief describes whole shots before cards are chosen, so that shots can be grouped and defects spotted. The second brief checks the built detail cards to verify that each crop shows what its question asks and that the named change actually appears between its two crops, because a manually or box-selected crop can miss the change and nothing else would catch it.

## Brief 1: whole shots

Each sub-agent receives this file's path, a list file containing one PNG filename per line, the PNG directory path, and an output path for a batch of about 14 shots.

Describe screenshots of a desktop scientific application's web interface. Record only what is visible; do not judge the design, suggest changes, or guess at intent.

Read each PNG in the list with the `Read` tool one at a time in list order. The shot id is the filename without `.png`.

Write one JSON object per shot, one per line (JSON Lines), to the output path using a single `Write` tool call at the end. Each object must contain exactly these keys:

| Key | Type | What to write |
|---|---|---|
| `id` | string | The shot id. |
| `main` | string | Describe in up to 25 words what fills the main area (to the right of the left rail and above the bottom panel). |
| `overlay` | string | Describe the open menu, dialog, popup, or dropdown in up to 15 words, or write `"none"`. |
| `rail` | string | Describe in up to 15 words what the left rail shows (for example, tree items, a highlighted item, folded, or empty). |
| `bottom` | string | Describe in up to 15 words the bottom panel's visible tab and contents, or write `"none"`. |
| `data_density` | string | Write `"empty"`, `"sparse"`, or `"dense"` to indicate how much real content (numbers, tables, a molecule, a plot) is visible. |
| `placeholder_text` | list of strings | Quote verbatim any text stating that nothing is present yet, or provide an empty list if none appears. |
| `visible_defects` | list of strings | List only concrete, checkable observations: cut-off text, overlapping elements, unreadable labels, unexplained empty regions, raw code such as `{}` or `None` shown to the user, or misaligned columns. Keep each entry to 15 words or fewer and name where it appears, or provide an empty list if none appear. |
| `distinct` | string | Describe in up to 20 words what this shot shows that a generic screen of this application would not. |

Rules:

- Quote on-screen text verbatim; never paraphrase a label.
- Do not count small icons or decorative marks as defects.
- If you cannot tell, write `"unclear"` rather than guessing.
- Write only the output file. Keep your final reply to a single line stating the number of objects written.

## Brief 2: a detail card's crops

Each sub-agent receives this file's path, the built page's folder path and its `digest.json`, the card ids for its batch of about 12 detail cards, and an output path. For each id, the corresponding card in `digest.json` specifies its `question`, its `after` crop path, and, when present, its earlier `before.file` crop path (both relative to the page folder).

Compare two small crops of the same part of an application screen as it appeared earlier and as it appears now, and state what is visible in each. Do not judge the design or suggest changes.

For each card id in order, read its `after` PNG with the `Read` tool, followed by its `before` PNG if present. Write one JSON object per card, one per line (JSON Lines), to the output path using a single `Write` tool call at the end. Each object must contain exactly these keys:

| Key | Type | What to write |
|---|---|---|
| `id` | string | The card id. |
| `before` | string | Describe in up to 20 words what the earlier crop shows, or write `"none"` if the card has no earlier crop. |
| `now` | string | Describe in up to 20 words what the current crop shows. |
| `changed` | string | Describe in up to 25 words what differs between the two crops, quoting on-screen words verbatim, or write `"new"` if there is no earlier crop. |
| `shows` | string | Write `"yes"` if the current crop shows what the card's question asks about, `"no"` if it does not, `"partly"` if it is cut off at the crop edge, or `"unclear"`. |
| `cut` | list of strings | List any text or controls cut off at the crop edge in up to 10 words per entry, or provide an empty list if none are cut off. |

Rules:

- Quote on-screen text verbatim; never paraphrase a label.
- Describe only what appears in the images, never what the question hopes to see.
- If you cannot tell, write `"unclear"` rather than guessing.
- Write only the output file. Keep your final reply to a single line stating the number of objects written.
