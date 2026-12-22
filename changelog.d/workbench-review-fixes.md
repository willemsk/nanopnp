The workbench's answers follow what they depend on, and exported figures show what the workbench draws
([the review](../docs/code_reviews/pr973.md), CR-36, CR-44 to CR-50, CR-52, CR-53, CR-55, CR-62 and CR-64 to CR-67).

- **Fixed**: *Prepare structure* starts afresh for each structure file. It kept the tilt, the azimuth, the *cis* end and the
  registration residues of the file before, and saved the new structure turned by them.
- **Fixed**: an exported map of two runs draws their arrows to one scale. Two flows that differ by a factor of 100 looked equal.
  The longest arrow of any exported map is now a twentieth of its panel's width.
- **Fixed**: a cut placed on the left half of a mirrored map is read at its distance from the axis. Its plot was empty.
- **Fixed**: a sweep with a record that does not read is named in the plot, its figure and the log, where it was left out
  without a word.
- **Fixed**: "The outline meets every check." goes when the model changes.
- **Fixed**: editing a sweep keeps its `workers:`, its name and every figure of its values, and never replaces a sweep file
  that does not read or that varies another case. A model's name in a *Stepped list* is written as its file.
- **Fixed**: a sweep whose `name:` is not its study's is listed with that study's results. It was in no list of the workbench.
- **Fixed**: a study run twice unchanged lists its newest run with its result, and a waiting build that is cancelled in the
  queue is shown as cancelled.
- **Fixed**: a charge edit's residue is picked in the chain that was clicked; `nan` and `inf` are refused in Molecular's
  boxes; the colour *changed* follows a second charge edit; and a map's range goes when its quantity changes.
- **Changed**: the figure of a sweep over anything but the bias is titled *current*, not *I-V curve*. Naming the runs of a
  plot reads each run's record once.
