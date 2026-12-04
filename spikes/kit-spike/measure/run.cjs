// The kit spike's one measuring script: the same checks on every candidate, by keyboard and by what
// the page reports through window.__spike.state() (SPIKE.md, "The contract").
//
//   node measure/run.cjs <candidate dir> <url> [--only audit,keyboard,response,tabs,restore,push,shots]
//
// Writes <candidate dir>/results.json and <candidate dir>/shots/*.png, prints a summary, exits 0 once
// the checks have run whether or not they pass, and 1 if the page never becomes ready.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const AXE = require.resolve("axe-core/axe.min.js");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const ARGS = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"];
const MAP = "map:p1-r1:potential", CUT = "cut:p1-r1:potential", TABLE = "table:p1-r1:potential";
const MAP_B = "map:p1-r2:cation";
const VIEWPORT = { width: 1440, height: 900 };

const [dir, url, ...rest] = process.argv.slice(2);
if (!dir || !url) { console.error("usage: node run.cjs <candidate dir> <url> [--only a,b]"); process.exit(1); }
const only = rest[0] === "--only" ? new Set(rest[1].split(",")) : null;
const wants = (name) => !only || only.has(name);
const keys = JSON.parse(fs.readFileSync(path.join(dir, "keyboard.json"), "utf8")).actions;
const results = { candidate: path.basename(path.resolve(dir)), url, when: new Date().toISOString() };

const state = (page) => page.evaluate(() => window.__spike.state());
const groupOf = (s, view) => s.groups.find((g) => g.views.includes(view));
const hasView = (s, view) => s.groups.some((g) => g.views.includes(view));

async function open(context) {
  const page = await context.newPage();
  page.on("pageerror", (error) => (results.pageErrors ||= []).push(String(error)));
  await page.goto(url);
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 30000 });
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

// Plays an action by keyboard alone, then waits up to 4 s for what it should have done.
async function act(page, action, holds, vars) {
  const before = await state(page);
  let error = null;
  try { await play(page, action, vars); } catch (e) { error = String(e.message || e); }
  const deadline = Date.now() + 4000;
  let after = await state(page), ok = false;
  while (!error && Date.now() < deadline) {
    after = await state(page);
    try { ok = Boolean(holds(after, before)); } catch { ok = false; }
    if (ok) break;
    await page.waitForTimeout(50);
  }
  const focus = await page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body || el === document.documentElement) return { kept: false };
    const box = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    const ring = style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0 || style.boxShadow !== "none";
    return { kept: true, onScreen: box.width > 0 && box.bottom > 0 && box.top < innerHeight, ring, tag: el.tagName.toLowerCase(), role: el.getAttribute("role") };
  });
  return { action, ok, error, focus, after };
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
  "toggle-theme": (s, b) => s.theme !== b.theme,
};
const ORDER = Object.keys(CHECKS);

async function audit(page, label) {
  await page.addScriptTag({ path: AXE });
  const found = await page.evaluate((tags) => window.axe.run(document, { runOnly: { type: "tag", values: tags } }), TAGS);
  return { state: label, violations: found.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help, example: v.nodes[0]?.html?.slice(0, 160) })) };
}

async function scenario(browser, theme) {
  const context = await browser.newContext({ viewport: VIEWPORT, deviceScaleFactor: 2, colorScheme: "light" });
  const page = await open(context);
  const out = { theme, actions: [], audits: [] };
  if (theme === "dark") await play(page, "toggle-theme");
  await page.waitForTimeout(300);
  out.themeReported = (await state(page)).theme;
  if (wants("audit")) out.audits.push(await audit(page, "empty"));
  for (const action of ORDER) {
    const step = await act(page, action, CHECKS[action]);
    out.actions.push({ action, ok: step.ok, error: step.error, focus: step.focus });
    if (action === "split-right") {
      await page.waitForTimeout(600);
      if (wants("audit")) out.audits.push(await audit(page, "two groups"));
      if (wants("shots")) {
        fs.mkdirSync(path.join(dir, "shots"), { recursive: true });
        await page.screenshot({ path: path.join(dir, "shots", `workspace-${theme}.png`) });
      }
    }
    if (action === "open-table" && wants("audit")) { await page.waitForTimeout(300); out.audits.push(await audit(page, "with table")); }
    if (theme === "dark" && action === "close-view") break; // the theme was toggled at the start
  }
  if (theme === "light") out.regions = await regions(page);
  await context.close();
  return out;
}

// Tab from wherever focus is: every region must be reachable, forwards and backwards, with no trap.
async function regions(page) {
  const walk = async (key) => {
    const seen = new Set();
    for (let i = 0; i < 120; i++) {
      await page.keyboard.press(key);
      const name = await page.evaluate(() => document.activeElement?.closest("[data-region]")?.getAttribute("data-region") || null);
      if (name) seen.add(name);
      if (seen.size === 4) return { reached: [...seen], presses: i + 1 };
    }
    return { reached: [...seen], presses: 120 };
  };
  return { forward: await walk("Tab"), backward: await walk("Shift+Tab") };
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
  for (const page of [a, b]) await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 30000 });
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
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 30000 });
  await page.waitForFunction((ids) => ids.every((id) => (window.__spike.state().revs[id] || 0) > 0), [MAP, CUT], { timeout: 8000 }).catch(() => {});
  const after = await state(page);
  await context.close();
  const shape = (s) => s.groups.map((g) => [...g.views].sort().join(",")).sort().join(" | ");
  const near = (x, y) => x && y && x.box.every((v, i) => Math.abs(v - y.box[i]) <= 2);
  return {
    groups: shape(before) === shape(after), sizes: near(groupOf(before, MAP), groupOf(after, MAP)) && near(groupOf(before, CUT), groupOf(after, CUT)),
    cut: after.cut["p1-r1"] === 2.5, activeView: before.activeView === after.activeView,
    remounted: after.mounts[MAP] === 1 && after.mounts[CUT] === 1,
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
  const told = await page.waitForFunction(() => window.__spike.state().runs["p2-r3"] === "solved", null, { timeout: 2000 }).then(() => true, () => false);
  await context.request.post(new URL("/api/dev/reset", url).href);
  await context.close();
  return { idleRequestsIn10s: requests.length, idleRequests: requests.slice(0, 5), runningAtStart: was === "running", solvedWithin2s: told };
}

(async () => {
  const browser = await chromium.launch({ args: ARGS });
  try {
    if (wants("keyboard") || wants("audit") || wants("shots")) { results.light = await scenario(browser, "light"); results.dark = await scenario(browser, "dark"); }
    if (wants("response")) results.response = await response(browser);
    if (wants("tabs")) results.tabs = await tabs(browser);
    if (wants("restore")) results.restore = await restore(browser);
    if (wants("push")) results.push = await push(browser);
  } catch (error) {
    console.error(`run.cjs: ${error.message}`);
    await browser.close();
    process.exit(1);
  }
  await browser.close();
  fs.writeFileSync(path.join(dir, only ? "results-partial.json" : "results.json"), JSON.stringify(results, null, 2));
  const say = (label, value) => console.log(`${label.padEnd(34)} ${value}`);
  for (const theme of ["light", "dark"]) {
    const run = results[theme]; if (!run) continue;
    say(`keyboard actions (${theme})`, `${run.actions.filter((a) => a.ok).length} of ${run.actions.length}` + run.actions.filter((a) => !a.ok).map((a) => ` ✕${a.action}`).join(""));
    say(`focus kept after each (${theme})`, `${run.actions.filter((a) => a.focus.kept).length} of ${run.actions.length}`);
    for (const a of run.audits) say(`axe ${theme}, ${a.state}`, a.violations.length ? a.violations.map((v) => `${v.id}×${v.nodes}`).join(", ") : "no violation");
    if (run.regions) say("regions by Tab / Shift+Tab", `${run.regions.forward.reached.length} of 4 / ${run.regions.backward.reached.length} of 4`);
  }
  if (results.response) say("typed cut to redrawn line", `median ${results.response.medianMs} ms, p95 ${results.response.p95Ms} ms, lost ${results.response.lost}`);
  if (results.tabs) say("a state per browser tab", JSON.stringify(results.tabs));
  if (results.restore) say("workspace after a reload", JSON.stringify(results.restore));
  if (results.push) say("idle, then a pushed event", JSON.stringify({ ...results.push, idleRequests: undefined }));
  if (results.pageErrors) say("page errors", results.pageErrors.length + ": " + results.pageErrors[0]);
})();
