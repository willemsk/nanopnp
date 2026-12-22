// A view's read kept up with its topics: read once mounted, again on each topic its answer names, and once more where
// a topic came while a read was in flight.

import type { Parameters, WorkbenchApi } from "../../src/workbench-api";

/** Why a read or a write failed, in words: a refusal's text, else an error's message. */
export function reasonOf(error: unknown): string {
  if (typeof error === "string") return error;
  if (error && typeof error === "object" && "refusal" in error) {
    const refusal = (error as { refusal: unknown }).refusal;
    if (typeof refusal === "string") return refusal;
  }
  return error instanceof Error ? error.message : "The library did not answer.";
}

/**
 * Read `name` now and on each topic its answer names, `draw` taking each answer; a refused read is said over the view
 * `view`. Returns the function that stops it.
 */
export function follow<T extends { topics: string[] }>(
  workbench: WorkbenchApi,
  view: string,
  name: string,
  parameters: Parameters,
  draw: (read: T) => void,
): () => void {
  let disposed = false;
  let reading = false;
  let again = false;
  let listened = "";
  let stops: (() => void)[] = [];
  const listen = (topics: string[]): void => {
    const key = [...topics].sort().join("\n");
    if (key === listened) return;
    for (const stop of stops) stop();
    listened = key;
    stops = topics.map((topic) => workbench.server.on(topic, () => void read()));
  };
  const read = async (): Promise<void> => {
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      // A write made while the read was in flight, before its topics were listened to, is read too.
      const heard = workbench.server.heard();
      const found = await workbench.server.read<T>(name, parameters);
      if (disposed) return;
      if (listened === "" && workbench.server.heard() !== heard) again = true;
      workbench.views.refused(view, null);
      listen(found.topics);
      draw(found);
    } catch (error) {
      if (!disposed) workbench.views.refused(view, reasonOf(error));
    } finally {
      reading = false;
      if (again && !disposed) {
        again = false;
        void read();
      }
    }
  };
  void read();
  return () => {
    disposed = true;
    for (const stop of stops) stop();
  };
}

/** An element of a class, its text where given. */
export function made<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className: string,
  text?: string,
): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}
