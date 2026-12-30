---
type: Ruling Record
title: "8.2 p1225: The tabs' close mark, agreed 30 December 2026"
description: "Records the author's ruling at the chore of pull request 1225: only the tab in front draws its close mark, so that a crowded tab bar keeps the names of its views."
---

#### 8.2 p1225: The tabs' close mark, agreed 30 December 2026

The chore of pull request 1225 fixes five faults of the workbench that WP0.1202 found, the first of which is that no tab
draws its close mark (REV-0.1202-1). Drawn on every tab, as the item recommends, the mark left 6 px for the name of a tab
shrunk to 54 px: with six views in one area each name was cut to one letter, on a 1280 px window as at 320 px, and a press
in the middle of a narrow tab closed its view, as the drag test of `web/tests/suites/study.test.ts` did. The chore put
the question with `AskUserQuestion`, with a sheet of pictures, and offered the mark on the tab in front alone, on every tab
with none narrower than 7 em, on every tab as the tabs shrink today, and no mark.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1225-1 | **Only the tab in front draws its close mark.** Asked "How should the × stand?", the author chose "Current tab only (Recommended)" | Every other tab keeps its room for its name, and the tab in front is at least 7 em wide. A view behind is closed by showing it and pressing its mark, or by *Delete* on its focused tab, the palette or the *View* menu | VER-102 (q), in this pull request |
