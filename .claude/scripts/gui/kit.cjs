// Measure the trial's marks that are not frame times: K1, K2, K3, K5, K6, K9, K10, K11, C3, P1 and P3
// of WP8.01's protocols table (D6). It reads the page through window.__nanopnp alone (D7).
// render_workbench.py --kit runs its phase frame. The other three measure the trial's page, which the
// repository no longer holds, and no script runs them.
//
//   node .claude/scripts/gui/kit.cjs <url> --phase base|full|failcheck [--keys <keyboard.json>, needed by K3]
//        [--route <route>] [--points <points.json>] [--only k1,k3,...] [--shots <dir>] [--json]
//
// base: `fields` alone is installed (K9): the plugins listed, no other plugin's command, a map opens.
// full: the five plugins. K1 runs axe-core (its five WCAG 2.0 to 2.2 A and AA tags) and K2
// shoot.cjs's checkPage in six states, built by commands: empty; map and cut in two groups; a probe
// and the table; molecule and outline with a vertex selected; volume; the palette open. K1 in both
// themes, K2 in both themes and both densities. K3 plays keyboard.json's actions in its order, keys
// alone, on one page per theme, checking each on state() and the focused element (a ring, and the
// topmost element at its centre); then 200 presses of Tab and of Shift+Tab must reach the six
// regions. K5: two pages of one context keep their own selection and view over a reload, send no
// request for 10 s, and both turn `coarse` solved on `/api/dev/finish`. K6: a split each way, a tab
// moved, a separator dragged 64 px, a reload: each group's box within 2 px. K11: the dock's tabs,
// panels, separators (a toolbar's own aside) and close controls, and a separator moved by its keys.
// C3: a probe placed by command at each of `--points` (exact.py points); `c3` holds what the page
// shows. P1: the molecule drawn, split right, moved to the next group, hidden, shown. P3: the
// volume with the map and the molecule open, moved, hidden, shown and played; the page's WebGL
// contexts counted.
// failcheck: three plugins that cannot load beside the five (K10): each refused and named, a map
// opens, no page error; and K1 and K2's seventh state, the refused plugin listed.
// --shots <dir> writes a PNG of each of K1's states in each theme, `trial-<state>-<theme>.png`, and
// `<dir>/index.json` in shoot.cjs's form, for `/np-gui publish`'s digest.
// frame: the rebuilt workbench's frame (WP8.04's D10), over the states file render_workbench.py
// --kit resolves from frame.states.json. K1 and K2 in each of its states, a page a state, both
// themes by the browser's scheme, K2 in both densities; both shots before the checks, dark on the
// light page once its scheme is switched, since K2 scrolls a form; the states of one server in
// order, the servers' side by side, `NANOPNP_SHOOT_JOBS` at a time (default: one fewer than the
// CPUs, at most 3), and a state's fixed waits ended once its page is still; K3 its keys' actions,
// keys alone (Tab to an element, never a click), then 200 presses of Tab and of Shift+Tab, each
// focus ringed and topmost, reaching its regions; K11 the dock's structure on its dock state. With
// K1 or K2, `view_area` gives each state's view area's width once its steps are played, the Phase 8
// plan's criterion 15 at its 1280 x 800 states (WP8.20's D13). A state naming `theme`, light or dark,
// chooses that theme in its steps, which the browser's scheme does not move: it is shot and measured
// in that theme alone (WP8.13). `cut` lists, in each state, theme and density as K2 has them, every
// box whose value is wider than the box, or which an ancestor clipping sideways hides in part, so cut
// at an edge (WB-120; REV-8.13-1), and every name cut short; a state that did not run fails it. `words` lists, once a
// state, every text it shows that names an identifier, signs a number with a hyphen, or opens a name as a clause or by
// its owner (WB-52, WB-80; WP8.16). With --shots, index.json gives
// each shot the medium density's list.
// `--state-ids` measures some states alone. A states file with `views` and `measures`, the shared
// views' (gallery/views.states.json), names its key actions' checks itself, a function of the state
// after and before over `V`, its views' ids, and adds C3, the value under the pointer rested at each
// of exact.py's points (WP8.21), a probe at each written to the map, and the cut's plot and table at
// three places, which `--c3 <file>` writes for exact.py check; P1, the molecule moved, hidden and
// shown; and P3, the map so, both built once and keeping their canvas. Analysis's file (WP8.12) names
// `measures.analysis`, whose C3 is its map's probes, its line and its three bottom tables, for
// exact.py analysis, and `measures.revolved`, whose P3 is the revolution so.
// Every request's origin is kept (K9). Prints one JSON object with --json; exits 0 once measured,
// whether or not a mark passes, and 1 if a page never readies.
//
// CommonJS: Playwright is installed globally and found through NODE_PATH; axe-core is this folder's
// own dependency (`npm ci` here).

"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");
const { checkPage, act: shootStep } = require("./shoot.cjs");
const { launch, open, state, run, until, machine, openMap, VIEWPORT } = require("./frames.cjs");

const AXE = require.resolve("axe-core/axe.min.js");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const RUN = "trial";
const MAP = "map:trial:potential", CUT = "cut:trial:potential", TABLE = "table:trial:potential";
const MOL = "molecule:trial:structure", OUTLINE = "outline:trial:contour", VOL = "volume:trial:potential";
const MAP_B = "map:coarse:c_Na+_mol_m3";
const REGIONS = ["title", "activity", "tree", "workspace", "properties", "bottom"];
const PLUGINS = ["fields", "molecule", "outline", "table", "volume"];
const REFUSED = ["broken", "future", "missing"];
const DRAW_MS = 30000;

const argv = process.argv.slice(2);
const flag = (name) => (argv.includes(name) ? argv[argv.indexOf(name) + 1] : null);
const phase = flag("--phase");
const url = phase === "frame" ? null : argv[0];
const only = flag("--only") ? new Set(flag("--only").split(",")) : null;
// The page under measure supplies K3's keys, in the file that --keys names.
if (phase === "frame" ? !flag("--states") : !url || url.startsWith("--") || !["base", "full", "failcheck"].includes(phase) || (phase === "full" && (!only || only.has("k3")) && !flag("--keys"))) {
  console.error("usage: kit.cjs <url> --phase base|full|failcheck [--keys <keyboard.json>, needed by K3] [--route <route>] [--points <points.json>] [--only k1,...] [--shots <dir>] [--json]");
  console.error("       kit.cjs --phase frame --states <resolved states.json> [--state-ids a,b] [--only k1,k2,cut,words,k3,k11,c3,p1,p3] [--points <points.json> --c3 <out.json>] [--shots <dir>] [--json]");
  process.exit(64);
}
const route = flag("--route") ?? "heatmap";
const shots = flag("--shots");
const shot = [];
const wants = (mark) => !only || only.has(mark);
const keyboard = flag("--keys") ? JSON.parse(fs.readFileSync(flag("--keys"), "utf8")) : { order: [], values: {}, actions: {} };
const errors = [];
// Where the page errors of the next shot begin: each shot names the errors since the one before it.
let shotErrors = 0;
const origins = new Set();

const hasView = (s, view) => s.groups.some((g) => g.views.includes(view));
const groupOf = (s, view) => s.groups.find((g) => g.views.includes(view));

// Each context counts the page's WebGL contexts (P3) and notes every request's origin (K9).
function countContexts() {
  const made = [];
  const getContext = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
    const context = getContext.call(this, type, ...rest);
    if (context && /webgl/.test(type) && !made.some((m) => m.context === context)) made.push({ canvas: this, context });
    return context;
  };
  window.__webgl = () => ({ made: made.length, live: made.filter((m) => m.canvas.isConnected && !m.context.isContextLost()).length });
}

async function context(browser, options = {}) {
  const made = await browser.newContext({ viewport: VIEWPORT, colorScheme: "light", ...options });
  await made.addInitScript(countContexts);
  made.on("request", (request) => origins.add(new URL(request.url()).origin));
  return made;
}

async function page(browser) {
  const made = await context(browser);
  return { ctx: made, page: await open(made, url, errors) };
}

// --- K1 and K2 -------------------------------------------------------------------------------

async function audit(page) {
  await page.addScriptTag({ path: AXE });
  const found = await page.evaluate((tags) => window.axe.run(document, { runOnly: { type: "tag", values: tags } }), TAGS);
  return found.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help, example: v.nodes[0]?.html?.slice(0, 160) }));
}

async function look(page, label, axe, out, theme) {
  await page.waitForTimeout(400);
  if (shots && axe) {
    const id = `trial-${label.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "").toLowerCase()}-${theme}`;
    await page.screenshot({ path: path.join(shots, `${id}.png`) });
    shot.push({ id, file: `${id}.png`, url, viewport: [VIEWPORT.width, VIEWPORT.height], scheme: theme, page_errors: errors.slice(shotErrors) });
    shotErrors = errors.length;
  }
  const record = { state: label };
  if (axe) record.violations = await audit(page);
  record.check = await page.evaluate(checkPage);
  out.push(record);
}

// The six states of the full phase, built by commands, each recorded by `see`.
async function states(page, see) {
  await see("empty");
  await openMap(page, route);
  await run(page, "fields:open-cut", { run: RUN, quantity: "potential" });
  await until(page, (s) => hasView(s, CUT));
  await run(page, "workspace:split-right");
  await until(page, (s) => s.groups.length === 2 && (s.revs[CUT] || 0) >= 1, DRAW_MS);
  await see("map and cut in two groups");
  await run(page, "workspace:activate", { view: MAP });
  await run(page, "fields:probe", { r: 1.3, z: 2.1 });
  await run(page, "table:open");
  await until(page, (s) => hasView(s, TABLE) && (s.probes[MAP]?.probes || []).length === 1);
  await see("a probe and the table");
  await run(page, "molecule:open", { run: RUN });
  await until(page, (s) => hasView(s, MOL));
  await run(page, "outline:open", { run: RUN });
  await until(page, (s) => hasView(s, OUTLINE) && (s.revs[OUTLINE] || 0) >= 1, DRAW_MS);
  await run(page, "workspace:move-next");
  await run(page, "outline:select-next");
  await until(page, (s) => (s.probes[MOL]?.draws || 0) >= 1 && s.probes[OUTLINE]?.selected === 1, DRAW_MS);
  // A picture waits for the structure loaded, which K1's state does not.
  if (shots) await until(page, (s) => (s.revs[MOL] || 0) >= 1, DRAW_MS);
  await see("molecule and outline with a vertex selected");
  await run(page, "workspace:activate", { view: MAP });
  await run(page, "volume:open");
  await until(page, (s) => (s.probes[VOL]?.frames || 0) >= 1, DRAW_MS);
  await see("volume");
  await page.keyboard.press("Control+k");
  await page.waitForSelector(".palette", { timeout: 4000 });
  await see("the palette open");
  await page.keyboard.press("Escape");
}

async function looks(browser, theme, density, axe) {
  shotErrors = errors.length;
  const { ctx, page: p } = await page(browser);
  if (theme === "dark") await run(p, "app:toggle-theme");
  if (density === "compact") await run(p, "app:toggle-density");
  const out = [];
  if (phase === "failcheck") {
    await p.getByRole("button", { name: /^Plugins:/ }).click();
    await p.waitForSelector(".plugin-list li", { timeout: 4000 });
    await look(p, "a refused plugin listed", axe, out, theme);
  } else {
    await states(p, (label) => look(p, label, axe, out, theme));
  }
  await ctx.close();
  return { theme, density, states: out };
}

// K1 and K2 each only where asked: `--only k1` runs one density, which is not K2's protocol.
function judgeLooks(runs) {
  const audits = runs.flatMap((r) => r.states.filter((s) => s.violations).map((s) => ({ theme: r.theme, state: s.state, violations: s.violations })));
  const checks = runs.flatMap((r) => r.states.map((s) => ({ theme: r.theme, density: r.density, state: s.state, ...s.check })));
  const judged = {};
  if (wants("k1")) judged.k1 = { runs: audits.length, failing: audits.filter((a) => a.violations.length).length, met: audits.length > 0 && audits.every((a) => a.violations.length === 0), audits };
  if (wants("k2")) {
    judged.k2 = {
      runs: checks.length,
      failing: checks.filter((c) => c.contrast.length || c.nontext.length || c.targets.length).length,
      met: checks.length > 0 && checks.every((c) => !c.contrast.length && !c.nontext.length && !c.targets.length),
      checks,
    };
  }
  return judged;
}

// --- K3 ----------------------------------------------------------------------------------------

async function play(p, action) {
  const steps = keyboard.actions[action];
  if (!steps) throw new Error(`keyboard.json has no action "${action}"`);
  for (const step of steps) {
    if (step.press !== undefined) await p.keyboard.press(step.press);
    else if (step.type !== undefined) await p.keyboard.type(String(keyboard.values?.[step.type] ?? step.type));
    else if (step.wait !== undefined) await p.waitForTimeout(step.wait);
  }
}

const value = (name) => Number(keyboard.values[name]);
const close = (a, b) => Math.abs(a - b) <= 1e-9;
const CHECKS = {
  "open-map": (s) => s.activeView === MAP && (s.revs[MAP] || 0) >= 1,
  pan: (s, b) => s.probes[MAP].range.r[0] > b.probes[MAP].range.r[0],
  zoom: (s, b) => s.probes[MAP].range.r[1] - s.probes[MAP].range.r[0] < b.probes[MAP].range.r[1] - b.probes[MAP].range.r[0],
  probe: (s, b) => s.probes[MAP].probes.length === b.probes[MAP].probes.length + 1 && typeof s.probes[MAP].probes.at(-1).value === "number",
  "set-cut": (s, b) => close(s.cut[RUN], value("$Z")) && s.revs[MAP] > b.revs[MAP],
  "open-cut": (s) => hasView(s, CUT) && (s.revs[CUT] || 0) >= 1,
  "split-right": (s) => s.groups.length === 2 && groupOf(s, CUT).box[0] > groupOf(s, MAP).box[0],
  resize: (s, b) => Math.abs(groupOf(s, MAP).box[2] - groupOf(b, MAP).box[2]) >= 8,
  "open-table": (s) => hasView(s, TABLE),
  "move-tab": (s, b) => hasView(s, TABLE) && groupOf(s, TABLE).id !== groupOf(b, TABLE).id && s.mounts[TABLE] === 1,
  "close-view": (s) => !hasView(s, TABLE) && hasView(s, MAP) && hasView(s, CUT),
  "open-outline": (s) => hasView(s, OUTLINE) && (s.revs[OUTLINE] || 0) >= 1,
  "select-vertex": (s, b) => s.probes[OUTLINE].selected !== b.probes[OUTLINE].selected,
  "move-vertex": (s, b) => Math.abs(s.probes[OUTLINE].at[0] - b.probes[OUTLINE].at[0] - 0.05) < 1e-9 && s.probes[OUTLINE].at[1] === b.probes[OUTLINE].at[1],
  "set-r": (s) => close(s.probes[OUTLINE].at[0], value("$R")),
  "open-molecule": (s) => hasView(s, MOL) && (s.probes[MOL]?.draws || 0) >= 1,
  "toggle-theme": (s, b) => s.theme !== b.theme,
};

// The focused element: kept off the body, drawn with a ring, and the topmost element at its centre.
function focusOf() {
  const focused = document.activeElement;
  if (!focused || focused === document.body || focused === document.documentElement) return { kept: false };
  // A visually hidden input, React Aria's switch, checkbox or radio, is drawn by the label around it; a slider's by
  // its thumb, which React Aria marks as focused from the keyboard.
  const tiny = focused.tagName === "INPUT" && focused.parentElement.getBoundingClientRect().width <= 1;
  const hidden = tiny && (focused.closest("label") || focused.parentElement.closest("[data-focus-visible]"));
  const el = hidden || focused;
  const style = getComputedStyle(el);
  // A view whose canvas covers it draws its ring on its `::after`, over the canvas.
  const after = getComputedStyle(el, "::after");
  const ring = (style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0) || style.boxShadow !== "none" || (after.content !== "none" && after.outlineStyle !== "none" && parseFloat(after.outlineWidth) > 0);
  const box = el.getBoundingClientRect();
  const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
  const topmost = Boolean(hit && (hit === el || el.contains(hit)));
  // What covers it, when something does: its tag and class, and the region it is in.
  const over = topmost || !hit ? undefined : `${hit.tagName.toLowerCase()}.${[...hit.classList].join(".")} in ${hit.closest("[data-region]")?.getAttribute("data-region") ?? "none"}`;
  return { kept: true, ring, topmost, over, tag: focused.tagName.toLowerCase(), role: focused.getAttribute("role"), label: focused.getAttribute("aria-label") };
}

async function act(p, action) {
  const before = await state(p);
  let error = null;
  try {
    await play(p, action);
  } catch (e) {
    error = String(e.message || e);
  }
  const holds = CHECKS[action];
  const after = error ? null : await until(p, (s) => holds(s, before), action === "open-molecule" || action === "open-map" ? DRAW_MS : 4000);
  await p.waitForTimeout(150);
  const focus = await p.evaluate(focusOf);
  return { action, ok: Boolean(after), error, focus, good: Boolean(after) && focus.kept && focus.ring && focus.topmost };
}

async function regions(p) {
  const walk = async (key) => {
    const seen = new Set();
    for (let i = 0; i < 200; i++) {
      await p.keyboard.press(key);
      const name = await p.evaluate(() => document.activeElement?.closest("[data-region]")?.getAttribute("data-region") || null);
      if (name) seen.add(name);
      if (REGIONS.every((r) => seen.has(r))) return { reached: [...seen], presses: i + 1 };
    }
    return { reached: [...seen], missing: REGIONS.filter((r) => !seen.has(r)), presses: 200 };
  };
  return { forward: await walk("Tab"), backward: await walk("Shift+Tab") };
}

async function k3(browser, theme) {
  const { ctx, page: p } = await page(browser);
  if (theme === "dark") await play(p, "toggle-theme");
  await p.waitForTimeout(300);
  const actions = [];
  for (const action of keyboard.order) actions.push(await act(p, action));
  const walked = await regions(p);
  await ctx.close();
  const both = (w) => !w.missing;
  return { theme, actions, regions: walked, met: actions.every((a) => a.good) && both(walked.forward) && both(walked.backward) };
}

// --- K5, K6, K11 ----------------------------------------------------------------------------------

async function k5(browser) {
  await fetch(new URL("/api/dev/reset", url), { method: "POST" });
  const ctx = await context(browser);
  const a = await open(ctx, url, errors), b = await open(ctx, url, errors);
  await a.bringToFront();
  await play(a, "open-map");
  const openedA = await until(a, (s) => s.activeView === MAP, DRAW_MS);
  await b.bringToFront();
  await play(b, "open-map-b");
  const openedB = await until(b, (s) => s.activeView === MAP_B, DRAW_MS);
  await a.reload();
  await b.reload();
  for (const p of [a, b]) await p.waitForFunction(() => window.__nanopnp && window.__nanopnp.ready === true, null, { timeout: 90000 });
  const ra = await until(a, (s) => (s.revs[MAP] || 0) >= 1, DRAW_MS), rb = await until(b, (s) => (s.revs[MAP_B] || 0) >= 1, DRAW_MS);
  await a.waitForTimeout(1500);
  const requests = [];
  const note = (request) => !request.url().includes("/api/events") && requests.push(request.url());
  for (const p of [a, b]) p.on("request", note);
  await a.waitForTimeout(10000);
  for (const p of [a, b]) p.off("request", note);
  const running = (await state(a)).runs.coarse === "running" && (await state(b)).runs.coarse === "running";
  await fetch(new URL("/api/dev/finish", url), { method: "POST" });
  const solved = Boolean(await until(a, (s) => s.runs.coarse === "solved", 2000)) && Boolean(await until(b, (s) => s.runs.coarse === "solved", 2000));
  await fetch(new URL("/api/dev/reset", url), { method: "POST" });
  await ctx.close();
  const kept = (s, view, selection, other) => Boolean(s) && s.activeView === view && s.selection === selection && !hasView(s, other);
  const result = {
    openedA: Boolean(openedA), openedB: Boolean(openedB),
    keptA: kept(ra, MAP, "trial:potential", MAP_B), keptB: kept(rb, MAP_B, "coarse:c_Na+_mol_m3", MAP),
    selections: [ra?.selection ?? null, rb?.selection ?? null], idleRequestsIn10s: requests.length, idleRequests: requests.slice(0, 5),
    runningAtStart: running, solvedWithin2s: solved,
  };
  result.met = result.keptA && result.keptB && result.idleRequestsIn10s === 0 && result.runningAtStart && result.solvedWithin2s;
  return result;
}

async function k6(browser) {
  const { ctx, page: p } = await page(browser);
  await openMap(p, route);
  await run(p, "fields:open-cut", { run: RUN, quantity: "potential" });
  await until(p, (s) => hasView(s, CUT));
  await run(p, "workspace:split-right");
  await until(p, (s) => s.groups.length === 2);
  await run(p, "table:open");
  await until(p, (s) => hasView(s, TABLE));
  await run(p, "workspace:split-down");
  await until(p, (s) => s.groups.length === 3);
  await run(p, "outline:open", { run: RUN });
  await until(p, (s) => hasView(s, OUTLINE));
  const beforeMove = await state(p);
  await run(p, "workspace:move-next");
  const moved = await until(p, (s) => hasView(s, OUTLINE) && groupOf(s, OUTLINE).id !== groupOf(beforeMove, OUTLINE).id);
  await p.waitForTimeout(500);
  const before = await state(p);
  const handle = await p.evaluate(() => {
    const el = [...document.querySelectorAll('[data-region="workspace"] [role="separator"]')].find((s) => s.offsetParent !== null && s.getAttribute("aria-orientation") === "vertical");
    if (!el) return null;
    const box = el.getBoundingClientRect();
    return [box.left + box.width / 2, box.top + box.height / 2];
  });
  if (handle) {
    await p.mouse.move(handle[0], handle[1]);
    await p.mouse.down();
    for (let i = 1; i <= 8; i++) await p.mouse.move(handle[0] + 8 * i, handle[1]);
    await p.mouse.up();
  }
  await p.waitForTimeout(500);
  const dragged = await state(p);
  await p.reload();
  await p.waitForFunction(() => window.__nanopnp && window.__nanopnp.ready === true, null, { timeout: 90000 });
  const after = await until(p, (s) => s.groups.length === dragged.groups.length, DRAW_MS);
  await p.waitForTimeout(1500);
  const restored = await state(p);
  await ctx.close();
  const key = (g) => [...g.views].sort().join(",");
  const pairs = dragged.groups.map((g) => [g, restored.groups.find((h) => key(h) === key(g))]);
  const worst = Math.max(...pairs.map(([g, h]) => (h ? Math.max(...g.box.map((v, i) => Math.abs(v - h.box[i]))) : Infinity)));
  const shifted = Math.max(...dragged.groups.map((g) => Math.abs(g.box[2] - (before.groups.find((h) => key(h) === key(g))?.box[2] ?? g.box[2]))));
  const result = { groups: dragged.groups.length, tabMoved: Boolean(moved), separatorFound: Boolean(handle), widthChangedPx: shifted, restored: Boolean(after), worstPx: worst, boxes: dragged.groups.map((g) => ({ views: g.views, box: g.box })) };
  result.met = result.groups === 3 && result.tabMoved && shifted >= 60 && result.restored && worst <= 2;
  return result;
}

// The dock's structure, as a screen reader meets it (the second spike's run2.cjs).
function dockAria(region = '[data-region="workspace"]') {
  const root = document.querySelector(region);
  const ids = (el, attr) => (el.getAttribute(attr) || "").split(/\s+/).filter(Boolean);
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const wired = tabs.filter((tab) =>
    ids(tab, "aria-controls").some((id) => {
      const panel = document.getElementById(id);
      return panel && panel.getAttribute("role") === "tabpanel" && tab.id && ids(panel, "aria-labelledby").includes(tab.id);
    }),
  );
  // A toolbar's separator is a static rule between its groups of tools, not a splitter (WAI-ARIA 1.2's separator).
  const separators = [...root.querySelectorAll('[role="separator"]')].filter((el) => el.offsetParent !== null && !el.closest('[role="toolbar"]'));
  const goodSeparators = separators.filter((el) => el.tabIndex >= 0 && el.hasAttribute("aria-valuenow") && el.hasAttribute("aria-orientation") && (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby")));
  const closes = tabs.flatMap((tab) => [...tab.querySelectorAll('[class*="lose"], [aria-label^="Close"], [title^="Close"]')]);
  const goodCloses = closes.filter((el) => {
    if (el.closest('[aria-hidden="true"]')) return Boolean(el.closest('[role="tab"]').getAttribute("aria-keyshortcuts"));
    return el.tabIndex >= 0 && (el.getAttribute("aria-label") || el.getAttribute("title") || el.textContent.trim());
  });
  const nested = tabs.filter((tab) => tab.querySelector('button:not([aria-hidden="true"]), [role="button"]:not([aria-hidden="true"]), a[href]'));
  return { tabs: tabs.length, tabsWired: wired.length, separators: separators.length, separatorsGood: goodSeparators.length, closes: closes.length, closesGood: goodCloses.length, tabsWithNestedControl: nested.length };
}

async function k11(browser) {
  const { ctx, page: p } = await page(browser);
  await openMap(p, route);
  await run(p, "fields:open-cut", { run: RUN, quantity: "potential" });
  await until(p, (s) => hasView(s, CUT));
  await run(p, "workspace:split-right");
  await until(p, (s) => s.groups.length === 2);
  await p.waitForTimeout(500);
  const dock = await p.evaluate(dockAria);
  const before = await state(p);
  const found = await p.evaluate(() => {
    const el = [...document.querySelectorAll('[data-region="workspace"] [role="separator"]')].find((s) => s.offsetParent !== null && s.tabIndex >= 0);
    if (!el) return null;
    el.focus();
    return { orientation: el.getAttribute("aria-orientation"), value: el.getAttribute("aria-valuenow") };
  });
  let keys = { found: false };
  if (found) {
    const key = found.orientation === "vertical" ? "ArrowRight" : "ArrowDown";
    for (let i = 0; i < 4; i++) await p.keyboard.press(key);
    await p.waitForTimeout(300);
    const after = await state(p);
    const moved = after.groups.some((g, i) => before.groups[i] && g.box.some((v, k) => Math.abs(v - before.groups[i].box[k]) >= 4));
    const valueAfter = await p.evaluate(() => document.activeElement?.getAttribute("aria-valuenow"));
    keys = { found: true, orientation: found.orientation, moved, valueBefore: found.value, valueAfter };
  }
  await ctx.close();
  const met = dock.tabs > 0 && dock.tabsWired === dock.tabs && dock.separators > 0 && dock.separatorsGood === dock.separators && dock.closesGood === dock.closes && dock.tabsWithNestedControl === 0 && keys.found && keys.moved && keys.valueAfter !== keys.valueBefore;
  return { dock, keys, met };
}

// --- C3, P1, P3 -----------------------------------------------------------------------------------

async function c3(browser, points) {
  const { ctx, page: p } = await page(browser);
  await openMap(p, route);
  for (const point of points) await run(p, "fields:probe", point);
  const s = await until(p, (s) => s.probes[MAP].probes.length === points.length, 10000);
  await ctx.close();
  const shown = s ? s.probes[MAP].probes : [];
  return { route, points, values: shown.map((q) => q.value), at: shown.map((q) => [q.r, q.z]), placed: shown.length };
}

async function p1(browser) {
  const { ctx, page: p } = await page(browser);
  await openMap(p, route);
  await run(p, "molecule:open", { run: RUN });
  const first = await until(p, (s) => (s.probes[MOL]?.draws || 0) >= 1, DRAW_MS);
  if (!first) {
    await ctx.close();
    return { drew: false, met: false };
  }
  const created = first.probes[MOL].canvasCreated;
  await run(p, "workspace:split-right");
  const split = await until(p, (s) => s.groups.length === 2);
  await run(p, "workspace:move-next");
  const joined = await until(p, (s) => s.groups.length === 1);
  await p.waitForTimeout(700);
  await run(p, "workspace:activate", { view: MAP });
  await p.waitForTimeout(700);
  const hidden = await state(p);
  await run(p, "workspace:activate", { view: MOL });
  await p.waitForTimeout(1500);
  const shown = await state(p);
  await ctx.close();
  const m = shown.probes[MOL];
  const result = {
    drew: true, split: Boolean(split), moved: Boolean(joined), mounts: shown.mounts[MOL], builds: m.builds, canvases: m.canvases,
    sameCanvas: m.canvasCreated === created, contextLost: Boolean(m.contextLost), drawsHidden: hidden.probes[MOL].draws, drawsShown: m.draws,
  };
  result.met = result.split && result.moved && result.mounts === 1 && result.builds === 1 && result.canvases === 1 && result.sameCanvas && !result.contextLost && result.drawsShown > result.drawsHidden;
  return result;
}

async function p3(browser) {
  const { ctx, page: p } = await page(browser);
  await openMap(p, route);
  await run(p, "molecule:open", { run: RUN });
  await until(p, (s) => (s.probes[MOL]?.draws || 0) >= 1, DRAW_MS);
  await run(p, "workspace:split-right");
  await until(p, (s) => s.groups.length === 2);
  await run(p, "workspace:activate", { view: MAP });
  await run(p, "volume:open");
  const first = await until(p, (s) => (s.probes[VOL]?.frames || 0) >= 1, DRAW_MS);
  if (!first) {
    await ctx.close();
    return { drew: false, met: false };
  }
  const created = first.probes[VOL].canvasCreated;
  await run(p, "workspace:move-next");
  const moved = await until(p, (s) => groupOf(s, VOL).id !== groupOf(first, VOL).id);
  await p.waitForTimeout(700);
  await run(p, "workspace:activate", { view: MAP });
  await p.waitForTimeout(700);
  await run(p, "workspace:activate", { view: VOL });
  await p.waitForTimeout(700);
  const back = await state(p);
  const f0 = back.probes[VOL].frames, t0 = Date.now();
  await run(p, "volume:play");
  await p.waitForTimeout(4000);
  await run(p, "volume:stop");
  const played = await state(p);
  const seconds = (Date.now() - t0) / 1000;
  const webgl = await p.evaluate(() => window.__webgl());
  await ctx.close();
  const v = back.probes[VOL];
  const result = {
    drew: true, moved: Boolean(moved), mounts: back.mounts[VOL], sameCanvas: v.canvasCreated === created, contextLost: Boolean(v.contextLost),
    framesWhilePlaying: played.probes[VOL].frames - f0, framesPerSecond: Math.round(((played.probes[VOL].frames - f0) / seconds) * 10) / 10,
    webglContexts: webgl, renderer: played.probes[VOL].renderer || null,
  };
  result.met = result.moved && result.mounts === 1 && result.sameCanvas && !result.contextLost && result.framesWhilePlaying > 0;
  return result;
}

// --- K9 and K10 -----------------------------------------------------------------------------------

async function plugins(browser, expect) {
  const { ctx, page: p } = await page(browser);
  const s = await state(p);
  const opened = await openMap(p, route);
  let listed = [];
  if (phase === "failcheck") {
    await p.getByRole("button", { name: /^Plugins:/ }).click();
    await p.waitForSelector(".plugin-list li", { timeout: 4000 });
    listed = await p.locator(".plugin-list li").allTextContents();
  }
  await ctx.close();
  const names = s.plugins.map((q) => q.name).sort();
  const own = (name) => s.commands.some((c) => c.startsWith(`${name}:`));
  const result = { activated: names, commands: s.commands.length, mapOpens: Boolean(opened), listed };
  if (phase === "base") {
    result.met = names.join() === "fields" && PLUGINS.filter((n) => n !== "fields").every((n) => !own(n)) && result.mapOpens;
  } else if (phase === "full") {
    result.met = names.join() === expect.join() && PLUGINS.every(own) && result.mapOpens;
  } else {
    result.refusedNamed = REFUSED.map((n) => ({ name: n, named: listed.some((line) => line.includes(n) && /refused/.test(line)) }));
    result.futureCommand = s.commands.includes("future:hello");
    result.met = names.join() === PLUGINS.join() && result.refusedNamed.every((r) => r.named) && !result.futureCommand && result.mapOpens;
  }
  return result;
}

// --- The rebuilt frame (WP8.04's D10) ---------------------------------------------------------------

// The frame phase reads a states file that render_workbench.py --kit resolves: each state's address and
// its steps, `@macro`s expanded. Its theme is the browser's scheme, the frame following the system's.
const frameSpec = () => JSON.parse(fs.readFileSync(flag("--states"), "utf8"));
const picked = flag("--state-ids") ? new Set(flag("--state-ids").split(",")) : null;

// A state may name its own `viewport`, [width, height], in place of 1440 x 900. The page's errors go to
// `into`; its reads and writes in flight are counted, the server's event stream aside.
const inFlight = new WeakMap();
async function framePage(browser, address, scheme, viewport = null, into = errors) {
  const ctx = await context(browser, { colorScheme: scheme, ...(viewport ? { viewport: { width: viewport[0], height: viewport[1] } } : {}) });
  ctx.on("page", (page) => {
    inFlight.set(page, 0);
    const counted = (request) => ["fetch", "xhr"].includes(request.resourceType()) && !request.url().includes("/api/events");
    page.on("request", (request) => counted(request) && inFlight.set(page, inFlight.get(page) + 1));
    for (const end of ["requestfinished", "requestfailed"]) {
      page.on(end, (request) => counted(request) && inFlight.set(page, inFlight.get(page) - 1));
    }
  });
  const p = await open(ctx, address, into);
  return { ctx, page: p };
}

// What changes while a page is not still: its DOM, its views' draws and its animations; a view whose
// probe is `busy` (the molecule's, while it reads, parses and draws a scene) is not still either.
function stillMark() {
  if (!window.__kitStill) {
    window.__kitStill = { changes: 0 };
    new MutationObserver(() => {
      window.__kitStill.changes += 1;
    }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true });
  }
  const s = window.__nanopnp.state();
  const probes = Object.entries(s.probes || {});
  const draws = probes.map(([id, probe]) => `${id}:${probe?.draws ?? ""}`).join();
  return {
    mark: `${window.__kitStill.changes}|${JSON.stringify(s.revs)}|${draws}`,
    busy:
      document.fonts.status !== "loaded" ||
      probes.some(([, probe]) => probe?.busy === true) ||
      document.getAnimations().some((a) => a.playState === "running" || a.playState === "pending"),
  };
}

// A state's fixed wait of `limit` ms, ended once the page has been still for STILL_QUIET_MS after
// STILL_FLOOR_MS: no DOM change, no view drawn, no animation running and no read or write in flight. A
// build's bar runs until the build ends, so a wait on a build still waits for it.
const STILL_FLOOR_MS = 300;
const STILL_QUIET_MS = 500;
async function stillFor(p, limit) {
  const begin = Date.now();
  await p.waitForTimeout(Math.min(limit, STILL_FLOOR_MS));
  let last = null;
  let since = Date.now();
  while (Date.now() - begin < limit) {
    const now = await p.evaluate(stillMark);
    if (now.busy || (inFlight.get(p) ?? 0) > 0 || now.mark !== last) {
      last = now.mark;
      since = Date.now();
    } else if (Date.now() - since >= STILL_QUIET_MS) return;
    await p.waitForTimeout(Math.max(0, Math.min(100, limit - (Date.now() - begin))));
  }
}

// A state's steps; with `still`, a `{wait}` step ends once the page is still (K1 and K2's states).
async function frameSteps(p, steps, still = false) {
  for (const step of steps) {
    if (still && step && typeof step === "object" && step.wait !== undefined) await stillFor(p, step.wait);
    else await shootStep(p, step);
    await p.waitForTimeout(150);
  }
  await p.waitForTimeout(400);
}

// The frame's own setting, written as the settings dialog writes it.
async function frameSetting(p, id, value) {
  await p.evaluate(
    async ([id, value]) => {
      const answer = await fetch(new URL("api/write/frame/setting", document.baseURI), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, value, scope: "user" }),
      });
      if (!answer.ok) throw new Error(`the setting ${id} was refused: ${await answer.text()}`);
    },
    [id, value],
  );
}

// Run inside the page: every box shown with a value whose text is wider than the box, so that its value
// is cut at the box's edge (WB-120). A box folded away, hidden or empty is not shown with a value. A box
// is `numeric` where its value is a number or a list of numbers; a name or a path, whose text has no
// bound, may scroll it as a desktop text field does, and is listed without failing the mark. A field's
// or a table row's name is cut, `name` true, where it runs past its column or a word of it breaks inside,
// for want of width (REV-8.26-3); a break after a hyphen or a slash is no cut.
function cutBoxes() {
  const NUMERIC = /^[\s\d.,;eE+\-\u2212\u00d7^()]+$/;
  const SKIP = new Set(["checkbox", "radio", "file", "range", "hidden", "color", "button", "submit", "reset", "image"]);
  const found = [];
  // A list of values wraps in a text area, which cuts its value where it is lower than its lines.
  for (const box of document.querySelectorAll("input, textarea.np-List")) {
    if (SKIP.has(box.type) || box.value === "") continue;
    const rect = box.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0 || getComputedStyle(box).visibility !== "visible") continue;
    // A box fits its value and is shown whole: no ancestor that clips sideways, a table that scrolls among them,
    // hides any of it. Only the chain of containing blocks clips: a fixed box, a popover's, escapes every ancestor,
    // and an absolute one each static ancestor below its containing block.
    let shown = rect.width;
    let placed = getComputedStyle(box).position;
    for (let up = box.parentElement; up; up = up.parentElement) {
      const style = getComputedStyle(up);
      const holds = style.transform !== "none";
      if (placed === "fixed" && !holds) continue;
      if (placed === "absolute" && style.position === "static" && !holds) continue;
      placed = style.position;
      if (style.overflowX === "visible") continue;
      const edge = up.getBoundingClientRect();
      shown = Math.min(shown, Math.max(0, Math.min(rect.right, edge.right) - Math.max(rect.left, edge.left)));
    }
    const clipped = shown < rect.width - 1;
    const low = box.localName === "textarea" && box.scrollHeight > box.clientHeight + 1;
    if (box.scrollWidth <= box.clientWidth && !clipped && !low) continue;
    found.push({
      region: box.closest("[data-region]")?.dataset.region ?? null,
      field: box.closest("[data-field]")?.dataset.field ?? null,
      table: box.closest("[data-table]")?.dataset.table ?? null,
      row: box.closest("[data-row]")?.dataset.row ?? null,
      label: box.getAttribute("aria-label") || box.labels?.[0]?.textContent?.trim() || null,
      value: box.value,
      numeric: NUMERIC.test(box.value),
      clipped,
      width: box.clientWidth,
      needed: box.scrollWidth,
    });
  }
  const NAMES = ".np-Form :is(.np-Label, .np-TableLabel, .np-TableKey), .np-Field-inline .np-Label";
  for (const name of document.querySelectorAll(NAMES)) {
    // A name for a reader alone is one pixel wide; one folded away has no width.
    if (name.getBoundingClientRect().width <= 1 || getComputedStyle(name).visibility !== "visible") continue;
    let broken = null;
    const texts = document.createTreeWalker(name, NodeFilter.SHOW_TEXT);
    while (texts.nextNode() && broken === null) {
      for (const word of texts.currentNode.data.matchAll(/[^\s\-\u2010/]+/g)) {
        const range = document.createRange();
        range.setStart(texts.currentNode, word.index);
        range.setEnd(texts.currentNode, word.index + word[0].length);
        if (new Set([...range.getClientRects()].map((line) => Math.round(line.top))).size > 1) broken = word[0];
      }
    }
    if (broken === null && name.scrollWidth <= name.clientWidth + 1) continue;
    found.push({
      region: name.closest("[data-region]")?.dataset.region ?? null,
      field: name.closest("[data-field]")?.dataset.field ?? null,
      table: name.closest("[data-table]")?.dataset.table ?? null,
      row: name.closest("[data-row]")?.dataset.row ?? null,
      label: name.textContent.trim(),
      value: broken ?? name.textContent.trim(),
      numeric: false,
      name: true,
      clipped: broken === null,
      width: name.clientWidth,
      needed: name.scrollWidth,
    });
  }
  return found;
}

// Run inside the page: every text it shows that breaks a counted rule of the words (WB-52, WB-80, WB-21), each once.
// Read are each visible element's own text, its accessible name, its tooltip and a box's placeholder, for `code`, an
// identifier or a section number, by the pattern of nanopnp_dev/errors.py's `_CODE`, and `minus`, a hyphen-minus that
// signs a number, outside a box the user types in and a piece of code. The text of a file shown in a text area is the
// file's own, and is not read. Each heading, tab, button, column's head and form's label is read for `possessive` and
// `clause`, a name that opens as no noun phrase does.
function wordsOf() {
  const CODE = /\b(?:FR|QR|CON|PHY|NUM|VER|VAL|IF|WB|ADR|RSK|OPN|REV|RUL|MOD)-[Pp]?\d+|\b[Ss]ection \d|\u00a7|\bWP\d+(?:\.\d+)? D\d+\b|\(D\d+\)/;
  // A hyphen inside a word, a date or a range signs nothing; an exponent's does.
  const MINUS = /(?<![\w.)\]\u2070-\u209f])-\d|\d[eE]-\d/;
  const POSSESSIVE = /^\s*(?:Its|Their)\b/;
  const CLAUSE = /^\s*(?:What|How|Where|Why|Which)\s/;
  const TYPED = 'input, textarea, code, pre, [contenteditable="true"], [role="textbox"]';
  const NAMES = 'h1, h2, h3, h4, h5, h6, [role="heading"], [role="tab"], button, [role="button"], th, [role="columnheader"], label, .np-Label';
  const listed = new Map();
  const list = (element, rule, text) => {
    const said = text.replace(/\s+/g, " ").trim();
    const key = `${rule}\n${said}`;
    if (listed.has(key)) return;
    const region = element.closest("[data-region]")?.dataset.region ?? null;
    const at = element.closest("[data-field], [data-note], [data-table], [data-tool-row], [data-view-id]");
    const part = at ? (at.dataset.field ?? at.dataset.note ?? at.dataset.table ?? at.dataset.toolRow ?? at.dataset.viewId) : null;
    listed.set(key, { text: said.slice(0, 200), rule, where: [region, part, element.tagName.toLowerCase()].filter(Boolean).join(" ") });
  };
  for (const element of document.body.querySelectorAll("*")) {
    if (element.closest("script, style, noscript, template")) continue;
    const rect = element.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0 || getComputedStyle(element).visibility !== "visible") continue;
    const own = [...element.childNodes].filter((node) => node.nodeType === Node.TEXT_NODE).map((node) => node.data).join("");
    const said = [own, ...["aria-label", "title", "data-tip", "placeholder"].map((name) => element.getAttribute(name) ?? "")];
    const typed = element.closest(TYPED) !== null;
    for (const text of said) {
      if (!element.matches("textarea") && CODE.test(text)) list(element, "code", text);
      if (!typed && MINUS.test(text)) list(element, "minus", text);
    }
    if (!element.matches(NAMES)) continue;
    for (const text of [element.textContent ?? "", element.getAttribute("aria-label") ?? ""]) {
      if (POSSESSIVE.test(text)) list(element, "possessive", text);
      if (CLAUSE.test(text)) list(element, "clause", text);
    }
  }
  return [...listed.values()];
}

// K1 in each state in both themes, and K2 and `cut` in both themes and both densities, and `words` once: one page a state, its
// steps played once, light first and dark after it on the same page. The states of one server run in
// order, since a server's state carries from one to the next; the servers' run side by side.
// How long a page side by side with others is given to apply a setting or the scheme: not a measure.
const SETTLED_MS = 30000;
const FRAME_JOBS = Math.max(1, Number(process.env.NANOPNP_SHOOT_JOBS) || Math.min(3, os.cpus().length - 1));
async function frameLooks(browser, spec) {
  const states = spec.states.filter((s) => !picked || picked.has(s.id));
  const chains = new Map();
  states.forEach((s, index) => {
    if (!chains.has(s.server)) chains.set(s.server, []);
    chains.get(s.server).push(index);
  });
  const queue = [...chains.values()];
  const found = states.map(() => ({ light: null, dark: null }));
  const taken = states.map(() => []);
  // The view area's width in CSS px once the state's steps are played, before any shot or check.
  const widths = states.map((s) => ({ state: s.id, viewport: s.viewport ?? [VIEWPORT.width, VIEWPORT.height], width: null }));

  // A theme's shot of the state, taken before any check: K2 focuses each control and switches the
  // density, which scrolls a form.
  const picture = async (s, p, theme, seen) => {
    if (!shots) return;
    const id = `frame-${s.id}-${theme}`;
    await p.screenshot({ path: path.join(shots, `${id}.png`) });
    seen.taken.push({ id, file: `${id}.png`, url: s.url, viewport: s.viewport ?? [VIEWPORT.width, VIEWPORT.height], scheme: theme, page_errors: seen.errors.slice(seen.from) });
    seen.from = seen.errors.length;
  };
  // A theme's K1 and K2 of the state.
  const look = async (s, p, theme) => {
    const record = { audit: null, checks: [], cut: [], words: [] };
    // The words are the same in both themes: read once, in the light one or in the one the state chose.
    if (wants("words") && theme === (s.theme ?? "light")) record.words.push({ state: s.id, texts: await p.evaluate(wordsOf) });
    if (wants("k1")) record.audit = { theme, state: s.id, violations: await audit(p) };
    const measure = async (density) => {
      if (wants("k2")) record.checks.push({ theme, density, state: s.id, ...(await p.evaluate(checkPage)) });
      if (wants("cut")) record.cut.push({ theme, density, state: s.id, boxes: await p.evaluate(cutBoxes) });
    };
    if (wants("k2") || wants("cut")) {
      await measure("medium");
      await frameSetting(p, "density", "compact");
      await p.waitForFunction(() => document.documentElement.dataset.density === "compact", null, { timeout: SETTLED_MS });
      await p.waitForTimeout(300);
      await measure("compact");
      await frameSetting(p, "density", "medium");
      await p.waitForFunction(() => document.documentElement.dataset.density === "medium", null, { timeout: SETTLED_MS });
    }
    // A shot of the state in this theme carries its medium density's list into index.json.
    if (wants("cut")) {
      for (const each of taken[states.indexOf(s)]) if (each.scheme === theme) each.cut = record.cut.find((c) => c.density === "medium")?.boxes ?? null;
    }
    return record;
  };
  // The frame follows the system's scheme: its views redraw once the page reads it.
  const scheme = async (p, theme) => {
    await p.emulateMedia({ colorScheme: theme });
    await p.waitForFunction((theme) => window.__nanopnp.state().theme === theme, theme, { timeout: SETTLED_MS });
    await stillFor(p, 2000);
  };
  // What K2 moves, the focus and a box's scroll, kept before the first theme's K1 and K2 and put back
  // before the second's: each theme's are measured on the state its shot shows.
  const keep = (p) =>
    p.evaluateHandle(() => ({
      focus: document.activeElement,
      scrolled: [...document.querySelectorAll("*")].filter((e) => e.scrollTop || e.scrollLeft).map((e) => [e, e.scrollTop, e.scrollLeft]),
    }));
  const restore = (kept) =>
    kept.evaluate(({ focus, scrolled }) => {
      for (const e of document.querySelectorAll("*")) if (e.scrollTop || e.scrollLeft) e.scrollTo({ top: 0, left: 0, behavior: "instant" });
      for (const [e, top, left] of scrolled) e.scrollTo({ top, left, behavior: "instant" });
      if (focus && focus.isConnected && focus !== document.body) focus.focus({ preventScroll: true });
      else document.activeElement?.blur();
    });
  // A state that did not run fails each mark, `cut` among them, rather than drop out of it.
  const failed = (s, theme, error) => {
    const why = String(error.message || error).slice(0, 300);
    return { audit: { theme, state: s.id, failed: why, violations: [{ id: "kit-failed" }] }, checks: [], cut: [{ theme, density: null, state: s.id, failed: why, boxes: [] }], words: theme === (s.theme ?? "light") ? [{ state: s.id, failed: why, texts: [] }] : [] };
  };

  const work = async () => {
    for (let chain = queue.shift(); chain; chain = queue.shift()) {
      for (const index of chain) {
        const s = states[index];
        const seen = { errors: [], from: 0, taken: taken[index] };
        const pinned = s.theme ?? null;
        let ctx = null;
        try {
          const made = await framePage(browser, s.url, pinned ?? "light", s.viewport, seen.errors);
          ctx = made.ctx;
          const p = made.page;
          await frameSteps(p, s.steps, true);
          widths[index].width = await p.evaluate(() => document.querySelector('[data-region="views"]')?.getBoundingClientRect().width ?? null);
          if (pinned !== null) {
            await picture(s, p, pinned, seen);
            found[index][pinned] = await look(s, p, pinned);
          } else {
            await picture(s, p, "light", seen);
            await scheme(p, "dark");
            await picture(s, p, "dark", seen);
            const kept = await keep(p);
            found[index].dark = await look(s, p, "dark");
            await restore(kept);
            await scheme(p, "light");
            found[index].light = await look(s, p, "light");
          }
        } catch (error) {
          for (const each of pinned === null ? ["light", "dark"] : [pinned]) found[index][each] ??= failed(s, each, error);
        }
        errors.push(...seen.errors);
        if (ctx) await ctx.close();
      }
    }
  };
  await Promise.all(Array.from({ length: Math.min(FRAME_JOBS, queue.length) }, work));

  const runs = ["light", "dark"].map((theme) => ({
    audits: found.map((f) => f[theme]?.audit).filter(Boolean),
    checks: found.flatMap((f) => f[theme]?.checks ?? []),
    cut: found.flatMap((f) => f[theme]?.cut ?? []),
    words: found.flatMap((f) => f[theme]?.words ?? []),
  }));
  for (const theme of ["light", "dark"]) {
    for (const list of taken) shot.push(...list.filter((each) => each.scheme === theme));
  }
  const audits = runs.flatMap((r) => r.audits), checks = runs.flatMap((r) => r.checks);
  const judged = { view_area: widths };
  if (wants("k1")) judged.k1 = { runs: audits.length, failing: audits.filter((a) => a.violations.length).length, met: audits.length > 0 && audits.every((a) => a.violations.length === 0), audits };
  if (wants("k2")) {
    const found = (c) => c.contrast.length || c.nontext.length || c.targets.length;
    judged.k2 = { runs: checks.length, failing: checks.filter(found).length, met: checks.length > 0 && !checks.some(found), checks };
  }
  if (wants("cut")) {
    const cut = runs.flatMap((r) => r.cut);
    const numbers = (c) => c.failed !== undefined || c.boxes.some((b) => b.numeric || b.name);
    judged.cut = { runs: cut.length, failing: cut.filter(numbers).length, met: cut.length > 0 && !cut.some(numbers), cut: cut.filter((c) => c.boxes.length || c.failed !== undefined) };
  }
  if (wants("words")) {
    const words = runs.flatMap((r) => r.words);
    const listed = words.filter((w) => w.texts.length || w.failed !== undefined);
    judged.words = { runs: words.length, failing: listed.length, met: words.length > 0 && listed.length === 0, listed };
  }
  return judged;
}

// What a frame check reads: the page's state, the open dialog's name, the chord shown for a command,
// and a served form's marks: the tree's selected tool rows, the focused field and region, the count of changed
// values, the form's notes, its tables' rows as `<table>/<row>`, its actions by id, each tool row's state by its row and
// each field's shown value by its id (`fields`: a box's text, a switch's "true" or "false", a choice's
// label).
function frameSnap() {
  const s = window.__nanopnp.state();
  const dialog = document.querySelector('[role="dialog"], [role="alertdialog"]');
  let name = null;
  if (dialog) {
    const by = dialog.getAttribute("aria-labelledby");
    name = dialog.getAttribute("aria-label") || (by && document.getElementById(by)?.textContent?.trim()) || "";
  }
  const shown = document.documentElement.dataset.theme || null;
  const form = '[data-region="properties"]';
  const rows = [...document.querySelectorAll('[role="row"][aria-selected="true"] [data-tool-row]')].map((e) => e.dataset.toolRow);
  const field = document.activeElement?.closest("[data-field]")?.dataset.field ?? null;
  const region = document.activeElement?.closest("[data-region]")?.dataset.region ?? null;
  const changed = Number(document.querySelector("[data-changed-count]")?.dataset.changedCount ?? NaN);
  const notes = [...document.querySelectorAll(`${form} [data-note]`)].map((e) => e.dataset.note);
  const listed = [...document.querySelectorAll(`${form} [data-table] [data-row]`)].map((e) => `${e.closest("[data-table]").dataset.table}/${e.dataset.row}`);
  const actions = [...document.querySelectorAll(`${form} [data-action]`)].map((e) => e.dataset.action);
  const states = Object.fromEntries([...document.querySelectorAll("[data-tool-row][data-state]")].map((e) => [e.dataset.toolRow, e.dataset.state]));
  const fields = Object.fromEntries(
    [...document.querySelectorAll(`${form} [data-field]`)].map((e) => {
      const input = e.querySelector("input:not([type=file]), textarea");
      const shownValue = input ? (input.type === "checkbox" ? String(input.checked) : input.value) : (e.querySelector(".np-SelectButton > :first-child")?.textContent?.trim() ?? null);
      return [e.dataset.field, shownValue];
    }),
  );
  // An open menu's name, as a row's menu opened by Shift+F10 is named by its item.
  const menu = document.querySelector('[role="menu"]')?.getAttribute("aria-label") ?? null;
  return { ...s, dialog: name, shownTheme: shown, views: s.groups.flatMap((g) => g.views), rows, field, region, changed, notes, listed, actions, states, fields, menu };
}

// A states file's own checks, each a function `(s, b) => boolean` over `V`, the file's views.
function ownChecks(spec) {
  const made = {};
  for (const [action, text] of Object.entries(spec.keys.checks || {})) {
    made[action] = new Function("V", `return (${text});`)(spec.views || {});
  }
  return made;
}

const frameOf = (s) => s.workspace?.frame ?? {};
const boxOf = (s, view) => s.boxes.find((b) => b.views.includes(view));
const MAP_VIEW = "boards:map";
const FRAME_CHECKS = {
  "palette-open-views": (s) => s.views.includes("boards:map") && s.views.includes("boards:cut") && s.dialog === null,
  "split-right": (s) => s.groups.length === 2,
  resize: (s, b) => Math.abs(boxOf(s, MAP_VIEW).width - boxOf(b, MAP_VIEW).width) >= 16,
  "move-tab": (s, b) => s.groups.length !== b.groups.length || JSON.stringify(s.groups.map((g) => g.views)) !== JSON.stringify(b.groups.map((g) => g.views)),
  "close-view": (s, b) => s.views.length === b.views.length - 1,
  "toggle-rail": (s, b) => frameOf(s).rail_folded === !frameOf(b).rail_folded,
  "toggle-bottom": (s, b) => frameOf(s).bottom_folded === !frameOf(b).bottom_folded,
  "show-problems": (s) => frameOf(s).bottom_folded === false && frameOf(s).bottom_tab === "problems",
  suite: (s) => s.suite === "molecular",
  help: (s) => s.dialog === "Help",
  "close-dialog": (s) => s.dialog === null,
  "open-project": (s) => /open/i.test(s.dialog || ""),
  "theme-dark": (s) => s.theme === "dark" && s.dialog === null,
  rebind: (s) => s.dialog === null,
  "run-rebound": (s, b) => frameOf(s).bottom_folded === !frameOf(b).bottom_folded,
  unbind: (s) => s.dialog === null,
  "run-unbound": (s, b) => frameOf(s).bottom_folded === frameOf(b).bottom_folded,
  "suite-back": (s) => s.suite === "analysis",
  // The gallery's suite, kind, tool, fields, row menu and tab, a plugin's parts (WP8.23).
  "suite-gallery": (s) => s.suite === "gallery",
  "sample-tool": (s) => s.selection === "gallery:sample/keyed" && s.fields["gallery.level"] !== undefined,
  "level-up": (s, b) => Number(s.fields["gallery.level"]) === Number(b.fields["gallery.level"]) + 1,
  "tag-pore": (s, b) => s.fields["gallery.tags"] !== b.fields["gallery.tags"],
  "row-menu": (s) => /sample keyed/i.test(s.menu || ""),
  "row-menu-run": (s) => s.menu === null && s.views.includes("gallery:samples"),
  "bottom-tab": (s) => frameOf(s).bottom_folded === false && frameOf(s).bottom_tab === "gallery:samples",
  // The guided route's card (WP8.17): opened, stepped back from Run to Bias, its control reached, and left by Escape.
  "route-open": (s) => s.dialog === "Start the run",
  "route-back": (s) => s.dialog === "Set the bias",
  "route-show": (s) => s.field === "boundary_conditions.bias_V",
  "route-leave": (s) => s.dialog === null,
};

// Run inside the page: the element that has the focus, by its region and its name or first words.
function stopOf() {
  const e = document.activeElement;
  if (!e || e === document.body) return "the page";
  return `${e.closest("[data-region]")?.getAttribute("data-region") ?? "no region"}: ${(e.getAttribute("aria-label") ?? e.textContent.trim()).slice(0, 40) || e.tagName.toLowerCase()}`;
}

// A frame step by keys alone: a key pressed, text typed, a wait, Tab pressed until the focused element
// matches `focus` (at most 80 presses; Shift+Tab with `back`), a choice made in an open list by
// typing its label, or a view's tool: Tab to the tab stop of the toolbar inside `strip`, which holds
// one stop, then ArrowRight until the tool named `tool` has the focus (at most 40 presses).
async function frameKey(p, step) {
  if (step.tool !== undefined) {
    await frameKey(p, { focus: `${step.strip} [role="toolbar"] button[tabindex="0"]`, back: step.back });
    for (let i = 0; ; i++) {
      if (await p.evaluate((id) => document.activeElement?.dataset?.tool === id, step.tool)) return;
      if (i === 40) throw new Error(`ArrowRight did not reach the tool ${step.tool} in ${step.strip}`);
      await p.keyboard.press("ArrowRight");
    }
  }
  if (step.press !== undefined) await p.keyboard.press(step.press);
  else if (step.type !== undefined) await p.keyboard.type(String(step.type));
  else if (step.wait !== undefined) await p.waitForTimeout(step.wait);
  else if (step.focus !== undefined) {
    const key = step.back ? "Shift+Tab" : "Tab";
    // A user presses Tab once the part is drawn: 80 presses made before it is miss it. A part never drawn is missed below.
    await p.waitForSelector(step.focus, { state: "attached", timeout: DRAW_MS }).catch(() => undefined);
    // The stops met, which tell a part never tabbed to from one more than 80 presses away, or met twice over.
    const met = [];
    for (let i = 0; ; i++) {
      if (await p.evaluate((selector) => Boolean(document.activeElement?.matches(selector)), step.focus)) break;
      if (i === 80) throw new Error(`${key} did not reach ${step.focus}; it met ${met.join(", ")}`);
      await p.keyboard.press(key);
      met.push(await p.evaluate(stopOf));
    }
  } else if (step.choose !== undefined) {
    await p.keyboard.press("Enter");
    // The list opens at once, but the browser answers late while a molecule is drawn without a graphics card.
    await p.waitForSelector('[role="listbox"]', { timeout: DRAW_MS });
    await p.keyboard.type(String(step.choose));
    await p.waitForTimeout(200);
    await p.keyboard.press("Enter");
  } else throw new Error(`a key step is press, type, wait, focus, choose or tool: ${JSON.stringify(step)}`);
}

async function frameAct(p, keys, action, checks = FRAME_CHECKS) {
  const before = await p.evaluate(frameSnap);
  let error = null;
  try {
    for (const step of keys.actions[action]) await frameKey(p, step);
  } catch (e) {
    error = String(e.message || e);
  }
  const holds = checks[action];
  // An action that opens a view, or that a states file names `slow` as one that redraws a large scene, waits for
  // the draw.
  const wait = /^open-/.test(action) || (keys.slow ?? []).includes(action) ? DRAW_MS : 4000;
  let after = null, last = null;
  if (!error) {
    const latest = Date.now() + DRAW_MS;
    let deadline = Date.now() + wait;
    for (;;) {
      const s = await p.evaluate(frameSnap);
      last = s;
      // A build that the action began ends in its own time, longer beside other work: while the page shows one, the
      // wait has not begun. A key press that was lost shows none.
      if (Object.values(s.states).includes("building")) deadline = Math.min(Date.now() + wait, latest);
      try {
        if (holds(s, before)) {
          after = s;
          break;
        }
      } catch {
        /* not yet */
      }
      if (Date.now() > deadline) break;
      await p.waitForTimeout(50);
    }
  }
  await p.waitForTimeout(150);
  const focus = await p.evaluate(focusOf);
  // An action that ends with the page's focus on its body (a dialog closed, a view closed) holds the
  // focus mark where the next Tab lands on a ring of the frame.
  // A check that did not hold keeps the form's values it last read, to tell why.
  const seen = !after && last ? { fields: last.fields, dialog: last.dialog } : undefined;
  return { action, ok: Boolean(after), error, focus, seen, good: Boolean(after) && (!focus.kept || (focus.ring && focus.topmost)) };
}

async function frameRegions(p, regions) {
  const walk = async (key) => {
    const seen = new Set(), rings = [];
    for (let i = 0; i < 200; i++) {
      await p.keyboard.press(key);
      const at = await p.evaluate(() => ({ region: document.activeElement?.closest("[data-region]")?.getAttribute("data-region") || null }));
      const focus = await p.evaluate(focusOf);
      if (focus.kept && !(focus.ring && focus.topmost)) rings.push(focus);
      if (at.region) seen.add(at.region);
      if (regions.every((r) => seen.has(r))) return { reached: [...seen], presses: i + 1, unringed: rings.slice(0, 5) };
    }
    return { reached: [...seen], missing: regions.filter((r) => !seen.has(r)), presses: 200, unringed: rings.slice(0, 5) };
  };
  return { forward: await walk("Tab"), backward: await walk("Shift+Tab") };
}

async function frameK3(browser, spec, theme) {
  const keys = spec.keys;
  const { ctx, page: p } = await framePage(browser, keys.url, theme);
  await frameSteps(p, keys.steps);
  // The views open first, so that the walk below meets every region.
  const checks = spec.keys.checks ? ownChecks(spec) : FRAME_CHECKS;
  const actions = [];
  for (const action of keys.order) actions.push(await frameAct(p, keys, action, checks));
  const walk = keys.walk?.length
    ? keys.walk
    : [{ press: "Control+k" }, { type: "Open the field map and the cut" }, { wait: 200 }, { press: "Enter" }, { wait: 500 }];
  for (const step of walk) await frameKey(p, step);
  await p.evaluate(() => document.activeElement?.blur());
  const walked = await frameRegions(p, keys.regions);
  // The theme set by keys is the user's: put it back for the pages after.
  await frameSetting(p, "theme", "system");
  await frameSetting(p, "keys", {});
  await ctx.close();
  const both = (w) => !w.missing && w.unringed.length === 0;
  return { theme, actions, regions: walked, met: actions.every((a) => a.good) && both(walked.forward) && both(walked.backward) };
}

async function frameK11(browser, spec) {
  const { ctx, page: p } = await framePage(browser, spec.dock.url, "light");
  await frameSteps(p, spec.dock.steps);
  const dock = await p.evaluate(dockAria, '[data-region="views"]');
  const before = await p.evaluate(frameSnap);
  const found = await p.evaluate(() => {
    // The dock's own, not the edge of a table's column, which moves no area.
    const el = [...document.querySelectorAll('[data-region="views"] [role="separator"]')].find((s) => s.offsetParent !== null && s.tabIndex >= 0 && !s.closest("table"));
    if (!el) return null;
    el.focus();
    return { orientation: el.getAttribute("aria-orientation"), value: el.getAttribute("aria-valuenow") };
  });
  let keys = { found: false };
  if (found) {
    const key = found.orientation === "vertical" ? "ArrowRight" : "ArrowDown";
    for (let i = 0; i < 4; i++) await p.keyboard.press(key);
    await p.waitForTimeout(300);
    const after = await p.evaluate(frameSnap);
    const moved = after.boxes.some((g, i) => before.boxes[i] && ["left", "top", "width", "height"].some((k) => Math.abs(g[k] - before.boxes[i][k]) >= 4));
    const valueAfter = await p.evaluate(() => document.activeElement?.getAttribute("aria-valuenow"));
    keys = { found: true, orientation: found.orientation, moved, valueBefore: found.value, valueAfter };
  }
  await ctx.close();
  const met = dock.tabs > 0 && dock.tabsWired === dock.tabs && dock.separators > 0 && dock.separatorsGood === dock.separators && dock.closesGood === dock.closes && dock.tabsWithNestedControl === 0 && keys.found && keys.moved && keys.valueAfter !== keys.valueBefore;
  return { dock, keys, met };
}

// --- The shared views' C3, P1 and P3 (WP8.05) --------------------------------------------------------

async function measuresPage(browser, spec) {
  const m = spec.measures;
  const ctx = await context(browser);
  const p = await open(ctx, m.url, errors);
  await frameSteps(p, m.steps);
  return { ctx, page: p };
}

// Write through the server as a view does, by the read's or write's name.
async function written(p, name, values) {
  await p.evaluate(
    async ([name, values]) => {
      const answer = await fetch(new URL(`api/write/${name}`, document.baseURI), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      });
      if (!answer.ok) throw new Error(`the write ${name} was refused: ${await answer.text()}`);
    },
    [name, values],
  );
}

// The plot's first curve and its table's rows, as the page holds and shows them.
function plotted(id) {
  const panel = [...document.querySelectorAll("[data-view-id]")].find((node) => node.dataset.viewId === id);
  const trace = panel?.querySelector(".js-plotly-plot")?.data?.[0];
  const rows = [...(panel?.querySelectorAll(".np-views-plot-table tbody tr") ?? [])].map((row) => [...row.cells].map((cell) => cell.textContent));
  return { x: trace ? [...trace.x] : [], y: trace ? [...trace.y] : [], rows };
}

// The value under the pointer (WP8.21's D1), read before any probe is placed, since a probe within 8 px
// takes the readout: the pointer rests on each point's pixel, moved into the plot by 2 px where the
// point lies outside it, and the map's `hovered` is kept once it names the point under the pointer,
// within a pixel, and the readout ends with its text.
async function hovered(p, id, points) {
  await p.waitForTimeout(1000);
  const found = [];
  for (const point of points) {
    const { camera, plot } = (await state(p)).probes[id];
    const inside = (v, low, size) => Math.min(Math.max(v, low + 2), low + size - 2);
    const x0 = plot.left + plot.width / 2 + (point.r - camera.centre[0]) * camera.scale;
    const y0 = plot.top + plot.height / 2 - (point.z - camera.centre[1]) * camera.scale;
    const x = inside(x0, plot.left, plot.width), y = inside(y0, plot.top, plot.height);
    const r = camera.centre[0] + (x - plot.left - plot.width / 2) / camera.scale;
    const z = camera.centre[1] - (y - plot.top - plot.height / 2) / camera.scale;
    await p.mouse.move(x - 3, y);
    await p.mouse.move(x, y);
    const s = await until(
      p,
      (s) => {
        const q = s.probes[id], h = q.hovered;
        return h !== null && Math.abs(h.r_nm - r) <= 1 / camera.scale && Math.abs(h.z_nm - z) <= 1 / camera.scale && q.readout.endsWith(`, ${h.text}`);
      },
      10000,
    );
    const h = s?.probes[id].hovered;
    found.push(h ? { r_nm: h.r_nm, z_nm: h.z_nm, value: h.value, text: h.text, readout: s.probes[id].readout, moved: x !== x0 || y !== y0 } : null);
  }
  await p.mouse.move(0, 0);
  return found;
}

async function viewsC3(browser, spec, points) {
  const V = spec.views, m = spec.measures;
  const { ctx, page: p } = await measuresPage(browser, spec);
  await run(p, m.open.map);
  await until(p, (s) => (s.revs[V.map] || 0) >= 1, 60000);
  const hovers = await hovered(p, V.map, points);
  for (const point of points) await written(p, m.probe_write, { r_nm: point.r, z_nm: point.z });
  const s = await until(p, (s) => (s.probes[V.map]?.probes || []).length === points.length, 20000);
  const shown = s ? s.probes[V.map].probes : [];
  // The cut's plot and table at three places, typed in the map's form.
  await run(p, m.open.cut);
  await until(p, (s) => (s.revs[V.cut] || 0) >= 1, 60000);
  await run(p, "workspace:split-right");
  await until(p, (s) => s.groups.length === 2);
  await p.click(`[data-view-id="${V.cut}"] button[data-tool="table"]`);
  await until(p, (s) => s.probes[V.cut]?.table === true);
  const cuts = [];
  for (const at of m.cuts_nm) {
    await run(p, m.open.map);
    await p.waitForSelector(`[data-region="properties"] [data-field="${m.cut_field}"] input`, { timeout: 10000 });
    const before = (await state(p)).revs[V.cut] || 0;
    const field = p.locator(`[data-region="properties"] [data-field="${m.cut_field}"] input`);
    await field.fill(String(at));
    await field.press("Enter");
    await until(p, (s) => (s.revs[V.cut] || 0) > before && s.probes[V.map].cuts.some((c) => c.at_nm === at), 20000);
    await p.waitForTimeout(500);
    const cut = (await state(p)).probes[V.map].cuts.find((c) => `cut:${c.id}` === m.cut_field);
    cuts.push({ r_nm: cut?.at_nm ?? null, ...(await p.evaluate(plotted, V.cut)) });
  }
  await ctx.close();
  return { quantity: m.quantity, points: shown.map((q) => ({ r: q.r_nm, z: q.z_nm })), values: shown.map((q) => q.value), texts: shown.map((q) => q.text), placed: shown.length, cuts, hovers };
}

// P1: the molecule opened, its area split off and joined again, hidden behind another view and shown,
// built once on one canvas. The shared views' file opens the gallery's map and molecule by commands; a
// suite's file names `measures.molecule`, `{view, steps, activate, hide, table?, show?}`: the view, the steps
// that open it (and the table `table` beside it, whose first draw is timed from the steps' start), the
// steps that make it the active view, and those that open a view over it. `show`, else its own steps,
// shows it again: another tool's row, where every tool of a suite opens the same views.
async function viewsP1(browser, spec) {
  const V = spec.views, m = spec.measures;
  const served = m.molecule;
  const id = served ? served.view : V.molecule;
  const { ctx, page: p } = await measuresPage(browser, spec);
  let tableMs = null;
  if (served) {
    const started = Date.now();
    await frameSteps(p, served.steps);
    if (served.table) tableMs = (await until(p, (s) => (s.revs[served.table] || 0) >= 1, DRAW_MS)) ? Date.now() - started : null;
  } else {
    await run(p, m.open.map);
    await until(p, (s) => (s.revs[V.map] || 0) >= 1, 60000);
    await run(p, m.open.molecule);
  }
  const first = await until(p, (s) => (s.probes[id]?.draws || 0) >= 1, DRAW_MS);
  if (!first) {
    await ctx.close();
    return { drew: false, met: false };
  }
  const created = first.probes[id].canvasCreated;
  // A page that restored the project's views before its reset has mounted them once already.
  const mountedAtFirst = first.mounts[id];
  // The molecule is the active view before the split, so that the split moves it.
  if (served?.activate) await frameSteps(p, served.activate);
  const groupsAtFirst = (await state(p)).groups.length;
  const alone = (s) => (s.groups.find((g) => g.views.includes(id))?.views.length ?? 0) === 1;
  if (served && alone(await state(p))) return servedAloneP1(p, ctx, served, id, { created, mountedAtFirst, groupsAtFirst, tableMs });
  await run(p, "workspace:split-right");
  const split = await until(p, (s) => s.groups.length === groupsAtFirst + 1);
  await run(p, "workspace:move-to-next");
  const joined = await until(p, (s) => s.groups.length === groupsAtFirst);
  await p.waitForTimeout(700);
  if (served) await frameSteps(p, served.hide);
  else await run(p, m.open.map);
  await p.waitForTimeout(700);
  const hidden = await state(p);
  if (served) await frameSteps(p, served.show ?? served.steps);
  else await run(p, m.open.molecule);
  await p.waitForTimeout(1500);
  const shown = await state(p);
  await ctx.close();
  const q = shown.probes[id];
  const result = {
    drew: true, split: Boolean(split), moved: Boolean(joined), mounts: shown.mounts[id] - mountedAtFirst + 1, builds: q.builds, canvases: q.canvases,
    sameCanvas: q.canvasCreated === created, contextLost: Boolean(q.contextLost), drawsHidden: hidden.probes[id].draws, drawsShown: q.draws,
    hidden: !hidden.groups.some((g) => g.active === id),
  };
  if (served?.table) result.tableFirstDrawMs = tableMs;
  result.met = result.split && result.moved && result.mounts === 1 && result.builds === 1 && result.canvases === 1 && result.sameCanvas && !result.contextLost && result.drawsShown > result.drawsHidden;
  return result;
}

// A served molecule alone in its area, as each of a suite's views opens in an area of its own, cannot be split
// off first: it is moved into the next area, hidden behind the view there, shown again by `show`, then split off.
async function servedAloneP1(p, ctx, served, id, first) {
  await run(p, "workspace:move-to-next");
  const joined = await until(p, (s) => s.groups.length === first.groupsAtFirst - 1);
  await p.waitForTimeout(700);
  await frameSteps(p, served.hide);
  await p.waitForTimeout(700);
  const hidden = await state(p);
  await frameSteps(p, served.show ?? served.steps);
  await p.waitForTimeout(1500);
  const shown = await state(p);
  await run(p, "workspace:split-right");
  const split = await until(p, (s) => s.groups.length === first.groupsAtFirst);
  await p.waitForTimeout(1500);
  const last = await state(p);
  await ctx.close();
  const q = last.probes[id];
  const result = {
    drew: true, order: "moved, hidden, shown, split", split: Boolean(split), moved: Boolean(joined), mounts: last.mounts[id] - first.mountedAtFirst + 1,
    builds: q.builds, canvases: q.canvases, sameCanvas: q.canvasCreated === first.created, contextLost: Boolean(q.contextLost),
    drawsHidden: hidden.probes[id].draws, drawsShown: shown.probes[id].draws, hidden: !hidden.groups.some((g) => g.active === id),
  };
  if (served.table) result.tableFirstDrawMs = first.tableMs;
  result.met = result.split && result.moved && result.hidden && result.mounts === 1 && result.builds === 1 && result.canvases === 1 && result.sameCanvas && !result.contextLost && result.drawsShown > result.drawsHidden;
  return result;
}

async function viewsP3(browser, spec) {
  const V = spec.views, m = spec.measures;
  const { ctx, page: p } = await measuresPage(browser, spec);
  await run(p, m.open.cut);
  await until(p, (s) => (s.revs[V.cut] || 0) >= 1, 60000);
  await run(p, m.open.map);
  const first = await until(p, (s) => (s.probes[V.map]?.frames || 0) >= 1, 60000);
  if (!first) {
    await ctx.close();
    return { drew: false, met: false };
  }
  const created = first.probes[V.map].canvasCreated;
  // A page that restored the project's views before its reset has mounted them once already.
  const mountedAtFirst = first.mounts[V.map];
  const madeAtFirst = (await p.evaluate(() => window.__webgl())).made;
  await run(p, "workspace:split-right");
  const split = await until(p, (s) => s.groups.length === 2);
  await run(p, "workspace:move-to-next");
  const joined = await until(p, (s) => s.groups.length === 1);
  await p.waitForTimeout(700);
  await run(p, m.open.cut);
  await p.waitForTimeout(700);
  const hidden = await state(p);
  await run(p, m.open.map);
  await p.waitForTimeout(1500);
  const shown = await state(p);
  const webgl = await p.evaluate(() => window.__webgl());
  await ctx.close();
  const q = shown.probes[V.map];
  const result = {
    drew: true, split: Boolean(split), moved: Boolean(joined), mounts: shown.mounts[V.map] - mountedAtFirst + 1, sameCanvas: q.canvasCreated === created,
    contextLost: Boolean(q.contextLost), framesHidden: hidden.probes[V.map].frames, framesShown: q.frames, webglContexts: { ...webgl, madeAtFirst },
  };
  result.met = result.split && result.moved && result.mounts === 1 && result.sameCanvas && !result.contextLost && result.framesShown > result.framesHidden && webgl.made === madeAtFirst && webgl.live === 1;
  return result;
}

// --- Analysis's C3 and P3 (WP8.12) -----------------------------------------------------------------
// A suite's file whose `measures.analysis` names `{map, line, cuts, tabs}`: a probe written at each of exact.py's
// points and each cut as the map's marks write them, then the map's probes as it shows them, the line's first curve
// and its table, and the three bottom tabs' rows with the reads they show, for exact.py analysis. `measures.revolved`
// names `{node, group, map}`: the shown run turned in 3D, its revolution moved, hidden behind the map and shown.

const nodeRow = (item) => `[data-region="rail"] [data-node="${item}"]`;
const viewOf = (s, prefix, item) => Object.keys(s.probes).find((id) => id.startsWith(prefix) && decodeURIComponent(id).includes(`item=${item}`));

async function readServed(p, name) {
  return p.evaluate(async (name) => (await (await fetch(new URL(`api/read/${name}`, document.baseURI))).json()).value, name);
}

// The rows of the bottom panel's table, each row's cells' text, a cell with a box (a probe's r and z, RUL-8.12-7) the
// box's own, its groups' headers left out; read until two reads a second apart agree.
async function bottomRows(p, tab) {
  await p.click(tab);
  let last = null;
  for (let k = 0; k < 30; k++) {
    await p.waitForTimeout(1000);
    const rows = await p.evaluate(() =>
      [...document.querySelectorAll("[data-region='bottom'] .np-PanelView tbody tr:not(.np-views-group)")].map((row) =>
        [...row.children].map((cell) => cell.querySelector("input[data-field]")?.value ?? cell.textContent),
      ),
    );
    if (rows.length > 0 && JSON.stringify(rows) === JSON.stringify(last)) return rows;
    last = rows;
  }
  return last ?? [];
}

async function analysisC3(browser, spec, points) {
  const a = spec.measures.analysis;
  const { ctx, page: p } = await measuresPage(browser, spec);
  const root = (await readServed(p, "frame/project")).root;
  for (const point of points) await written(p, "analysis/probe", { root, r_nm: point.r, z_nm: point.z });
  for (const cut of a.cuts) await written(p, "analysis/cut", { root, axis: cut.axis, at_nm: cut.at_nm });
  await p.click(nodeRow(a.map));
  const mapped = await until(p, (s) => { const id = viewOf(s, "views:map", a.map); return id && (s.probes[id].frames || 0) > 0 && s.probes[id].probes.length >= points.length; }, DRAW_MS);
  const mapId = mapped ? viewOf(mapped, "views:map", a.map) : null;
  // The probes K3's keys placed on the same server are among them: exact.py reads every probe the file holds.
  await p.waitForTimeout(1000);
  const shown = mapId ? (await state(p)).probes[mapId].probes : [];
  await p.click(nodeRow(a.line));
  const lined = await until(p, (s) => { const id = viewOf(s, "views:plot", a.line); return id && (s.revs[id] || 0) >= 1; }, DRAW_MS);
  const lineId = lined ? viewOf(lined, "views:plot", a.line) : null;
  let line = null;
  if (lineId) {
    await p.click(`[data-view-id="${lineId}"] button[data-tool="table"]`);
    await until(p, (s) => s.probes[lineId]?.table === true, 10000);
    await p.waitForTimeout(500);
    line = { group: a.line.split("/").pop(), ...(await p.evaluate(plotted, lineId)) };
  }
  await run(p, "app:show-queue");
  await p.waitForTimeout(500);
  const tables = {};
  for (const [name, tab] of Object.entries(a.tabs)) {
    const rows = await bottomRows(p, tab);
    const read = await readServed(p, `analysis/${name === "cut-values" ? "cuts" : name}`);
    tables[name] = { rows, read_rows: read.rows ?? null, values: read.values ?? null };
  }
  await ctx.close();
  return {
    root, quantity: "potential", placed: shown.length,
    map: { points: shown.map((q) => ({ r: q.r_nm, z: q.z_nm })), values: shown.map((q) => q.value), texts: shown.map((q) => q.text) },
    line, tables,
  };
}

async function revolvedP3(browser, spec) {
  const r = spec.measures.revolved;
  const { ctx, page: p } = await measuresPage(browser, spec);
  const root = (await readServed(p, "frame/project")).root;
  // The map first, so that the revolution, opened beside it, can be moved and hidden behind it.
  await p.click(nodeRow(r.map));
  await until(p, (s) => { const id = viewOf(s, "views:map", r.map); return id && (s.probes[id].frames || 0) > 0; }, DRAW_MS);
  await written(p, "analysis/act", { root, node: r.node, action: "revolve" });
  await p.waitForSelector(nodeRow(r.group), { timeout: 30000 });
  await p.click(nodeRow(r.group));
  const first = await until(p, (s) => { const id = viewOf(s, "views:revolved", r.group); return id && (s.probes[id].frames || 0) >= 1; }, DRAW_MS);
  if (!first) {
    await ctx.close();
    return { drew: false, met: false };
  }
  const id = viewOf(first, "views:revolved", r.group);
  const mountedAtFirst = first.mounts[id];
  const groupsAtFirst = first.groups.length;
  // The canvas the revolution drew on is marked, and found marked once it has been moved, hidden and shown.
  await p.evaluate((id) => { [...document.querySelectorAll("[data-view-id]")].find((n) => n.dataset.viewId === id).querySelector("canvas").__p3 = true; }, id);
  const madeAtFirst = (await p.evaluate(() => window.__webgl())).made;
  await run(p, "workspace:split-right");
  const split = await until(p, (s) => s.groups.length === groupsAtFirst + 1);
  await run(p, "workspace:move-to-next");
  const joined = await until(p, (s) => s.groups.length === groupsAtFirst);
  await p.waitForTimeout(700);
  await p.click(nodeRow(r.map));
  await until(p, (s) => s.groups.some((g) => g.active === viewOf(s, "views:map", r.map)));
  await p.waitForTimeout(700);
  const hidden = await state(p);
  await p.click(nodeRow(r.group));
  await until(p, (s) => s.groups.some((g) => g.active === id));
  await p.waitForTimeout(1500);
  const shown = await state(p);
  const sameCanvas = await p.evaluate((id) => [...document.querySelectorAll("[data-view-id]")].find((n) => n.dataset.viewId === id)?.querySelector("canvas")?.__p3 === true, id);
  const webgl = await p.evaluate(() => window.__webgl());
  await ctx.close();
  const q = shown.probes[id];
  const result = {
    drew: true, order: "split, moved, hidden, shown", split: Boolean(split), moved: Boolean(joined), mounts: shown.mounts[id] - mountedAtFirst + 1, sameCanvas,
    contextLost: Boolean(q.contextLost), hidden: !hidden.groups.some((g) => g.active === id), framesHidden: hidden.probes[id].frames, framesShown: q.frames,
    webglContexts: { ...webgl, madeAtFirst },
  };
  result.met = result.split && result.moved && result.hidden && result.mounts === 1 && result.sameCanvas && !result.contextLost && result.framesShown > result.framesHidden && webgl.made === madeAtFirst && webgl.live === webgl.made;
  return result;
}

async function frameMain() {
  const spec = frameSpec();
  if (shots) fs.mkdirSync(shots, { recursive: true });
  const browser = await launch();
  const result = { script: "kit.cjs", phase, states: spec.states.map((s) => s.id), when: new Date().toISOString() };
  try {
    const first = await context(browser);
    Object.assign(result, await machine(browser, await open(first, spec.states[0].url, errors)));
    await first.close();
    if (wants("k1") || wants("k2") || wants("cut") || wants("words")) Object.assign(result, await frameLooks(browser, spec));
    if (wants("k3")) result.k3 = { light: await attempt(() => frameK3(browser, spec, "light")), dark: await attempt(() => frameK3(browser, spec, "dark")) };
    if (wants("k11")) result.k11 = await attempt(() => frameK11(browser, spec));
    if (spec.measures) {
      if (wants("c3") && flag("--points")) {
        const measured = spec.measures.analysis ? analysisC3 : viewsC3;
        result.c3 = await attempt(() => measured(browser, spec, JSON.parse(fs.readFileSync(flag("--points"), "utf8"))));
        if (flag("--c3")) fs.writeFileSync(flag("--c3"), JSON.stringify(result.c3));
      }
      if (wants("p1")) result.p1 = await attempt(() => viewsP1(browser, spec));
      if (wants("p3")) result.p3 = await attempt(() => (spec.measures.revolved ? revolvedP3(browser, spec) : viewsP3(browser, spec)));
    }
  } finally {
    await browser.close();
  }
  if (shots) fs.writeFileSync(path.join(shots, "index.json"), JSON.stringify(shot, null, 2) + "\n");
  result.origins = [...origins].sort();
  result.page_errors = errors;
  if (argv.includes("--json")) return console.log(JSON.stringify(result));
  const say = (label, text) => console.log(`${label.padEnd(30)} ${text}`);
  const mark = (m) => (m ? "pass" : "MISS");
  if (result.k1) say("K1 axe-core", `${result.k1.failing} of ${result.k1.runs} runs with a violation: ${mark(result.k1.met)}`);
  if (result.k2) say("K2 checkPage", `${result.k2.failing} of ${result.k2.runs} runs with a finding: ${mark(result.k2.met)}`);
  if (result.cut) {
    say("cut boxes", `${result.cut.failing} of ${result.cut.runs} runs with a number box cutting its value or a name cut short: ${mark(result.cut.met)}`);
    const named = new Map();
    for (const c of result.cut.cut) {
      if (c.failed !== undefined) named.set(`${c.state} (${c.theme})`, `not measured: ${c.failed}`);
      for (const b of c.boxes) named.set(`${c.state} ${b.region}/${b.table ?? b.field ?? b.label}`, `${b.name ? "name" : b.numeric ? "number" : "text, scrolled"}${b.clipped ? ", past its pane's edge" : ""} ${JSON.stringify(b.value)} ${b.needed} > ${b.width} px (${c.density})`);
    }
    for (const [where, what] of named) say(`  ${where}`, what);
  }
  for (const theme of ["light", "dark"]) {
    const r = result.k3?.[theme];
    if (r?.failed) say(`K3 keyboard (${theme})`, `failed: ${r.failed}`);
    else if (r) say(`K3 keyboard (${theme})`, `${r.actions.filter((a) => a.good).length} of ${r.actions.length} good${r.actions.filter((a) => !a.good).map((a) => ` x${a.action}`).join("")}: ${mark(r.met)}`);
  }
  if (result.k11) say("K11", `${mark(result.k11.met)} ${JSON.stringify({ ...result.k11, met: undefined })}`);
  for (const w of result.view_area ?? []) if (w.viewport[0] !== VIEWPORT.width || w.viewport[1] !== VIEWPORT.height) say(`views ${w.state}`, `${w.width} px wide at ${w.viewport.join(" x ")}`);
  if (result.c3) say("C3 probes placed", `${result.c3.placed} of ${JSON.parse(fs.readFileSync(flag("--points"), "utf8")).length}; ${result.c3.cuts?.length ?? 0} cuts; ${result.c3.hovers?.filter((h) => h !== null).length ?? 0} values under the pointer`);
  for (const m of ["p1", "p3"]) if (result[m]) say(m.toUpperCase(), `${mark(result[m].met)} ${JSON.stringify({ ...result[m], met: undefined })}`);
  say("origins", result.origins.join(", "));
  if (errors.length) say("page errors", `${errors.length}: ${errors[0]}`);
}

// --- main ---------------------------------------------------------------------------------------

// A mark whose script throws is recorded as failed and missed, and the marks after it still run.
async function attempt(measure) {
  try {
    return await measure();
  } catch (error) {
    console.error(`kit: ${error.stack || error.message}`);
    return { failed: String(error.message || error).slice(0, 300), met: false };
  }
}

async function main() {
  if (shots) fs.mkdirSync(shots, { recursive: true });
  const browser = await launch();
  const result = { script: "kit.cjs", phase, url, route, when: new Date().toISOString() };
  try {
    const first = await context(browser);
    Object.assign(result, await machine(browser, await open(first, url, errors)));
    await first.close();
    result.plugins = await plugins(browser, PLUGINS);
    if (phase !== "base" && (wants("k1") || wants("k2"))) {
      const runs = [];
      for (const theme of ["light", "dark"]) {
        for (const density of ["comfortable", "compact"]) {
          if (density === "compact" && !wants("k2")) continue;
          runs.push(await looks(browser, theme, density, density === "comfortable" && wants("k1")));
        }
      }
      Object.assign(result, judgeLooks(runs));
    }
    if (phase === "full") {
      if (wants("k3")) result.k3 = { light: await attempt(() => k3(browser, "light")), dark: await attempt(() => k3(browser, "dark")) };
      if (wants("k5")) result.k5 = await attempt(() => k5(browser));
      if (wants("k6")) result.k6 = await attempt(() => k6(browser));
      if (wants("k11")) result.k11 = await attempt(() => k11(browser));
      if (wants("c3") && flag("--points")) result.c3 = await attempt(() => c3(browser, JSON.parse(fs.readFileSync(flag("--points"), "utf8"))));
      if (wants("p1")) result.p1 = await attempt(() => p1(browser));
      if (wants("p3")) result.p3 = await attempt(() => p3(browser));
    }
  } catch (error) {
    console.error(`kit: ${error.stack || error.message}`);
    await browser.close();
    process.exit(1);
  }
  await browser.close();
  if (shots) {
    // A later phase's shots join an index already in the folder, as the failcheck's refused plugin does.
    const file = path.join(shots, "index.json");
    const kept = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")).filter((e) => !shot.some((n) => n.id === e.id)) : [];
    fs.writeFileSync(file, JSON.stringify([...kept, ...shot], null, 2) + "\n");
  }
  result.origins = [...origins].sort();
  result.page_errors = errors;
  if (argv.includes("--json")) return console.log(JSON.stringify(result));
  const say = (label, text) => console.log(`${label.padEnd(30)} ${text}`);
  const mark = (m) => (m ? "pass" : "MISS");
  say("renderer", result.gpu.renderer);
  say(`plugins (${phase})`, `${result.plugins.activated.join(", ")}: ${mark(result.plugins.met)}`);
  if (result.k1) say("K1 axe-core", `${result.k1.failing} of ${result.k1.runs} runs with a violation: ${mark(result.k1.met)}`);
  if (result.k2) say("K2 checkPage", `${result.k2.failing} of ${result.k2.runs} runs with a finding: ${mark(result.k2.met)}`);
  for (const theme of ["light", "dark"]) {
    const r = result.k3?.[theme];
    if (r?.failed) say(`K3 keyboard (${theme})`, `failed: ${r.failed}`);
    else if (r) say(`K3 keyboard (${theme})`, `${r.actions.filter((a) => a.good).length} of ${r.actions.length} good${r.actions.filter((a) => !a.good).map((a) => ` x${a.action}`).join("")}: ${mark(r.met)}`);
  }
  for (const m of ["k5", "k6", "k11", "p1", "p3"]) if (result[m]) say(m.toUpperCase(), `${mark(result[m].met)} ${JSON.stringify({ ...result[m], met: undefined, boxes: undefined, idleRequests: undefined })}`);
  if (result.c3) say("C3 probes placed", `${result.c3.placed} of ${result.c3.points.length}`);
  say("origins", result.origins.join(", "));
  if (errors.length) say("page errors", `${errors.length}: ${errors[0]}`);
}

(phase === "frame" ? frameMain : main)().catch((error) => {
  console.error(error);
  process.exit(1);
});
