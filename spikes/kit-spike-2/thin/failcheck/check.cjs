// Shows that plugins which fail to load do not take the host down. Run by failcheck/run.sh.
const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(process.argv[2]);
  await page.waitForFunction(() => window.__spike && window.__spike.ready, null, { timeout: 30000 });
  await page.evaluate(() => window.__spike.execute("fields:open-map", { run: "p1-r1", quantity: "potential" }));
  await page.waitForTimeout(1500);
  const s = await page.evaluate(() => window.__spike.state());
  await page.getByRole("button", { name: /^Plugins:/ }).click();
  await page.waitForTimeout(300);
  const listed = await page.locator(".plugin-list li").allTextContents();
  await page.screenshot({ path: process.argv[3] });
  console.log(JSON.stringify({ ready: true, activated: s.plugins.map((p) => p.name), mapOpened: s.activeView, hostCommands: s.commands.filter((c) => c.startsWith("workspace:")).length, futureCommand: s.commands.includes("future:hello"), listed, pageErrors: errors }, null, 1));
  await browser.close();
})();
