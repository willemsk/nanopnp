// The page: header, the four regions, the key bindings, and window.__spike.

import { useState } from "react";
import { createRoot } from "react-dom/client";
import { Button, Dialog, Heading, Modal, ToggleButton, ToggleButtonGroup } from "react-aria-components";
import "dockview-react/dist/styles/dockview.css";
import "./shared/tokens.css";
import "./app.css";
import { api, DEMO } from "./shared/api";
import { Properties } from "./Properties";
import { ResultsTree } from "./ResultsTree";
import { mounts, revs, store, update, useStore } from "./store";
import * as ws from "./Workspace";

const toggleTheme = () => update({ theme: store.theme === "dark" ? "light" : "dark" });
const focusFirst = (selector: string) => () => document.querySelector<HTMLElement>(selector)?.focus();
const focusCut = () => {
  const input = document.querySelector<HTMLInputElement>(".cut-z input");
  input?.focus();
  input?.select();
};

/** Every binding: the chord matched against KeyboardEvent.code, how it is shown, what it does. */
const KEYS: [string, string, string, () => void][] = [
  ["Alt+Shift+Digit1", "Alt+Shift+1", "Focus the results tree", focusFirst("[data-region=tree] [role=treegrid]")],
  ["Alt+Shift+Digit2", "Alt+Shift+2", "Focus the workspace's active tab", ws.focusWorkspace],
  ["Alt+Shift+Digit3", "Alt+Shift+3", "Focus the properties", focusFirst("[data-region=properties] input, [data-region=properties] button")],
  ["Alt+Shift+KeyZ", "Alt+Shift+Z", "Edit the cut position z; Enter commits", focusCut],
  ["Alt+Shift+KeyC", "Alt+Shift+C", "Open the cut line of the active view", ws.openSibling("cut")],
  ["Alt+Shift+KeyT", "Alt+Shift+T", "Open the table of the active view", ws.openSibling("table")],
  ["Alt+Shift+ArrowRight", "Alt+Shift+→", "Move the active view into a new group to the right", ws.split("right")],
  ["Alt+Shift+ArrowDown", "Alt+Shift+↓", "Move the active view into a new group below", ws.split("bottom")],
  ["Alt+Shift+KeyM", "Alt+Shift+M", "Move the active view to the next group", ws.moveToNextGroup],
  ["Alt+Shift+Equal", "Alt+Shift+=", "Make the active group larger", ws.resize(40)],
  ["Alt+Shift+Minus", "Alt+Shift+−", "Make the active group smaller", ws.resize(-40)],
  ["Alt+Shift+KeyW", "Alt+Shift+W", "Close the active view", ws.closeView],
  ["Ctrl+BracketRight", "Ctrl+]", "Next tab in the active group", ws.switchTab(1)],
  ["Ctrl+BracketLeft", "Ctrl+[", "Previous tab in the active group", ws.switchTab(-1)],
  ["F6", "F6", "Focus the next group", ws.focusGroup(1)],
  ["Shift+F6", "Shift+F6", "Focus the previous group", ws.focusGroup(-1)],
  ["Alt+Shift+KeyD", "Alt+Shift+D", "Switch between light and dark", toggleTheme],
];
const OTHER_KEYS: [string, string][] = [
  ["Tab, Shift+Tab", "Move between the header, tree, workspace and properties"],
  ["Arrows, Home, End, letters", "Move in the tree; → and ← expand and collapse"],
  ["Enter", "On a quantity: open its map in the active group, or show it"],
  ["← →, Home, End", "On a tab strip: move between tabs; Enter or Space shows one, Delete closes it"],
];

addEventListener("keydown", (event) => {
  const chord = [event.ctrlKey && "Ctrl", event.altKey && "Alt", event.shiftKey && "Shift", event.code].filter(Boolean).join("+");
  const binding = KEYS.find(([keys]) => keys === chord);
  if (!binding) return;
  event.preventDefault();
  event.stopPropagation();
  binding[3]();
}, true);

function Shortcuts() {
  return (
      <Dialog className="dialog">
        {({ close }) => (
          <>
            <Heading slot="title">Keyboard shortcuts</Heading>
            <table className="keys">
              <tbody>
                {[...KEYS.map(([, shown, does]) => [shown, does]), ...OTHER_KEYS].map(([shown, does]) => (
                  <tr key={shown}><th scope="row"><kbd>{shown}</kbd></th><td>{does}</td></tr>
                ))}
              </tbody>
            </table>
            <Button className="button primary" onPress={close} autoFocus>Close</Button>
          </>
        )}
      </Dialog>
  );
}

function App() {
  const s = useStore();
  const [help, setHelp] = useState(false);
  return (
    <div className="app">
      <header data-region="header" className="header">
        <h1>nanopnp <span>Results workspace</span></h1>
        {DEMO && <Button className="button" onPress={api.simulateFinish}>Simulate: run finishes</Button>}
        <ToggleButtonGroup aria-label="Theme" className="segmented" selectionMode="single" disallowEmptySelection
          selectedKeys={[s.theme]} onSelectionChange={(keys) => update({ theme: [...keys][0] as "light" | "dark" })}>
          <ToggleButton id="light">Light</ToggleButton>
          <ToggleButton id="dark">Dark</ToggleButton>
        </ToggleButtonGroup>
        <Button className="button" onPress={() => setHelp(true)}>Keyboard shortcuts</Button>
        <Modal isOpen={help} onOpenChange={setHelp} isDismissable className="modal"><Shortcuts /></Modal>
      </header>
      <nav data-region="tree" className="side" aria-label="Results tree">
        <h2>Results</h2>
        <ResultsTree />
      </nav>
      <main data-region="workspace" className="workspace">{s.tree && <ws.Workspace />}</main>
      <aside data-region="properties" className="side props-panel" aria-label="Properties">
        <h2>Properties</h2>
        <Properties />
      </aside>
    </div>
  );
}

const ready = { ready: false, state: () => ({
  theme: store.theme,
  selection: store.selection,
  activeView: ws.dockApi()?.activePanel?.id ?? null,
  groups: ws.groupsNow(),
  cut: { ...store.cut },
  runs: Object.fromEntries((store.tree?.projects ?? []).flatMap((p) => p.runs.map((r) => [r.id, r.status]))),
  mounts: { ...mounts },
  revs: { ...revs },
}) };
(window as any).__spike = ready;

update({});
createRoot(document.getElementById("root")!).render(<App />);
api.onRunFinished((run) => {
  const projects = store.tree?.projects.map((p) => ({ ...p, runs: p.runs.map((r) => (r.id === run ? { ...r, status: "solved" as const } : r)) }));
  if (projects) update({ tree: { projects } });
});
update({ tree: await api.tree() });
const markReady = () => (ws.dockApi() ? (ready.ready = true) : requestAnimationFrame(markReady));
markReady();
