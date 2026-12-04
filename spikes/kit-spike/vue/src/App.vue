<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { Dark, type QInput, type QToggle } from "quasar";
import { matKeyboard } from "@quasar/extras/material-icons";
import { DockviewVue, themeLight, type DockviewApi, type DockviewReadyEvent } from "dockview-vue";
import { api, DEMO, type Tree } from "./shared/api";
import { SCALES } from "./shared/plots";
import PlotView from "./PlotView.vue";
import TableView from "./TableView.vue";
import { activeView, applyTheme, labels, mapOf, mounts, parseView, revs, saved, zOf, type Kind } from "./store";

const tree = ref<Tree>();
const help = ref(false);
const ready = ref(false);
const zInput = ref<QInput>(), zText = ref(""), zError = ref(false);
const themeToggle = ref<QToggle>();
let dock: DockviewApi | undefined;

const nodes = computed(() =>
  (tree.value?.projects ?? []).map((p) => ({
    id: p.id, label: p.label,
    children: p.runs.map((r) => ({
      id: r.id, label: r.label, status: r.status,
      children: r.quantities.map((q) => ({
        id: `${r.id}:${q.id}`, label: q.label, unit: q.unit, disabled: r.status === "running",
        handler: () => openView("map", r.id, q.id),
      })),
    })),
  })),
);
const active = computed(() => (activeView.value ? parseView(activeView.value) : null));

// The workspace commands, by keyboard here and by mouse through Dockview's own tabs and sashes.
function openView(kind: Kind, run: string, quantity: string) {
  const id = `${kind}:${run}:${quantity}`;
  const open = dock?.getPanel(id);
  if (open) return open.api.setActive();
  dock?.addPanel({ id, component: kind, title: id, params: { run, quantity }, position: dock.activeGroup ? { referenceGroup: dock.activeGroup } : undefined });
}
const openFromActive = (kind: Kind) => active.value && openView(kind, active.value.run, active.value.quantity);
function split(direction: "right" | "below") {
  const panel = dock?.activePanel;
  if (panel && panel.group.panels.length > 1) panel.api.moveTo({ group: dock!.addGroup({ referenceGroup: panel.group, direction }) });
}
function moveToNextGroup() {
  const panel = dock?.activePanel, groups = dock?.groups ?? [];
  if (!panel || groups.length < 2) return;
  panel.api.moveTo({ group: groups[(groups.indexOf(panel.group) + 1) % groups.length], position: "center" });
}
function resize(by: number) {
  const group = dock?.activeGroup;
  group?.api.setSize({ width: group.api.width + by, height: group.api.height + by });
}
function cycleGroup(step: number) {
  const groups = dock?.groups ?? [], at = dock?.activeGroup ? groups.indexOf(dock.activeGroup) : -1;
  if (groups.length) groups[(at + step + groups.length) % groups.length].api.setActive();
  focusActiveTab();
}
const activeTab = () => dock?.activeGroup?.element.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]');
const focusActiveTab = () => activeTab()?.focus();
function toggleTheme() {
  saved.theme = saved.theme === "dark" ? "light" : "dark";
  applyTheme();
  Dark.set(saved.theme === "dark");
}

const BINDINGS: [string, string, () => unknown][] = [
  ["Alt+Digit1", "Focus the results tree", () => document.querySelector<HTMLElement>('[role="treeitem"][tabindex="0"]')?.focus()],
  ["Alt+Digit2", "Focus the active view's tab", focusActiveTab],
  ["Alt+Digit3", "Focus the cut position", () => (zInput.value?.focus(), zInput.value?.select())],
  ["Alt+KeyC", "Open the cut line of the active view", () => openFromActive("cut")],
  ["Alt+KeyT", "Open the table of the active view", () => openFromActive("table")],
  ["Alt+KeyW", "Close the active view", () => dock?.activePanel?.api.close()],
  ["Alt+Shift+ArrowRight", "Move the active view to a new group on the right", () => split("right")],
  ["Alt+Shift+ArrowDown", "Move the active view to a new group below", () => split("below")],
  ["Alt+Shift+KeyM", "Move the active view to the next group", moveToNextGroup],
  ["Alt+Equal", "Make the active group larger", () => resize(32)],
  ["Alt+Minus", "Make the active group smaller", () => resize(-32)],
  ["F6", "Focus the next group", () => cycleGroup(1)],
  ["Shift+F6", "Focus the previous group", () => cycleGroup(-1)],
  ["Alt+Shift+KeyD", "Switch between the light and dark theme", toggleTheme],
];
const KEYS = new Map(BINDINGS.map(([keys, , run]) => [keys, run]));
const shown = (keys: string) => keys.replace(/Digit|Key|Arrow/g, "").replace("Equal", "=").replace("Minus", "−");
const LIBRARY_KEYS: [string, string][] = [
  ["↑ ↓ Home End", "Results tree: move; → opens a branch, ← closes it"],
  ["Enter", "Results tree: open the quantity's map, or show it"],
  ["← → Home End, Enter", "Tabs: move along a group's tabs, then show one"],
  ["Delete", "Tabs: close the focused view"],
];

function onKey(event: KeyboardEvent) {
  const keys = [event.ctrlKey && "Ctrl", event.altKey && "Alt", event.shiftKey && "Shift", event.code].filter(Boolean).join("+");
  const run = KEYS.get(keys);
  if (!run) return;
  event.preventDefault();
  event.stopPropagation();
  run();
  // A moved or closed tab takes DOM focus with it: put it back on something visible.
  if (!document.activeElement || document.activeElement === document.body) activeTab() ? focusActiveTab() : themeToggle.value?.$el.focus();
}

function onReady(event: DockviewReadyEvent) {
  dock = event.api;
  if (saved.layout) {
    try {
      dock.fromJSON(saved.layout as Parameters<DockviewApi["fromJSON"]>[0]);
    } catch {
      dock.clear(); // a layout this version cannot read: start empty
    }
  }
  activeView.value = dock.activePanel?.id ?? null;
  dock.onDidActivePanelChange(({ panel }) => (activeView.value = panel?.id ?? null));
  dock.onDidLayoutChange(() => (saved.layout = dock!.toJSON()));
  ready.value = true;
}

// The properties of the active view.
watch([activeView, () => active.value && zOf(active.value.run)], () => {
  zText.value = active.value ? String(zOf(active.value.run)) : "";
  zError.value = false;
});
function commitZ() {
  const text = String(zText.value).trim(), z = Number(text);
  zError.value = text === "" || !(z >= -10 && z <= 10);
  if (!zError.value && active.value) saved.cut[active.value.run] = z;
}
function setMap(change: object) {
  if (activeView.value) saved.maps[activeView.value] = { ...mapOf(activeView.value), ...change };
}

onMounted(async () => {
  applyTheme();
  Dark.set(saved.theme === "dark");
  window.addEventListener("keydown", onKey, true); // before the tree and tabs take arrow keys
  tree.value = await api.tree();
  for (const q of tree.value.projects[0].runs[0].quantities) labels[q.id] = q.label;
  api.onRunFinished((id) => tree.value?.projects.flatMap((p) => p.runs).filter((r) => r.id === id).forEach((r) => (r.status = "solved")));
});

const groups = () =>
  (dock?.groups ?? []).map((g) => {
    const { x, y, width, height } = g.element.getBoundingClientRect();
    return { id: g.id, views: g.panels.map((p) => p.id), active: g.activePanel?.id ?? null, box: [x, y, width, height] };
  });
const runs = () => Object.fromEntries((tree.value?.projects ?? []).flatMap((p) => p.runs.map((r) => [r.id, r.status])));
Object.defineProperty(window, "__spike", {
  value: {
    get ready() { return ready.value; },
    state: () => ({ theme: saved.theme, selection: saved.selected, activeView: activeView.value, groups: groups(), cut: { ...saved.cut }, runs: runs(), mounts: { ...mounts }, revs: { ...revs } }),
  },
});
</script>

<template>
  <div class="shell">
    <header data-region="header" class="region header">
      <h1 class="title">nanopnp <span>Results workspace</span></h1>
      <q-space />
      <q-btn v-if="DEMO" outline dense no-caps class="btn" label="Simulate: run finishes" @click="api.simulateFinish()" />
      <q-btn flat dense no-caps class="btn" :icon="matKeyboard" label="Keyboard shortcuts" @click="help = true" />
      <q-toggle ref="themeToggle" dense :model-value="saved.theme === 'dark'" label="Dark theme" @update:model-value="toggleTheme" />
    </header>

    <aside data-region="tree" class="region side" aria-labelledby="tree-title">
      <h2 id="tree-title" class="heading">Results</h2>
      <q-tree v-model:selected="saved.selected" v-model:expanded="saved.expanded" :nodes="nodes" node-key="id" dense no-connectors no-selection-unset no-transition aria-label="Results" class="tree">
        <template #default-header="{ node }">
          <span class="node">{{ node.label }}</span>
          <span v-if="node.unit" class="meta">{{ node.disabled ? "unavailable" : node.unit }}</span>
          <template v-else-if="node.status">
            <span class="meta mono">{{ node.id }}</span>
            <span :class="['status', node.status]"><span aria-hidden="true">{{ node.status === "running" ? "●" : "✓" }}</span> {{ node.status }}</span>
          </template>
        </template>
      </q-tree>
    </aside>

    <main data-region="workspace" class="region workspace" aria-label="Workspace">
      <DockviewVue v-if="tree" class="dock" default-renderer="always" :theme="themeLight" @ready="onReady">
        <template #panel-map="{ params }"><PlotView :id="`map:${params.run}:${params.quantity}`" kind="map" :run="params.run" :quantity="params.quantity" /></template>
        <template #panel-cut="{ params }"><PlotView :id="`cut:${params.run}:${params.quantity}`" kind="cut" :run="params.run" :quantity="params.quantity" /></template>
        <template #panel-table="{ params }"><TableView :id="`table:${params.run}:${params.quantity}`" :run="params.run" :quantity="params.quantity" /></template>
        <template #defaultTab="{ api: tab }">
          <span class="tab-title">{{ tab.title }}</span>
          <!-- Pointer only: a button inside role="tab" is nested-interactive; the keyboard closes with Delete or Alt+W. -->
          <span class="tab-close" aria-hidden="true" title="Close" @pointerdown.stop @click.stop="tab.close()">×</span>
        </template>
        <template #watermark><p class="empty">Open a quantity from the results tree: select it and press Enter.</p></template>
      </DockviewVue>
    </main>

    <aside data-region="properties" class="region side" aria-labelledby="props-title">
      <h2 id="props-title" class="heading">Properties</h2>
      <p v-if="!active" class="empty">No view is active.</p>
      <div v-else class="props">
        <dl class="facts">
          <dt>View</dt><dd class="mono">{{ activeView }}</dd>
          <dt>Run</dt><dd class="mono">{{ active.run }}</dd>
          <dt>Quantity</dt><dd>{{ labels[active.quantity] }}</dd>
        </dl>
        <label for="cut-z" class="label">Cut position z (nm)</label>
        <q-input ref="zInput" v-model="zText" for="cut-z" type="number" min="-10" max="10" step="0.1" borderless dense hide-bottom-space class="field"
          :error="zError" error-message="A number from −10 to 10" hint="Enter commits; −10 to 10" @keydown.enter="commitZ" />
        <template v-if="active.kind === 'map'">
          <span class="label" aria-hidden="true">Colour scale</span>
          <q-select :model-value="mapOf(activeView!).scale" :options="SCALES" label="Colour scale" borderless dense options-dense class="field"
            @update:model-value="(scale) => setMap({ scale })" />
          <q-toggle dense :model-value="mapOf(activeView!).contours" label="Contours" @update:model-value="(contours) => setMap({ contours })" />
        </template>
        <div class="actions">
          <q-btn outline dense no-caps class="btn" label="Open cut line" @click="openFromActive('cut')" />
          <q-btn outline dense no-caps class="btn" label="Open table" @click="openFromActive('table')" />
        </div>
      </div>
    </aside>

    <q-dialog v-model="help" aria-labelledby="help-title">
      <q-card class="help">
        <h2 id="help-title" class="heading">Keyboard shortcuts</h2>
        <q-markup-table dense flat square separator="horizontal">
          <tbody>
            <tr v-for="[keys, what] in BINDINGS" :key="keys"><td><kbd>{{ shown(keys) }}</kbd></td><td>{{ what }}</td></tr>
            <tr v-for="[keys, what] in LIBRARY_KEYS" :key="keys"><td><kbd>{{ keys }}</kbd></td><td>{{ what }}</td></tr>
          </tbody>
        </q-markup-table>
        <div class="actions"><q-btn v-close-popup outline dense no-caps class="btn" label="Close" /></div>
      </q-card>
    </q-dialog>
  </div>
</template>
