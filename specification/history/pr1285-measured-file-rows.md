---
type: Ruling Record
title: "8.2 p1285: A measured file's rows, agreed 1 January 2027"
description: "Records the author's ruling at the chore of pull request 1285: a measured file's row with a value past the header's last named column is refused, and a short row is still read."
---

#### 8.2 p1285: A measured file's rows, agreed 1 January 2027

The review of pull request 1285 found that a measured file's cells were read by their place with no check of a row against
the header (REV-p1285-1). Under the header `V,I`, the row `0,1,2,5`, which is 0.1 and 2.5 with decimal commas, read as
V = 0 and I = 1. The author asked for the fix as a second pull request. The chore put the question of short rows with
`AskUserQuestion`.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1285-1 | **A short row is still read.** Asked "Besides refusing rows with extra values, should short rows be refused too?", the author chose "Extra cells only (Recommended)" | A row with a value past the header's last named column is refused, naming its line. A short row reads where each column to read has a value, and empty extra cells are passed over. A row whose cells still fit the header is not detected: under `V,I,I2`, the row `0,1` reads as V = 0 and I = 1 | §5.3.5 and VER-114 (g), in the second part of this stack |
