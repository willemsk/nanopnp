// The gallery's front end: a command per view it opens, each over one of `gallery.py`'s reads. It
// draws nothing itself: the shared views of the plugin `views` draw every scene.

const OPENS = [
  ["map", "Open the potential's map", "views:map", { source: "gallery/field", quantity: "potential" }],
  ["map-sodium", "Open the Na⁺ concentration's map", "views:map", { source: "gallery/field", quantity: "c_Na+_mol_m3" }],
  ["revolved", "Open the potential turned in 3D", "views:revolved", { source: "gallery/revolved", quantity: "potential" }],
  ["revolved-sodium", "Open the Na⁺ concentration turned in 3D", "views:revolved", { source: "gallery/revolved", quantity: "c_Na+_mol_m3" }],
  ["cut", "Open the plot along the cut", "views:plot", { source: "gallery/cut", quantity: "potential", cut: "c1" }],
  ["plane", "Open the Conditions view's map", "views:map", { source: "gallery/plane" }],
  ["mesh", "Open the Conditions view's map with the mesh", "views:map", { source: "gallery/plane", mesh: "true" }],
  ["outline", "Open the outline's map", "views:map", { source: "gallery/outline" }],
  ["electrolyte", "Open the electrolyte's chart", "views:plot", { source: "gallery/chart", which: "electrolyte" }],
  ["iv", "Open the I-V chart", "views:plot", { source: "gallery/chart", which: "iv" }],
  ["molecule", "Open the molecule", "views:molecule", { source: "gallery/molecule" }],
  ["molecule-empty", "Open a molecule with no structure", "views:molecule", { source: "gallery/molecule", empty: "1" }],
  ["equations", "Open the equations", "views:equations", { source: "gallery/equations" }],
  ["table", "Open the table of symbols", "views:table", { source: "gallery/table" }],
  ["handles", "Open the handles' map", "views:map", { source: "gallery/regions" }],
  ["steps", "Open the stepped chart", "views:plot", { source: "gallery/steps" }],
  ["scales", "Open the scales' map", "views:map", { source: "gallery/scales" }],
];

export default {
  name: "gallery",
  api: 0,
  activate(workbench) {
    for (const [noun, label, kind, subject] of OPENS) {
      workbench.commands.register({
        id: `gallery:${noun}`,
        label,
        group: "workspace",
        run: () => workbench.views.open(kind, subject),
      });
    }
    workbench.commands.register({
      id: "gallery:clear",
      label: "Clear the gallery's marks",
      group: "workspace",
      run: () => workbench.server.write("gallery/clear"),
    });
  },
};
