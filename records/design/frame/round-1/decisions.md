# The gui-reviewer's findings on workbench-4ceba7e, decided at item 5 (fixed in e070aeb, render workbench-r4)

Fixed on the boards: 1 (count button, title bar), 2 (one form, titled with the active view), 3 (shots on Analysis;
the per-suite dock to item 8, REV-8.04-1 1), 4 (File/View/Go/Help menus with chords), 5 (active area outlined, other
areas' tab grey, "Active view <title>" heading the properties), 6 (Comparisons dropped; glossary), 7 (kind icons,
open item bold with accent edge), 8 (folded strip with counts and states; board rail-folded), 9 (pane-head size menu,
12 px separator targets), 10 (settings nav + search left, control right, keys list Change/Unbind/Reset; board
settings-keys), 11 (list by default, table toggle, labels as links to the item, item names; field jump REV-8.04-1 3),
12 (np-Mark colour, "Value set"), 13 (one line, cross, linked label, Blocked; REV-8.04-1 3 and 4), 14 (glyph, word,
colour; "Build charged-tube, up to the charge stage"), 15 (recent projects in Open, name in New, copy/link in Import,
include the store in Export; server writes take link, case, store), 16 (start page in the view area: New, New from a
case, Open, Recent, the guided route as a later phase; boards start, start-first, new-from-case), 17 (banner in the
view area with Copy), 18 (help page: Getting started, Keys, Glossary, About; glossary.py synced; the check REV-8.04-1
7), 19 (no ids, groups, recents, marked matches, palette not listed in itself), 20 (reset per shot, map active),
21 (Inter tabular in numbers and fields; tokens.css's --font-num stays for paths), 22 (boards close the plugins'
table; the first view REV-8.04-1 6).
REV-273 point 4: every board at 2560 x 1440 too (author's word). Point 5: a view-tools strip and a readout line
drawn on the stand-ins, reading no number.
Doubts: D1 to the round (REV-8.04-1 5); D2 fixed (targets); D3 fixed (isWheelDisabled); D4 stands (no run
entries in the fixture); D5 tabs closable by Delete, the x hidden by the dock's renderer, left as the trial ruled;
D6 REV-8.04-1 1; D7 the folders read hides dot-folders, by design; the boards now give the servers a home with
folders and a case.
Not checked by the reviewer, contrast and targets: empty lists in index.json mean none found; r4 has 0 findings.

# The impeccable critique of workbench-r4, decided at item 5 (render workbench-r6; workbench-r5, the first render of these fixes, is superseded)

The critique's reply is `workbench-r4/critique.md`, unedited. Fixed on the boards and the frame:
F1 in part (every board opens the tree's continuum model, so the open item's accent edge shows beside the
active view's form; the rest is REV-8.04-1 8 and the round's question), F2 (the tools' modes edged, the pressed
one filled, a divider before Reset view, the keys moved to the readout line, which wraps), F4 (the caption
dropped; a dashed "Stand-in picture" chip in the strip; the readout shows r, z and φ as dashes, no number no
artefact supplies), F5 (one recent-project row, `Recent.tsx`, in the start and Open: the name on its line, the
folder under it, one button, the chosen one marked), F6 (a path keeps its tail: the field scrolls to it after a
listing's choice, the recents' paths cut their start; the chosen case file is marked "chosen"), F7 (a waiting
action says what it waits for; "Create project" where a project is made; Quit red only where a run stops, else
the accent), F8 in part ("Default" and "From model", the panel 280 px by default; the panel scrolls), F10 in part
(the log's queued line in the queue's words; the Quit sentence plain), F11 in part (a problem's message hangs
clear of its cross), F12 (says what stops; names the runs it stops), F13 (Change, Unbind and Reset edged and
beside the chord, the boards' commands named "Open the field map and the cut" and "Show the field map", the
settings' nav 250 px), F15 (a filled dot for the chosen radio, the focus ring apart), F18 in part (the cut cropped
inside its area's edge), F3 in part (C's tab body padded as A's and B's panes).
Carried to REV-8.04-1: F1's tree and form (8), F10's queue rows and F11's one count per fault (9), F9 and F16 (10),
F3's badge, F14 and F17 (11).
Answered: F18's softness at 2560 is the 1440 trial render upscaled, a stand-in's, gone with the real views.
F19 goes on the gallery's 2560 cards: the chrome is fixed, so 1440 is where the layouts differ. Of the critique's
three questions, the first is REV-8.04-1 8's and goes to the round; the second is settled by F4's chip (the
product's voice holds no stand-in sentence); the third goes to the round with F19.
The detector's side-tab at `frame.css` `.np-Row[data-open]`: kept, a false positive here; the reviewer's finding
7 asks the open item bold with an accent edge, which the inset is, on a square row, not a rounded card.
