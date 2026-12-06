// The seam between a map and what draws it (WP8.02's D2): MapView holds one MapRenderer and knows no
// route's drawing. Plotly's three routes are PlotlyRenderer (routes.ts), their drawing unchanged;
// `canvas` and `vtk` draw the corner triangles themselves with the furniture around them.

import { CanvasRenderer } from "./canvas-route";
import { VtkRenderer } from "./vtk-route";
import { PlotlyRenderer, type MapLook, type Marks, type Prepared, type Range, type Route } from "./routes";

export interface MapRenderer {
  /** Draw the whole map. Resolves once it is drawn. */
  draw(p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void>;
  /** Move the view to a range, without drawing the layers again where the route can. */
  move(range: Range): Promise<void>;
  /** Draw the marks alone: the probes and the crosshair. */
  mark(marks: Marks): Promise<void>;
  /** Move the cut's line alone. */
  cut(z: number): Promise<void>;
  /** The range of the last frame painted, after a drag or a wheel too. */
  range(): Range;
  /** The element's box changed. */
  resize(): void;
  /** Take everything the route put on the element away. */
  dispose(): void;
}

export function create(route: Route, element: HTMLElement): MapRenderer {
  switch (route) {
    case "heatmap":
    case "contour":
    case "mesh3d":
      return new PlotlyRenderer(element, route);
    case "canvas":
      return new CanvasRenderer(element);
    case "vtk":
      return new VtkRenderer(element);
  }
}
