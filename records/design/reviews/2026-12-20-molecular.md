# Molecular, the structure's layers and its second pass: the author's verdicts, round 3

WP8.14's Molecular and Meso, the render of `molecular.states.json` and `meso.states.json` (14 shots, of which the
seven dark are unjudged; [the round](../molecular/round-3/picks.json)), published as 15 cards as round 3 of the digest
`molecular`, on a private page with the `verdicts` collection, at `https://claude.ai/artifact/53ppUrFpei884e5jR6qJze`.

**The verdicts.** Collected on 20 December 2026, round 3: 15 cards (three feel and twelve detail) standing for the seven
light shots, all marked. Fourteen are `keep` and one, `net-charge-plot`, is `change`; none is `drop`. One card carries a
note and four carry a pin each.

**What the marks ask.** The `change` asks for a wider plot of the net charge against pH, with its key out of the way.
*Net charge against pH* now opens across the view area, under the molecule and the groups' table, and its key stands
in one row above the curves, as a plot scene's new `key: "above"`; the key's entries are shortened. *Frame shown*
loses the line under it where the slider's value is already the file's frame, and View loses its note over the
colours. The layer list's use of space is filed as REV-8.14-3. The cards' other hints were not marked and stand as
built: View's *Background* label running into its box, the 1,092 markers over the curves, and the dielectric map's
mesh edges over the protein's small elements.

**What is fixed.** `protonation-frames`, `ensemble-frames` and `view-layered` were shot again
(`render_workbench.py --kit … --only k1,cut`, `protonation-frames` and `view-layered` again alone): K1 0 of 10 runs
failing, the `cut` mark 0 listed in 20 runs; K3 and K11 over `molecular.states.json` met in both themes. Both themes
were inspected by eye: the plot spans 950 px, its key one row above the curves, and the rule's label *The case's pH,
7.5* is whole; *Frame shown* has nothing under it; View's form begins at *Colour by*, so the second layer's opacity and
*Add layer* now show at 1440 × 900.

**Rules beyond the screen.** "Legends are too verbose (again a general remarknon how you name things, features, and
titles)" states a rule for every key, feature name and title in the workbench, the one REV-8.24-2 already holds for
titles. This screen's key is fixed here. REV-8.24-2 now names legends and features too; its language polishing
package, the follow-up chore, folds the rule into `docs/design/workbench.md` and the GUI reviewer's checklist after
the merge (RUL-p801-5).

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `layered`, feel | The layer list in View's form beside the molecule it draws: does the screen read well? | 1 | keep | — | ① (352, 480): "The layer tooling looks very space inefficient. Something to look into later how to make this lean, yet intuitive and feature packed. " | D2, D3; WB-49, WB-125; REV-265. | Later, as the pin asks: filed as REV-8.14-3, the author's, with the six rows a layer takes and a lean list's outline to be offered as a choice panel. Here, View's note was dropped (`view-note`), so two layers fit the form with *Add layer* in sight |
| `frames`, feel | Protonation of a model of three frames, with its curve and the groups' table: does the screen read well? | 1 | keep | — | ① (799, 637): "Legends are too verbose (again a general remarknon how you name things, features, and titles)" | D10; RUL-P8.4-9; REV-274's point 1. | Fixed on this screen: the key of *Net charge against pH* reads *Frames*, *Mean*, *Range*, *At the case's pH* and *Groups' pKa* (it read *Each frame*, *Mean over the frames*, *Lowest and highest*, *Each frame at the case's pH* and *A titrated group, at its mean pKa*), shot again. The rule beyond the screen extends REV-8.24-2, whose language polishing package walks the other keys, names and titles |
| `empty-model`, feel | A model just made with the + opens on Prepare structure with an empty molecule: is it clear what to do first? | 1 | keep | — | — | D5, D6; WB-126; REV-242's first point; RUL-8.14-1, RUL-8.14-5. |  |
| `new-model`, detail | The + beside Molecular models makes an empty model, and its form waits on a structure file: is that clear? | 1 | keep | — | — | D5; WB-126, amending WB-110; RUL-8.14-5. |  |
| `frame-slider`, detail | Frame shown is a slider, with the file's frame named under it: is this clear? | 1 | keep | — | ① (348, 372): "I don't think this needs a subtitle." | D8; ledger 4.1-2. | Fixed: the line under *Frame shown* is gone wherever the ensemble keeps each of the file's frames and the file records no time, as here, since the slider's value is then the file's frame. It stays only where it says what the slider cannot: the file's frame of a thinned or windowed ensemble, and a trajectory's time (D8's index and time). Shot again; VER-116 (k)'s check asserts no hint |
| `rmsd-plot`, detail | Each frame's RMSD from the first, with a dashed line at the frame shown: does the plot read clearly? | 1 | keep | — | — | D8; item 23's whole-frame ticks; describer's note of the label confirmed by eye. |  |
| `view-note`, detail | The note says this model's colours last until the workbench closes, while the layers below are saved with the project: does that read clearly? | 1 | keep | — | ① (377, 109): "Is it needed to start this?" (the author's correction: "View note pin: start --> state", so the pin reads "Is it needed to state this?") | D2; WB-92; describer's cut boxes confirmed by eye. | No: the note is dropped. WB-92's override for one model, for the session, is unchanged; [the workbench guide](../../../docs/guide/workbench.md#molecular) now says that *Colour by*, *Background* and *Charge colours* last until the workbench closes, while the layers are saved. The design document's View row says the form no longer annotates it. Shot again |
| `layers`, detail | Each layer chooses what it draws, its style, its colour and its opacity, where round 2 had one Representation: is the list clear? | 1 | keep | — | — | D2; WB-49, WB-125; REV-265; RUL-8.14-4. |  |
| `layer-drawn`, detail | Chain A is drawn as an orange surface over the cartoon of all twelve chains: is the layer easy to see? | 1 | keep | — | — | D2, D3. |  |
| `cut-switch`, detail | Cutting away the front half is now the switch Cut in the view's strip, where round 2 had it in the form: is it easy to find? | 1 | keep | — | — | D12; ledger 4.1-9. |  |
| `fetch`, detail | Prepare structure fetches a deposited entry by its four-character ID: is the field and its note clear? | 1 | keep | — | — | D7; WB-109; RUL-P8.4-10; REV-8.14-1. |  |
| `pka-range`, detail | The table gives each group's pKa in the frame shown with its lowest and highest over the frames: is it clear? | 1 | keep | — | — | D10; D12's wording; ledger 4.1-4. |  |
| `net-charge-plot`, detail | The legend takes half the plot, and the label of the case's pH is cut at the right: should the legend move, or the plot be wider? | 1 | change | "Plot wider, legend placed in a non obtrusive way, potentially by annotations or hover popup?" | — | D10; criterion 18; the audit's second look; describer's cut label confirmed by eye. | Both: Protonation opens the plot second, under the molecule, and the groups' table beside the molecule, so the plot spans the view area (950 px where it had 470); its key stands in one row above the curves (`Chart(key="above")`, plugin interface version 0, additive), leaving the curves the plot's whole width, and the rule's label is whole. A key in a row was chosen over labels on the curves, which the five series' near ends would crowd, and over a hover label, which a reader without a pointer would not reach. Shot again |
| `meso-layers`, detail | Meso's Density shows the same layer list as the molecular model it is built over: is it clear that the two are one list? | 1 | keep | — | — | D2; RUL-8.14-4. |  |
| `dielectric`, detail | Each mesh element is coloured by how much of it counts as solid, from 0 to 1: at the whole map, do the mesh's edges over the protein let you read it? | 1 | keep | — | — | D11; RUL-8.14-6; REV-274's point 3; the audit's first look. |  |
