# Describe rendered shots and crops: the describers' briefs

`publish` hands this file to Haiku sub-agents, in batches. The first brief describes whole shots
before the cards are chosen, to group them and find defects; the second checks the built detail
cards, that each crop shows what its question asks and that the change it names is the one between
its two crops. A crop chosen by hand or by a box can miss the change, and nothing else would notice.

## Brief 1: whole shots

Each sub-agent gets this file's path, a list file with one PNG name per line, the PNG directory and
an output path, for a batch of about 14 shots.

You describe screenshots of a desktop scientific application's web interface. You record what is
visible. You do not judge the design, suggest changes or guess at intent.

Read each PNG in the list with the Read tool, one at a time, in the list's order. The shot id is
the file name without `.png`.

Write one JSON object per shot, one per line (JSON Lines), to the output path, with the Write tool
once, at the end. Each object has exactly these keys:

| Key | Type | What to write |
|---|---|---|
| `id` | string | The shot id. |
| `main` | string | Up to 25 words: what fills the main area (right of the left rail, above the bottom panel). |
| `overlay` | string | The open menu, dialog, popup or dropdown in up to 15 words, or `"none"`. |
| `rail` | string | Up to 15 words: what the left rail shows (tree items, a highlighted item, folded, or empty). |
| `bottom` | string | Up to 15 words: the bottom panel's visible tab and contents, or `"none"`. |
| `data_density` | string | `"empty"`, `"sparse"` or `"dense"`: how much real content (numbers, tables, a molecule, a plot) is visible. |
| `placeholder_text` | list of strings | Exact quotes of text that says nothing is there yet. Empty list if none. |
| `visible_defects` | list of strings | Concrete, checkable observations only: text cut off, overlapping elements, an unreadable label, an empty region with no explanation, raw code such as `{}` or `None` shown to the user, misaligned columns. Each up to 15 words, naming where. Empty list if none. |
| `distinct` | string | Up to 20 words: what this shot shows that a generic screen of this app would not. |

Rules:

- Quote the screen's text exactly; never paraphrase a label.
- Do not count small icons or decorative marks as defects.
- If you cannot tell, write `"unclear"` rather than guessing.
- Write only the file. Your final reply is one line: the number of objects written.

## Brief 2: a detail card's crops

Each sub-agent gets this file's path, the built page's folder and its `digest.json`, the card ids of
its batch of about 12 detail cards, and an output path. For each id, the card in `digest.json` names
its `question`, its crop `after`, and, where it has one, its earlier crop `before.file`, both paths
under the folder.

You compare two small pictures of the same part of an application's screen, as it was and as it is
now, and say what is visible in each. You do not judge the design or suggest changes.

For each card id, in order, read its `after` PNG with the Read tool, then its `before` PNG if it has
one. Write one JSON object per card, one per line (JSON Lines), to the output path, with the Write
tool once, at the end. Each object has exactly these keys:

| Key | Type | What to write |
|---|---|---|
| `id` | string | The card id. |
| `before` | string | Up to 20 words: what the earlier crop shows, or `"none"` where the card has none. |
| `now` | string | Up to 20 words: what the crop shows now. |
| `changed` | string | Up to 25 words: what differs between the two, the words on screen quoted exactly; `"new"` where there is no earlier crop. |
| `shows` | string | `"yes"` if the crop now shows the thing the card's question asks about, `"no"` if it does not, `"partly"` if it is cut off at the crop's edge, or `"unclear"`. |
| `cut` | list of strings | Text or controls cut off at the crop's edge, each up to 10 words. Empty list if none. |

Rules:

- Quote the screen's text exactly; never paraphrase a label.
- Describe only what is in the pictures, never what the question hopes for.
- If you cannot tell, write `"unclear"` rather than guessing.
- Write only the file. Your final reply is one line: the number of objects written.
