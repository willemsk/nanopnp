// The window's picture: the page copied by SnapDOM, each WebGL canvas that keeps no drawing buffer, which the copy
// would read blank, replaced by the drawing its view gave, read in the same task as it was drawn. SnapDOM loads at the
// first picture.

import type { SnapdomPlugin } from "@zumer/snapdom";
import { workspace } from "./workspace";

const SCROLLS = new Set(["auto", "scroll"]);

// Whether a box that scrolls shows no bar beside its content: its bars are hidden or drawn over it, and take no room.
function barless(node: HTMLElement): boolean {
  const style = getComputedStyle(node);
  if (!SCROLLS.has(style.overflowX) && !SCROLLS.has(style.overflowY)) return false;
  const across =
    node.offsetWidth - node.clientWidth - parseFloat(style.borderLeftWidth) - parseFloat(style.borderRightWidth);
  const down =
    node.offsetHeight - node.clientHeight - parseFloat(style.borderTopWidth) - parseFloat(style.borderBottomWidth);
  // Below 2 px is the rounding of the four lengths; the thinnest bar is wider.
  return across < 2 && down < 2;
}

// The copy is an image, where the browser draws classic bars: they cover what the screen shows and narrow the box.
const bars: SnapdomPlugin = {
  name: "nanopnp-bars",
  afterClone({ nodeMap }) {
    if (!(nodeMap instanceof Map)) return;
    for (const [copy, node] of nodeMap)
      if (copy instanceof HTMLElement && node instanceof HTMLElement && barless(node))
        copy.style.scrollbarWidth = "none";
  },
};

/** A picture of the window as shown, a PNG at the screen's pixels per CSS pixel. */
export async function picture(): Promise<Blob> {
  const { snapdom } = await import("@zumer/snapdom");
  const drawn = new Map<HTMLCanvasElement, string>();
  for (const { canvas, image } of workspace.drawings()) drawn.set(canvas, image);
  const swap = {
    name: "nanopnp-drawings",
    resolveNode(node: Element): Node | undefined {
      const image = node instanceof HTMLCanvasElement ? drawn.get(node) : undefined;
      if (image === undefined) return undefined;
      const copy = document.createElement("img");
      copy.src = image;
      return copy;
    },
  };
  return snapdom.toBlob(document.body, {
    format: "png",
    dpr: window.devicePixelRatio || 1,
    // The part of the page the window shows: a stacked frame scrolls, and its body is taller than the window.
    clip: "viewport",
    plugins: [swap, bars],
  });
}
