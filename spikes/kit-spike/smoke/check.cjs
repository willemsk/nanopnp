const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"] });
  for (const url of ["http://127.0.0.1:8800/", "http://127.0.0.1:8810/"]) {
    const page = await browser.newPage(); const errors = [];
    page.on("pageerror", (e) => errors.push(String(e))); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    await page.goto(url);
    await page.waitForFunction(() => window.__smoke, null, { timeout: 30000 });
    const smoke = await page.evaluate(() => window.__smoke);
    const drawn = await page.evaluate(() => document.querySelectorAll(".js-plotly-plot").length);
    if (url.includes("8800")) { await page.request.post(url + "api/dev/finish"); await page.waitForFunction(() => window.__finished, null, { timeout: 3000 }); await page.request.post(url + "api/dev/reset"); }
    console.log(url, JSON.stringify(smoke), "plots", drawn, "finished", await page.evaluate(() => window.__finished || null), "errors", errors);
    await page.screenshot({ path: `smoke/${url.includes("8800") ? "http" : "demo"}.png` });
  }
  await browser.close();
})();
