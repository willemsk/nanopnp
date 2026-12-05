---
id: REV-7.14-2
title: The stage 4, 5 and 6 gate templates join the measured value and the limit in one long sentence
area: usability
severity: medium
status: open
ruling: none; a doubt on a judged rule of FR-35's NOTE (a description of at most 25 words)
---

# REV-7.14-2: The stage 4, 5 and 6 gate templates join the measured value and the limit in one long sentence

Found at WP7.14's review ([report](../../code_reviews/wp7.14.md), finding 9). The templates of
`geometry/contour.py:129`, `geometry/gate.py:37` and `mesh/generate.py:68` read
`{criterion}: {measured}, against {threshold}, {where} (…)` as one sentence. VER-88 (e) counts each formatted value as
one word, so the template passes. Rendered, a sentence is about 30 to 50 words: the stage-5 offset gate's `measured`
(`geometry/region.py:517`) is 30 words alone, and the contour radius-profile gate renders at about 45. FR-35's NOTE
allows 25.

*Recommendation:* split each template into two sentences, the measured value with its place and then the limit
(`… {measured}, {where}. The gate asks for {threshold} (…).`), and reword the about 40 raise sites' fragments to fit.
No test reads "against". The change rewords every geometric gate's diagnostic, so it is more than a small edit and the
author's call.
