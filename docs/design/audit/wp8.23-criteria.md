# The criteria's walk: WCAG 2.2 A and AA over the plugin interface opened

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.23 changes in the workbench (K4; QR-16; the Phase 8
plan's criteria 4 and 19; the plan's D11, item 12): a plugin's suite in the bar after the own six, with its own icon,
its tooltip and its chord; its kind of item in the project tree, with its + and its row menu, opened by its button, a
right-click or Shift+F10; its tab in the bottom panel; its commands in a title-bar menu after a separator and in an
item's row menu; the five new form fields, a slider, a range, a multiple choice, a code box and a colour; and a file
sent from this computer as it is, with the share sent and *Cancel*. The gallery (`.claude/scripts/gui/gallery/`)
stands for a plugin: its suite *Gallery*, its kind *Samples*, its tool *Sample* of the five fields, its tab
*Samples* and its command *Open the samples*. 39 pass, none fails and 16 are not applicable, so K4 is met: A 22 pass
and 9 not applicable, no fail; AA 17 pass and 7 not applicable, no fail. The frame was last walked by WP8.20 ([its
walk](wp8.20-criteria.md)) and undo by WP8.22 ([its walk](wp8.22-criteria.md)); a row here judges what WP8.23
changes, and says where it rests on theirs.

The measures and the walk found five faults a small edit fixes, each measured or walked again after. 2.4.7 and 2.1.1:
a row menu opened by Shift+F10 focused the menu, not an entry, so no ring showed; the menu now focuses its first entry
when the key opened it (`web/src/frame/Rail.tsx:123-124`, fixed at `976e2a6`, before the `RUN`). 2.4.11: Meso's
*Edit*, pressed, gives the focus to the edit's name, and the properties' footer, grown by the edit's checks, then
covered it, K3 missing the `edit` action in both themes; the footer's observer now scrolls the focused field clear
(`web/src/frame/Properties.tsx:213-231`, fixed at `e1e1327` and `23bef8e`), Meso's K3 22 of 22 in each theme after it.
2.5.8: the slider's and the range's thumbs took the pointer over 16 × 16 px on a track 16 px tall, which K2 does not
measure, reading the thumb's hidden input; the track is 24 px tall and each thumb, drawn at 16 px, takes the pointer
over a circle of 24 px (`web/src/frame/frame.css:1734-1780`, fixed at `66fa279`). 1.4.10: at 320 × 256 the bottom
panel's *Changed values*, a list of `max-content` columns, ran past the panel and the page was 479 px wide; the list
scrolls in its own box and holds its buttons' hidden words (`web/src/frame/frame.css:1400-1412`, fixed at `532fb11`),
the page 320 px wide after it. 2.4.3: *Cancel* left with the upload it ended and the focus fell to the page's body,
no read of the form following a cancelled upload, which writes nothing; *Cancel*'s focus passes to *From this
computer…* (`web/src/frame/Form.tsx:158-183`, fixed at `818c2de`). The first and the fourth are older than WP8.23 in
what they draw, the row menu's ring in WP8.20's tree and the changed values in WP8.21's panel; this walk found them.

One look fails no criterion and goes to the digest: in Gallery, as in every suite, the tree lists every kind, and a
molecular model selected there shows Molecular's tool; the colour's box writes `#2A78D6` in capitals.

The walk read the measures of the `RUN` at `826bb30` ([`wp8.23.json`](wp8.23.json)): K1, axe-core, 0 of 202 runs
failing over the 102 states of `frame.states.json` and the five suites' files in both themes, `plugin-suite`,
`plugin-tab` and `plugin-menu` among them; K2, 0 of 404; K3, 129 of 131 key actions in each theme, Meso's `edit`
missing (above), the six regions reached both ways in every file with every focus ringed and topmost; K11 met in
every file; P1 met in Molecular and Meso. After the fixes, K3 over Meso's file met 22 of 22 and over the frame's 28 of
28 in each theme; K1 and K2 over `changes`, `changes-table`, `stack-700` and the three plugin states 0 of 12 and 0 of
24 runs failing (`--state-ids`).
The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on the
`plugin` server of `frame.states.json` (`charged-tube` with the gallery, a sample `first` made) and, for the upload,
Molecular's `pore` server, at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at 400 %), in
the light theme, the dark one read from K1 to K3 and the shots, and under the criterion's text spacing, with every
`status`, `alert` and `aria-live` region read after each action. The upload sent 10.5 MB at 1 MB/s by the browser's
network conditions. The file:line evidence is this step's, under `web/src/` unless it names another root. No person
with a screen reader has tried a plugin's parts.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 202 runs. The suite's button, its icon the plugin's `.svg`, is named "Gallery" (`frame/ActivityBar.tsx:55`); the colour's swatch beside its box of `#2A78D6` reads "vibrant cyan blue". |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 202 runs failing. Walk, the pane's tree: the slider a `group` "Level" holding a `slider` "Level" and its value in a `status`; the range a `group` "Window" of `slider`s "Low Window" and "High Window" (`frame/Form.tsx:306-331`); the multiple choice a `group` "Tags" of three `checkbox`es (`frame/Form.tsx:348-373`); the code box a `textbox` "Text", its hint its description; the tab *Samples* a `tab` with its `tabpanel`; the row menu's plugin entry after a `separator`. |
| 1.3.2 Meaningful Sequence | A | pass | The suites read the own six, then Gallery; the tree's branches the own kinds, then *Samples*; a menu its own entries, then the plugins' after a separator; a field its label, its control, its value, its reset. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name, not by place or shape: the tooltip "Gallery Ctrl Alt 7", *Open the samples*, "Sending big.pdb, 24 %". |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the stack at 720 and 320 px wide holds the pane at the page's width (walk). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | The slider's and the range's values are written beside them, "7" and "2 to 8"; a chosen tag is ticked; the colour is written as its hex beside its swatch; the changed mark is ◆ with "changed from its default" (walk). |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 404 runs over the 102 states, both themes and densities, `plugin-suite` with the five fields, `plugin-tab` and `plugin-menu` among them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide, the pane's fields each 720 px wide, from the slider's 52 px row to the colour's 58, no text cut; the hidden words of the marks and resets are all that overflow their boxes. |
| 1.4.5 Images of Text | AA | pass | The suite's icon is a picture with a name, not text; values, tabs and entries are text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide after `532fb11` (479 before, the changed values, above); the suite bar wraps Gallery to a second row; the five fields each 320 px wide; the row menu 252 px wide. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 404 runs, the thumbs, checkboxes and the code box's edge among them. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: the fields grow, the slider's row from 52 to 78 px, the code box's from 145 to 206 and the colour's from 75 to 125, no text cut and the page 1,440 px wide. |
| 1.4.13 Content on Hover or Focus | AA | pass | The suite's tooltip, shown on hover or focus after 300 ms, stays while the pointer is on it and Escape dismisses it, as the own suites' do (`frame/ActivityBar.tsx:89-120`, WP8.20's row). Menus open on a press or Shift+F10, not a hover. |
| 2.1.1 Keyboard | A | pass | K3: 131 of 131 key actions in each theme after the fixes, the gallery's eight among the frame's 28: Ctrl+Alt+7, *Sample* by Enter, the slider's arrows, a tag by Space, Shift+F10 and its entry by Enter, the tab *Samples*. Walk: the slider takes Arrow, Home, End and PageUp (5 to 6, 10, 0, 1); *Cancel* by Enter ends an upload. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every file. Walk: the code box keeps no Tab: typed in, Tab moved to *Colour* with "a: 1" kept; Escape leaves the row menu with the focus on its row. |
| 2.1.4 Character Key Shortcuts | A | pass | The suite's chord holds Ctrl and Alt (`platform/suites.ts:10-14`), and the row menu's Shift+F10 a modifier; no plugin part adds a single-key shortcut. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit: an upload takes as long as it takes, and a plugin's job runs until it ends or is stopped. |
| 2.2.2 Pause, Stop, Hide | A | pass | The upload's bar moves only after the user sends a file, and *Cancel* stops it; a plugin's stream, as the example's counts, moves only while the job the user queued runs, and the queue's *Stop* ends it (VER-101 (l)). |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; the bar fills once, a stream redraws its view on each message. |
| 2.4.1 Bypass Blocks | A | pass | A plugin's suite is one more button in the bar's `toolbar`, one Tab stop; its tab one more in the bottom panel's `tablist`; the frame's landmarks stand (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Walk: Tab through the tool goes Level, Low, High, the three tags, Text, Colour, then the pane's separator; Shift+F10's menu focuses *Clone…* and Escape gives the focus back to the row; *Cancel* gives it to *From this computer…* (fixed at `818c2de`, above). |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | Each field is labelled by the plugin's words, "Level", "Window", "Tags", "Text", "Colour"; the range's thumbs "Low" and "High"; the code box's hint "Plain text, such as a few lines of YAML."; the tab "Samples"; the entry "Open the samples". |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk; the slider's ring drawn on its thumb (`frame/frame.css:1777-1780`), a tag's on its label. Fixed at `976e2a6`: the row menu opened by Shift+F10 showed no ring (above). |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle in every file after `e1e1327` and `23bef8e` (above); VER-107 (k) asserts the edit's name uncovered. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: a thumb is dragged along its track or the track pressed at a point. |
| 2.5.2 Pointer Cancellation | A | pass | The suite, the menu's entries, the tab and *Cancel* act on the release (React Aria's `Button`, `MenuItem`, `Tab`); a thumb's value is sent at the drag's end (`frame/Form.tsx:314`). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 202 runs. Walk: the slider's name "Level" is its label; a thumb's "Low Window" starts with its word; a tag's name is its text. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | A thumb's drag has a single press for it: a press on the track moves the nearest thumb there (React Aria's `SliderTrack`), and the keys step it. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 404 runs; walk: each thumb a circle of 24 px and the track 24 px tall after `66fa279` (above); a tag's label 67 × 24 px; *Cancel* 65 × 28; the suite 43 × 40; the tab 28 px tall; each menu entry 252 × 28. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the gallery's text is English; a plugin's own words are its own to mark. |
| 3.2.1 On Focus | A | pass | A field's or a thumb's focus changes nothing; the suite's tooltip shows on focus and moves nothing. |
| 3.2.2 On Input | A | pass | A thumb's value, a tag, a code box left and a colour entered each write the item's file and say it; none moves the suite, the item or the focus (walk). |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. Within it a plugin's suites and entries keep their places after the own (D1, D8). |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a plugin's kind keeps its words in the tree, its +, its dialogs and the queue (`platform/suites.ts`). |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A colour of "12" is refused in words under the field and in the pane's status, "12 is not a colour. Write # and six hex digits, such as #5b3fd6." (`frame/Form.tsx:453`; walk); an upload that fails says "The upload did not reach the workbench's server."; a refused plugin's suite says so (VER-102 (w)). |
| 3.3.2 Labels or Instructions | A | pass | Each field shows its default, "Default 5", and its hint; the colour's refusal says the form it takes. |
| 3.3.3 Error Suggestion | AA | pass | The colour's refusal gives the correction and an example (above); a value outside a slider's ends cannot be set. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Reversible: a plugin's item made, cloned, renamed, deleted or set is undone by Ctrl+Z (VER-113 (d)); *Delete…* asks first, *Cancel* focused (WP8.20's row); a cancelled upload writes nothing, the field still naming `pore.pdb` (walk). |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 202 runs; K11: every file's tabs wired and separators whole, the tab *Samples* `aria-selected` with its panel. Walk: each slider states `aria-valuenow`; the upload's bar is a `progressbar` "Sending big.pdb" at 24; Browse and *From this computer…* are disabled while it runs. |
| 4.1.3 Status Messages | AA | pass | The upload's share is a `progressbar` with its value (`frame/Form.tsx:227`); a slider's value is said by its `output`; the colour's refusal stands in the pane's `status`; a plugin's job is listed in the queue's `status` with its steps (VER-101 (l)). |
