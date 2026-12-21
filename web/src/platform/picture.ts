// The window's picture: the page copied by SnapDOM, each WebGL canvas that keeps no drawing buffer, which the copy
// would read blank, replaced by the drawing its view gave, read in the same task as it was drawn. SnapDOM loads at the
// first picture.

import { workspace } from "./workspace";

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
    plugins: [swap],
  });
}
