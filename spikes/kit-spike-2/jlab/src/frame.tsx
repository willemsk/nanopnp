// The frame's five regions besides the workspace, each a Lumino widget holding a React root, every control
// from React Aria Components.

import { useState, useSyncExternalStore, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { CommandRegistry } from "@lumino/commands";
import { Widget } from "@lumino/widgets";
import {
  Autocomplete, Button, Dialog, Group, Heading, Input, Label, Menu, MenuItem, Modal, ModalOverlay, NumberField,
  SearchField, Tree, TreeItem, TreeItemContent, useFilter, type Key,
} from "react-aria-components";
import { api, DEMO } from "./shared/api";
import { saved, type Workbench } from "./workbench";

let version = 0;
let bench: Workbench;
export const ui = { palette: false, keys: false, refresh: () => {} };

/** A region of the frame: a Lumino widget whose content React draws. */
export class Region extends Widget {
  constructor(tag: string, name: string, label: string | null, content: () => ReactNode) {
    super({ node: document.createElement(tag) });
    this.node.dataset.region = name;
    if (label) this.node.setAttribute("aria-label", label);
    this.addClass(`region-${name}`);
    createRoot(this.node).render(<Live>{content}</Live>);
  }
}

function Live({ children }: { children: () => ReactNode }) {
  useSyncExternalStore((l) => bench.listen("frame", l), () => version);
  return <>{children()}</>;
}

export function connect(b: Workbench): void {
  bench = b;
  bench.listen("frame", () => version++);
  ui.refresh = () => bench.emit("frame");
}

const keyText = (keys: string) => CommandRegistry.formatKeystroke(keys.split(" "));

export function TitleBar() {
  return (
    <>
      <span className="app">nanopnp</span>
      <span className="muted" aria-hidden="true">·</span>
      <h1 className="proj">Spike project</h1>
      <span className="sp" />
      {DEMO && <Button className="btn small" onPress={() => api.simulateFinish()}>Simulate: run finishes</Button>}
      <Button className="btn small palette-open" onPress={() => void bench.commands.execute("app:palette")} aria-keyshortcuts="Control+K">
        Commands <span className="muted num">Ctrl K</span>
      </Button>
      <Button className="btn small" onPress={() => void bench.commands.execute("app:toggle-theme")} aria-pressed={bench.state.theme() === "dark"}>
        Dark theme
      </Button>
      <Button className="btn small" onPress={() => { ui.keys = true; ui.refresh(); }}>Key bindings</Button>
      <Palette />
      <KeysDialog />
    </>
  );
}

function Palette() {
  const { contains } = useFilter({ sensitivity: "base" });
  const close = () => { ui.palette = false; ui.refresh(); };
  const items = bench.commands.list().filter((c) => c.id !== "app:palette");
  return (
    <ModalOverlay isOpen={ui.palette} onOpenChange={(open) => !open && close()} isDismissable className="overlay">
      <Modal className="modal palette">
        <Dialog aria-label="Commands" className="dialog">
          <Autocomplete filter={contains}>
            <SearchField aria-label="Search commands" autoFocus className="search"><Input placeholder="Type a command" /></SearchField>
            <Menu
              className="palette-list"
              aria-label="Commands"
              items={items}
              disabledKeys={items.filter((c) => !bench.enabled(c.id)).map((c) => c.id)}
              onAction={(id) => { close(); void bench.commands.execute(String(id)); }}
              renderEmptyState={() => <p className="empty">No command matches.</p>}
            >
              {(c) => (
                <MenuItem id={c.id} textValue={`${c.label} ${c.id}`} className="palette-item">
                  <span>{c.label}</span>
                  <span className="muted num">{c.keys[0] ? keyText(c.keys[0]) : c.id}</span>
                </MenuItem>
              )}
            </Menu>
          </Autocomplete>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}

function KeysDialog() {
  const close = () => { ui.keys = false; ui.refresh(); };
  const rows = bench.commands.list().flatMap((c) => c.keys.map((k) => [keyText(k), c.label] as const));
  return (
    <ModalOverlay isOpen={ui.keys} onOpenChange={(open) => !open && close()} isDismissable className="overlay">
      <Modal className="modal">
        <Dialog className="dialog">
          <Heading slot="title">Key bindings</Heading>
          <table className="keys">
            <tbody>
              {[...rows, ["↑ ↓ ← → Home End, a letter", "Results tree: move, fold, unfold"] as const, ["Enter", "Results tree: open a quantity's map"] as const,
                ["← → Home End, Enter", "Tabs of a group: move, show"] as const, ["Delete", "Tabs of a group: close the focused view"] as const,
                ["← → or ↑ ↓", "A split handle: move it"] as const].map(([k, does]) => (
                <tr key={k + does}><th scope="row"><kbd>{k}</kbd></th><td>{does}</td></tr>
              ))}
            </tbody>
          </table>
          <Button className="btn primary" onPress={close} autoFocus>Close</Button>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}

const SUITES = [["Build", [["Molecular", "⬡"], ["Meso", "◎"], ["Continuum", "△"], ["Physics", "∇"]]], ["Use", [["Study", "⧉"], ["Analysis", "∿"]]]] as const;

export function Activity() {
  return (
    <>
      {SUITES.map(([group, suites]) => (
        <div key={group} role="group" aria-labelledby={`suite-${group}`} className="suite-group">
          <span className="grp" id={`suite-${group}`}>{group}</span>
          {suites.map(([name, icon]) =>
            name === "Analysis" ? (
              <Button key={name} className="suite" aria-current="page"><span className="ico" aria-hidden="true">{icon}</span>{name}</Button>
            ) : (
              <Button key={name} className="suite later" aria-describedby="suite-note" onPress={() => { bench.lastEvent = `${name} is not part of this spike`; ui.refresh(); }}>
                <span className="ico" aria-hidden="true">{icon}</span>{name}
              </Button>
            ),
          )}
        </div>
      ))}
      <span id="suite-note" className="vh">Not part of this spike</span>
    </>
  );
}

function Row({ label, note, noteClass }: { label: string; note?: string; noteClass?: string }) {
  return (
    <TreeItemContent>
      {({ hasChildItems }) => (
        <>
          {hasChildItems ? <Button slot="chevron" className="chevron" aria-label={`Unfold ${label}`}><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 4l4 4-4 4" /></svg></Button> : <span className="chevron" />}
          <span className="label">{label}</span>
          {note && <span className={`note ${noteClass ?? ""}`}>{note}</span>}
        </>
      )}
    </TreeItemContent>
  );
}

export function ResultsTree() {
  const [expanded, setExpanded] = useState<string[]>(() => saved.expanded);
  const projects = bench.tree.projects;
  const disabled = projects.flatMap((p) => p.runs.filter((r) => r.status === "running").flatMap((r) => r.quantities.map((q) => `${r.id}:${q.id}`)));
  const act = (key: Key) => {
    const [run, quantity] = String(key).split(":");
    if (quantity) void bench.commands.execute("fields:open-map", { run, quantity }).catch(() => {});
  };
  return (
    <>
      <h2 className="rail-head">Results</h2>
      <Tree
        aria-label="Results"
        className="tree"
        selectionMode="single"
        selectionBehavior="replace"
        selectedKeys={bench.state.selection() ? [bench.state.selection()!] : []}
        onSelectionChange={(keys) => keys !== "all" && bench.select(keys.size ? String([...keys][0]) : null)}
        expandedKeys={expanded}
        onExpandedChange={(keys) => { const list = [...keys].map(String); setExpanded(list); saved.expanded = list; bench.save(); }}
        disabledKeys={disabled}
        onAction={act}
        renderEmptyState={() => <p className="empty">Loading results…</p>}
      >
        {projects.map((project) => (
          <TreeItem key={project.id} id={project.id} textValue={project.label}>
            <Row label={project.label} note={`${project.runs.length} runs`} />
            {project.runs.map((run) => (
              <TreeItem key={run.id} id={run.id} textValue={run.label}>
                <Row label={run.label} note={run.status} noteClass={run.status} />
                {run.quantities.map((q) => (
                  <TreeItem key={q.id} id={`${run.id}:${q.id}`} textValue={q.label}>
                    <Row label={q.label} note={run.status === "running" ? "unavailable" : q.unit} />
                  </TreeItem>
                ))}
              </TreeItem>
            ))}
          </TreeItem>
        ))}
      </Tree>
    </>
  );
}

export function Properties() {
  const view = bench.views.active();
  const viewCommands = [...bench.meta].filter(([id, m]) => m.group === "view" && bench.enabled(id));
  return (
    <>
      <h2 className="pane-head">Properties</h2>
      {!view ? (
        <p className="empty">No active view. Select a quantity in the results tree and press Enter.</p>
      ) : (
        <div className="props">
          <dl className="facts">
            <dt>Run</dt><dd>{bench.runLabel(view.run)}</dd>
            <dt>Quantity</dt><dd>{bench.quantityLabel(view.quantity)}</dd>
            <dt>View</dt><dd className="num">{view.kind}</dd>
          </dl>
          <NumberField
            key={view.run}
            className="field cut-z"
            defaultValue={bench.state.cut(view.run)}
            onChange={(z) => Number.isFinite(z) && z !== bench.state.cut(view.run) && bench.state.setCut(view.run, z)}
            minValue={-10}
            maxValue={10}
            step={0.1}
            formatOptions={{ maximumFractionDigits: 3 }}
          >
            <Label>Cut position z (nm)</Label>
            <Group className="number">
              <Button slot="decrement" aria-label="Lower z">−</Button>
              <Input />
              <Button slot="increment" aria-label="Raise z">+</Button>
            </Group>
          </NumberField>
          <div className="actions" role="group" aria-label="View commands">
            {viewCommands.map(([id, m]) => (
              <Button key={id} className="btn small" onPress={() => void bench.commands.execute(id)}>{m.label}</Button>
            ))}
          </div>
        </div>
      )}
    </>
  );
}

export function Bottom() {
  const [open, setOpen] = useState(false);
  const running = Object.values(bench.runs()).filter((s) => s === "running").length;
  return (
    <div className="qrow">
      <b>Queue</b>
      <span className={running ? "info" : "ok"}>{running ? `${running} running` : "Nothing running"}</span>
      <span className="muted event" aria-live="polite">{bench.lastEvent}</span>
      <Button className="btn small" aria-expanded={open} onPress={() => setOpen(!open)}>{open ? "Hide runs" : "Show runs"}</Button>
      {open && (
        <ul className="runs-list">
          {Object.entries(bench.runs()).map(([id, s]) => <li key={id}><span className="num">{id}</span> <span className={s === "running" ? "info" : "ok"}>{s}</span></li>)}
        </ul>
      )}
    </div>
  );
}
