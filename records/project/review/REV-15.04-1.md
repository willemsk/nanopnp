---
id: REV-15.04-1
title: "A number spelled out in another language than English carries no mark in the assistant's text"
area: interface
severity: low
status: fixed
ruling: 'none; decided by the session under the author''s delegation of 30 December 2026'
---

# REV-15.04-1: number words of other languages in the assistant's text

Owner: Phase 15, at WP15.06.

Every number in the text of the assistant in the page is linked to the run or the setting that holds it, or marked as
not from the project (FR-57's NOTE on numbers and solves; VER-151). The check in `src/nanopnp/agent/chat/numbers.py`
finds each digit, superscript and fraction of any script by its Unicode class, and number words in English. A number
written out in another language, such as *drie nanosiemens*, stands without a mark, and FR-57's NOTE names this as a
known gap. A model that is asked in Dutch or French answers in it. The instructions that go with each request ask for
every number in digits, which a model can ignore.

*Recommendation.* Ask some of WP15.06's twelve tasks in Dutch as well, and count the number words that come back. If
there are none, keep the instruction and close this item. If there are some, add the number words of the languages that
were asked in, and no list of all languages, since *six* and *dix* are easy to find and *un* or *een* is mostly an
article. It would change if a user reports one earlier.

**Fixed** on 1 January 2027, in WP15.06. One of the page's three Dutch answers (task 2 of round 1) has *twee
manieren* and *verdubbelt* without a mark, and its *ten opzichte van* was marked as the English *ten*. The
Dutch number words are added, *ten* stays a word in such Dutch phrases, and *een* is marked only with its accents or
before an ordinal, as in *een derde*. FR-57's NOTE, VER-151 (a) and the guide say so. Other languages stay a known gap.
