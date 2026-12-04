// Checks a demo build served statically: loads, no error, no request off its origin, a map opens by keyboard.
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
const [dir, url] = process.argv.slice(2);
(async () => {
  const keys = JSON.parse(fs.readFileSync(path.join(dir, "keyboard.json"), "utf8")).actions;
  const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [], foreign = []; let requests = 0;
  page.on("pageerror", (e) => errors.push(String(e))); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("request", (r) => { requests++; if (!r.url().startsWith(url) && !r.url().startsWith("data:") && !r.url().startsWith("blob:")) foreign.push(r.url()); });
  await page.goto(url);
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 30000 });
  for (const action of ["open-map", "open-cut", "split-right"]) for (const s of keys[action]) { if (s.press) await page.keyboard.press(s.press); else if (s.type !== undefined) await page.keyboard.type(s.type); else if (s.wait) await page.waitForTimeout(s.wait); }
  await page.waitForTimeout(1500);
  const state = await page.evaluate(() => window.__spike.state());
  const button = page.getByRole("button", { name: /simulate/i });
  const has = await button.count(); if (has) await button.first().click();
  await page.waitForTimeout(500);
  const after = await page.evaluate(() => window.__spike.state().runs["p2-r3"]);
  await page.screenshot({ path: path.join(dir, "shots", "demo.png") });
  console.log(JSON.stringify({ requests, foreign, errors, groups: state.groups.length, revs: state.revs, simulateButton: has, p2r3: after }));
  await browser.close();
})();
