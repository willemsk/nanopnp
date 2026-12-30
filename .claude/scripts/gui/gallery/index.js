// The gallery's front end: a command per view it opens, each over one of `gallery.py`'s reads. It
// draws nothing itself in those: the shared views of the plugin `views` draw every scene.
//
// It also adds what a plugin may add to the frame, for the measures of WP8.23: the tool *Sample*
// under each sample of its suite, its form `gallery.py`'s; the bottom panel's tabs *Samples*, a list
// of the project's samples read again on a write to one, and *Field*, the potential's map; and *Open the samples*, in the View menu
// and in a sample's row menu, which opens the same list in the view area.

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
  ["muted", "Open the electrolyte's chart with a correction not applied", "views:plot", { source: "gallery/chart", which: "muted" }],
  ["iv", "Open the I-V chart", "views:plot", { source: "gallery/chart", which: "iv" }],
  ["molecule", "Open the molecule", "views:molecule", { source: "gallery/molecule" }],
  ["molecule-empty", "Open a molecule with no structure", "views:molecule", { source: "gallery/molecule", empty: "1" }],
  ["equations", "Open the equations", "views:equations", { source: "gallery/equations" }],
  ["table", "Open the table of symbols", "views:table", { source: "gallery/table" }],
  ["opening", "Open the table with rows under rows", "views:table", { source: "gallery/opening" }],
  ["long", "Open the table of 1,000 rows", "views:table", { source: "gallery/long" }],
  ["paced", "Open the table read at a pace", "views:table", { source: "gallery/paced" }],
  ["handles", "Open the handles' map", "views:map", { source: "gallery/regions" }],
  ["steps", "Open the stepped chart", "views:plot", { source: "gallery/steps" }],
  ["scales", "Open the scales' map", "views:map", { source: "gallery/scales" }],
];

// The gallery's kind of item and its tool, as `gallery.py` names them, and the topic a write to a
// sample names; the samples' list, a view kind and the bottom panel's tab.
const SAMPLE = "gallery:sample";
const SAMPLES = "gallery:samples";
const FIELDS = ["level", "window", "tags", "text", "colour"].map((key) => `gallery.${key}`);

// The samples' list: each sample's name, level and colour, its swatch beside it.
function listSamples(workbench, element, view) {
  const said = document.createElement("p");
  const list = document.createElement("ul");
  list.style.margin = "0";
  element.append(said, list);
  const show = async () => {
    try {
      const found = await workbench.server.read("samples");
      said.textContent = found.length > 0 ? "The project's samples, each with its level:" : "The project holds no sample yet.";
      list.replaceChildren(
        ...found.map((sample) => {
          const row = document.createElement("li");
          row.dataset.sample = sample.name;
          const swatch = document.createElement("span");
          swatch.setAttribute("aria-hidden", "true");
          Object.assign(swatch.style, {
            display: "inline-block",
            width: "0.8em",
            height: "0.8em",
            marginRight: "0.4em",
            background: sample.colour,
          });
          row.append(swatch, `${sample.name}, level ${sample.level}`);
          return row;
        }),
      );
      workbench.views.refused(view.id, null);
      workbench.drawn(view.id);
    } catch (error) {
      workbench.views.refused(view.id, error?.refusal ?? "The samples could not be read.");
    }
  };
  void show();
  return workbench.server.on(SAMPLE, () => void show());
}

export default {
  name: "gallery",
  api: 0,
  activate(workbench) {
    for (const [noun, label, kind, subject] of OPENS) {
      workbench.commands.register({
        id: `gallery:${noun}`,
        label,
        run: () => workbench.views.open(kind, subject),
      });
    }
    workbench.views.register({
      kind: SAMPLES,
      title: () => "Samples",
      mount(element, view) {
        const stop = listSamples(workbench, element, view);
        return {
          dispose() {
            stop();
            element.replaceChildren();
          },
        };
      },
    });
    workbench.bottom.register({ id: SAMPLES, title: "Samples", suite: "gallery", view: { kind: SAMPLES } });
    // A map outside the dock, for the test of the window's picture (VER-103 (y)).
    const field = { source: "gallery/field", quantity: "potential" };
    workbench.bottom.register({ id: "gallery:field", title: "Field", suite: "gallery", view: { kind: "views:map", subject: field } });
    workbench.tools.register({
      id: SAMPLE,
      suite: "gallery",
      title: "Sample",
      paths: FIELDS,
      topics: [SAMPLE],
      served: { read: "sample-form", write: "sample-set" },
    });
    workbench.commands.register({
      id: "gallery:open-samples",
      label: "Open the samples",
      menu: "view",
      items: [SAMPLE],
      run: () => workbench.views.open(SAMPLES),
    });
    // The window's picture as a PNG's data address, for the tests of the plugin interface's picture.
    workbench.commands.register({
      id: "gallery:picture",
      label: "Take a picture of the window",
      hidden: true,
      run: async () => {
        const blob = await workbench.picture();
        return await new Promise((done, failed) => {
          const reader = new FileReader();
          reader.onload = () => done(reader.result);
          reader.onerror = () => failed(reader.error);
          reader.readAsDataURL(blob);
        });
      },
    });
    // How many writes' topics the page has heard, for the test of a view's pace.
    workbench.commands.register({
      id: "gallery:heard",
      label: "Count the topics heard",
      hidden: true,
      run: () => workbench.server.heard(),
    });
    workbench.commands.register({
      id: "gallery:clear",
      label: "Clear the gallery's marks",
      run: () => workbench.server.write("gallery/clear"),
    });
  },
};
