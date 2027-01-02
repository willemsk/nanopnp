// The component tests of web/tests/ (SPECIFICATION.md §7.1): each draws one view, or the whole page, in a real
// headless Chromium over the answers recorded in tests/answers/, with no workbench's server. `uv run just web-test`
// runs them. As build.mjs, this file is not type-checked.
import { existsSync, readFileSync, statSync } from "node:fs";
import { dirname, extname, join, normalize, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { playwright } from "@vitest/browser-playwright";
import { chromium } from "playwright";
import { defineConfig } from "vitest/config";
import { BaseSequencer } from "vitest/node";
import { PATIENCE_MS } from "./tests/patience.ts";

const web = dirname(fileURLToPath(import.meta.url));

// The browser: the one named, else Playwright's own, else the headless shell that a session's container links.
function browser() {
  const named = process.env.NANOPNP_CHROMIUM;
  if (named) return named;
  if (existsSync(chromium.executablePath())) return undefined;
  const linked = join(process.env.PLAYWRIGHT_BROWSERS_PATH ?? "", "chromium_headless_shell");
  return process.env.PLAYWRIGHT_BROWSERS_PATH && existsSync(linked) ? linked : undefined;
}

// The same as `tests/gui/gui_server.py`'s BROWSER_ARGS: WebGL in software, and text without subpixels.
const DRAWING = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader", "--disable-lcd-text"];
// A key scrolls at once: Chromium drops the scroll's animation, and so the scroll, where the frame after the key takes
// longer than it, some 0.15 s, as on a busy computer.
const ARGS = [...DRAWING, "--disable-smooth-scrolling"];

// What the built front end holds beside its modules, and the recorded answers, each sent from where it lies, as it is:
// Vite would rewrite a script it serves itself.
const FILES = [
  ["/plugins/views/molstar/", join(web, "vendor", "molstar")],
  ["/katex/", join(web, "vendor", "katex")],
  ["/fonts.css", join(web, "fonts.css")],
  ["/fonts/", join(web, "vendor", "fonts")],
  ["/tests/answers/", join(web, "tests", "answers")],
  // The explainers of the documentation, at the places that they have on the site beside one another.
  ["/javascripts/explainers/", resolve(web, "..", "docs", "javascripts", "explainers")],
  ["/_generated/explainers/katex/", join(web, "vendor", "katex")],
  ["/_generated/explainers/maps/", join(web, "tests", "explainers", "data", "maps")],
  ["/tests/explainers/data/", join(web, "tests", "explainers", "data")],
  ["/tokens.css", resolve(web, "..", "docs", "design", "tokens.css")],
];
const TYPES = {
  ".js": "text/javascript",
  ".mjs": "text/javascript",
  ".css": "text/css",
  ".json": "application/json",
  ".woff2": "font/woff2",
};

const asTheyAre = {
  name: "files-as-they-are",
  configureServer(server) {
    server.middlewares.use((request, response, next) => {
      const path = decodeURIComponent(new URL(request.url ?? "/", "http://localhost").pathname);
      for (const [prefix, from] of FILES) {
        if (!path.startsWith(prefix)) continue;
        const file = prefix.endsWith("/") ? normalize(join(from, path.slice(prefix.length))) : from;
        if (!(file === from || file.startsWith(from + sep)) || !existsSync(file) || !statSync(file).isFile()) continue;
        response.setHeader("Content-Type", TYPES[extname(file)] ?? "application/octet-stream");
        response.end(readFileSync(file));
        return;
      }
      next();
    });
  },
};

// A page's point is the test frame's, whose box stands in the browser's own page.
async function offset(context) {
  const box = await (await (await context.frame()).frameElement()).boundingBox();
  if (box === null) throw new Error("the test's frame has no box");
  return box;
}

/** The real mouse, step by step: `tests/browser.ts` types the steps. */
async function mouse(context, steps) {
  const { mouse: real } = context.page;
  for (const step of steps) {
    const { button = "left" } = step;
    if ("x" in step) {
      const { x, y } = await offset(context);
      const at = [x + step.x, y + step.y];
      if (step.do === "move") await real.move(...at, { steps: step.steps ?? 1 });
      else if (step.do === "click") await real.click(...at, { button });
      else if (step.do === "double") await real.dblclick(...at, { button });
      else throw new Error(`the mouse does no ${step.do} at a point`);
    } else if (step.do === "down") await real.down({ button });
    else if (step.do === "up") await real.up({ button });
    else if (step.do === "wheel") await real.wheel(step.dx ?? 0, step.dy ?? 0);
    else throw new Error(`the mouse does no ${step.do}`);
  }
}

/** The system's colour scheme, as the page's `prefers-color-scheme` reads it; null gives back the browser's. */
async function scheme(context, colours) {
  await context.page.emulateMedia({ colorScheme: colours });
}

/** How many elements of the test's window have the role and exactly the name, as Playwright reads both. */
async function named(context, role, name) {
  return context.iframe.getByRole(role, { name, exact: true }).count();
}

/** Each file's seconds in a CI run (`just gui-seconds`); one with no time yet counts as the median one. */
function seconds() {
  const known = JSON.parse(readFileSync(join(web, "tests", "seconds.json"), "utf-8"));
  const usual = Object.values(known).sort((a, b) => a - b)[Math.floor(Object.keys(known).length / 2)];
  return (spec) => known[relative(web, spec.moduleId).replaceAll(sep, "/")] ?? usual;
}

/** CI's legs, `--shard=K/N`: Vitest cuts the files by number, this by their times, and starts the longest first. */
class ByTime extends BaseSequencer {
  async shard(specs) {
    const { index, count } = this.ctx.config.shard;
    const loads = Array(count).fill(0);
    const own = [];
    for (const [cost, spec] of this.longestFirst(specs)) {
      const least = loads.indexOf(Math.min(...loads));
      loads[least] += cost;
      if (least === index - 1) own.push(spec);
    }
    return own;
  }

  async sort(specs) {
    return this.ctx.config.shard ? this.longestFirst(specs).map(([, spec]) => spec) : super.sort(specs);
  }

  // Of two equal times the name decides, so that every leg cuts alike.
  longestFirst(specs) {
    const of = seconds();
    return Array.from(specs, (spec) => [of(spec), spec]).sort(
      ([a, one], [b, other]) => b - a || (one.moduleId < other.moduleId ? -1 : 1),
    );
  }
}

export default defineConfig({
  root: web,
  plugins: [asTheyAre],
  // The packages run as they do in the built page. Under `test`, which Vitest sets, React Aria draws every row of a
  // list whatever its box, and reads a `process` that no browser has.
  define: { "process.env.NODE_ENV": JSON.stringify("development"), "process.env.VIRT_ON": "undefined" },
  // Found during a run, a package is built then and the page loaded again, which fails the file that needed it.
  optimizeDeps: {
    include: [
      "@kitware/vtk.js/Common/Core/CellArray",
      "@kitware/vtk.js/Common/Core/DataArray",
      "@kitware/vtk.js/Common/Core/LookupTable",
      "@kitware/vtk.js/Common/DataModel/PolyData",
      "@kitware/vtk.js/Filters/Core/PolyDataNormals",
      "@kitware/vtk.js/Rendering/Core/Actor",
      "@kitware/vtk.js/Rendering/Core/Camera",
      "@kitware/vtk.js/Rendering/Core/Mapper",
      "@kitware/vtk.js/Rendering/Core/RenderWindow",
      "@kitware/vtk.js/Rendering/Core/Renderer",
      "@kitware/vtk.js/Rendering/Core/Texture",
      "@kitware/vtk.js/Rendering/OpenGL/RenderWindow",
      "@kitware/vtk.js/Rendering/Profiles/Geometry",
      "@lumino/commands",
      "@lumino/messaging",
      "@lumino/widgets",
      "@zumer/snapdom",
      "lucide-static",
      "plotly.js-dist-min",
      "react",
      "react-aria-components",
      "react-dom",
      "react-dom/client",
      "react/jsx-dev-runtime",
    ],
  },
  test: {
    include: ["tests/**/*.test.{ts,tsx}"],
    // Left out of the push gate, and run by CI: each test that takes over 3 s in a run of them all (RUL-0.1015-4).
    tags: [
      { name: "ci", description: "Over 3 s in a run of every component test: CI runs it, the push gate does not." },
    ],
    sequence: { sequencer: ByTime },
    testTimeout: 2 * PATIENCE_MS,
    hookTimeout: 2 * PATIENCE_MS,
    // `expect.poll` gives up after 1 s of its own, which a busy computer takes over one draw.
    expect: { poll: { timeout: PATIENCE_MS } },
    browser: {
      enabled: true,
      headless: true,
      provider: playwright({
        launchOptions: { args: ARGS, executablePath: browser() },
        contextOptions: { viewport: { width: 1440, height: 900 } },
      }),
      instances: [{ browser: "chromium" }],
      viewport: { width: 1440, height: 900 },
      commands: { mouse, named, scheme },
      screenshotDirectory: ".vitest/screenshots",
      trace: { mode: "off", tracesDir: ".vitest/traces" },
    },
  },
});
