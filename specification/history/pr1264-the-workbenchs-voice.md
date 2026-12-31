---
type: Ruling Record
title: "8.2 p1264: The workbench's voice, agreed 31 December 2026"
description: "Records the author's rulings at the chore of pull request 1264: the workbench's texts take one of three voices, short, plain or explained, chosen by what the reader is doing, and that voice replaces ASD-STE100 for them, with at most 25 words to a sentence."
---

#### 8.2 p1264: The workbench's voice, agreed 31 December 2026

The chore of pull request 1264 is the one that `REV-15.05-3` asks for (RUL-15.05-8). The author marked two rounds of
texts on a private page ([the record](../../records/design/reviews/2026-12-31-voice.md)). After round 1 the chore put
three questions in the conversation: whether the voice replaces ASD-STE100, how the change should arrive and whether
the rewrite uses lanes, each with a recommendation. The author answered "Marked, as you advise", which took all three:
the replacement, two linked pull requests, and lanes where they pay.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1264-1 | **A text takes one of three voices, chosen by what its reader is doing.** On the rules that the chore deduced from the picks of round 1, the author marked "Right" | *Short* by default, *Plain* where the reader has to act, *Explained* where the reader meets something new or is about to change more than what is in front of them without having asked to. Round 2 adds that a dialog which confirms a change the reader asked for says what happens and what follows, with no background, and that a formula is written as an equation: "Consider using an equation here." | FR-35's NOTE on the workbench's voice; WB-170, in this pull request |
| RUL-p1264-2 | **The voice replaces ASD-STE100 in the workbench, and a sentence keeps at most 25 words.** Asked "should your voice replace ASD-STE100 for the workbench's messages, keeping only a limit of 25 words a sentence?", the author took the recommendation | The passive voice and modal verbs are allowed in a text built under `gui/`. The other requirements of FR-35's NOTE stay, and so does ASD-STE100 for a text that the library or the command line writes | FR-35's NOTEs; VER-88 (e); WB-170, in this pull request |
