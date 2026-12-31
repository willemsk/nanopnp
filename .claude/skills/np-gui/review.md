# Review rendered screens

Command: `/np-gui review [<r>]`, run after `render`. If `<r>` is omitted, use the newest directory matching `<s>/gui-render/*/`.

1. Start a new `gui-reviewer` agent (`.claude/agents/gui-reviewer.md`) and provide four inputs:
   - The render directory path `<r>`.
   - The design document path (`docs/design/workbench.md`), or `"none yet"` if none exists yet.
   - The job or screens under review, specified by shot id.
   - For a change, the diff file path generated via `git diff origin/main...HEAD > <r>/change.diff` (for a part of a stack, with `origin/<the branch below>` in place of `origin/main`).

   Ask only for the agent's findings, including checks against the standing rules on its checklist (WB-80 to WB-86, WB-119, WB-120, WB-127 and WB-159 to WB-161), so that any breach is caught before the author sees the screen.
2. Save the reviewer's reply unedited to `<r>/review.md`.
3. Resolve each finding as the caller:
   - Fix small findings immediately in the current item (§8.4.6; §8.2.58 BH1), record one in a screen the change neither touched nor broke as a review item (RUL-p988-4), answer questions or trade-offs in the gallery card, or leave an item open as a review item if it outlives the session.
   - Never soften a finding to close it. An open `blocking` finding prevents completing a mockup item (WP5.01 D3).
4. Where the change adds or changes a text on a screen, start a new `gui-reader` agent
   (`.claude/agents/gui-reader.md`) as well. Give it the render directory, its `index.json` and the list
   of new or changed texts with the shot that shows each, and nothing else: no diff, no design document
   and no account of what the texts should say. Save its reply unedited to `<r>/reader.md`. Fix each text
   that it did not understand or found awkward, as `.claude/skills/np-voice/SKILL.md` says, and name in
   the gallery card any that you keep against its reading.
5. If the host provides the `impeccable:impeccable` skill, run its `critique` over the same `<r>` PNGs and `<r>/change.diff`, and save its reply unedited to `<r>/critique.md`. If the host lacks the plugin, skip this step and state so in your report (§8.2.34 AJ6).
6. Resolve each critique finding using the process in step 3. The design document, `tokens.css`, and the WB rulings take precedence over the plugin's rules: answer any finding against a ruling by citing that ruling (for instance, `critique` flags Inter, which is ruled by WB-21), and never modify the screen against the ruling.
