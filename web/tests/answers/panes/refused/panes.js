export default {
  name: "panes",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: "panes:pane",
      title: (context) =>
        context.subject.item
          ? `Pane ${context.subject.n}, ${context.subject.item.split("/")[1]}`
          : `Pane ${context.subject.n}`,
      mount(element, context) {
        element.textContent = `pane ${context.subject.n}`;
        return { dispose: () => element.replaceChildren() };
      },
    });
    workbench.commands.register({
      id: "panes:open",
      label: "Open a pane",
      run: (args) =>
        workbench.views.open(
          "panes:pane",
          args.item ? { n: String(args.n), item: String(args.item) } : { n: String(args.n) },
        ),
    });
    workbench.trees.register({
      suite: "analysis", read: "tree", write: "act", topics: ["panes:tree"],
    });
    workbench.tools.register({
      id: "panes:node",
      suite: "analysis",
      title: "Node",
      topics: ["panes:tree"],
      served: { read: "form", write: "set" },
      views: (item) => [{ kind: "panes:pane", subject: { n: `node ${item}`, item: String(item) } }],
    });
    for (const [noun, title, paths] of [
      ["served", "Served", ["panes.count", "panes.held", "panes.mode", "panes.parts"]],
      ["other", "Other", ["panes.label"]],
      ["file", "File", ["panes.file"]],
    ]) {
      workbench.tools.register({
        id: `panes:${noun}`,
        suite: "study",
        title,
        paths,
        topics: ["panes:form"],
        served:
          noun === "file"
            ? { read: "form", write: "set", states: "states", shown: "shown" }
            : { read: "form", write: "set", states: "states" },
        views: (item) =>
          noun === "file"
            ? [
                { kind: "panes:pane", subject: { n: `file ${item}` } },
                { kind: "panes:pane", subject: { n: `beside ${item}` }, beside: "right" },
                { kind: "panes:pane", subject: { n: `under ${item}` }, beside: "down" },
              ]
            : [{ kind: "panes:pane", subject: { n: `${noun} ${item}` } }],
      });
    }
  },
};
