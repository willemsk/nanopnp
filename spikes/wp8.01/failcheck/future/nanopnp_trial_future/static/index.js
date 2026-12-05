// K10: a plugin written for an interface the host does not serve; its manifest does not say so.
export default {
  name: "future",
  api: 2,
  activate(workbench) {
    workbench.commands.register({ id: "future:hello", label: "Say hello", run: () => undefined });
  },
};
