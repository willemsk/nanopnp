---
id: REV-8.24-2
title: Analysis's table titles are worded as phrases where a plain noun would do
area: interface
severity: low
status: fixed
ruling: 'fixed by the chore of PR 932 (RUL-p932-1 to RUL-p932-10): the rule stands as WB-127 and in the GUI reviewer''s standing rules, and the workbench''s titles, keys and commands are renamed under it'
---

# REV-8.24-2: table titles worded as phrases where a plain noun would do

*Area:* interface. *Severity:* low. *Found:* WP8.24's digest, round 3, the card `differences`
([the record](../../design/reviews/2026-12-18-analysis.md)).

The author kept the card and wrote: "The subtitles have the typical Claude phrasing again: For example, \"How they
differ\" --> \"Differences\", or something simple. We will tackle these later in a language polishing package." As
built in WP8.24's item 10, a comparison's form titles its two tables *How they differ* and *How their numbers differ*
(`gui/workbench/suites/analysis.py`, the `ComparisonNode` branch), and the digest's card title read "How two runs'
numbers differ". The word "again" makes it a rule beyond this screen: a title in the workbench names its contents
with a plain noun or a short noun phrase (*Differences*, *Quantities*), not a clause.

WP8.14's digest, round 3, extends the rule to legends and names
([the record](../../design/reviews/2026-12-20-molecular.md)). On the card `frames` the author pinned the key of *Net
charge against pH*: "Legends are too verbose (again a general remarknon how you name things, features, and titles)".
WP8.14 shortened that key (*Frames*, *Mean*, *Range*, *At the case's pH*, *Groups' pKa*); the rest of the workbench's
legends, the names of its features and its titles are this item's, under the same rule: a key's entry, a feature's
name and a title each say what they name in the fewest plain words.

*Recommendation:* a language polishing package, added by `/np-plan amend 8` once the author asks for it, that walks
every suite's section and table titles, the plots' keys, the glossary and the digests' card titles against that
rule, renames them, and then folds the rule into `docs/design/workbench.md` and the GUI reviewer's checklist
(RUL-p801-5).

*Resolution:* the chore of PR 932 did this item's work in place of a planned package, at the author's request. The rule
stands as WB-127 in `docs/design/workbench.md` and as item 10 of the GUI reviewer's standing rules
(`.claude/agents/gui-reviewer.md`; `.claude/skills/np-gui/review.md`). The author ruled on eight representative examples
(RUL-p932-1 to RUL-p932-10), and the sweep renamed every string of each kind:

- *Section, form and table titles:* *How they differ* to *Differences*, *How their numbers differ* to *Numbers*,
  *Recorded quantities* to *Quantities*, *Chains in the file* to *Chains*, *States left unapplied* to *Unapplied
  states*, *PDB2PQR and PROPKA warnings* to *Warnings*, *Chains' differences* to *Differences*, *Fetch by PDB ID* to
  *PDB ID*, *Frames shown* to *Frames*, *The molecule* to *Molecule*, *Edit a residue* to *New edit*, the section *Save
  as variant* to *Variant*, *Run picked* to *Picked run*, the section *Add axis* to *New axis*, *Distance to the wall*
  to *Wall distance* and *Legs: relative error, against its tolerance* to *Legs*.
- *Note titles:* *The solve was cleaned from the store* to *Solve removed*, *The model's file forms no case* to *No
  case*, *The sweep does not plan* to *Sweep refused*, *The loop would not load* to *Loop not loaded*, *… was not drawn*
  to *… not drawn*, *N settings away from the validated model* to *N changed settings* and *The outline fails N checks*
  to *N failed checks*.
- *Plot-group names:* *Map of potential, …* to *Potential map, …*, *… along the axis, …* to *… along axis, …*,
  *…, average over the sections, …* to *…, section average, …*, *… at the probes, …* to *… at probes, …*, *along a
  lost cut* to *along lost cut* and *the swept value* to *swept value*; the deviations button *Show the N* and *Hide them* to *Show list* and *Hide list*.
- *Plot keys and axes:* the RMSD key to *RMSD* and its axis to *RMSD (nm)*; the axes *current through the section* to
  *current*, *distance from the first end* to *distance*, *…, average over the section* to *…, section average* (with
  *section integral* and *section sum of samples*), and *distance d to the pore wall* to *wall distance d*, in the
  library's figure as well.
- *Commands:* Analysis's *Show*, *Compare with shown*, *Overlay on shown*, *Plot map*, *Plot along axis*, *Plot over
  sections*, *Turn in 3D*, *Plot current against bias*, *Plot measured points*, *Add definition*, *Add probe*, *Add
  map* and *Save figure* or *Save data*; Molecular's *Pick residue* and *Overlay first N frames*; Meso's *Clear pick*
  and *Seed from map*; Continuum's *Outline …*; the frame's *Split right*, *Split down*, *Close view*, *Close other
  views*, *Next area*, *Move view to next area*, *Maximise or restore area*, *Grow active area*, *Shrink active area*,
  *Show or hide project tree* (and *properties* and *bottom panel*), *Focus views*, *Show queue* (and *log*, *problems*
  and *changed values*), *Show changed values only*, *Reset layout*, *Reload tab* and *Show plugins*, with the area
  menu's *Maximise area* and *Restore areas*; the plugins'
  *Copy Python*, *Open in Marimo* and *Show console*; and the example plugin's *List studies*, *Open summary* and *Plot
  Debye length*.

The glossary's term names are plain nouns already and were left as they are, as were WP8.14's key (*Frames*, *Mean*,
*Range*, *At the case's pH*, *Groups' pKa*), the commands no menu or palette lists, the field labels that are noun
phrases already, and the digests' card titles, which are dated records.
