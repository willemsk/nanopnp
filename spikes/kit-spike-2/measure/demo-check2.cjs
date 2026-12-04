// Checks a demo build served statically: loads, plugins load at run time, a map and the 3D view open, no request off its origin.
const { chromium } = require("playwright");
const url = process.argv[2];
(async () => {
  const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [], foreign = []; let requests = 0;
  page.on("pageerror", (e) => errors.push(String(e))); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("request", (r) => { requests++; if (!r.url().startsWith(url) && !/^(data|blob):/.test(r.url())) foreign.push(r.url()); });
  await page.goto(url);
  await page.waitForFunction(() => window.__spike && window.__spike.ready === true, null, { timeout: 45000 });
  await page.evaluate(() => window.__spike.execute("fields:open-map", { run: "p1-r1", quantity: "potential" }));
  await page.evaluate(() => window.__spike.execute("volume:open", { run: "p1-r1", quantity: "potential" }));
  await page.waitForFunction(() => (window.__spike.state().probes["volume:p1-r1:potential"]?.frames || 0) >= 1, null, { timeout: 30000 });
  const s = await page.evaluate(() => window.__spike.state());
  const button = page.getByRole("button", { name: /simulate/i }); const has = await button.count(); if (has) await button.first().click();
  await page.waitForTimeout(500);
  console.log(JSON.stringify({ requests, foreign, errors, plugins: s.plugins.map((p) => p.name), views: s.groups.flatMap((g) => g.views), simulateButton: has, p2r3: await page.evaluate(() => window.__spike.state().runs["p2-r3"]) }));
  await browser.close();
})();
