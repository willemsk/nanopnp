// The map's strip of tools: the modes, those its marks take, and the zoom's.

import { isPinned } from "../cameras";
import { type StripTool, strip } from "../chrome";
import { act, clearMarks, link, pressTool, savePicture } from "./acts";
import { ZOOM_STEP } from "./gestures";
import type { MapState } from "./state";

const holdTools = (on: MapState): void => {
  for (const each of on.markTools()) on.tools?.hold(`marks:${each.id}`, each.held ?? null);
};

export const refreshStrip = (on: MapState): void => {
  const writes = on.marks?.writes ?? {};
  const given = on.markTools();
  const key = `${Boolean(writes.probe)}${Boolean(writes.cut)}${on.movesMarks(writes)}${Boolean(writes.clear)}${JSON.stringify(
    given.map(({ id, label, icon }) => [id, label, icon]),
  )}`;
  if (key === on.stripKey && on.tools !== null) {
    holdTools(on);
    return;
  }
  on.stripKey = key;
  // A strip drawn again keeps the focus on the tool it was on.
  const focusedTool = on.top.contains(document.activeElement)
    ? (document.activeElement as HTMLElement | null)?.dataset.tool
    : undefined;
  // The pan's mode moves the map by a click as well as a drag, and the zoom's buttons by single
  // presses: a pointer that cannot drag or wheel still pans and zooms (WCAG 2.2 2.5.7).
  const listed: StripTool[] = [
    {
      id: "pan",
      icon: "pan",
      label: "Pan",
      hint: "a drag moves the map, a click centres it there",
      pressed: on.tool === "pan",
      run: () => on.setTool("pan"),
    },
  ];
  if (writes.probe)
    listed.push({
      id: "probe",
      icon: "probe",
      label: "Probe",
      keys: "P",
      hint: "a click places one",
      pressed: on.tool === "probe",
      run: () => on.setTool("probe"),
    });
  if (writes.cut)
    listed.push({
      id: "cut",
      icon: "cut",
      label: "Cut",
      keys: "C",
      hint: "a click places one along z",
      pressed: on.tool === "cut",
      run: () => on.setTool("cut"),
    });
  listed.push({
    id: "ruler",
    icon: "ruler",
    label: "Ruler",
    keys: "R",
    hint: "two clicks measure the distance between them",
    pressed: on.tool === "ruler",
    run: () => on.setTool("ruler"),
  });
  if (on.movesMarks(writes))
    listed.push({
      id: "move",
      icon: "move",
      label: "Move",
      keys: "M",
      hint: "the next click moves the chosen mark there",
      pressed: on.tool === "move",
      disabled: on.chosen === null || on.chosen.kind === "pick",
      run: () => act(on, { kind: "move" }),
    });
  // The marks' tools, as an outline's vertex tools, stand after *Move* as icons alone (WB-128).
  for (const [index, each] of given.entries())
    listed.push({
      id: `marks:${each.id}`,
      icon: each.icon,
      label: each.label,
      held: each.held ?? null,
      separator: index === 0,
      run: () => pressTool(on, each.id),
    });
  if (writes.clear)
    listed.push({
      id: "clear",
      icon: "clear",
      label: "Clear marks",
      hint: "removes the marks placed on the map",
      run: () => clearMarks(on),
    });
  const centre = (): [number, number] => [on.at.plot.width / 2, on.at.plot.height / 2];
  listed.push(
    { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => on.zoomAbout(ZOOM_STEP, ...centre()) },
    {
      id: "zoom-out",
      icon: "zoom-out",
      label: "Zoom out",
      keys: "−",
      run: () => on.zoomAbout(1 / ZOOM_STEP, ...centre()),
    },
    { id: "fit", icon: "fit", label: "Fit", keys: "0", run: () => act(on, { kind: "fit" }) },
    {
      id: "link",
      icon: "link",
      label: "Link",
      hint: "linked maps share one view",
      pressed: isPinned(on.context.id),
      run: () => link(on, !isPinned(on.context.id)),
    },
    {
      id: "save-png",
      icon: "save-png",
      label: "Save PNG",
      hint: "a picture of the map on white, at twice its size",
      run: () => void savePicture(on),
    },
  );
  on.tools = strip("Map tools", listed);
  on.command();
  on.tools.enable(!on.blank);
  on.top.replaceChildren(on.tools.element, on.chooser.element, on.places.element);
  if (focusedTool !== undefined) on.top.querySelector<HTMLElement>(`[data-tool="${focusedTool}"]`)?.focus();
};
