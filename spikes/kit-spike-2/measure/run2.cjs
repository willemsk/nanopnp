// The second kit spike's measuring script: the same checks on both candidates, by keyboard, by named
// commands and by what the page reports through window.__spike (SPIKE2.md, "The contract").
//
//   node measure/run2.cjs <candidate dir> <url> --phase base|full [--only a,b]
//
// base: only the `fields` plugin is installed. full: `table` and `volume` are installed too.
// Writes <candidate dir>/results-<phase>.json and shots/, prints a summary, exits 0 once the checks
// have run whether or not they pass, and 1 if the page never becomes ready.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const AXE = require.resolve("axe-core/axe.min.js");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const ARGS = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"];
const MAP = "map:p1-r1:potential", CUT = "cut:p1-r1:potential", TABLE = "table:p1-r1:potential", VOL = "volume:p1-r1:potential";
const MAP_B = "map:p1-r2:cation";
const REGIONS = ["title", "activity", "tree", "workspace", "properties", "bottom"];
const VIEWPORT = { width: 1440, height: 900 };

const argv = process.argv.slice(2);
const [dir, url] = argv;
const flag = (name) => (argv.includes(name) ? argv[argv.indexOf(name) + 1] : null);
const phase = flag("--phase");
if (!dir || !url || !["base", "full"].includes(phase)) { console.error("usage: node run2.cjs <candidate dir> <url> --phase base|full [--only a,b]"); process.exit(1); }
const only = flag("--only") ? new Set(flag("--only").split(",")) : null;
const wants = (name) => !only || only.has(name);
const keys = JSON.parse(fs.readFileSync(path.join(dir, "keyboard.json"), "utf8")).actions;
const results = { candidate: path.basename(path.resolve(dir)), url, phase, when: new Date().toISOString() };

const state = (page) => page.evaluate(() => window.__spike.state());
const run = (page, id, args) => page.evaluate(([id, args]) => window.__spike.execute(id, args), [id, args || {}]);
const groupOf = (s, view) => s.groups.find((g) => g.views.includes(view));
const hasView = (s, view) => s.groups.some((g) => g.views.includes(view));
const until = async (page, holds, ms = 4000) => {
  const deadline = Date.now() + ms;
  for (;;) {
    const s = await state(page);
    try { if (holds(s)) return s; } catch { /* not yet */ }
    if (Date.now() > deadline) return null;
    await page.waitForTimeout(50);
  }
};

async function open(context) {
  const page = await context.newPage();
  page.on("pageerror", (error) => (results.pageErrors ||= []).push(String(error)));
  page.on("console", (m) => m.type() === "error" && (results.consoleErrors ||= []).push(m.text().slice(0, 200)));
  await page.goto(url);
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 45000 });
  return page;
}

async function play(page, action, vars = {}) {
  const steps = keys[action];
  if (!steps) throw new Error(`keyboard.json has no action "${action}"`);
  for (const step of steps) {
    if (step.press !== undefined) await page.keyboard.press(step.press);
    else if (step.type !== undefined) await page.keyboard.type(String(step.type).replace("$Z", vars.z ?? "2.5"));
    else if (step.wait !== undefined) await page.waitForTimeout(step.wait);
  }
}

// Plays an action by keyboard alone, then waits for what it should have done.
async function act(page, action, holds, ms = 4000) {
  const before = await state(page);
  let error = null;
  try { await play(page, action); } catch (e) { error = String(e.message || e); }
  const after = error ? null : await until(page, (s) => holds(s, before), ms);
  const focus = await page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body || el === document.documentElement) return { kept: false };
    const style = getComputedStyle(el);
    const ring = (style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0) || style.boxShadow !== "none";
    return { kept: true, ring, tag: el.tagName.toLowerCase(), role: el.getAttribute("role") };
  });
  return { action, ok: Boolean(after), error, focus };
}

const CHECKS = {
  "open-map": (s) => s.activeView === MAP && s.groups.length === 1,
  "open-cut": (s) => hasView(s, CUT) && hasView(s, MAP),
  "split-right": (s) => s.groups.length === 2 && groupOf(s, MAP) !== groupOf(s, CUT) && groupOf(s, CUT).box[0] > groupOf(s, MAP).box[0],
  "set-cut": (s, b) => s.cut["p1-r1"] === 2.5 && s.revs[CUT] > (b.revs[CUT] || 0) && s.revs[MAP] > (b.revs[MAP] || 0),
  "move-tab": (s) => s.groups.length === 1 && hasView(s, MAP) && hasView(s, CUT) && s.mounts[CUT] === 1 && s.mounts[MAP] === 1,
  "split-down": (s) => s.groups.length === 2 && groupOf(s, CUT).box[1] > groupOf(s, MAP).box[1] && s.mounts[CUT] === 1,
  "resize": (s, b) => Math.abs(groupOf(s, MAP).box[3] - groupOf(b, MAP).box[3]) >= 8,
  "open-table": (s) => hasView(s, TABLE),
  "close-view": (s) => !hasView(s, TABLE) && hasView(s, MAP),
  "open-volume": (s) => hasView(s, VOL) && (s.probes[VOL]?.frames || 0) >= 1,
  "toggle-theme": (s, b) => s.theme !== b.theme,
};
const ORDER = Object.keys(CHECKS);

async function audit(page, label) {
  await page.addScriptTag({ path: AXE });
  const found = await page.evaluate((tags) => window.axe.run(document, { runOnly: { type: "tag", values: tags } }), TAGS);
  return { state: label, violations: found.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help, example: v.nodes[0]?.html?.slice(0, 160) })) };
}

// The dock's structure, as a screen reader meets it: tabs wired to their panels, split handles that
// are real separators, and close controls that are reachable or deliberately hidden.
const dockAria = (page) => page.evaluate(() => {
  const root = document.querySelector('[data-region="workspace"]');
  const ids = (el, attr) => (el.getAttribute(attr) || "").split(/\s+/).filter(Boolean);
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const wired = tabs.filter((tab) => ids(tab, "aria-controls").some((id) => {
    const panel = document.getElementById(id);
    return panel && panel.getAttribute("role") === "tabpanel" && tab.id && ids(panel, "aria-labelledby").includes(tab.id);
  }));
  const separators = [...root.querySelectorAll('[role="separator"]')].filter((el) => el.offsetParent !== null);
  const goodSeparators = separators.filter((el) => el.tabIndex >= 0 && el.hasAttribute("aria-valuenow") && el.hasAttribute("aria-orientation") && (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby")));
  const closes = tabs.flatMap((tab) => [...tab.querySelectorAll('[class*="lose"], [aria-label^="Close"], [title^="Close"]')]);
  const goodCloses = closes.filter((el) => el.closest('[aria-hidden="true"]') || (el.tabIndex >= 0 && (el.getAttribute("aria-label") || el.getAttribute("title") || el.textContent.trim())));
  const nested = tabs.filter((tab) => tab.querySelector('button:not([aria-hidden="true"]), [role="button"]:not([aria-hidden="true"]), a[href]'));
  return { tabs: tabs.length, tabsWired: wired.length, separators: separators.length, separatorsGood: goodSeparators.length, closes: closes.length, closesGood: goodCloses.length, tabsWithNestedControl: nested.length };
});

// A split handle moved by the keyboard, as the window-splitter pattern asks.
async function separatorKeys(page) {
  const before = await state(page);
  const found = await page.evaluate(() => {
    const el = [...document.querySelectorAll('[data-region="workspace"] [role="separator"]')].find((s) => s.offsetParent !== null && s.tabIndex >= 0);
    if (!el) return null;
    el.focus();
    return el.getAttribute("aria-orientation");
  });
  if (!found) return { found: false };
  const key = found === "vertical" ? "ArrowRight" : "ArrowDown";
  for (let i = 0; i < 4; i++) await page.keyboard.press(key);
  await page.waitForTimeout(300);
  const after = await state(page);
  const moved = after.groups.some((g, i) => before.groups[i] && g.box.some((v, k) => Math.abs(v - before.groups[i].box[k]) >= 4));
  const value = await page.evaluate(() => document.activeElement?.getAttribute("aria-valuenow"));
  return { found: true, orientation: found, moved, valueNowAfter: value };
}

async function scenario(browser, theme) {
  const context = await browser.newContext({ viewport: VIEWPORT, deviceScaleFactor: 2, colorScheme: "light" });
  const page = await open(context);
  const out = { theme, actions: [], audits: [] };
  if (theme === "dark") await play(page, "toggle-theme");
  await page.waitForTimeout(300);
  if (wants("audit")) out.audits.push(await audit(page, "empty"));
  fs.mkdirSync(path.join(dir, "shots"), { recursive: true });
  for (const action of ORDER) {
    if (theme === "dark" && action === "toggle-theme") break;
    const step = await act(page, action, CHECKS[action], action === "open-volume" ? 30000 : 4000);
    out.actions.push(step);
    if (action === "split-right") {
      await page.waitForTimeout(600);
      if (wants("audit")) out.audits.push(await audit(page, "two groups"));
      out.dock = await dockAria(page);
      if (theme === "light") out.separator = await separatorKeys(page);
      await page.screenshot({ path: path.join(dir, "shots", `workspace-${theme}.png`) });
    }
    if (action === "open-table" && wants("audit")) { await page.waitForTimeout(300); out.audits.push(await audit(page, "with table")); }
    if (action === "open-volume") {
      await page.waitForTimeout(1500);
      if (wants("audit")) out.audits.push(await audit(page, "with volume"));
      await page.screenshot({ path: path.join(dir, "shots", `volume-${theme}.png`) });
    }
  }
  if (theme === "light") out.regions = await regions(page);
  await context.close();
  return out;
}

async function regions(page) {
  const walk = async (key) => {
    const seen = new Set();
    for (let i = 0; i < 200; i++) {
      await page.keyboard.press(key);
      const name = await page.evaluate(() => document.activeElement?.closest("[data-region]")?.getAttribute("data-region") || null);
      if (name) seen.add(name);
      if (REGIONS.every((r) => seen.has(r))) return { reached: [...seen], presses: i + 1 };
    }
    return { reached: [...seen], missing: REGIONS.filter((r) => !seen.has(r)), presses: 200 };
  };
  return { forward: await walk("Tab"), backward: await walk("Shift+Tab") };
}

// A 3D view moved, hidden and shown must keep its content and its WebGL context; then it plays.
async function volume(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context);
  await run(page, "fields:open-map", { run: "p1-r1", quantity: "potential" });
  await until(page, (s) => hasView(s, MAP));
  await run(page, "volume:open", { run: "p1-r1", quantity: "potential" });
  const first = await until(page, (s) => (s.probes[VOL]?.frames || 0) >= 1, 30000);
  if (!first) { await context.close(); return { drew: false }; }
  const created = first.probes[VOL].canvasCreated;
  await run(page, "workspace:split-right");
  const split = await until(page, (s) => s.groups.length === 2);
  await run(page, "workspace:move-next");
  const joined = await until(page, (s) => s.groups.length === 1);
  await run(page, "workspace:activate", { view: MAP });
  await page.waitForTimeout(700);
  await run(page, "workspace:activate", { view: VOL });
  await page.waitForTimeout(700);
  const back = await state(page);
  const f0 = back.probes[VOL].frames, t0 = Date.now();
  await run(page, "volume:play");
  await page.waitForTimeout(4000);
  await run(page, "volume:stop");
  const played = await state(page);
  const seconds = (Date.now() - t0) / 1000;
  await context.close();
  return {
    drew: true, movedThroughGroups: Boolean(split && joined), mounts: back.mounts[VOL], sameCanvas: back.probes[VOL].canvasCreated === created,
    contextLost: Boolean(back.probes[VOL].contextLost), framesWhilePlaying: played.probes[VOL].frames - f0, framesPerSecond: Math.round(((played.probes[VOL].frames - f0) / seconds) * 10) / 10,
    renderer: played.probes[VOL].renderer || null,
  };
}

// A command asked for from outside the page, as a script or an assistant would.
async function outside(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context);
  await page.waitForTimeout(500);
  const before = (await state(page)).theme;
  await context.request.post(new URL("/api/dev/command", url).href, { data: { id: "app:toggle-theme" } });
  const flipped = await until(page, (s) => s.theme !== before, 2000);
  await context.request.post(new URL("/api/dev/command", url).href, { data: { id: "fields:open-map", args: { run: "p1-r2", quantity: "cation" } } });
  const opened = await until(page, (s) => hasView(s, MAP_B), 4000);
  const listed = (await state(page)).commands;
  await context.close();
  return { themeFlipped: Boolean(flipped), viewOpened: Boolean(opened), commands: listed.length };
}

async function response(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context);
  for (const action of ["open-map", "open-cut", "split-right"]) await act(page, action, CHECKS[action]);
  const steps = keys["set-cut"], last = steps[steps.length - 1], times = [];
  for (let i = 0; i < 23; i++) {
    const z = (((i * 37) % 180) / 10 - 9).toFixed(1);
    for (const step of steps.slice(0, -1)) {
      if (step.press !== undefined) await page.keyboard.press(step.press);
      else if (step.type !== undefined) await page.keyboard.type(String(step.type).replace("$Z", z));
      else if (step.wait !== undefined) await page.waitForTimeout(step.wait);
    }
    await page.evaluate((id) => {
      const from = window.__spike.state().revs[id] || 0, t0 = performance.now();
      window.__timed = new Promise((resolve) => {
        const tick = () => (window.__spike.state().revs[id] > from ? resolve(performance.now() - t0) : requestAnimationFrame(tick));
        tick();
      });
    }, CUT);
    await page.keyboard.press(last.press);
    const ms = await page.evaluate(() => Promise.race([window.__timed, new Promise((r) => setTimeout(() => r(null), 5000))]));
    if (i >= 3) times.push(ms);
    await page.waitForTimeout(250);
  }
  await context.close();
  const good = times.filter((t) => t !== null).sort((a, b) => a - b);
  const at = (q) => (good.length ? Math.round(good[Math.min(good.length - 1, Math.ceil(q * good.length) - 1)] * 10) / 10 : null);
  return { counted: times.length, lost: times.length - good.length, medianMs: at(0.5), p95Ms: at(0.95) };
}

async function tabs(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const a = await open(context), b = await open(context);
  await a.bringToFront();
  const sa = await act(a, "open-map", CHECKS["open-map"]);
  await b.bringToFront();
  const sb = await act(b, "open-map-b", (s) => s.activeView === MAP_B);
  await a.reload(); await b.reload();
  for (const page of [a, b]) await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 45000 });
  await a.waitForTimeout(500);
  const ra = await state(a), rb = await state(b);
  await context.close();
  return { openedA: sa.ok, openedB: sb.ok, keptA: ra.activeView === MAP && !hasView(ra, MAP_B), keptB: rb.activeView === MAP_B && !hasView(rb, MAP) };
}

async function restore(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context);
  for (const action of ["open-map", "open-cut", "split-right", "set-cut"]) await act(page, action, CHECKS[action]);
  await page.waitForTimeout(300);
  const before = await state(page);
  await page.reload();
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 45000 });
  await until(page, (s) => [MAP, CUT].every((id) => (s.revs[id] || 0) > 0), 8000);
  const after = await state(page);
  await context.close();
  const shape = (s) => s.groups.map((g) => [...g.views].sort().join(",")).sort().join(" | ");
  const near = (x, y) => x && y && x.box.every((v, i) => Math.abs(v - y.box[i]) <= 2);
  return {
    groups: shape(before) === shape(after), sizes: near(groupOf(before, MAP), groupOf(after, MAP)) && near(groupOf(before, CUT), groupOf(after, CUT)),
    cut: after.cut["p1-r1"] === 2.5, activeView: before.activeView === after.activeView, remounted: after.mounts[MAP] === 1 && after.mounts[CUT] === 1,
  };
}

async function push(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  await context.request.post(new URL("/api/dev/reset", url).href);
  const page = await open(context);
  await page.waitForTimeout(1500);
  const requests = [];
  const note = (request) => { if (!request.url().includes("/api/events")) requests.push(request.url()); };
  page.on("request", note);
  await page.waitForTimeout(10000);
  page.off("request", note);
  const was = (await state(page)).runs["p2-r3"];
  await context.request.post(new URL("/api/dev/finish", url).href);
  const told = Boolean(await until(page, (s) => s.runs["p2-r3"] === "solved", 2000));
  await context.request.post(new URL("/api/dev/reset", url).href);
  await context.close();
  return { idleRequestsIn10s: requests.length, idleRequests: requests.slice(0, 5), runningAtStart: was === "running", solvedWithin2s: told };
}

// With only `fields` installed: the host starts, lists it alone, and offers no other plugin's command.
async function base(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await open(context);
  const s = await state(page);
  const opened = await act(page, "open-map", CHECKS["open-map"]);
  await context.close();
  return { plugins: s.plugins.map((p) => p.name), noTable: !s.commands.includes("table:open"), noVolume: !s.commands.includes("volume:open"), mapOpens: opened.ok };
}

(async () => {
  const browser = await chromium.launch({ args: ARGS });
  try {
    if (phase === "base") results.base = await base(browser);
    else {
      const first = await browser.newContext(); const probe = await open(first);
      const s = await state(probe); results.plugins = s.plugins; results.commands = s.commands; await first.close();
      if (wants("keyboard") || wants("audit")) { results.light = await scenario(browser, "light"); results.dark = await scenario(browser, "dark"); }
      if (wants("volume")) results.volume = await volume(browser);
      if (wants("outside")) results.outside = await outside(browser);
      if (wants("response")) results.response = await response(browser);
      if (wants("tabs")) results.tabs = await tabs(browser);
      if (wants("restore")) results.restore = await restore(browser);
      if (wants("push")) results.push = await push(browser);
    }
  } catch (error) {
    console.error(`run2.cjs: ${error.message}`);
    await browser.close();
    process.exit(1);
  }
  await browser.close();
  fs.writeFileSync(path.join(dir, only ? "results-partial.json" : `results-${phase}.json`), JSON.stringify(results, null, 2));
  const say = (label, value) => console.log(`${label.padEnd(36)} ${value}`);
  if (results.base) say("base: plugins, and no others' commands", JSON.stringify(results.base));
  if (results.plugins) say("plugins loaded", results.plugins.map((p) => `${p.name} ${p.version}`).join(", "));
  for (const theme of ["light", "dark"]) {
    const r = results[theme]; if (!r) continue;
    say(`keyboard actions (${theme})`, `${r.actions.filter((a) => a.ok).length} of ${r.actions.length}` + r.actions.filter((a) => !a.ok).map((a) => ` ✕${a.action}`).join(""));
    say(`focus kept and ringed (${theme})`, `${r.actions.filter((a) => a.focus.kept && a.focus.ring).length} of ${r.actions.length}`);
    for (const a of r.audits) say(`axe ${theme}, ${a.state}`, a.violations.length ? a.violations.map((v) => `${v.id}×${v.nodes}`).join(", ") : "no violation");
    if (r.dock) say(`dock structure (${theme})`, JSON.stringify(r.dock));
    if (r.separator) say("split handle by keyboard", JSON.stringify(r.separator));
    if (r.regions) say("regions by Tab / Shift+Tab", `${r.regions.forward.reached.length} of 6 / ${r.regions.backward.reached.length} of 6` + (r.regions.forward.missing ? ` missing ${r.regions.forward.missing}` : ""));
  }
  if (results.volume) say("3D view moved, hidden, played", JSON.stringify(results.volume));
  if (results.outside) say("commands from outside the page", JSON.stringify(results.outside));
  if (results.response) say("typed cut to redrawn line", `median ${results.response.medianMs} ms, p95 ${results.response.p95Ms} ms, lost ${results.response.lost}`);
  if (results.tabs) say("a state per browser tab", JSON.stringify(results.tabs));
  if (results.restore) say("workspace after a reload", JSON.stringify(results.restore));
  if (results.push) say("idle, then a pushed event", JSON.stringify({ ...results.push, idleRequests: undefined }));
  if (results.pageErrors) say("page errors", results.pageErrors.length + ": " + results.pageErrors[0]);
  if (results.consoleErrors) say("console errors", results.consoleErrors.length + ": " + results.consoleErrors[0]);
})();
