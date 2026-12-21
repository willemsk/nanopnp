⚠️ DEGRADED: single-context (delegated read-only run)

# Critique: the library round's five concept boards (A to E), 1440 light

Target: `docs/design/concepts/library/{a-study-tree,b-project-map,c-trimmed-tree,d-library-suite,e-library-picker}.html`, judged from their 1440 × 900 light renders in `gui-render/library-b63595c/`. Mode: Operate (a scientific workbench). The frame (title bar, 52 px suite bar, tree, properties, views, Inter, purple accent, tokens) is governed by `docs/design/workbench.md` and `docs/design/tokens.css` and is not critiqued; findings that a WB ruling settles are dropped. The question these boards serve is organisation, so findings rank by how much they blur the organising idea, the legibility of the tree and tables, or the fairness of the comparison.

## Design Health Score

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | 3 | ◆ takes the build-state slot, so a changed model's build state is hidden (F5 → 4) |
| 2 | Match System / Real World | 3 | B's stray "drop" and A's "5 ×" read as other things (F13, F14 → 4) |
| 3 | User Control and Freedom | 3 | E never shows the share-or-copy choice for a model already in the project (F4 → 4) |
| 4 | Consistency and Standards | 2 | ◆ has three meanings, the accent marks status, and B's trailing column means two things (F5, F6, F8, F12 → 3) |
| 5 | Error Prevention | 3 | A guards shared edits well. E and A's collapsed state hide what a change reaches (F4, F7 → 4) |
| 6 | Recognition Rather Than Recall | 2 | Names cut to "2w…", "na…", and "unused" against "—" left unexplained (F2, F10 → 3) |
| 7 | Flexibility and Efficiency | 3 | Commands, search and filters are present, but D shows no multi-select for Clone or Save to my library |
| 8 | Aesthetic and Minimalist Design | 3 | D has three navigators over 14 rows, and C has two study selectors (F9, F16 → 4) |
| 9 | Error Recovery | 2 | No board draws a refused state, such as WB-110's Delete refused while used or a library source gone missing |
| 10 | Help and Documentation | 2 | Only B has a glyph legend. Each organising idea is buried in a 180-character caption (F5, F17 → 3) |
| **Total** | | **26/40** | **Acceptable** |

## Design Specificity Verdict

- **LLM assessment:** The boards are authored for this product, not interchangeable with any other. All five boards show the same real project: 2wcd-ph7.5, willems2020_nacl, the 2WCD outline, the Prepare → Protonation → Charge map → Runs pipeline. They also borrow named patterns from COMSOL, Ansys, KiCad and Figma. Where they go wrong is structure, not genericness. They present five peers when there are really two trees and three libraries, and two boards are drawn in a state that makes them look better or worse than their idea.
- **Deterministic scan:** On sources, `detect --json docs/design/concepts/library` found 67 items, all advisory except 9 `side-tab` warnings. On the rendered pages, `detect --json file://…/<board>.html --viewport 1440x900` was run for all five boards. Real: text under tokens.css's 12 px floor (`.node .sh` shared count 11 px, `.sec` and `.chip` 11.5 px, ◆ 10 px), and caption line length of about 180 characters per line on every board. False positives: `side-tab` (tokens.css sanctions the `--accent` edge on `--sel`), `overused-font` (Inter, WB-21), `repeating-stripes-gradient` (the tree's indent guides), 12 and 13 px sizes (on the token ramp), `text-occlusion` ×3 on E (background rows behind the modal scrim), and `em-dash-overuse` on D (the "—" cells, though they feed F10).
- **Visual overlays:** None. This was a delegated run with no live server or script injection, so no overlay is available. The fallback signal is the static PNGs plus the headless URL scans.

## Overall Impression

The round asks the right question and draws it in real data, but the set misleads at the comparison level. A's tree is inside B, D and E, so the real choice is "A or C" × "toolbox, suite or picker". C is drawn illegibly, and B is drawn in its single best case. The single biggest opportunity is to restate the round as a two-axis matrix and re-render C and B honestly before the author marks them.

## What's Working

- **A's shared-edit guard.** "Shared by 3 studies … a change here reaches all three" sits at the moment of editing, with *Clone for this study* beside it. This is the best error prevention in the set, and B, D and E should reuse it.
- **D's Source column.** The folder, person and lock icons, together with "From Shipped" and the "newer" badge, make provenance and drift legible. That is the weak point of the copy pattern in the index's own table.
- **B's rows by stage.** They show sharing at a glance: one wide continuum cell across three studies says more than three link marks.

## Priority Issues

- **[F1 · P1] What:** The five boards are not five alternatives. A's tree reappears in B ("Inside the suites, the tree is A's"), D ("as in A") and E (the background tree, plus "as in A"). C is the only rival tree. B bundles a home view with a library toolbox. D says the project tree "shows only what studies use, as in A", yet A keeps an *Unused* fold.
  **Why it matters:** The author will compare five shots when the real decision is two choices on two axes. They may also pick D believing it removes unused models from the tree.
  **Fix:** Head index.html with a matrix: Tree A | C; Home view none | B's map; Library none (C) | toolbox (B) | suite (D) | picker (E). Reword the B, D and E captions as "with the tree of A or C", and state whether *Unused* stays in the tree under D.
  **Suggested command:** /impeccable clarify
- **[F2 · P1] What:** C's tree is illegible. Its labels read "2w…", "na…", "2wcd…", "Prepare struct…" and "Show all: 7 more, 3 unu…". The heads' + (WB-110) is pushed out of the pane: Physics's + is half cut, and Molecular's and Continuum's are gone. The caption's own examples, 2wcd-ref and nacl-1m, cannot be read. The cause is the "N studies" meta plus the count eating the label's width. A and E ("2wcd-ph…") and B ("2wcd…") lose the distinguishing pH suffix the same way.
  **Why it matters:** C looks worse because of a drawing defect, not its idea.
  **Fix:** Give `.lab` priority (let meta shrink first, or show it on hover). Show use as A's compact "⛓2". Keep each head's + and count inside the pane. Then re-render.
  **Suggested command:** /impeccable layout
- **[F3 · P1] What:** B's map is drawn in its best case. The column order (low-salt, charged, asp21-neutral) is the only one in which every shared model's studies sit side by side. A fourth study that shares with a non-adjacent one breaks "a wide cell is one model shared by the studies it spans". At about 240 px a column, more than four studies also overflow the view.
  **Why it matters:** The author will judge B's clarity on data built to suit it.
  **Fix:** Add a fourth study with non-adjacent sharing and draw how it shows, for example a repeated cell with a link mark as in A. Also state the column count at which the map scrolls.
  **Suggested command:** /impeccable harden
- **[F4 · P1] What:** E draws only the copy-in case (kcl-1m from My library). Choosing nacl-1m, already used by two studies, is the share-or-copy decision that the index's first two table rows are about. Yet "Name in the project" and "Copy in and use" don't say whether that choice links or copies.
  **Why it matters:** E's central behaviour is undecided on the board, so the author can't compare it with A's sharing.
  **Fix:** Draw the second state. With a project model selected, the footer reads "Use, shared with 2wcd-charged and asp21-neutral" and offers *Copy instead*.
  **Suggested command:** /impeccable clarify
- **[F5 · P2] What:** On every board, the row's state slot shows ◆ in place of the build glyph. In A, 2wcd-ref and Mesh show ◆ while the footer says "✓ 12,480 triangles". B's legend lists ◆ beside "built" and "not built". D's State column does the same. Only B has a legend at all.
  **Why it matters:** A reader can't tell built, stale or unbuilt apart for a changed model. WB-28's ◆ means a value changed from its default, while WB-20 gives stale its own amber glyph.
  **Fix:** Keep build state in the slot (✓, ○, or amber stale). Put ◆ as its own marker before the name or count. Copy B's legend strip onto A, C, D and E.
  **Suggested command:** /impeccable clarify

## Persona Red Flags

- **Alex (power user):**
  - In A, comparing the three studies' physics models means opening three studies and reading three repeated subtrees.
  - D shows no multi-select, so cloning or saving several models to My library is one row at a time.
  - In B, using a library model is drag first. The keyboard route exists (*Replace in a study…*) but is not on the map.
- **Sam (keyboard and screen reader):**
  - Tree rows carry state as a bare glyph (✓ ◆ ○ –) with no text. WB-20 asks for a glyph and a label, so name the state in the row's accessible name.
  - B's spanning cells sit in a CSS grid. A screen reader will not associate a wide cell with the columns it spans, so each needs "shared by 2wcd-low-salt and 2wcd-charged" in its name.
  - D's unused rows are distinguished by colour (dim) alone.
  - The 11 px purple ⛓ counts are under the 12 px floor.

## Minor Observations

- F6: E's diff panel marks differing rows with ◆ in `--changed`, a third meaning of that glyph, on a screen whose tree behind it also shows ◆.
- F12: The accent marks status: the shared marks, the shared note's rule, D's "newer" badge and B's "+ New". WB-20 reserves the accent for selection, the primary action and focus.
- F13: B's "drop" placeholder reads as stray text, and its Results row has no empty cell where Runs has one.
- F14: In A, the unit in "Size scale 5 ×" reads as a clear button.
- F15: E's left nav repeats the list's group heads under different names ("Shipped" against "Shipped with nanopnp").
- F16: C has two study selectors: the head dropdown and the Studies branch.
- F17: Each caption is a three-line, roughly 180-character measure that carries the organising idea.
- F18: Section heads and chips are 11.5 px and the shared counts 11 px, under tokens.css's 12 px floor.
- Cognitive load is moderate, with 3 of 8 checks failed: grouping (A, F7), minimal choices (D, F9), and working memory (the "⛓2" and "2 studies" counts make the reader recall which studies).
- Emotional journey: B is the peak (the whole project at a glance) and C's cut tree is the valley. The high-stakes moment, editing or choosing a shared model, is reassured in A but not in E.

## Questions to Consider

- If A's tree sits in four of the five boards, is the round's real decision "A or C" × "toolbox, suite or picker", and should the author mark those two axes separately?
- The author asked for a tree that "would then only hold and show things it actually uses". Should *Unused* leave the project tree entirely whenever a library exists (D or E)?
- WB-04 makes a molecular variant linked by default. Should a model taken from the library be linked by default too, making E's copy the explicit exception, or the other way round?
- Is B's map A's tree turned sideways, and so a view that any board could add rather than a suite of its own?

## All Findings

| ID | P | H | Where | What | Fix |
|---|---|---|---|---|---|
| F1 | P1 | 4, 10 | index.html and captions of B, D, E | A's tree sits in B, D and E; C is the only rival tree; D's "shows only what studies use, as in A" contradicts A's *Unused* fold | Two-axis matrix on index.html; captions say "with the tree of A or C"; settle *Unused* under D |
| F2 | P1 | 6 | C tree pane; also A, E ("2wcd-ph…") and B ("2wcd…") | Names cut to 2 letters; heads' + (WB-110) and counts pushed past the pane edge; "Show all…" cut | Label shrinks last; compact "⛓n" or hover for use; head controls inside the pane; re-render |
| F3 | P1 | 4 | B map columns | Only column order with all shares adjacent; non-adjacent sharing and 5+ studies undrawn | Draw a fourth study with non-adjacent sharing and the overflow behaviour |
| F4 | P1 | 3, 5 | E picker footer | Share-or-copy for a project model undrawn; "Copy in and use" covers only the outside case | Second state: "Use, shared with …" plus *Copy instead* |
| F5 | P2 | 1, 4, 10 | Row state slot on all boards; B legend; D State column | ◆ (changed from default) replaces the build glyph; built, stale and unbuilt hidden; legend only on B | Build glyph in the slot, ◆ as its own marker; legend on every board |
| F6 | P2 | 4 | E diff panel | ◆ in `--changed` marks "differs from nacl-0.15m" | Mark differences by weight or an info-toned dot |
| F7 | P2 | 8, 6 | A tree | Models and the study's own rows share one indent with no gap; one study open hides 2wcd-ref repeating under all three | Sub-heads or a gap between models and study rows; render two studies open |
| F8 | P2 | 4 | B Library pane | Usage groups (Unused, In use) beside source groups (My library, Shipped); trailing column means state in one group and study count in another; in-use rows lack state | Group by source with *Unused* as a shortcut, as D does; one meaning per column |
| F9 | P2 | 8 | D tree, chips, table groups | Three navigators over 14 rows; tree children cut to "Molecular mo…" | Tree = source and shortcuts; chips = usage; table groups = kind; children named "Molecular", "Continuum", "Physics" |
| F10 | P2 | 6 | D Used by and State columns | "unused" (italic), "—" (not in project) and "—" (no state) look alike; dim rows by colour only | Sections "In this project" and "Available to add", or the words "not in project" |
| F11 | P2 | 4 | All boards, selected item | Each board selects a different item and suite (Mesh; map; View on a dark viewport; table; modal), so the view area drives the impression and trees can't be compared row for row | Add a second shot per tree board in one shared state, or a strip of the five trees side by side on index.html |
| F12 | P2 | 4 | A, E shared marks; A shared note; D "newer"; B "+ New" | Accent used for status and competing with the selected row; counts 11 px | `--muted` or `--info` at 12 px |
| F13 | P3 | 2 | B "+ New" column; Results row | "drop" reads as stray text; empty cells inconsistent | Dashed cell "Drop a model to start a study"; same empty cell for Results |
| F14 | P3 | 2 | A Size scale | "5 ×" reads as a clear button | Unit as "× base" or a label |
| F15 | P3 | 4 | E left nav and list heads | Same groups twice, named differently | One name; drop one of the two |
| F16 | P3 | 8 | C head and Studies branch | Two study selectors | The Studies branch scopes, or the branch is hidden in One-study mode |
| F17 | P3 | 10 | Every caption | About 180 characters a line over 3 lines; the claim is buried | One-line claim plus what changes from today, at no more than 90 characters a line |
| F18 | P3 | 4 | `.sec`, `.chip`, table group rows, `.sh`, ◆ | 10 to 11.5 px text under the 12 px floor | `--text-xs` |

## Run Notes

- No sub-agent tool was exposed and this is a delegated read-only run, so Assessments A and B ran in one context. A ran first, on the five PNGs and their sources, before any detector output was read.
- No browser session or overlay. The detector ran on the sources and, headless, on `file://` URLs at 1440x900 for all five boards.
- The sources of B and D changed at 16:17, the minute of the render. B's PNG shows a "10 frames" meta on 2wcd-frames that the current source does not hold, so the render may predate the last edit by seconds.
- No PRODUCT.md and no `.impeccable/critique/ignore.md`, so there are no project personas and nothing was ignored.
- Snapshot persistence was skipped because this is a delegated read-only run and no repository file was written. No trend.

Questions skipped: delegated run
