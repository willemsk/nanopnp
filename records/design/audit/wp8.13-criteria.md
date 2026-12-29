# The criteria's walk: WCAG 2.2 A and AA over what today's workbench leaves behind

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.13 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4; the plan's D1 to D3, item 13): *About*'s licence line; *Modified only* in the settings, and its
empty list; a suite whose plugin did not load, said in a banner with *Show the plugins*; *Colours* under *Theme*, a
shipped theme's colours read-only with *Duplicate this theme*, and a user's own theme edited colour by colour; and
*The store* at the end of *Runs and storage*, its line and its two clean-ups, each asking first. 36 pass, none fails
and 19 are not applicable, so K4 is met: A 20 pass and 11 not applicable, no fail; AA 16 pass and 8 not applicable, no
fail. The frame was last walked by WP8.22 ([its walk](wp8.22-criteria.md)) and WP8.20
([its walk](wp8.20-criteria.md)); a row here judges what WP8.13 changes, and says where it rests on theirs.

The walk found five faults that a small edit fixes, all fixed at `51363eb` and walked again after:

- **2.4.3, twice.** *Duplicate this theme* went as the copy was chosen, and the focus fell to the sheet's *Close*.
  It now moves to the copy's first colour (`frame/Settings.tsx:121-128`). A store question, answered or cancelled,
  replaces the settings, which open again at their start. The focus therefore landed on the search, 87 presses of Tab
  from the button. The button that asked now takes the focus back once the store is read
  (`frame/Settings.tsx:237-238,249-259`).
- **3.3.1.** A colour box put back a colour it could not read, such as "#12", and said nothing. The box is now
  `aria-invalid` and says "#12 is not a colour, so Accent keeps its own. Write # and six hex digits, such as
  #5b3fd6." under it, in an alert (`frame/Settings.tsx:118-119,129-133,178-212`). The box takes no character but a
  hex digit and #, so a fault is always a short colour.
- **4.1.3.** *Modified only*'s empty list, "No setting is set away from its default.", was not said. It now stands
  in a status that is always there (`frame/Settings.tsx:527-536`).
- **1.4.10.** At 320 × 256 the settings' and the help's sections were squeezed to 1 px beside their 250 px list. This
  layout predates WP8.13, but it hid *About*'s line, *Colours* and *The store*. Below 600 px both sheets are now one
  column that scrolls as one, with the sections' list above (`frame/frame.css:1572-1596`).

One look fails no criterion and goes to the digest. A user's own theme takes any colour typed, so a user can choose a
pairing under 4.5:1. The two shipped themes are measured, and a copy starts from one of them; a user's choice of
colours, like a browser's own, is not content the workbench delivers.

The walk read the measures of the `RUN` at `fef0841` ([`wp8.13.json`](wp8.13.json)):

- **K1, axe-core:** 0 of 220 runs failing over the 111 states of `frame.states.json` and the six suites' files, in
  both themes, among them item 13's six Settings states.
- **K2:** 0 of 440 runs failing. *Colours*' hover fill had failed before the `RUN` and was fixed at `ef08b43`.
- **K3:** 137 of 137 key actions in each theme once the measure was fixed. In the `RUN`, 136 held in each theme:
  Analysis's probe checks read the map's probes before its marks were read, which is a fault of the measure, fixed at
  `a7215d1` and 14 of 14 in 4 of 4 runs after. The six regions were reached both ways in every file, with every focus
  ringed and topmost.
- **K11:** met in every file.

After `51363eb`, K1 to K3 over the frame's Settings and Help states (`settings`, `settings-keys`,
`settings-modified`, `settings-colours`, `theme-shipped`, `theme-yours`, `settings-store`, `store-ask`, `help` and
`stack-700`) found K1 0 of 18 failing, K2 0 of 36 and K3 20 of 20 in each theme. `test_gui_frame.py`'s VER-102 (e),
(f), (w), (x) and (y) and `test_gui_frame_side.py` pass, the former with the browser required.

The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on a server of
the state `charged-tube`, at these sizes:

- 1440 × 900;
- 900 × 800 and 1440 × 900 under the criterion's text spacing;
- 599 × 600;
- 720 × 450, which is 1440 × 900 at 200 %;
- 320 × 256, which is 1280 × 1024 at 400 %.

It walked in the light theme and in a user's copy of dark, with every `status`, `alert` and `aria-live` region read
after each action; the dark theme was read from K1 to K3 and the shots. The banner was walked with Meso's plugin
refused by the browser. The file:line evidence is this step's, under `web/src/` unless it names another root. No
person with a screen reader has tried these parts.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 220 runs. A colour's swatch is hidden beside its name and its value in text, "Background #f6f7f9" (`frame/Settings.tsx:169,187`); the banner and *About*'s line are text. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 220 runs failing. *Colours* is a button with `aria-expanded` (`frame/Settings.tsx:144`); each colour box is labelled by its colour's name, one `label` per input (walk; `frame/Settings.tsx:198`); *The store* is a heading, its line a `status` (`frame/Settings.tsx:298,302`); *Modified only* is a toggle, `aria-pressed`; the banner a `section` in a `status` (`frame/ViewArea.tsx:78-89`). |
| 1.3.2 Meaningful Sequence | A | pass | *Theme*, then *Colours*, its help line, *Duplicate this theme* and the colours, each its name then its value; *The store*, its line, *Remove the unused results…*, *Remove every result…*; the banner's words, then *Show the plugins*. |
| 1.3.3 Sensory Characteristics | A | pass | The words name the thing, not a place or a colour: "A shipped theme's colours are read-only; duplicate it to change them.", "Remove every result…". |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; walked at 720 × 450 and 320 × 256. |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A colour is said by its value beside its swatch; *Remove every result…* is red and says what it does; *Modified only* pressed is filled and `aria-pressed`, as the changed values' filter (WP8.20's row). |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 440 runs, `theme-shipped` (light's colours) and `theme-yours` (a copy of dark) among the states. A user's own colours are the user's (the look above). |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the settings 677 px wide; *About*'s line 377 px; the store's line on two lines, 377 px; its buttons 200 and 159 px; a user's colour box 349 px; nothing cut. |
| 1.4.5 Images of Text | AA | pass | Every new word is text. |
| 1.4.10 Reflow | AA | pass | Fixed at `51363eb` (above). Walk at 320 × 256: the page 320 px wide; the sections' list above the section; *About*'s line 275 px on two lines; the store's line 275 px on three lines and its buttons one under the other; a user's colour box 247 px; the question 292 px; the banner 320 px, its button under its words. The keys' table, a table of two dimensions, alone scrolls sideways in the sheet. At 599 × 600 the same, 537 px wide. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 440 runs. Fixed at `ef08b43`: *Colours* under the pointer, 1.07:1 and 1.1:1 (`wp8.13.json`). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 and 900 × 800 with the criterion's spacing: the store's buttons 246 and 194 px, whole; its line on two lines; the question's buttons 74 and 81 px; a colour box 237 px at 900; the banner 64 px tall; none clipped or overflowing. |
| 1.4.13 Content on Hover or Focus | AA | pass | Nothing new opens on a hover or a focus: *Colours* and the questions open on a press. |
| 2.1.1 Keyboard | A | pass | K3: 137 of 137 key actions in each theme. Walk by keys alone: F1 and 4 presses of Tab to *About*, Enter; *Show the plugins*; Ctrl+Alt+S, 1 press to *Modified only*, Space; *Theme* by Enter, "Light" typed, Enter; *Colours* and *Duplicate this theme* by Enter; a colour typed, Enter; *Remove the unused results…* by Enter, Escape; *Remove every result…* and *Remove* by Enter; the banner's *Show the plugins* in 17 presses. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every file. Escape leaves a question for the settings; Tab leaves a colour box. |
| 2.1.4 Character Key Shortcuts | A | not applicable | No new shortcut. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing new moves, blinks or scrolls. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a theme chosen recolours the page once. |
| 2.4.1 Bypass Blocks | A | pass | The settings' `nav` "Settings sections" stands, with *Modified only* in it; the frame's landmarks stand (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Fixed at `51363eb` (above). Walk: *Duplicate this theme* leaves the focus on the copy's first colour box; a question cancelled leaves it on *Remove the unused results…*, one answered on *Remove every result…*; *Modified only* and *Colours* keep it; the banner's *Show the plugins* keeps it as the plugins' view opens. |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | *The store* heads its part; its line says the size and what is kept, "The store holds 13.2 MB in 7 results; the project's runs and this window keep 13.2 MB of it."; the question is titled "Remove stored results?" and says what goes and what it frees; *Theme* lists a copy as "light-copy (yours)". |
| 2.4.7 Focus Visible | AA | pass | K3: each focus ringed. Walk: a 2 px ring on every focus, in the accent of light and of a user's dark copy. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focus topmost after each action. Walk: topmost at every step, the colour box after *Duplicate* and the button after a question among them. |
| 2.5.1 Pointer Gestures | A | pass | Each action is one click. |
| 2.5.2 Pointer Cancellation | A | pass | The new buttons act on the release (React Aria's `Button` and `ToggleButton`). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 220 runs; each button is named by its text, a colour box by its colour's name. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | not applicable | Nothing new is dragged. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 440 runs. Walk: *Modified only* 106 × 28, *Colours* 70 × 28, *Duplicate this theme* 148 × 28, the store's buttons 200 × 28 and 159 × 28, *Cancel* 65 × 28 and *Remove* 71 × 28, the banner's button 128 × 28. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All text is English. |
| 3.2.1 On Focus | A | pass | A focus changes nothing. |
| 3.2.2 On Input | A | pass | *Modified only* filters the list; a theme chosen or a colour typed recolours the page, as the setting says, moving no focus; *Duplicate this theme* chooses the copy it makes, as its help line says. None moves the suite or the page. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it, *Show the plugins* keeps its name in *About*, the banner and the palette (`frame/Help.tsx:119-127`, `frame/ViewArea.tsx:84-86`, `frame/commands.ts:683`). |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | Fixed at `51363eb` (above). A colour not read is said under its box; a write the server refuses, of a colour, a copy or a clean-up, stands in an alert under its part (`frame/Settings.tsx:216,317`). |
| 3.3.2 Labels or Instructions | A | pass | Each colour box is labelled; the help line under *Colours* says what to do; each clean-up says what it removes, its question how much it frees. |
| 3.3.3 Error Suggestion | AA | pass | The colour's message gives the form, "Write # and six hex digits, such as #5b3fd6."; a theme that no longer loads says "The theme … does not load, so the page follows the system's choice of light or dark." (`frame/Settings.tsx:151`). |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Both clean-ups delete stored results, which no undo restores (the history read `{undo: null, redo: null}` after one), so each asks first, whatever the confirmations setting (`frame/Settings.tsx:283`; VER-102 (y)), with *Cancel* focused and the question saying what goes; *Duplicate this theme* leaves the shipped theme whole; a colour is set back by typing it again. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 220 runs; K11: every file's tabs wired and separators whole. *Colours* says `aria-expanded`, *Modified only* `aria-pressed`, a colour box not read `aria-invalid` with its message as its description (`frame/Settings.tsx:200-203`). |
| 4.1.3 Status Messages | AA | pass | The store's line is a `status`, saying its new size after a clean-up, "The store holds 0 B in 0 results; …"; the banner is a `status`; *Modified only*'s empty list stands in one (fixed at `51363eb`); a refusal is an alert. |
