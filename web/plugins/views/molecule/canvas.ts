// The molecule's canvas: its rules, its graphics context, which the browser may take back and give again, the waits for
// its events, and its picture as a blob to save.

import type { Stream } from "./molstar";

/**
 * Mol* fills its element, which stands positioned and sized. A scene is one snapshot, so the control
 * that steps through snapshots has nothing to step; Mol*'s logo link takes a focus no ring shows. Mol*'s
 * label of the residue under the pointer stood over the canvas at 1.6:1, named the file by its blob's
 * address and went only as the pointer moved: the readout names that residue instead (WCAG 2.2 1.4.3,
 * 1.4.13). The canvas covers the holder, so the holder's focus ring is drawn over it.
 */
export const RULES = `
.np-views-molecule-holder, .np-views-molecule-viewer { position: absolute; inset: 0; }
.np-views-molecule-holder:focus { outline: none; }
.np-views-molecule-holder:focus-visible::after {
  content: ""; position: absolute; inset: 0; z-index: 10; pointer-events: none;
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-molecule-viewer .msp-viewport-controls,
.np-views-molecule-viewer .msp-state-snapshot-viewport-controls,
.np-views-molecule-viewer .msp-logo,
.np-views-molecule-viewer .msp-logo-link,
.np-views-molecule-viewer .msp-highlight-toast-wrapper { display: none; }
.np-views-molecule-bar { display: flex; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
.np-views-molecule-bar-title { font-weight: 600; }
.np-views-molecule-bar-ramp {
  flex: 0 1 12em; min-width: 4em; height: 10px; border: 1px solid var(--canvas-plot-ink); border-radius: 2px;
}
.np-views-molecule-keys { display: flex; flex-wrap: wrap; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
.np-views-molecule-key { display: inline-flex; align-items: center; gap: 4px; }
.np-views-molecule-swatch {
  width: 10px; height: 10px; border: 1px solid var(--canvas-plot-ink); border-radius: 2px;
}
/* A scene with no structure says so in place of the canvas. */
.np-views-molecule-empty {
  position: absolute; inset: 0; display: grid; place-content: center; place-items: center; padding: var(--pad);
  color: var(--muted); text-align: center; background: var(--panel);
}
.np-views-molecule-empty p { margin: 0; }
.np-views-molecule-empty[hidden] { display: none; }
.np-views-molecule-empty[data-drop] {
  inset: var(--pad); border: 2px dashed var(--line); border-radius: 4px;
}
.np-views-molecule-empty[data-over] {
  border-color: var(--accent); background: color-mix(in srgb, var(--accent) 10%, var(--panel));
}
`;

/** A data address's bytes as a blob, decoded from base64. */
export function blobOf(address: string): Blob {
  const comma = address.indexOf(",");
  const type = address.slice("data:".length, comma).split(";")[0] || "image/png";
  const text = atob(address.slice(comma + 1));
  const bytes = new Uint8Array(text.length);
  for (let k = 0; k < text.length; k += 1) bytes[k] = text.charCodeAt(k);
  return new Blob([bytes], { type });
}

export const once = <T>(stream: Stream<T>, test: (value: T) => boolean): Promise<void> =>
  new Promise((done) => {
    let fired = false;
    const subscription = stream.subscribe((value) => {
      if (fired || !test(value)) return;
      fired = true;
      done();
      setTimeout(() => subscription.unsubscribe(), 0);
    });
  });

export const contextOf = (canvas: HTMLCanvasElement): WebGLRenderingContext | WebGL2RenderingContext | null =>
  canvas.getContext("webgl2") ?? canvas.getContext("webgl");

export const NO_MEMORY = "The browser gave this view no graphics memory. Close another view, then show this one again.";

/** Whether the browser gives a canvas a context now, asked with one that is given back at once. */
export const givesContext = (): boolean => {
  const given = contextOf(document.createElement("canvas"));
  given?.getExtension("WEBGL_lose_context")?.loseContext();
  return given !== null;
};

/** How long a canvas may take to lose its context or to get it back, in ms. */
const CONTEXT_MS = 2000;

/** Wait for an event of a canvas, for `CONTEXT_MS` at most. */
export const heard = (canvas: HTMLCanvasElement, event: string): Promise<void> =>
  new Promise((done) => {
    const over = (): void => {
      clearTimeout(timer);
      canvas.removeEventListener(event, over);
      done();
    };
    const timer = setTimeout(over, CONTEXT_MS);
    canvas.addEventListener(event, over);
  });
