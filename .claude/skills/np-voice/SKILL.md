---
name: np-voice
description: The voice of the texts a user reads in the nanopnp workbench - labels, settings, choices, statuses, notices, dialogs, errors, explanations and the step-by-step guide. Read it before writing or changing any such text, and when reviewing one.
---

# The workbench's voice

The reader is a scientist who knows ion channels and simulation but not how nanopnp works inside.
Write what a well-made scientific program would write in the same place. The author marked the
pairs at the end of this file in two rounds on 31 December 2026 (`REV-15.05-3`). A third round, on
the screens, marked words to replace (1 January 2027). When a rule and a pair seem to disagree,
follow the pair.

This voice holds for each text built in `src/nanopnp/gui/` or `web/`. It also holds for each text
that a module outside them builds for the page without raising it, such as the names on the
assistant's cards (`src/nanopnp/agent/chat/named.py`). `.claude/rules/gui-texts.md` lists those
modules, so add a new one there. A text that the library raises keeps ASD-STE100, even where the
workbench shows it. So does a text that the command line shows too (FR-35's NOTE on the workbench's
voice).

## Choose the voice

Ask these questions in order about the text's reader. The first *yes* decides.

| Question | Voice | Where this happens |
|---|---|---|
| Is the reader meeting something that they may not know, or about to change more than what is in front of them without having asked to? | **Explained** | The (i) text of a technical term (not the (i) line of a setting), a step of the step-by-step guide, and a note beside a form whose edits reach other studies or finished runs. |
| Does the reader have to do something before the work can go on? | **Plain** | An error that stops a build or a run, a refused action, an empty screen or panel that says what to do next, and the help of a field that asks for free input. |
| Neither of these. | **Short** | Labels, setting names and descriptions, choices, statuses, notices, search results, notes of values, and the dialog that confirms a change or a deletion that the reader asked for. |

Most texts are Short.

## Short

- Give each thought the fewest words that still say it. A fragment is enough: *No matches.*
- Leave out the subject when it is the thing named above: *Deletes the oldest unused results
  first.* under the name *Storage limit*.
- Leave out *a* and *the* where the text reads as a label: *Drawing dielectric…*
- Give values as *Name: value*: *Blank: no limit.* *Default: 1.2 e/nm³ (99th percentile).*
- Give a task that is running as the *-ing* form and an ellipsis: *Reconnecting…*
- In a confirmation dialog, say what the action does and what follows, with no background. It may
  keep whole sentences: *Deletes every stored result and frees about 3.4 GB. They are solved again
  when needed.*

## Plain

- Write whole sentences with their articles.
- Say what happened or what is there, then the numbers, then what to do as an instruction: *The
  elements at the wall are 0.072 nm on average. The limit is 0.058 nm. Reduce the global size and
  build again.*
- Give a reason only when the reader needs it to act, as one *because* clause.
- Do not teach the physics in an error.

## Explained

- Use two or three sentences.
- Start from what the reader already knows, then say what happens, then say what it means for
  them: what stays as it was, what they can do instead, or that the defaults are fine.
- Name the thing in physical terms before nanopnp's name for it carries any weight.
- Give a formula as an equation, in LaTeX between `$` signs, where the place can draw one: the title
  or a line of a form's note, a table's line, a field's hint or aside, and the meaning of a term. A
  term's hover title and the documentation's table of terms draw none, and write `\gamma`, `\mathrm{…}`
  and a subscript as plain text. Keep a meaning's formula to those, or teach the command you add to
  `web/src/frame/Term.tsx` and to `markdown_table` in `src/nanopnp/gui/web/glossary.py`.

## In every voice

- Use the words that other programs use. The table below lists the ones that keep coming up.
- Keep a sentence to 25 words and use no semicolon. The passive voice, *would* and *could* are
  fine where they read naturally, because this voice replaces ASD-STE100 in the workbench
  (RUL-p1264-2).
- Write from the reader's side. Do not describe how the program reads or passes its own data.
- Do not let a run, a map or another thing act as a person: it does not wait, ask or tell. A short
  description may say what a setting does (*Checks every 5 seconds.*).
- Do not join two sentences with a colon or a dash.
- Name the thing where *it* would send the reader looking.
- Call the program *nanopnp*, not *the workbench*. A *workbench plugin* keeps its name, which is that
  of a kind of extension.
- In a dialog's title, put the name of a thing between quotation marks: *Delete the physics model
  “spare”?* A button whose label becomes that title does the same.
- Say only what the code does, and check each claim against the code. A switch that only stops
  downloads does not stop *any connection to an address outside this computer*, so its text is *When
  off, no structure is downloaded.* The guide's mesh step once said that the element sizes are the
  reference model's where some differed.
- Keep the word that carries a glossary link. A term is linked only where its word stands in a
  field's help, meaning or note line (`Marked` in `web/src/frame/Term.tsx`), so a reworded line can
  lose its link without any test failing.
- The word rules of `docs/design/workbench.md` also hold, as does its rule that no text shows an
  identifier.

| Write | Not |
|---|---|
| nanopnp | the workbench (the program) |
| until you quit nanopnp | until the workbench stops |
| AI service, AI model (the assistant's). *Model* alone means a molecular, a continuum or a physics model | model service |
| API key, API format, context window | Key, Format, context (of the assistant's service) |
| uses, has, contains, is in | holds, reads (of data the program uses), lies, stands |
| average | mean side |
| limit, storage limit | cap |
| storage folder | the store's folders |
| Reduce …, Increase … | Make … smaller, Make … larger |
| No matches. | No line holds the words typed. |
| original files | the files where they lie |
| appears when it is ready | the map shows it when the drawing ends |
| Cannot undo this edit | it is not undone alone |
| Select… (the empty value of a choice picker), Search… (of a picker that is typed in) | Choose one, Type to find one, Choose a place |
| select, selected | pick, picked |
| click (a cell, a row, a mark), hover over. *Press* stays for a button or a key | press a cell, point at |
| Delete (a stored result or a run). *Remove* stays for an entry of a list or a key | Remove |
| Duplicate (an independent second item) | Clone |
| linked copy (a model that follows its source), Copy for this study | fork |
| Built-in, copied | Shipped, taken (of a model from a library) |
| quality check, minimum quality, click a bar | quality gate, quality floor, pick a bar |
| step-by-step guide, guide, Exit guide | guided route, route, Leave the route |
| continuation step | rung |
| Parallel solves | Solves at once |
| confirmations | editing guards |
| Row height, Group spacing (two settings) | Density, Spacing |

## Approved pairs

| Place | Before | Approved |
|---|---|---|
| Question before a layout change (Short) | Every view of this suite closes, and this layout's views open. | Replaces all open views in this suite. |
| Notice of a lost connection (Short) | The connection to the workbench's server is lost. The page reconnects by itself, then reads again what changed. | Connection lost. Reconnecting… |
| Setting and its description (Short) | **Store size cap.** Above it, the store removes unused results, oldest first. Blank for no cap. | **Storage limit.** Deletes the oldest unused results first. Blank: no limit. |
| Setting and its description (Short) | **Notice files deleted from the store by hand.** Looks through the store's folders every 5 seconds. Slow on a network drive. | **Watch storage folder.** Checks every 5 seconds. Slow on network drives. |
| Status while computing (Short) | Drawing the dielectric: the map shows it when the drawing ends. | Drawing dielectric… |
| Two choices and their descriptions (Short) | **Copy them into the project · Link them where they lie.** The project then stands alone. · A file moved later breaks its link. | **Copy to project · Link to originals.** Project is self-contained. · Links break if files move. |
| Search with no result (Short) | No line holds the words typed. | No matches. |
| Note of a colour scale's values (Short) | The scale opens on 1.2 e/nm³, the 99th percentile of the charge's size. The largest is 8.4 e/nm³. | Default: 1.2 e/nm³ (99th percentile). Maximum: 8.4 e/nm³. |
| Empty project tree (Plain) | No study yet. A study uses one model of each kind. | No studies yet. Create one from a molecular, a continuum and a physics model. |
| Error that stops a build (Plain) | **The mesh is too coarse along the pore wall.** The mean side of its elements on the wall is 0.072 nm, 1.44 times the 0.05 nm asked for. At most 1.15 times is allowed. Make the global size smaller, so that the mesher can follow the wall's size, and build again. | **The mesh is too coarse at the pore wall.** The elements at the wall are 0.072 nm on average. The limit is 0.058 nm. Reduce the global size and build again. |
| Help of a free-input field (Plain) | A number, or an expression of the fields and the other definitions. | Enter a number, or an expression that uses fields and other definitions. |
| Refused undo (Plain) | Another edit was made after this one, so it is not undone alone. Undo the later one first. | Cannot undo this edit, because a later edit was made after it. Undo the later edit first. |
| (i) text of a term (Explained) | **Deployed charge.** The fixed charge as the solve reads it: deposited onto the mesh's elements, one r-weighted mean per element, each atom's charge kept. | **Deployed charge.** The charges of the protein belong to its atoms, but the solver needs them on the mesh. The deployed charge is the result of that transfer: one average value for each mesh element, weighted by the distance to the pore axis. The transfer conserves the charge of each atom. |
| Step of the step-by-step guide (Explained) | Press Build mesh: it draws the pore's outline, the membrane and the reservoirs, and divides them into triangles. Each size starts at the reference model's. | The equations are solved on a mesh: the pore, the membrane and the reservoirs, divided into small triangles. Press Build mesh to create it. The element sizes are already set to those of the reference model, so you can start without changing them. |
| Note before an edit of a shared model (Explained) | tube-iv and tube-ph use this model. An edit changes it for each of them and leaves 3 finished runs out of date, each point of a sweep counted. | tube-iv and tube-ph both use this model, so an edit here changes both. Their 3 finished runs, including sweep points, would then no longer match the model. To change this study alone, copy the model first. |
| Dialog that removes unused results (Short) | Removes the results nothing uses and frees about 1.2 GB. | Deletes unused results. Frees about 1.2 GB. |
| Dialog that removes every result (Short) | Removes every stored result and frees about 3.4 GB. They are solved again when needed. | Deletes every stored result and frees about 3.4 GB. They are solved again when needed. |
| (i) text of a term (Explained) | The distance over which the permittivity goes from the protein's to the water's. At 0 it steps at the outline. | The protein and the water have different permittivities. The transition width is the distance over which the permittivity goes from one value to the other. At 0, it changes in one step at the protein's outline. |
| (i) text of a term (Explained) | A mesh triangle's quality: twice its inscribed circle's radius over its circumscribed circle's, 1 for an equilateral triangle and near 0 for a flat one. | The equations are solved on small triangles, and their shape affects the accuracy of the result. Gamma rates that shape: $\gamma = 2 r_{\mathrm{in}} / r_{\mathrm{circ}}$, the radii of the inscribed and circumscribed circles. It is 1 for an equilateral triangle and near 0 for a flat one, so higher is better. |
| Note under the assistant's answer (Short) | All 3 numbers were written by the model, not read from a run or a setting. Check them before you use them. | All 3 numbers were written by the AI model, not read from a run or setting. Check them before use. |
| Note under the key field (Plain) | Your key was for the previous address. Paste a key if the new service needs one. | Your key was for the previous address. If the new service needs a key, paste one. |
| Old value on a card (Short) | The value in the project has changed since. | Project value has since changed. |
| What the assistant may do (Short) | Edits apply immediately, and you can undo them. Deletions and solves need your approval. | Edits apply immediately and can be undone. Deletions and solves need approval. |
| Empty properties panel (Plain) | Select an item in the project tree to set its Continuum values. | No item is selected. Select an item in the project tree to set its Continuum values. |

Round 3 changed words in three of these pairs. *Fork the model first* became *copy the model first*.
In the dialog that removes every result, the author kept the old text and rejected a longer one that
explained the store, and *Removes* is now *Deletes*. The place *Step of the guided route* is now
*Step of the step-by-step guide*.

Two approved texts use a colon to introduce a list or a definition after a whole sentence. That use
is fine. A colon that joins two sentences is not.
