// The frame's icons: Lucide's (ISC; lucide-static, pinned in web/), one per own suite, each the icon of its items'
// kind too, a plugin's own `.svg` read from its folder, and the controls' icons: a form's reset, remove and delete, a branch's add, a row's small actions, a
// tree's chevron, a pane's and an area's menu and the drawer's button, drawn in the text's colour and hidden from
// assistive technology: the button that holds one is named by its label. Only the icons named here are bundled.

import {
  ArrowLeft,
  ArrowUp,
  Atom,
  ChartLine,
  ChartScatter,
  Check,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  CodeXml,
  Copy,
  Crosshair,
  Database,
  Disc,
  Ellipsis,
  FileSpreadsheet,
  FlaskConical,
  GalleryVerticalEnd,
  GitCompare,
  GitFork,
  Hash,
  History,
  Info,
  Keyboard,
  Layers,
  Library,
  Link2,
  MessageSquare,
  NotebookPen,
  PanelLeftOpen,
  Play,
  Plus,
  Repeat,
  Rotate3d,
  RotateCcw,
  Ruler,
  Settings,
  Sigma,
  Spline,
  Square,
  Trash2,
  Triangle,
  TriangleAlert,
  Undo2,
  Unlink,
  Variable,
  X,
} from "lucide-static";
import { useLayoutEffect, useRef, useSyncExternalStore } from "react";

// A map plot group's icon: Lucide's `square` (ISC, lucide-static 1.89.0) with its inside shaded in
// three bands of the text's colour, light at the top and dark at the bottom, COMSOL's heat-map square drawn in one
// colour. The bands lie inside the 2 px stroke, which is drawn over them.
const BANDED_SQUARE = `
<svg
  class="lucide lucide-square np-banded-square"
  xmlns="http://www.w3.org/2000/svg"
  width="24"
  height="24"
  viewBox="0 0 24 24"
  fill="none"
  stroke="currentColor"
  stroke-width="2"
  stroke-linecap="round"
  stroke-linejoin="round"
>
  <rect width="16" height="5.333" x="4" y="4" fill="currentColor" fill-opacity="0.2" stroke="none" />
  <rect width="16" height="5.334" x="4" y="9.333" fill="currentColor" fill-opacity="0.5" stroke="none" />
  <rect width="16" height="5.333" x="4" y="14.667" fill="currentColor" fill-opacity="0.85" stroke="none" />
  <rect width="18" height="18" x="3" y="3" rx="2" />
</svg>
`;

/** The icons the own suites and kinds name, each by its suite's id; a plugin's suite or kind may name them too. */
const OWN_ICONS: Record<string, string> = {
  library: Library,
  molecular: Atom,
  meso: Layers,
  continuum: Triangle,
  physics: Sigma,
  study: FlaskConical,
  analysis: ChartLine,
};

/** The controls' icons, by name: a field's reset, an action's `icon`, and the frame's small actions. */
const CONTROL_ICONS: Record<string, string> = {
  reset: RotateCcw,
  add: Plus,
  remove: X,
  delete: Trash2,
  close: X,
  copy: Copy,
  copied: Check,
  keys: Keyboard,
  unbind: Unlink,
  stop: Square,
  more: Ellipsis,
  drawer: PanelLeftOpen,
  chevron: ChevronRight,
  up: ChevronUp,
  down: ChevronDown,
  python: CodeXml,
  notebook: NotebookPen,
  shared: Link2,
  fork: GitFork,
  info: Info,
  assistant: MessageSquare,
  settings: Settings,
  conversations: History,
  send: ArrowUp,
  undo: Undo2,
  back: ArrowLeft,
};

/** The icons a suite's tree may name for its nodes, by name (WB-54): a node names none of the others. */
const TREE_ICONS: Record<string, string> = {
  data: Database,
  run: Play,
  sweep: Repeat,
  comparison: GitCompare,
  set: GalleryVerticalEnd,
  revolution: Rotate3d,
  dataset: FileSpreadsheet,
  definition: Variable,
  probe: Crosshair,
  cut: Ruler,
  quantity: Hash,
  map: BANDED_SQUARE,
  line: Spline,
  point: ChartScatter,
  global: ChartLine,
  section: Disc,
  warning: TriangleAlert,
};

// A plugin's icons, `plugins/<plugin>/<name>.svg`, by address: each read once, its source kept, null while it is read
// or where it was refused.
const PLUGIN_ICONS = new Map<string, string | null>();
let iconsRead = 0;
const iconListeners = new Set<() => void>();

function readIcon(address: string): void {
  if (PLUGIN_ICONS.has(address)) return;
  PLUGIN_ICONS.set(address, null);
  fetch(new URL(address, document.baseURI))
    .then((response) => (response.ok ? response.text() : Promise.reject(new Error(`it answered ${response.status}`))))
    .then(
      (source) => {
        PLUGIN_ICONS.set(address, source);
        iconsRead += 1;
        for (const listener of [...iconListeners]) listener();
      },
      (error: unknown) => console.warn(`the icon ${address} was not read`, error),
    );
}

// A plugin's icon is drawn, never run: its scripts and handlers go.
function drawnOnly(svg: Element): void {
  for (const script of svg.querySelectorAll("script, foreignObject")) script.remove();
  for (const element of [svg, ...svg.querySelectorAll("*")]) {
    for (const { name } of [...element.attributes]) if (/^on/i.test(name)) element.removeAttribute(name);
  }
}

/**
 * A suite's, a kind's or a control's icon as an element, `size` pixels square; null for a name not listed, or a
 * plugin's `.svg` not read yet, which is read once.
 */
export function iconNode(name: string, size: number): Element | null {
  const own = name.endsWith(".svg");
  if (own) readIcon(name);
  const source = own ? PLUGIN_ICONS.get(name) : (OWN_ICONS[name] ?? CONTROL_ICONS[name] ?? TREE_ICONS[name]);
  if (source == null) return null;
  // Lucide's source is laid out on lines: the spaces between its tags would join the text around the icon.
  const parsed = new DOMParser().parseFromString(
    source.replace(/>\s+</g, "><").trim(),
    "image/svg+xml",
  ).documentElement;
  if (parsed.localName !== "svg") return null;
  const svg = document.importNode(parsed, true);
  if (own) drawnOnly(svg);
  svg.setAttribute("width", String(size));
  svg.setAttribute("height", String(size));
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  return svg;
}

/** A suite's, a kind's or a control's icon, `size` pixels square. */
export function Icon({ name, size, className }: { name: string; size: number; className?: string }) {
  const at = useRef<HTMLSpanElement>(null);
  // A plugin's icon is drawn once it is read.
  const read = useSyncExternalStore(
    (listener) => {
      iconListeners.add(listener);
      return () => void iconListeners.delete(listener);
    },
    () => iconsRead,
  );
  // biome-ignore lint/correctness/useExhaustiveDependencies: an icon read draws the icons not drawn yet again
  useLayoutEffect(() => {
    const svg = iconNode(name, size);
    if (at.current && svg) at.current.replaceChildren(svg);
  }, [name, size, read]);
  return <span ref={at} className={className ?? "np-Icon"} aria-hidden="true" data-icon={name} />;
}
