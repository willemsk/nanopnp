// Time the trial's frames: C1, C2, K7 and P2 of WP8.01's protocols table (D6). It reads the page through
// window.__nanopnp alone (D7), so it measures any build that keeps that contract.
//
//   node .claude/scripts/gui/frames.cjs <url> [--marks c1,c2,k7,p2] [--routes heatmap,contour,mesh3d,canvas,vtk]
//        [--route <route>] [--pages 5] [--json]
//   node .claude/scripts/gui/frames.cjs --states <resolved states.json> [--marks c1,c2,k7,p2] [--pages 5] [--json]
//
// C1: per route, five fresh pages; from `fields:open-map` with the route to the first frame after the
// map's first `drawn` whose probe lists four layers.
// C2: per route, one page: a drag of 240 px in 60 pointer moves (on a served map narrower than 300 px, 80 %
// of its width), then 40 wheel steps, in and out by
// turns. A step is sent once the last one shows; its interval runs from the input event to the first
// frame whose shown range differs from the one before it, which is the frame interval with one step a
// frame. A step that changes nothing within 5 s counts as unchanged and is not timed.
// K7: on `--route`, with the map and its cut side by side: 23 cut positions typed in the properties
// pane, each from the committing Enter to the frame after the cut view's next `drawn`.
// P2: the outline beside the map: the vertex nearest the axis pressed and moved 30 steps of 4 px,
// one a step; each from the pointer's move to the frame at which the vertex's drawn marker is within
// 1 px of the pointer.
// K7, C2 and P2 drop their first three samples, per gesture, as warm-up; the lines bind the median and
// the nearest-rank 95th percentile (`percentile`, below). The route chosen is the one passing C1 and C2 with
// the lowest C2 median; `chosen` names it, or null.
//
// The browser: Playwright's Chromium with BROWSER_ARGS (tests/tier1/gui_server.py), or the
// executable NANOPNP_CHROMIUM names with the flags NANOPNP_CHROMIUM_ARGS lists, space-separated, in
// their place. Viewport 1440 x 900. Exits 0 once measured, whether or not a line is met; 1 if a page
// never readies.
//
// With `--states <resolved states.json>` in place of <url> (render_workbench.py --frames), the marks
// are measured on the shared views over the file's `measures` and `views` (WP8.05): C1 from the map's
// open command, on a fresh page each, to the frame after its first draw that lists the file's layers;
// C2 the same drag and wheel on that map, a step changed when the map's camera differs; K7 the cut
// typed in the map's form, its plot beside it, from the Enter to the frame after the plot's next draw;
// P2 the outline map's first vertex dragged, its square within 1 px of the pointer, or, where the
// measures name a `grip`, that grip dragged along z, its bar within 1 px of the pointer along z. A suite's
// served map, `measures.map` and `measures.vertex`, opens by its tool's row: C1 from the row's press. No
// route is chosen.
//
// CommonJS: Playwright is installed globally and found through NODE_PATH.

"use strict";

const { chromium } = require("playwright");

const VIEWPORT = { width: 1440, height: 900 };

const BROWSER_ARGS = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"];
const ROUTES = ["heatmap", "contour", "mesh3d", "canvas", "vtk"];
const RUN = "trial";
const QUANTITY = "potential";
const MAP = `map:${RUN}:${QUANTITY}`;
const CUT = `cut:${RUN}:${QUANTITY}`;
const OUTLINE = `outline:${RUN}:contour`;
const READY_MS = 90000;
const STEP_MS = 5000;
const WARMUP = 3;
const LINES = { c1_ms: 5000, c2_ms: 100, c2_gpu_ms: 33, k7_ms: 200, p2_ms: 100 };

// Nearest rank: the smallest value with at least p of the sample at or below it.
function percentile(values, p) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  return sorted[Math.max(0, Math.ceil(p * sorted.length) - 1)];
}

function summary(values) {
  values = values.filter((v) => v !== null);
  return { count: values.length, median: percentile(values, 0.5), p95: percentile(values, 0.95) };
}

async function gpuOf(page) {
  return page.evaluate(() => {
    const canvas = document.createElement("canvas");
    const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
    if (!gl) return { renderer: null, vendor: null, note: "no WebGL context" };
    const info = gl.getExtension("WEBGL_debug_renderer_info");
    if (!info) return { renderer: null, vendor: null, note: "WEBGL_debug_renderer_info is unavailable" };
    return { renderer: gl.getParameter(info.UNMASKED_RENDERER_WEBGL), vendor: gl.getParameter(info.UNMASKED_VENDOR_WEBGL) };
  });
}

function launchOptions() {
  const options = { args: BROWSER_ARGS };
  if (process.env.NANOPNP_CHROMIUM) {
    options.executablePath = process.env.NANOPNP_CHROMIUM;
    if (process.env.NANOPNP_CHROMIUM_ARGS !== undefined) options.args = process.env.NANOPNP_CHROMIUM_ARGS.split(/\s+/).filter(Boolean);
  }
  return options;
}

async function launch() {
  return chromium.launch(launchOptions());
}

// A fresh page of a context, ready by the contract; its page errors go to `errors`.
async function open(context, url, errors) {
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(String(error).slice(0, 300)));
  await page.goto(url);
  await page.waitForFunction(() => window.__nanopnp && window.__nanopnp.ready === true, null, { timeout: READY_MS });
  return page;
}

const state = (page) => page.evaluate(() => window.__nanopnp.state());
const run = (page, id, args) => page.evaluate(([id, args]) => window.__nanopnp.execute(id, args), [id, args || {}]);

async function until(page, holds, ms = 4000) {
  const deadline = Date.now() + ms;
  for (;;) {
    const s = await state(page);
    try {
      if (holds(s)) return s;
    } catch {
      /* not yet */
    }
    if (Date.now() > deadline) return null;
    await page.waitForTimeout(50);
  }
}

// What every result names: the browser, its renderer and the viewport.
async function machine(browser, page) {
  return { chromium: browser.version(), gpu: await gpuOf(page), viewport: VIEWPORT };
}

const tenth = (x) => (x === null ? null : Math.round(x * 10) / 10);
const counted = (values) => values.slice(WARMUP);
function lined(values, line) {
  const s = summary(values);
  return { count: s.count, median_ms: tenth(s.median), p95_ms: tenth(s.p95), met: s.count > 0 && s.median <= line && s.p95 <= line };
}

// Run in the page: wait for `holds()` to turn true, then for the next frame; resolve with the time
// since `from` (performance.now's clock), or null after `ms`.
function frameAfter(holds, from, ms) {
  return new Promise((resolve) => {
    const deadline = performance.now() + ms;
    const tick = () => {
      if (holds()) return requestAnimationFrame(() => resolve(performance.now() - from));
      if (performance.now() > deadline) return resolve(null);
      requestAnimationFrame(tick);
    };
    tick();
  });
}

// Run in the page: note each input event's time, so that a step is timed from the event itself.
function noteInputs() {
  window.__frames = { last: null };
  for (const type of ["pointermove", "wheel", "keydown"]) {
    window.addEventListener(type, (event) => (window.__frames.last = { type, at: event.timeStamp }), true);
  }
}

async function openMap(page, route) {
  await run(page, "fields:open-map", { run: RUN, quantity: QUANTITY, route });
  return until(page, (s) => (s.revs[MAP] || 0) >= 1 && (s.probes[MAP]?.layers || []).length === 4, 60000);
}

async function c1(browser, url, route, pages, errors) {
  const times = [];
  for (let k = 0; k < pages; k++) {
    const context = await browser.newContext({ viewport: VIEWPORT });
    const page = await open(context, url, errors);
    const ms = await page.evaluate(
      ([route, id, run, quantity, limit, frameAfterText]) => {
        const after = eval(`(${frameAfterText})`);
        const t0 = performance.now();
        window.__nanopnp.execute("fields:open-map", { run, quantity, route });
        const drawn = () => (window.__nanopnp.state().revs[id] || 0) >= 1 && (window.__nanopnp.state().probes[id]?.layers || []).length === 4;
        return after(drawn, t0, limit);
      },
      [route, MAP, RUN, QUANTITY, 60000, frameAfter.toString()],
    );
    times.push(tenth(ms));
    await context.close();
  }
  const good = times.filter((t) => t !== null);
  return { route, pages_ms: times, met: good.length === pages && good.every((t) => t <= LINES.c1_ms) };
}

// One timed step: `send()` makes the input; the page times it from the input event to the first
// frame at which `changed` (run in the page, given the state before) holds.
async function step(page, send, changedText, before) {
  await page.evaluate(() => (window.__frames.last = null));
  await send();
  return page.evaluate(
    ([changedText, before, limit, frameAfterText]) => {
      const after = eval(`(${frameAfterText})`);
      const changed = eval(`(${changedText})`);
      const from = window.__frames.last ? window.__frames.last.at : performance.now();
      return after(() => changed(before), from, limit);
    },
    [changedText, before, STEP_MS, frameAfter.toString()],
  );
}

const rangeOf = (page, id) => page.evaluate((id) => JSON.stringify(window.__nanopnp.state().probes[id]?.range ?? null), id);
const RANGE_CHANGED = `(before) => JSON.stringify(window.__nanopnp.state().probes["${MAP}"]?.range ?? null) !== before`;

async function c2(browser, url, route, errors) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context, url, errors);
  await page.evaluate(noteInputs);
  if (!(await openMap(page, route))) {
    await context.close();
    return { route, drew: false, met: false };
  }
  await page.waitForTimeout(500);
  const box = await page.locator(`[aria-label$="map over r and z"]`).first().boundingBox();
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
  const drag = [], zoom = [];
  let unchanged = 0;
  await page.mouse.move(cx - 120, cy);
  await page.mouse.down();
  for (let i = 1; i <= 60; i++) {
    const before = await rangeOf(page, MAP);
    const ms = await step(page, () => page.mouse.move(cx - 120 + 4 * i, cy), RANGE_CHANGED, before);
    if (ms === null) unchanged++;
    else drag.push(ms);
  }
  await page.mouse.up();
  await page.waitForTimeout(500);
  await page.mouse.move(cx, cy);
  for (let i = 0; i < 40; i++) {
    const before = await rangeOf(page, MAP);
    const ms = await step(page, () => page.mouse.wheel(0, i % 2 ? 120 : -120), RANGE_CHANGED, before);
    if (ms === null) unchanged++;
    else zoom.push(ms);
  }
  const gpu = await gpuOf(page);
  await context.close();
  const pooled = [...counted(drag), ...counted(zoom)];
  const onCard = Boolean(gpu.renderer && /NVIDIA/.test(gpu.renderer) && !/SwiftShader/.test(gpu.renderer));
  const line = onCard ? LINES.c2_gpu_ms : LINES.c2_ms;
  const result = lined(pooled, line);
  return {
    route, drew: true, line_ms: line, unchanged, ...result, met: result.met && unchanged === 0,
    drag: lined(counted(drag), line), zoom: lined(counted(zoom), line), drag_ms: drag.map(tenth), zoom_ms: zoom.map(tenth),
  };
}

async function k7(browser, url, route, errors) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context, url, errors);
  await page.evaluate(noteInputs);
  await openMap(page, route);
  await run(page, "fields:open-cut", { run: RUN, quantity: QUANTITY });
  await until(page, (s) => s.groups.some((g) => g.views.includes(CUT)));
  await run(page, "workspace:split-right");
  await until(page, (s) => s.groups.length === 2 && (s.revs[CUT] || 0) >= 1, 20000);
  await run(page, "workspace:activate", { view: CUT });
  const times = [];
  let lost = 0;
  for (let i = 0; i < 23; i++) {
    const z = (((i * 37) % 180) / 10 - 9).toFixed(1);
    await page.keyboard.press("Alt+z");
    await page.keyboard.type(z);
    const before = (await state(page)).revs[CUT] || 0;
    const ms = await step(page, () => page.keyboard.press("Enter"), `(before) => (window.__nanopnp.state().revs["${CUT}"] || 0) > before`, before);
    if (ms === null) lost++;
    else times.push(ms);
    await page.waitForTimeout(250);
  }
  const s = await state(page);
  await context.close();
  return { route, typed: 23, lost, cut_after: s.cut[RUN], ...lined(counted(times), LINES.k7_ms), times_ms: times.map(tenth) };
}

async function p2(browser, url, route, errors) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context, url, errors);
  await page.evaluate(noteInputs);
  await openMap(page, route);
  await run(page, "outline:open", { run: RUN });
  await until(page, (s) => s.groups.some((g) => g.views.includes(OUTLINE)));
  await run(page, "workspace:split-right");
  const drawn = await until(page, (s) => (s.revs[OUTLINE] || 0) >= 1 && Array.isArray(s.probes[OUTLINE]?.pixels), 20000);
  if (!drawn) {
    await context.close();
    return { route, drew: false, met: false };
  }
  // The vertex nearest the axis, moved away from it: it stays inside the editor's range.
  const vertices = drawn.probes[OUTLINE].vertices;
  let nearest = 0, least = Infinity;
  for (let k = 0; k < vertices; k++) {
    await run(page, "outline:select-next");
    const at = (await state(page)).probes[OUTLINE].at;
    if (at[0] < least) (least = at[0]), (nearest = (k + 1) % vertices);
  }
  for (let k = 0; k < nearest; k++) await run(page, "outline:select-next");
  await page.waitForTimeout(300);
  const [x0, y0] = (await state(page)).probes[OUTLINE].pixels;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  const times = [];
  let missed = 0;
  for (let i = 1; i <= 30; i++) {
    const target = [x0 + 4 * i, y0];
    const near = `() => { const p = window.__nanopnp.state().probes["${OUTLINE}"]?.pixels; return Array.isArray(p) && Math.hypot(p[0] - ${target[0]}, p[1] - ${target[1]}) <= 1; }`;
    const ms = await step(page, () => page.mouse.move(target[0], target[1]), near, null);
    if (ms === null) missed++;
    else times.push(ms);
  }
  await page.mouse.up();
  const s = await state(page);
  await context.close();
  return { route, vertex: nearest, steps: 30, missed, at_after: s.probes[OUTLINE]?.at ?? null, ...lined(counted(times), LINES.p2_ms), met: lined(counted(times), LINES.p2_ms).met && missed === 0, times_ms: times.map(tenth) };
}

// --- The shared views (WP8.05) -------------------------------------------------------------------

const fs = require("fs");

// A measures step: a selector clicked, {execute}, {drawn: <view id>} or {wait}.
async function servedStep(page, step) {
  if (typeof step === "string") await page.click(step, { timeout: 30000 });
  else if (step.execute !== undefined) await run(page, step.execute, step.args);
  else if (step.drawn !== undefined) await until(page, (s) => (s.revs[step.drawn] || 0) >= 1, 60000);
  else if (step.wait !== undefined) await page.waitForTimeout(step.wait);
  else throw new Error(`frames: a measures step is a selector, {execute}, {drawn} or {wait}: ${JSON.stringify(step)}`);
}

async function viewsPage(browser, spec, errors) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context, spec.measures.url, errors);
  for (const step of spec.measures.steps) await servedStep(page, step);
  await page.waitForTimeout(300);
  return { context, page };
}

// The map measured: the shared views' opened by a command, or a suite's served map, `measures.map`,
// `{view, row, layers}`, opened by its tool's row.
const mapOf = (spec) => spec.measures.map?.view ?? spec.views.map;
const layersOf = (spec) => spec.measures.map?.layers ?? spec.measures.layers;

async function viewsOpenMap(page, spec) {
  const m = spec.measures, id = mapOf(spec), layers = layersOf(spec);
  if (m.map) await page.click(m.map.row, { timeout: 30000 });
  else await run(page, m.open.map);
  return until(page, (s) => (s.revs[id] || 0) >= 1 && layers.every((l) => (s.probes[id]?.layers || []).includes(l)), 60000);
}

async function viewsC1(browser, spec, pages, errors) {
  const m = spec.measures, id = mapOf(spec);
  const times = [];
  for (let k = 0; k < pages; k++) {
    const { context, page } = await viewsPage(browser, spec, errors);
    // A served map's row is pressed in the page, so that the time runs from the press itself.
    const ms = await page.evaluate(
      ([command, row, id, layers, limit, frameAfterText]) => {
        const after = eval(`(${frameAfterText})`);
        const t0 = performance.now();
        if (row) document.querySelector(row).click();
        else window.__nanopnp.execute(command);
        const drawn = () => {
          const s = window.__nanopnp.state();
          return (s.revs[id] || 0) >= 1 && layers.every((l) => (s.probes[id]?.layers || []).includes(l)) && (s.probes[id]?.frames || 0) >= 1;
        };
        return after(drawn, t0, limit);
      },
      [m.open?.map ?? null, m.map?.row ?? null, id, layersOf(spec), 60000, frameAfter.toString()],
    );
    const triangles = (await state(page)).probes[id]?.triangles ?? null;
    times.push({ ms: tenth(ms), triangles });
    await context.close();
  }
  const good = times.filter((t) => t.ms !== null);
  return { pages_ms: times.map((t) => t.ms), triangles: times[0]?.triangles ?? null, met: good.length === pages && good.every((t) => t.ms <= LINES.c1_ms) };
}

async function viewsC2(browser, spec, errors) {
  const V = { map: mapOf(spec) };
  const { context, page } = await viewsPage(browser, spec, errors);
  await page.evaluate(noteInputs);
  if (!(await viewsOpenMap(page, spec))) {
    await context.close();
    return { drew: false, met: false };
  }
  await page.waitForTimeout(500);
  const box = (await state(page)).probes[V.map].plot;
  const cx = box.left + box.width / 2, cy = box.top + box.height / 2;
  const cameraOf = () => page.evaluate((id) => JSON.stringify(window.__nanopnp.state().probes[id]?.camera ?? null), V.map);
  const changed = `(before) => JSON.stringify(window.__nanopnp.state().probes[${JSON.stringify(V.map)}]?.camera ?? null) !== before`;
  const drag = [], zoom = [];
  let unchanged = 0;
  // 240 px, or as much of a narrow plot's width as starts and ends inside it.
  const reach = Math.min(120, 0.4 * box.width);
  // The press stands 4 px short of the first step and is moved there untimed: a narrow plot's steps are
  // under the 3 px a press moves before it pans (CLICK_PX, views/map/gestures.ts).
  await page.mouse.move(cx - reach - 4, cy);
  await page.mouse.down();
  await page.mouse.move(cx - reach, cy);
  for (let i = 1; i <= 60; i++) {
    const before = await cameraOf();
    const ms = await step(page, () => page.mouse.move(cx - reach + (2 * reach * i) / 60, cy), changed, before);
    if (ms === null) unchanged++;
    else drag.push(ms);
  }
  await page.mouse.up();
  await page.waitForTimeout(500);
  await page.mouse.move(cx, cy);
  for (let i = 0; i < 40; i++) {
    const before = await cameraOf();
    const ms = await step(page, () => page.mouse.wheel(0, i % 2 ? 120 : -120), changed, before);
    if (ms === null) unchanged++;
    else zoom.push(ms);
  }
  const gpu = await gpuOf(page);
  await context.close();
  const pooled = [...counted(drag), ...counted(zoom)];
  const onCard = Boolean(gpu.renderer && /NVIDIA/.test(gpu.renderer) && !/SwiftShader/.test(gpu.renderer));
  const line = onCard ? LINES.c2_gpu_ms : LINES.c2_ms;
  const result = lined(pooled, line);
  return {
    drew: true, line_ms: line, unchanged, ...result, met: result.met && unchanged === 0,
    drag: lined(counted(drag), line), zoom: lined(counted(zoom), line), drag_ms: drag.map(tenth), zoom_ms: zoom.map(tenth),
  };
}

async function viewsK7(browser, spec, errors) {
  const V = spec.views, m = spec.measures;
  const { context, page } = await viewsPage(browser, spec, errors);
  await page.evaluate(noteInputs);
  await run(page, m.open.cut);
  await until(page, (s) => (s.revs[V.cut] || 0) >= 1, 60000);
  await viewsOpenMap(page, spec);
  await run(page, "workspace:split-right");
  await until(page, (s) => s.groups.length === 2, 20000);
  const field = page.locator(`[data-region="properties"] [data-field="${m.cut_field}"] input`);
  await field.waitFor({ timeout: 10000 });
  const times = [];
  let lost = 0;
  for (let i = 0; i < 23; i++) {
    const r = (((i * 37) % 50) / 10 + 0.05).toFixed(2);
    await field.fill(r);
    const before = (await state(page)).revs[V.cut] || 0;
    const ms = await step(page, () => field.press("Enter"), `(before) => (window.__nanopnp.state().revs[${JSON.stringify(V.cut)}] || 0) > before`, before);
    if (ms === null) lost++;
    else times.push(ms);
    await page.waitForTimeout(250);
  }
  const s = await state(page);
  await context.close();
  return { typed: 23, lost, cut_after: s.probes[V.map]?.cuts ?? null, ...lined(counted(times), LINES.k7_ms), times_ms: times.map(tenth) };
}

// A suite's served map names `measures.vertex`, `{view, steps}`: the steps that open the map and hold an
// edit of its outline. Its first vertex with no other within the map's hit radius of it is dragged: a press
// near several takes the last of the loop.
async function viewsP2(browser, spec, errors) {
  const m = spec.measures;
  const V = { outline: m.vertex?.view ?? spec.views.outline };
  const { context, page } = await viewsPage(browser, spec, errors);
  await page.evaluate(noteInputs);
  if (m.vertex) for (const step of m.vertex.steps) await servedStep(page, step);
  else await run(page, m.open.outline);
  const drawn = await until(page, (s) => (s.revs[V.outline] || 0) >= 1 && (s.probes[V.outline]?.vertices || []).length > 0, 60000);
  if (!drawn) {
    await context.close();
    return { drew: false, met: false };
  }
  await page.waitForTimeout(500);
  // The map takes a press within this many pixels of a vertex as one on it (HIT_VERTEX_PX, views/map/view.ts).
  const hit = 8;
  // The square is chosen and its centre read in one evaluation: the marks are drawn anew on each read of
  // them, and a square found first and measured after may be detached by then.
  const found = await page.evaluate(
    ([id, hit, alone]) => {
      const panel = [...document.querySelectorAll("[data-view-id]")].find((n) => n.dataset.viewId === id);
      const centres = [...(panel?.querySelectorAll("[data-vertex]") ?? [])].map((q) => {
        const box = q.getBoundingClientRect();
        return [Number(q.dataset.vertex), box.left + box.width / 2, box.top + box.height / 2];
      });
      const first = alone ? centres.find(([k, x, y]) => centres.every(([j, u, v]) => j === k || Math.hypot(u - x, v - y) > hit)) : undefined;
      return first ?? centres.find(([k]) => k === 0) ?? null;
    },
    [V.outline, hit, Boolean(m.vertex)],
  );
  if (found === null) {
    await context.close();
    return { drew: false, met: false };
  }
  const [index, x0, y0] = found;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  const times = [];
  let missed = 0;
  for (let i = 1; i <= 30; i++) {
    const target = [x0 + 4 * i, y0];
    const near = `() => { const panel = [...document.querySelectorAll("[data-view-id]")].find((n) => n.dataset.viewId === ${JSON.stringify(V.outline)}); const q = panel?.querySelector('[data-vertex="${index}"]')?.getBoundingClientRect(); return Boolean(q) && Math.hypot(q.left + q.width / 2 - ${target[0]}, q.top + q.height / 2 - ${target[1]}) <= 1; }`;
    const ms = await step(page, () => page.mouse.move(target[0], target[1]), near, null);
    if (ms === null) missed++;
    else times.push(ms);
  }
  await page.mouse.up();
  await page.waitForTimeout(1000);
  const s = await state(page);
  await context.close();
  const result = lined(counted(times), LINES.p2_ms);
  return { steps: 30, vertex: index, missed, at_after: s.probes[V.outline]?.vertices?.[index] ?? null, ...result, met: result.met && missed === 0, times_ms: times.map(tenth) };
}

// P2 on a served grip (WP8.07): the measures' `grip` names a map view, the steps that draw it on the
// measures' server, and a handle along z; its grip pressed and moved 30 steps of 4 px along z, one a
// step, each from the pointer's move to the frame at which the grip's drawn bar is within 1 px of it
// along z. Across, the bar keeps to the middle of its segment's part in view, not to the pointer.
async function viewsGripP2(browser, spec, errors) {
  const grip = spec.measures.grip;
  const { context, page } = await viewsPage(browser, spec, errors);
  for (const step of grip.steps) await servedStep(page, step);
  await page.evaluate(noteInputs);
  const bar = `[data-view-id="${grip.view}"] [data-handle="${grip.handle}"] .np-map-grip`;
  const found = await page.locator(bar).boundingBox().catch(() => null);
  if (found === null) {
    await context.close();
    return { drew: false, met: false };
  }
  const x0 = found.x + found.width / 2, y0 = found.y + found.height / 2;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  const times = [];
  let missed = 0;
  for (let i = 1; i <= 30; i++) {
    const target = [x0, y0 - 4 * i];
    const near = `() => { const panel = [...document.querySelectorAll("[data-view-id]")].find((n) => n.dataset.viewId === ${JSON.stringify(grip.view)}); const q = panel?.querySelector(${JSON.stringify(`[data-handle="${grip.handle}"] .np-map-grip`)})?.getBoundingClientRect(); return Boolean(q) && Math.abs(q.top + q.height / 2 - ${target[1]}) <= 1; }`;
    const ms = await step(page, () => page.mouse.move(target[0], target[1]), near, null);
    if (ms === null) missed++;
    else times.push(ms);
  }
  await page.mouse.up();
  await page.waitForTimeout(1000);
  const s = await state(page);
  await context.close();
  const result = lined(counted(times), LINES.p2_ms);
  const handle = (s.probes[grip.view]?.handles || []).find((h) => h.id === grip.handle);
  return { handle: grip.handle, steps: 30, missed, at_after: handle?.at_nm ?? null, ...result, met: result.met && missed === 0, times_ms: times.map(tenth) };
}

async function viewsMain(argv) {
  const flag = (name, fallback) => (argv.includes(name) ? argv[argv.lastIndexOf(name) + 1] : fallback);
  const spec = JSON.parse(fs.readFileSync(flag("--states"), "utf8"));
  const marks = flag("--marks", "c1,c2,k7,p2").split(",");
  const pages = Number(flag("--pages", "5"));
  const browser = await launch();
  const errors = [];
  const result = { script: "frames.cjs", states: flag("--states"), when: new Date().toISOString(), lines_ms: LINES };
  try {
    const context = await browser.newContext({ viewport: VIEWPORT });
    Object.assign(result, await machine(browser, await open(context, spec.measures.url, errors)));
    await context.close();
    // A mark that fails says why in its place, and the marks measured before it are kept.
    const measured = async (name, take) => {
      try {
        result[name] = await take();
      } catch (error) {
        console.error(`frames: ${name}: ${error.stack || error.message}`);
        result[name] = { error: String(error.message || error).slice(0, 300), met: false };
      }
    };
    if (marks.includes("c1")) await measured("c1", () => viewsC1(browser, spec, pages, errors));
    if (marks.includes("c2")) await measured("c2", () => viewsC2(browser, spec, errors));
    if (marks.includes("k7")) await measured("k7", () => viewsK7(browser, spec, errors));
    if (marks.includes("p2")) await measured("p2", () => (spec.measures.grip ? viewsGripP2 : viewsP2)(browser, spec, errors));
  } catch (error) {
    console.error(`frames: ${error.stack || error.message}`);
    await browser.close();
    process.exit(1);
  }
  await browser.close();
  result.page_errors = errors;
  if (argv.includes("--json")) return console.log(JSON.stringify(result));
  const say = (label, value) => console.log(`${label.padEnd(28)} ${value}`);
  say("renderer", result.gpu.renderer);
  if (result.c1?.pages_ms) say("C1", `${result.c1.pages_ms.join(", ")} ms over ${result.c1.triangles} triangles${result.c1.met ? "" : "  MISS"}`);
  for (const mark of ["c2", "k7", "p2"]) {
    const r = result[mark];
    if (r) say(mark.toUpperCase(), `median ${r.median_ms} ms, p95 ${r.p95_ms} ms, ${JSON.stringify({ unchanged: r.unchanged, lost: r.lost, missed: r.missed })}${r.met ? "" : "  MISS"}`);
  }
  if (errors.length) say("page errors", `${errors.length}: ${errors[0]}`);
}

function parse(argv) {
  const flag = (name, fallback) => (argv.includes(name) ? argv[argv.lastIndexOf(name) + 1] : fallback);
  const options = {
    url: argv[0],
    marks: flag("--marks", "c1,c2,k7,p2").split(","),
    routes: flag("--routes", ROUTES.join(",")).split(","),
    route: flag("--route", null),
    pages: Number(flag("--pages", "5")),
    json: argv.includes("--json"),
  };
  if (!options.url || options.url.startsWith("--")) {
    console.error("usage: frames.cjs <url> [--marks c1,c2,k7,p2] [--routes ...] [--route <route>] [--pages 5] [--json]");
    process.exit(64);
  }
  for (const route of [...options.routes, ...(options.route ? [options.route] : [])]) {
    if (!ROUTES.includes(route)) {
      console.error(`frames: no route ${route}; the routes are ${ROUTES.join(", ")}`);
      process.exit(64);
    }
  }
  return options;
}

// The route that passes C1 and C2 with the lowest C2 median, or null.
function choose(result) {
  const passing = result.routes.filter((r) => r.c1?.met && r.c2?.met);
  passing.sort((a, b) => a.c2.median_ms - b.c2.median_ms);
  return passing.length ? passing[0].route : null;
}

async function main() {
  const options = parse(process.argv.slice(2));
  const browser = await launch();
  const errors = [];
  const result = { script: "frames.cjs", url: options.url, when: new Date().toISOString(), lines_ms: LINES };
  try {
    const context = await browser.newContext({ viewport: VIEWPORT });
    Object.assign(result, await machine(browser, await open(context, options.url, errors)));
    await context.close();
    if (options.marks.includes("c1") || options.marks.includes("c2")) {
      result.routes = [];
      for (const route of options.routes) {
        const entry = { route };
        if (options.marks.includes("c1")) entry.c1 = await c1(browser, options.url, route, options.pages, errors);
        if (options.marks.includes("c2")) entry.c2 = await c2(browser, options.url, route, errors);
        result.routes.push(entry);
      }
      result.chosen = choose(result);
    }
    const route = options.route ?? result.chosen ?? "heatmap";
    if (options.marks.includes("k7")) result.k7 = await k7(browser, options.url, route, errors);
    if (options.marks.includes("p2")) result.p2 = await p2(browser, options.url, route, errors);
  } catch (error) {
    console.error(`frames: ${error.message}`);
    await browser.close();
    process.exit(1);
  }
  await browser.close();
  result.page_errors = errors;
  if (options.json) return console.log(JSON.stringify(result));
  const say = (label, value) => console.log(`${label.padEnd(28)} ${value}`);
  say("renderer", result.gpu.renderer);
  for (const r of result.routes || []) {
    if (r.c1) say(`C1 ${r.route}`, `${r.c1.pages_ms.join(", ")} ms${r.c1.met ? "" : "  MISS"}`);
    if (r.c2) say(`C2 ${r.route}`, `median ${r.c2.median_ms} ms, p95 ${r.c2.p95_ms} ms, unchanged ${r.c2.unchanged}${r.c2.met ? "" : "  MISS"}`);
  }
  if (result.routes) say("route chosen", String(result.chosen));
  if (result.k7) say(`K7 ${result.k7.route}`, `median ${result.k7.median_ms} ms, p95 ${result.k7.p95_ms} ms, lost ${result.k7.lost}${result.k7.met ? "" : "  MISS"}`);
  if (result.p2) say(`P2 ${result.p2.route}`, `median ${result.p2.median_ms} ms, p95 ${result.p2.p95_ms} ms, missed ${result.p2.missed}${result.p2.met ? "" : "  MISS"}`);
  if (errors.length) say("page errors", `${errors.length}: ${errors[0]}`);
}

module.exports = { BROWSER_ARGS, launch, open, state, run, until, machine, openMap, tenth, percentile, summary, gpuOf, VIEWPORT };

if (require.main === module) {
  (process.argv.includes("--states") ? viewsMain(process.argv.slice(2)) : main()).catch((error) => {
    console.error(error);
    process.exit(1);
  });
}
