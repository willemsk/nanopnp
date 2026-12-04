// The workspace: Dockview's groups and tabs, the three kinds of view, and the commands the keyboard and
// the properties panel call. Dockview's own key bindings ship only in dockview-enterprise, so the
// commands below drive its free API.

import { useEffect, useId, useRef, useState } from "react";
import { DockviewReact, type DockviewApi, type IDockviewPanelProps, type IDockviewPanelHeaderProps, type DockviewReadyEvent } from "dockview-react";
import { Cell, Column, Row, Table, TableBody, TableHeader } from "react-aria-components";
import { api, type CutData, type MapData } from "./shared/api";
import { plotCut, plotMap, purgePlot, resizePlot } from "./shared/plots";
import { count, mapSettings, mounts, quantityLabel, revs, runLabel, store, update, useStore } from "./store";

type Kind = "map" | "cut" | "table";
interface Params { run: string; quantity: string }
const KIND_LABEL: Record<Kind, string> = { map: "Map", cut: "Cut line", table: "Table" };

let dock: DockviewApi | null = null;
export const dockApi = () => dock;

/** The element that holds a Plotly drawing: counted once when created, resized with its box. */
function usePlotBox(id: string) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const element = ref.current!;
    count(mounts, id);
    const observer = new ResizeObserver(() => revs[id] && resizePlot(element));
    observer.observe(element);
    return () => (observer.disconnect(), purgePlot(element));
  }, [id]);
  return ref;
}

function Frame({ id, params, children }: { id: string; params: Params; children: React.ReactNode }) {
  const z = useStore().cut[params.run] ?? 0;
  return (
    <section className="view" aria-label={id}>
      <header className="view-bar">
        <code>{id}</code>
        <span className="run">{runLabel(params.run)}</span>
        <span className="num">z = {z.toFixed(2)} nm</span>
      </header>
      {children}
    </section>
  );
}

function MapView({ api: panel, params }: IDockviewPanelProps<Params>) {
  const id = panel.id, ref = usePlotBox(id), s = useStore();
  const z = s.cut[params.run] ?? 0, { scale, contours } = mapSettings(id);
  const [data, setData] = useState<MapData | null>(null);
  useEffect(() => void api.map(params.run, params.quantity).then(setData), [params.run, params.quantity]);
  useEffect(() => {
    if (!data) return;
    // A fresh outer array makes Plotly.react recompute: with the same z arrays and only the cut line
    // moved, Plotly 4.3.1 throws in the contour trace's redraw ("reading 'z'").
    plotMap(ref.current!, data, { scale, contours, cutZ: z, label: quantityLabel(params.quantity) }).then(() => count(revs, id));
  }, [data, scale, contours, z, s.theme]);
  return <Frame id={id} params={params}><div className="plot" ref={ref} role="img" aria-label={`Map of ${quantityLabel(params.quantity)} over r and z, cut at z = ${z} nm`} /></Frame>;
}

function CutView({ api: panel, params }: IDockviewPanelProps<Params>) {
  const id = panel.id, ref = usePlotBox(id), s = useStore();
  const z = s.cut[params.run] ?? 0;
  useEffect(() => {
    let live = true;
    api.cut(params.run, params.quantity, z).then(async (data) => {
      if (!live) return;
      await plotCut(ref.current!, data, quantityLabel(params.quantity));
      count(revs, id);
    });
    return () => void (live = false);
  }, [z, s.theme]);
  return <Frame id={id} params={params}><div className="plot" ref={ref} role="img" aria-label={`${quantityLabel(params.quantity)} along r at z = ${z} nm`} /></Frame>;
}

function TableView({ api: panel, params }: IDockviewPanelProps<Params>) {
  const id = panel.id, caption = useId();
  const z = useStore().cut[params.run] ?? 0;
  const [cut, setCut] = useState<CutData | null>(null);
  useEffect(() => void count(mounts, id), [id]);
  useEffect(() => {
    let live = true;
    api.cut(params.run, params.quantity, z).then((data) => live && setCut(data));
    return () => void (live = false);
  }, [z]);
  useEffect(() => void (cut && count(revs, id)), [cut]);
  const rows = cut ? Array.from({ length: 20 }, (_, k) => Math.round((k * (cut.r.length - 1)) / 19)) : [];
  return (
    <Frame id={id} params={params}>
      <div className="table-box">
        <p id={caption} className="caption">
          {quantityLabel(params.quantity)} along the cut at z = {cut?.z ?? z} nm: 20 evenly spaced rows.
        </p>
        <Table aria-labelledby={caption}>
          <TableHeader>
            <Column isRowHeader>r (nm)</Column>
            <Column>{quantityLabel(params.quantity)} ({cut?.unit})</Column>
          </TableHeader>
          <TableBody items={rows.map((i) => ({ id: i }))}>
            {({ id: i }) => (
              <Row>
                <Cell>{cut!.r[i].toFixed(3)}</Cell>
                <Cell>{cut!.values[i].toPrecision(5)}</Cell>
              </Row>
            )}
          </TableBody>
        </Table>
      </div>
    </Frame>
  );
}

/** Dockview's own tab nests a role="button" in the role="tab" (axe: nested-interactive). This one
 *  keeps the close cross for the mouse only; the keyboard closes with Delete on the tab. */
function Tab({ api: panel }: IDockviewPanelHeaderProps) {
  return (
    <span className="tab">
      {panel.title}
      <span className="tab-close" aria-hidden="true" title="Close (Delete)" onPointerDown={(e) => e.preventDefault()} onClick={() => panel.close()}>×</span>
    </span>
  );
}

function Empty() {
  return <p className="empty">No view is open. Choose a quantity in the results tree and press Enter.</p>;
}

const components = { map: MapView, cut: CutView, table: TableView };

function onReady({ api: ready }: DockviewReadyEvent): void {
  dock = ready;
  try { if (store.layout) ready.fromJSON(store.layout); } catch { ready.clear(); }
  const sync = () => update({ layout: ready.toJSON(), activeView: ready.activePanel?.id ?? null });
  ready.onDidLayoutChange(sync);
  ready.onDidActivePanelChange(sync);
  sync();
}

export function Workspace() {
  return (
    <DockviewReact
      components={components}
      watermarkComponent={Empty}
      defaultTabComponent={Tab}
      onReady={onReady}
      defaultRenderer="always"
      disableFloatingGroups
      theme={{ name: "nanopnp", className: "dv-nanopnp" }}
    />
  );
}

// Commands. Each keeps focus on a visible element: if it was in the workspace, or was lost, it goes to
// the active tab.

const activeTab = () => dock?.activeGroup?.element.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]');

export function focusWorkspace(): void {
  activeTab()?.focus();
}

function command(change: (api: DockviewApi) => void): () => void {
  return () => {
    if (!dock) return;
    const region = document.querySelector("[data-region=workspace]");
    const inside = region?.contains(document.activeElement);
    change(dock);
    requestAnimationFrame(() => {
      if (inside || document.activeElement === document.body) focusWorkspace();
    });
  };
}

export function openView(kind: Kind, run: string, quantity: string): void {
  if (!dock) return;
  const id = `${kind}:${run}:${quantity}`;
  const open = dock.getPanel(id);
  if (open) return open.api.setActive();
  dock.addPanel({
    id, component: kind, params: { run, quantity }, title: `${KIND_LABEL[kind]} · ${quantityLabel(quantity)}`,
    position: dock.activeGroup ? { referenceGroup: dock.activeGroup, direction: "within" } : undefined,
  });
}

/** Opens a view of another kind for the active view's run and quantity. */
export const openSibling = (kind: Kind) => () => {
  const [, run, quantity] = store.activeView?.split(":") ?? [];
  if (run) openView(kind, run, quantity);
};

export const split = (position: "right" | "bottom") =>
  command((api) => api.activePanel && api.activePanel.group.panels.length > 1 && api.activePanel.api.moveTo({ group: api.activePanel.group, position }));

export const moveToNextGroup = command((api) => {
  const panel = api.activePanel, groups = api.groups;
  if (!panel || groups.length < 2) return;
  panel.api.moveTo({ group: groups[(groups.indexOf(panel.group) + 1) % groups.length], position: "center" });
});

export const resize = (by: number) =>
  command((api) => {
    const group = api.activeGroup;
    group?.api.setSize({ width: group.api.width + by, height: group.api.height + by });
  });

export const closeView = command((api) => api.activePanel?.api.close());

export const switchTab = (step: number) =>
  command((api) => {
    const group = api.activeGroup;
    if (!group?.activePanel) return;
    const panels = group.panels;
    panels[(panels.indexOf(group.activePanel) + step + panels.length) % panels.length].api.setActive();
  });

export const focusGroup = (step: number) => () => {
  if (!dock?.activeGroup) return;
  const groups = dock.groups;
  groups[(groups.indexOf(dock.activeGroup) + step + groups.length) % groups.length].api.setActive();
  requestAnimationFrame(focusWorkspace);
};

/** What window.__spike reports about the workspace. */
export function groupsNow() {
  return (dock?.groups ?? []).map((group) => {
    const box = group.element.getBoundingClientRect();
    return { id: group.id, views: group.panels.map((p) => p.id), active: group.activePanel?.id ?? null, box: [box.x, box.y, box.width, box.height] };
  });
}
