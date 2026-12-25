---
id: REV-8.08-3
title: Staged edits and drafts outlive a deleted or recreated model
area: interface
severity: low
status: fixed
ruling: 'a finding of WP8.08''s review, which the author deferred to WP8.17, the package that adds the new-model action; fixed in WP8.17'
---

# REV-8.08-3: Staged edits and drafts outlive a deleted or recreated model

*Area:* interface. *Severity:* low. *Found:* WP8.08's review (`docs/code_reviews/wp8.08.md`, finding 4).

`_STAGED` in `gui/web/molecular.py` and `_DRAFTS` in `gui/web/tools.py` are keyed by project and model name for the
server's life. A model deleted and made again under its name inherits the staged edits and the draft, and its build
is held. Today it needs the file changed outside the server: neither workbench deletes, renames or creates a
molecular model. The form lists the edits with *Remove*, and the held build names the remedy.

*Recommendation:* WP8.17, which adds the new-model action, clears the `_STAGED` and `_DRAFTS` entries, and the
side's look, edit and dismissed warnings, wherever the workbench creates, renames or deletes a model. Keying the
entries by the model file's identity is no small edit, as every write replaces the file.

**Fixed** (WP8.17, 25 December 2026). Each suite registers what it holds by an item's name, and the workbench forgets it
where it makes or deletes that item, and moves it with a rename (VER-126 (h)). What is held for a project's folder goes
where another project is made in it (RUL-8.17-7; VER-126 (p)).
