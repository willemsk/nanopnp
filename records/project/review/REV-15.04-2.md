---
id: REV-15.04-2
title: "In plain prose, the last words of a folder's name can still be sent to the model service"
area: interface
severity: low
status: fixed
ruling: 'none; decided by the session under the author''s delegation of 30 December 2026'
---

# REV-15.04-2: the last words of an unlisted folder's name in a sentence

Owner: Phase 15, at WP15.06.

Before the assistant in the page sends a text, nanopnp cuts each path in it to the file's name, or replaces a folder's
path by fixed words (FR-57's NOTE on what leaves the computer). It knows the names of the project's folder, of the
user's own folders, of those that hold a linked input, and of every folder above one of these. It finds any other path
by its form alone. In a sentence without quotation marks nothing says where such a path ends once a name in it holds a
space, so *open /srv/Smith and Jones/a.pdb* is sent as *open a folder on this computer and Jones/a.pdb*, and *open
/srv/My Lab* as *open a folder on this computer Lab*. A path in quotation marks or backticks, and one that is a value of
its own in an action's answer, is cut whole.

The review of WP15.04's first part found it
([finding 21](../../code_reviews/wp15.04-2.md)). `Outgoing._end` in `src/nanopnp/agent/chat/outgoing.py` ends the path.
Reading on instead would take the user's own words out of a request such as *use /data/a and models/b*.

*Recommendation.* Keep the behaviour, and read at WP15.06 what the twelve tasks sent. If a folder's words stand there, or
a user names such folders often, have the workbench ask before it sends a message with an unquoted path that no list
holds. It would change earlier if the trial's project lies beside folders with people's names.

**Settled** on 1 January 2027, in WP15.06, with no change, as the recommendation has it. None of the trial's messages to
the page names a path, so no folder's words could stand in one. Each conversation went with its task's project, so the
answers of the actions that the tasks called were made again on a second build: of the 29 answers, which held 171 words
of the project's own folders, none was left in what is sent. Nobody has reported naming such a folder. FR-57's NOTE keeps
the gap as a known one.
