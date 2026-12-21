// Where a comment points, in the workbench's own terms, which a coding session acts on without a source map: the view
// and its probe, the case path of a form's field, the tool row, the region of the frame, and on a field map the point's
// r and z in nm, from the camera the map's probe gives. The element below the frozen picture is found through it.

/** The part of the page's state hook the anchors read. */
export interface StateHook {
  probe(viewId: string): unknown;
  state(): Record<string, unknown>;
}

export const hook = (): StateHook | null => (window as unknown as { __nanopnp?: StateHook }).__nanopnp ?? null;

type Json = Record<string, unknown>;

/** The element of the page under a point of the window, the overlay `above` left out. */
export function below(x: number, y: number, above: Element): Element | null {
  return document.elementsFromPoint(x, y).find((each) => !above.contains(each)) ?? null;
}

const words = (text: string | null | undefined, most = 80): string | null => {
  const said = (text ?? "").replace(/\s+/g, " ").trim();
  return said ? said.slice(0, most) : null;
};

function probed(viewId: string): Json | null {
  try {
    const found = hook()?.probe(viewId);
    return found && typeof found === "object" ? (found as Json) : null;
  } catch {
    return null;
  }
}

// A field map's point: its camera has `centre`, r and z in nm, and `scale`, CSS pixels per nm, over the plot's box.
function mapPoint(probe: Json, x: number, y: number): Json | null {
  const camera = probe.camera as { centre?: [number, number]; scale?: number } | null | undefined;
  const plot = probe.plot as { left: number; top: number; width: number; height: number } | undefined;
  if (!camera?.centre || !camera.scale || !plot) return null;
  if (x < plot.left || x > plot.left + plot.width || y < plot.top || y > plot.top + plot.height) return null;
  const r = camera.centre[0] + (x - (plot.left + plot.width / 2)) / camera.scale;
  const z = camera.centre[1] - (y - (plot.top + plot.height / 2)) / camera.scale;
  const round = (value: number): number => Math.round(value * 1000) / 1000;
  return { r_nm: round(r), z_nm: round(z), shown: probe.shown ?? null };
}

/** The view under an element: a dock view by its id, or a bottom tab's view by its kind. */
export function viewOf(element: Element | null): { id: string | null; kind: string; box: DOMRect } | null {
  const docked = element?.closest<HTMLElement>("[data-view-id]");
  if (docked?.dataset.viewKind) {
    return { id: docked.dataset.viewId ?? null, kind: docked.dataset.viewKind, box: docked.getBoundingClientRect() };
  }
  const bottom = element?.closest<HTMLElement>("[data-bottom-tab]");
  if (bottom?.dataset.viewKind) return { id: null, kind: bottom.dataset.viewKind, box: bottom.getBoundingClientRect() };
  return null;
}

/** Everything the workbench says of the point (x, y), whose element is `element`. */
export function anchor(element: Element | null, x: number, y: number): Json {
  const found: Json = {};
  const view = viewOf(element);
  if (view !== null) {
    const probe = view.id === null ? null : probed(view.id);
    found.view = { id: view.id, kind: view.kind, probe };
    if (view.kind === "views:map" && probe !== null) {
      const point = mapPoint(probe, x, y);
      if (point !== null) found.map = point;
    }
  }
  const field = element?.closest<HTMLElement>("[data-field]")?.dataset.field;
  if (field) found.field = field;
  const row = element?.closest<HTMLElement>("[data-tool-row]")?.dataset.toolRow;
  if (row) found.toolRow = row;
  const region = element?.closest<HTMLElement>("[data-region]")?.dataset.region;
  if (region) found.region = region;
  const item = element?.closest<HTMLElement>("[data-item]")?.dataset.item;
  if (item) found.item = item;
  if (element !== null) {
    const labelled = element.closest<HTMLElement>("[aria-label]");
    found.element = {
      tag: element.tagName.toLowerCase(),
      role: element.getAttribute("role") ?? element.closest("[role]")?.getAttribute("role") ?? null,
      label: words(labelled?.getAttribute("aria-label")) ?? words(element.textContent),
      classes: words(typeof element.className === "string" ? element.className : null, 200),
    };
  }
  return found;
}
