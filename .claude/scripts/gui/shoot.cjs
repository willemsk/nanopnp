// Shoot pages headless with Playwright's Chromium, and check each shot's contrast and target sizes.
//
//   node .claude/scripts/gui/shoot.cjs <manifest.json> <out-dir>
//   node .claude/scripts/gui/shoot.cjs --self-check <out-dir>
//
// The manifest is a JSON list of {id, url, viewport: [w, h], scheme: "light"|"dark", wait_ms,
// expand, via, ready, click, boxes}. With `expand`, a CSS selector, the page is shot once per matching element's
// `data-screen` value, after setting `location.hash` to it, as `<id>-<screen>`. `via` lists
// addresses to load first, so that a server's token cookie is set; `ready` is a selector awaited
// (90 s) after the load, as the workbench's `body[data-screen-ready="1"]`. `click` lists selectors
// clicked in order once the page is ready, each awaited (30 s) and followed by a short settle, so
// that a menu, a dialog or a folded rail is open when the page is shot; a step may instead type
// into a field, `{fill, value}`, click a vertex of the plane's edited outline, `{plane_vertex}`,
// press a key, `{press}`, rest the pointer on a fraction of an element's box, `{hover, x, y}`, run a
// command of the rebuilt workbench, `{execute, args}`, wait for a view's first draw, `{drawn: <view id>}`,
// or wait, `{wait: ms}` (`act`).
//
// `clip`, `{steps, of}`, shoots a moving picture for a digest's try card once the entry's own shot is
// taken: its `steps` are those of `click`, played one after another, each held `CLIP_HOLD_MS`, while the
// box of the selector `of`, the whole page by default, is shot at most each 100 ms. The frames are
// written as one animated PNG, `<out>/<id>-clip.png`, each shown as long as it took and equal ones
// merged, and the shot's `clip` names it with its frames and length. A drag is `{hover}`,
// `{pointer: "down"}`, `{hover}` and `{pointer: "up"}`. The clip starts from the shot's page and focus,
// but a menu open in the shot has been closed by its checks. An entry with `expand` takes no clip.
// Entries that share a server
// (the first address of `via`) run in order, since a server's state carries from one shot to the
// next; the servers' entries run side by side, `NANOPNP_SHOOT_JOBS` at a time (default: one fewer
// than the CPUs, at most 3; more starves the software-GL pages, and a menu opens after the shot's
// wait). `index.json` keeps the manifest's order. Writes
// `<out>/<id>.png` and `<out>/index.json`; a shot's `viewer` is the page's `window.__nanopnp_viewer` flag, or
// null on a page that sets none, and `unmeasured` lists the text the contrast check could not measure.
// A shot's `boxes` names where its parts are, `[x, y, w, h]` in the PNG's pixels, so that the
// digest can crop a part by name (publish.md): each visible `[data-region]` by its value, the open
// dialog, menu or list box, and the entry's own `boxes`, a name to a CSS selector each, the first
// visible match. A shot's `theme` is the one its page paints, light or dark, and null where the page paints
// no background. A page that states its theme, as the documentation and the workbench do, is waited for until
// it paints the scheme asked for, and fails where it does not: a dark shot of a light page answers no question.
// Exits 0, or 2 if a page failed to load or showed the other theme.
//
// CommonJS: Playwright is installed globally and found through NODE_PATH, which serves
// `require` and not `import`. NANOPNP_CHROMIUM names the browser where Playwright has none of its own.

"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");
const zlib = require("zlib");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

const DEFAULT_JOBS = Math.max(1, Math.min(3, os.cpus().length - 1));
const SCREEN_SETTLE_MS = 150;
const CLICK_SETTLE_MS = 400;
const QUIET_MS = 150;
const SETTLE_EXTRA_MS = 2000;
const THEME_LIMIT_MS = 5000;
const CLIP_FRAME_MS = 100;
const CLIP_HOLD_MS = 700;
const CLIP_END_MS = 1200;

// Run inside the page: WCAG 2.2 1.4.3 (contrast) and 2.5.8 (target size, minimum), measured.
function checkPage() {
  // A `color-mix()` computes to `color(srgb r g b / a)`, its channels from 0 to 1.
  const parse = (text) => {
    const mixed = text.match(/color\(srgb ([^)]+)\)/);
    const match = mixed || text.match(/rgba?\(([^)]+)\)/);
    if (!match) return null;
    const parts = match[1].split(/[\s,/]+/).filter(Boolean).map(Number);
    const scale = mixed ? 255 : 1;
    return { r: parts[0] * scale, g: parts[1] * scale, b: parts[2] * scale, a: parts.length > 3 ? parts[3] : 1 };
  };
  const over = (top, bottom) => ({
    r: top.r * top.a + bottom.r * (1 - top.a),
    g: top.g * top.a + bottom.g * (1 - top.a),
    b: top.b * top.a + bottom.b * (1 - top.a),
    a: 1,
  });
  const luminance = (c) => {
    const channel = (v) => {
      const s = v / 255;
      return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * channel(c.r) + 0.7152 * channel(c.g) + 0.0722 * channel(c.b);
  };
  const ratio = (a, b) => {
    const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  };
  const hex = (c) =>
    "#" + [c.r, c.g, c.b].map((v) => Math.round(v).toString(16).padStart(2, "0")).join("");
  const selector = (element) => {
    const parts = [];
    let node = element;
    while (node && node.nodeType === 1 && parts.length < 4) {
      let part = node.tagName.toLowerCase();
      if (node.id) {
        parts.unshift(`${part}#${node.id}`);
        break;
      }
      const classes = [...node.classList].slice(0, 2);
      if (classes.length) part += "." + classes.join(".");
      const parent = node.parentElement;
      if (parent) {
        const same = [...parent.children].filter((c) => c.tagName === node.tagName);
        if (same.length > 1) part += `:nth-of-type(${same.indexOf(node) + 1})`;
      }
      parts.unshift(part);
      node = parent;
    }
    return parts.join(" > ");
  };
  const visible = (element) => {
    const rect = element.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const style = getComputedStyle(element);
    if (style.visibility === "hidden" || style.display === "none" || Number(style.opacity) === 0) return false;
    // Inside a box clipped to nothing, as React Aria hides a select's native twin and as `sr-only` text
    // is hidden, nothing is drawn.
    for (let node = element; node && node.nodeType === 1; node = node.parentElement) {
      const own = node === element ? style : getComputedStyle(node);
      if (own.clipPath === "inset(50%)" || own.clip === "rect(0px, 0px, 0px, 0px)") return false;
    }
    return true;
  };
  // The canvas behind a page that paints no background of its own.
  const root = () => {
    const scheme = getComputedStyle(document.documentElement).colorScheme || "";
    const dark = scheme.includes("dark") && matchMedia("(prefers-color-scheme: dark)").matches;
    return dark ? { r: 18, g: 18, b: 18, a: 1 } : { r: 255, g: 255, b: 255, a: 1 };
  };
  const background = (element) => {
    const layers = [];
    for (let node = element; node && node.nodeType === 1; node = node.parentElement) {
      const colour = parse(getComputedStyle(node).backgroundColor);
      if (colour && colour.a > 0) {
        layers.push(colour);
        if (colour.a >= 1) break;
      }
    }
    return layers.reduceRight((below, layer) => over(layer, below), root());
  };

  // Opacity below 1 on the element or an ancestor fades the text by an amount the layer walk
  // cannot place, so such text is reported as not measured rather than passed.
  const faded = (element) => {
    for (let node = element; node && node.nodeType === 1; node = node.parentElement) {
      if (Number(getComputedStyle(node).opacity) < 1) return true;
    }
    return false;
  };

  const contrast = [];
  const unmeasured = [];
  // A text of `style`, on the ground behind `element`, that stands below its needed ratio; `share` is what of the
  // text's colour is drawn.
  const judge = (element, text, style, share = 1) => {
    const back = background(element);
    const fore = parse(style.color);
    if (!fore) return;
    fore.a *= share;
    const measured = ratio(over(fore, back), back);
    const size = parseFloat(style.fontSize);
    const large = size >= 24 || (size >= 18.66 && Number(style.fontWeight) >= 700);
    const needed = large ? 3 : 4.5;
    if (measured < needed) {
      contrast.push({
        selector: selector(element),
        text: text.trim().slice(0, 60),
        ratio: Math.round(measured * 100) / 100,
        needed,
        foreground: hex(over(fore, back)),
        background: hex(back),
        font_px: size,
      });
    }
  };
  for (const element of document.body.querySelectorAll("*")) {
    if (["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE"].includes(element.tagName)) continue;
    const own = [...element.childNodes].some(
      (n) => n.nodeType === 3 && n.textContent.trim().length > 0,
    );
    if (!own || !visible(element)) continue;
    // SVG text is painted by `fill` over sibling shapes, neither of which the walk above sees.
    const reason = element instanceof SVGElement ? "svg text" : faded(element) ? "opacity" : "";
    if (reason) {
      unmeasured.push({
        selector: selector(element),
        text: element.textContent.trim().slice(0, 60),
        reason,
      });
      continue;
    }
    judge(element, element.textContent, getComputedStyle(element));
  }

  // An empty box draws its placeholder, a pseudo-element that the walk above never reaches.
  for (const box of document.body.querySelectorAll("input[placeholder], textarea[placeholder]")) {
    const text = box.getAttribute("placeholder");
    if (!text.trim() || box.value || !visible(box)) continue;
    if (faded(box)) {
      unmeasured.push({ selector: selector(box), text: text.trim().slice(0, 60), reason: "opacity" });
      continue;
    }
    const style = getComputedStyle(box, "::placeholder");
    judge(box, text, style, Number(style.opacity));
  }

  // Text drawn through <use> lives in a shadow tree the loop above never reaches.
  for (const use of document.body.querySelectorAll("use")) {
    if (!visible(use)) continue;
    const ref = use.getAttribute("href") || use.getAttribute("xlink:href") || "";
    const target = ref.startsWith("#") ? document.getElementById(ref.slice(1)) : null;
    if (!target) continue;
    for (const text of target.querySelectorAll("text")) {
      const words = text.textContent.trim();
      if (words) unmeasured.push({ selector: selector(use), text: words.slice(0, 60), reason: "svg text" });
    }
  }


  // 1.4.11: a control's edge or fill, its focus ring, a selected item's fill and a colour bar's
  // ends each need 3:1 against the surface behind them. A control with neither edge nor fill is
  // identified by its text and is not measured; a native checkbox, radio or range draws itself.
  const NON_TEXT = 3;
  const nontext = [];
  const surface = (element) => background(element.parentElement || document.body);
  const nontextFinding = (element, kind, fore, back) => {
    const measured = ratio(fore, back);
    if (measured >= NON_TEXT) return;
    nontext.push({
      selector: selector(element),
      kind,
      ratio: Math.round(measured * 100) / 100,
      needed: NON_TEXT,
      foreground: hex(fore),
      background: hex(back),
    });
  };
  const edge = (style) => {
    const width = parseFloat(style.borderTopWidth);
    const colour = parse(style.borderTopColor);
    if (width > 0 && style.borderTopStyle !== "none" && colour && colour.a > 0) return colour;
    const outline = parse(style.outlineColor);
    if (parseFloat(style.outlineWidth) > 0 && style.outlineStyle !== "none" && outline) return outline;
    return null;
  };
  const sideEdge = (style) => {
    for (const side of ["Right", "Bottom", "Left"]) {
      const colour = parse(style[`border${side}Color`]);
      if (parseFloat(style[`border${side}Width`]) > 0 && style[`border${side}Style`] !== "none" && colour && colour.a > 0) return colour;
    }
    return null;
  };
  // A toggle group's single choice is a radio group: its checked button is its selected item.
  const SELECTED = "[aria-selected=true], [aria-pressed=true], [role=radio][aria-checked=true], [aria-current]:not([aria-current=false])";
  const edged = "input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]), select, textarea, button, [role=switch]";
  for (const element of document.body.querySelectorAll(edged)) {
    if (!visible(element)) continue;
    // A selected control's fill marks the selection: the pass below measures its marker.
    if (element.matches(SELECTED)) continue;
    const back = surface(element);
    const style = getComputedStyle(element);
    const line = edge(style);
    const fill = parse(style.backgroundColor);
    const filled = fill && fill.a > 0;
    if (line) nontextFinding(element, "edge", over(line, back), back);
    else if (filled) nontextFinding(element, "fill", over(fill, back), back);
  }
  // A selected item (aria-selected, aria-pressed, a checked radio or aria-current) is told apart by a marker: its
  // edge or its fill, whichever reaches 3:1 against the surface behind it. A selected item with
  // neither drawn is told apart by weight or text alone, which 1.4.11 does not accept.
  for (const element of document.body.querySelectorAll(SELECTED)) {
    if (!visible(element)) continue;
    const back = surface(element);
    const style = getComputedStyle(element);
    // A marker may be one edge only: a bar along any side counts.
    const line = edge(style) || sideEdge(style);
    const fill = parse(style.backgroundColor);
    const markers = [];
    if (line) markers.push(["selected edge", over(line, back)]);
    if (fill && fill.a > 0) markers.push(["selected fill", over(fill, back)]);
    if (markers.length === 0) {
      nontext.push({ selector: selector(element), kind: "selected, no marker", ratio: 1, needed: NON_TEXT, foreground: hex(back), background: hex(back) });
      continue;
    }
    const [kind, colour] = markers.reduce((best, next) => (ratio(next[1], back) > ratio(best[1], back) ? next : best));
    nontextFinding(element, kind, colour, back);
  }
  for (const element of document.body.querySelectorAll("[data-colorbar]")) {
    if (!visible(element)) continue;
    const stops = (getComputedStyle(element).backgroundImage.match(/rgba?\([^)]+\)/g) || []).map(parse);
    if (stops.length < 2) continue;
    const back = surface(element);
    for (const [name, stop] of [["colour bar start", stops[0]], ["colour bar end", stops[stops.length - 1]]]) {
      nontextFinding(element, name, over(stop, back), back);
    }
  }
  // The focus ring, after the pass above: focusing changes the page, so it is last, and undone.
  // An element out of the tab order (tabindex -1, a menu's own box) takes focus only from a script;
  // its shadow is elevation, not a ring.
  for (const element of document.body.querySelectorAll(edged + ", a[href], [tabindex]:not([tabindex='-1'])")) {
    if (!visible(element) || element.disabled) continue;
    // A shadow that the control has without the focus, as under a pointer left on it, is no ring.
    element.blur();
    const resting = getComputedStyle(element).boxShadow;
    element.focus({ preventScroll: true });
    if (document.activeElement !== element) continue;
    const style = getComputedStyle(element);
    const back = surface(element);
    let ring = null;
    if (style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0) ring = parse(style.outlineColor);
    else if (style.boxShadow !== "none" && style.boxShadow !== resting) ring = parse(style.boxShadow);
    if (ring && ring.a > 0) nontextFinding(element, "focus ring", over(ring, back), back);
    element.blur();
  }

  const targets = [];
  const controls = "a, button, input:not([type=hidden]), select, textarea, [role=button]";
  for (const element of document.body.querySelectorAll(controls)) {
    if (!visible(element)) continue;
    // A visually hidden element (a skip link before it takes focus), or one inside a visually hidden
    // box (React Aria's Dismiss button of a dialog), is no pointer target.
    let hidden = false;
    for (let at = element; at && !hidden; at = at.parentElement) hidden = getComputedStyle(at).clipPath === "inset(50%)";
    if (hidden) continue;
    let rect = element.getBoundingClientRect();
    // A checkbox or radio is hit through its label too, so the larger of the two is its target.
    if (element.type === "checkbox" || element.type === "radio") {
      for (const label of element.labels || []) {
        const box = label.getBoundingClientRect();
        if (box.width * box.height > rect.width * rect.height) rect = box;
      }
    }
    if (rect.width < 24 || rect.height < 24) {
      const inline =
        element.tagName === "A" && getComputedStyle(element).display === "inline";
      targets.push({
        selector: selector(element),
        text: (element.textContent || element.value || "").trim().slice(0, 40),
        width: Math.round(rect.width * 10) / 10,
        height: Math.round(rect.height * 10) / 10,
        // A link inside a sentence is excepted by 2.5.8; the reviewer decides.
        inline,
      });
    }
  }
  return { contrast, nontext, targets, unmeasured };
}

// A page reports whether its scene initialised through `window.__nanopnp_viewer`, `{ready, error}`: a
// WebGL context that failed is caught there, not as a page error.
function viewerState() {
  const flag = window.__nanopnp_viewer;
  if (typeof flag !== "object" || flag === null) return null;
  return { ready: Boolean(flag.ready), error: String(flag.error || "") };
}

// Sleep `floor` ms, as every shot did, then wait on for a page that is still changing, at most
// SETTLE_EXTRA_MS: an animation or transition runs, the fonts are loading, or the DOM changed less
// than QUIET_MS ago. A server answering late, as with several pages open at once, would otherwise
// be shot half drawn, a menu mid-fade. A page already still returns after two frames.
async function settle(page, floor, entry) {
  await page.waitForTimeout(floor);
  if (!entry.ready) return;
  await page.evaluate(
    ([limit, quiet]) =>
      new Promise((resolve) => {
        const begin = performance.now();
        let changed = begin - quiet;
        const watch = new MutationObserver(() => {
          changed = performance.now();
        });
        watch.observe(document.documentElement, {
          subtree: true,
          childList: true,
          attributes: true,
          characterData: true,
        });
        const tick = () => {
          const now = performance.now();
          const moving = document
            .getAnimations()
            .some((a) => a.playState === "running" || a.playState === "pending");
          if ((now - changed >= quiet && !moving && document.fonts.status === "loaded") || now - begin >= limit) {
            watch.disconnect();
            resolve();
          } else requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      }),
    [SETTLE_EXTRA_MS, QUIET_MS],
  );
}

// Run inside the page: the theme that its background shows, and whether it is one that the page states and could
// therefore be shown wrongly. MkDocs Material states it on the body, the workbench on the root once one is chosen.
function themeOf() {
  const stated = document.body?.dataset.mdColorScheme !== undefined || /^(light|dark)$/.test(document.documentElement.dataset.theme || "");
  for (const element of [document.body, document.documentElement]) {
    const [r, g, b, a = 1] = (element && getComputedStyle(element).backgroundColor.match(/[\d.]+/g)?.map(Number)) || [];
    if (r !== undefined && a > 0) return { stated, theme: 0.2126 * r + 0.7152 * g + 0.0722 * b < 128 ? "dark" : "light" };
  }
  return { stated, theme: null };
}

// The theme that the page paints, once it is the one asked for. A page keeps its theme in its storage, so waiting
// longer cannot mend one that began with another shot's: it is an error.
async function themed(page, scheme) {
  const until = Date.now() + THEME_LIMIT_MS;
  for (;;) {
    const { stated, theme } = await page.evaluate(themeOf);
    if (!stated || theme === null || theme === scheme) return theme;
    if (Date.now() > until) throw new Error(`the page shows its ${theme} theme, and the shot asks for the ${scheme} one`);
    await page.waitForTimeout(50);
  }
}

// One worker's browser context and its page, kept from shot to shot: a page that is navigated again
// keeps the scripts Chromium has compiled (the workbench loads React, Lumino and React Aria, and its
// views Mol*, Plotly and vtk.js), where a fresh context compiles them anew, about a second a shot.
// Each shot sets the viewport and colour scheme it names, and starts with the storage of the previous
// page cleared and no error recorded.
class Seat {
  constructor(browser) {
    this.browser = browser;
    this.context = null;
    this.page = null;
    this.consoleErrors = [];
    this.pageErrors = [];
  }

  async open(entry) {
    const [width, height] = entry.viewport || [1280, 800];
    const colorScheme = entry.scheme === "dark" ? "dark" : "light";
    if (this.page === null) {
      this.context = await this.browser.newContext({ viewport: { width, height }, colorScheme });
      this.page = await this.context.newPage();
      this.page.on("console", (message) => {
        if (message.type() === "error") this.consoleErrors.push(message.text());
      });
      this.page.on("pageerror", (error) => this.pageErrors.push(String(error)));
    } else {
      await this.page
        .evaluate(() => {
          try {
            localStorage.clear();
            sessionStorage.clear();
          } catch (error) {
            // about:blank and a file page have none to clear.
          }
        })
        .catch(() => {});
      // The page's own clearing may reach the browser after the next page has read the storage, and with it the
      // theme of the previous shot. So the page is left, and the browser is asked to clear what it keeps.
      await this.page.goto("about:blank");
      if (/^https?:/.test(entry.url)) {
        const devtools = await this.context.newCDPSession(this.page);
        await devtools.send("Storage.clearDataForOrigin", {
          origin: new URL(entry.url).origin,
          storageTypes: "local_storage",
        });
        await devtools.detach();
      }
      await this.page.setViewportSize({ width, height });
      await this.page.emulateMedia({ colorScheme });
    }
    this.consoleErrors.length = 0;
    this.pageErrors.length = 0;
    return this;
  }

  // After a page that did not load or a shot that failed, the next shot starts afresh.
  async discard() {
    const context = this.context;
    this.context = null;
    this.page = null;
    if (context) await context.close().catch(() => {});
  }
}

// One step of an entry's `click`: a selector, clicked; `{fill, value}`, the field the selector
// names typed into; `{plane_vertex}`, the vertex of that index of the plane's edited outline,
// clicked where the canvas draws it, since a vertex has no element of its own; `{press}`, a key
// pressed, as Playwright names it (`Control+K`); `{hover, x, y}`, the pointer rested on the fraction
// (x, y) of the selector's box, the middle by default; `{execute, args}`, a command of the rebuilt
// workbench run through `window.__nanopnp`; `{select, value}`, the option of that value chosen in the
// select the selector names, as a map's *Zoom to* place by its id; or `{until}`, a JavaScript expression waited on until it
// is true, as `window.__nanopnp.state().history.undo !== null` once a write's step reaches the page;
// or `{pointer}`, the pointer's button pressed, `down`, or let go, `up`, where the pointer is.
async function act(page, step) {
  if (typeof step === "string") {
    await page.waitForSelector(step, { state: "visible", timeout: 30000 });
    await page.click(step, { timeout: 30000 });
  } else if (step.fill !== undefined) {
    await page.waitForSelector(step.fill, { state: "visible", timeout: 30000 });
    await page.fill(step.fill, String(step.value), { timeout: 30000 });
  } else if (step.select !== undefined) {
    await page.waitForSelector(step.select, { state: "visible", timeout: 30000 });
    await page.selectOption(step.select, String(step.value), { timeout: 30000 });
  } else if (step.press !== undefined) {
    await page.keyboard.press(step.press);
  } else if (step.focus !== undefined) {
    await page.waitForSelector(step.focus, { state: "visible", timeout: 30000 });
    await page.focus(step.focus, { timeout: 30000 });
  } else if (step.hover !== undefined) {
    // The pointer moved onto the point and rested there, as a map reads the value under a pointer that moves.
    const element = await page.waitForSelector(step.hover, { state: "visible", timeout: 30000 });
    const box = await element.boundingBox();
    const x = box.x + box.width * (step.x ?? 0.5), y = box.y + box.height * (step.y ?? 0.5);
    await page.mouse.move(x - 3, y);
    await page.mouse.move(x, y);
  } else if (step.pointer !== undefined) {
    if (!["down", "up"].includes(step.pointer)) throw new Error(`a pointer step is "down" or "up", not ${JSON.stringify(step.pointer)}`);
    await page.mouse[step.pointer]();
  } else if (step.execute !== undefined) {
    await page.evaluate(([id, args]) => window.__nanopnp.execute(id, args), [step.execute, step.args || {}]);
  } else if (step.drawn !== undefined) {
    await page.waitForFunction((id) => (window.__nanopnp.state().revs[id] || 0) >= 1, step.drawn, { timeout: 60000 });
  } else if (step.wait !== undefined) {
    await page.waitForTimeout(step.wait);
  } else if (step.until !== undefined) {
    await page.waitForFunction(step.until, null, { timeout: 60000 });
  } else if (step.write !== undefined) {
    // A write through the server, as a plugin's form sends it; a value "@root" is the open project's
    // folder, which a served write names. A `refusable` write may be refused, as one that undoes what
    // a first run of the state did; one with `unless` is skipped where that selector finds an element,
    // as a toggle the state's run in the other theme already turned on. A write that `reloads` a view,
    // its id, waits until the view has loaded again and is no longer busy: the server's work after a
    // write takes longer on a loaded host. The write names the page's browser tab, as the page's own do,
    // since the server holds what each tab shows (Physics' pick, mesh and study).
    if (step.unless !== undefined && (await page.$(step.unless)) !== null) return;
    const loads = (id) => window.__nanopnp.state().probes[id]?.loads ?? 0;
    const before = step.reloads === undefined ? 0 : await page.evaluate(loads, step.reloads);
    await page.evaluate(
      async ([name, values, refusable]) => {
        const at = (tail) => new URL(tail, document.baseURI);
        const root = Object.values(values).includes("@root") ? (await (await fetch(at("api/read/frame/project"))).json()).value.root : null;
        const body = Object.fromEntries(Object.entries(values).map(([key, value]) => [key, value === "@root" ? root : value]));
        const tab = sessionStorage.getItem("nanopnp/workbench/tab");
        const headers = { "Content-Type": "application/json", ...(tab === null ? {} : { "X-Nanopnp-Tab": tab }) };
        const answer = await fetch(at(`api/write/${name}`), { method: "POST", headers, body: JSON.stringify(body) });
        if (!answer.ok && !refusable) throw new Error(`the write ${name} was refused: ${await answer.text()}`);
      },
      [step.write, step.values || {}, Boolean(step.refusable)],
    );
    if (step.reloads !== undefined) {
      await page.waitForFunction(
        ([id, before]) => {
          const probe = window.__nanopnp.state().probes[id];
          return Boolean(probe) && probe.loads > before && probe.busy !== true;
        },
        [step.reloads, before],
        { timeout: 60000 },
      );
    }
  } else if (step.plane_vertex !== undefined) {
    // The view is fitted again as the pane beside it grows, which moves the vertex: it is found
    // and clicked again until the view has picked it.
    for (let attempt = 1; ; attempt++) {
      const at = await page.waitForFunction(
        (index) => {
          const view = window.nano && window.nano.canvas;
          const layers = (view && view.drawing && view.drawing.layers) || [];
          const edited = layers.find((layer) => layer.role === "contour" && layer.editable);
          if (!edited || edited.points_nm.length < 2 * index + 2) return null;
          const [x, y] = view.toScreen(edited.points_nm[2 * index], edited.points_nm[2 * index + 1]);
          return { x, y };
        },
        step.plane_vertex,
        { timeout: 30000 },
      );
      await page.click("#plane canvas", { position: await at.jsonValue(), timeout: 30000 });
      const picked = await page.evaluate(() => window.nano.canvas.picked);
      if (picked && picked.layer === "contour" && picked.index === step.plane_vertex) break;
      if (attempt === 5) throw new Error(`the plane did not pick vertex ${step.plane_vertex}`);
      await page.waitForTimeout(1000);
    }
  } else {
    throw new Error(
      `a click step is a selector, {fill, value}, {select, value}, {plane_vertex}, {press}, {focus}, {hover, x?, y?}, {pointer}, {execute, args}, {drawn}, {until}, {wait} or {write, values, refusable?, unless?, reloads?}: ${JSON.stringify(step)}`,
    );
  }
}

// One PNG's chunks, each `[type, data]`.
function chunksOf(png) {
  const chunks = [];
  for (let at = 8; at < png.length; ) {
    const length = png.readUInt32BE(at);
    chunks.push([png.toString("latin1", at + 4, at + 8), png.subarray(at + 8, at + 8 + length)]);
    at += length + 12;
  }
  return chunks;
}

function chunk(type, data) {
  const head = Buffer.alloc(8);
  head.writeUInt32BE(data.length, 0);
  head.write(type, 4, "latin1");
  const check = Buffer.alloc(4);
  check.writeUInt32BE(zlib.crc32(data, zlib.crc32(head.subarray(4))), 0);
  return Buffer.concat([head, data, check]);
}

// The frames, each `{png, ms}`, as one animated PNG that plays without end: the first frame's own
// data stays in IDAT, which a reader without animation shows, and each later one's goes to fdAT.
function animated(frames) {
  const first = chunksOf(frames[0].png);
  const header = first.find(([type]) => type === "IHDR")[1];
  const parts = [Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", header)];
  const control = Buffer.alloc(8);
  control.writeUInt32BE(frames.length, 0);
  parts.push(chunk("acTL", control));
  let sequence = 0;
  frames.forEach(({ png, ms }, position) => {
    const chunks = position === 0 ? first : chunksOf(png);
    if (!chunks.find(([type]) => type === "IHDR")[1].equals(header)) throw new Error("the clip's frames are not of one size and form");
    const frame = Buffer.alloc(26);
    frame.writeUInt32BE(sequence++, 0);
    header.copy(frame, 4, 0, 8);
    frame.writeUInt16BE(Math.min(65535, Math.max(20, Math.round(ms))), 20);
    frame.writeUInt16BE(1000, 22);
    parts.push(chunk("fcTL", frame));
    for (const [type, data] of chunks) {
      if (type !== "IDAT") continue;
      if (position === 0) {
        parts.push(chunk("IDAT", data));
        continue;
      }
      const number = Buffer.alloc(4);
      number.writeUInt32BE(sequence++, 0);
      parts.push(chunk("fdAT", Buffer.concat([number, data])));
    }
  });
  return Buffer.concat([...parts, chunk("IEND", Buffer.alloc(0))]);
}

// Play an entry's clip and write it; its file, frames and length. A step that fails fails the entry.
async function shootClip(page, entry, out) {
  const { steps, of } = entry.clip;
  if (!Array.isArray(steps) || steps.length === 0) throw new Error("a clip is {steps, of?}, its steps those of `click`");
  let area;
  if (of !== undefined) {
    const element = await page.waitForSelector(of, { state: "visible", timeout: 30000 });
    area = await element.boundingBox();
  }
  const frames = [];
  let playing = true;
  let fault = null;
  const play = (async () => {
    for (const step of steps) {
      await act(page, step);
      await page.waitForTimeout(CLIP_HOLD_MS);
    }
    await page.waitForTimeout(CLIP_END_MS);
  })()
    .catch((error) => (fault = error))
    .finally(() => (playing = false));
  const shots = [];
  while (playing) {
    const began = Date.now();
    shots.push({ png: await page.screenshot(area ? { clip: area } : {}), at: began });
    await new Promise((done) => setTimeout(done, Math.max(0, CLIP_FRAME_MS - (Date.now() - began))));
  }
  const ended = Date.now();
  await play;
  if (fault) throw fault;
  shots.forEach(({ png, at }, position) => {
    const ms = (shots[position + 1]?.at ?? ended) - at;
    const last = frames.at(-1);
    if (last && last.png.equals(png)) last.ms += ms;
    else frames.push({ png, ms });
  });
  const file = `${entry.id}-clip.png`;
  fs.writeFileSync(path.join(out, file), animated(frames));
  return { file, frames: frames.length, ms: ended - shots[0].at };
}

// The parts a digest card can name without a selector of its own.
const OVERLAY_BOXES = {
  dialog: '[role="dialog"], [role="alertdialog"], dialog[open]',
  menu: '[role="menu"]',
  listbox: '[role="listbox"]',
};

// Run inside the page: each named part's box, in the screenshot's pixels.
function boxesOf(named) {
  const scale = window.devicePixelRatio || 1;
  const shown = (element) => {
    const rect = element.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return null;
    const style = getComputedStyle(element);
    // An element under a modal is marked aria-hidden or inert and is still drawn: it is shown.
    const drawn = style.visibility !== "hidden" && style.display !== "none" && Number(style.opacity) > 0;
    return drawn ? rect : null;
  };
  const box = (rect) => [rect.x, rect.y, rect.width, rect.height].map((v) => Math.round(v * scale));
  const boxes = {};
  for (const element of document.querySelectorAll("[data-region]")) {
    const name = element.getAttribute("data-region");
    const rect = name && !(name in boxes) ? shown(element) : null;
    if (rect) boxes[name] = box(rect);
  }
  for (const [name, selector] of Object.entries(named)) {
    let elements = [];
    try {
      elements = [...document.querySelectorAll(selector)];
    } catch (error) {
      // A selector Playwright reads but the page does not (`:has-text`) names no box.
    }
    for (const element of elements) {
      const rect = shown(element);
      if (rect) {
        boxes[name] = box(rect);
        break;
      }
    }
  }
  return boxes;
}

async function shootOne(seat, entry, out) {
  if (entry.clip && entry.expand) throw new Error("an entry with `expand` takes no clip");
  const [width, height] = entry.viewport || [1280, 800];
  const { context, page, consoleErrors, pageErrors } = await seat.open(entry);

  const records = [];
  let loaded = true;
  try {
    // A request in the context's cookie jar takes the launch token's cookie as a page load would,
    // without drawing the page.
    for (const address of entry.via || []) await context.request.get(address, { timeout: 60000 });
    await page.goto(entry.url, { waitUntil: "load", timeout: 60000 });
    if (entry.ready) await page.waitForSelector(entry.ready, { timeout: 90000 });
    // After the ready wait: a click on a page whose socket has not connected is lost.
    for (const step of entry.click || []) {
      await act(page, step);
      await settle(page, CLICK_SETTLE_MS, entry);
    }
    // A window that lost its server shows the frame's notice and holds a stale state: not a shot.
    if (await page.getByText("Connection lost. Reconnecting…").first().isVisible().catch(() => false)) {
      pageErrors.push("the window lost its server: the frame's reconnect notice is shown");
    }
  } catch (error) {
    loaded = false;
    pageErrors.push(`load failed: ${error.message}`);
  }
  // Each shot carries the errors raised since the previous shot, the first one those of the load.
  let seenConsole = 0;
  let seenPage = 0;
  const record = (id, url) => {
    const shot = {
      id,
      file: `${id}.png`,
      url,
      viewport: [width, height],
      scheme: entry.scheme || "light",
      console: consoleErrors.slice(seenConsole),
      page_errors: pageErrors.slice(seenPage),
      viewer: null,
      contrast: [],
      nontext: [],
      targets: [],
      unmeasured: [],
      boxes: {},
    };
    seenConsole = consoleErrors.length;
    seenPage = pageErrors.length;
    return shot;
  };

  if (!loaded) {
    records.push({ ...record(entry.id, entry.url), file: null });
    await seat.discard();
    return { records, loaded };
  }
  await settle(page, entry.wait_ms || 0, entry);
  const theme = await themed(page, entry.scheme || "light");

  const screens = entry.expand
    ? await page.$$eval(entry.expand, (elements) =>
        elements.map((e) => e.getAttribute("data-screen")).filter(Boolean),
      )
    : [null];
  const focused = await page.evaluateHandle(() => document.activeElement);
  for (const screen of screens) {
    const id = screen ? `${entry.id}-${screen}` : entry.id;
    if (screen) {
      await page.evaluate((hash) => {
        location.hash = hash;
      }, screen);
      await page.waitForTimeout(SCREEN_SETTLE_MS);
    }
    await page.screenshot({ path: path.join(out, `${id}.png`) });
    // Measured before the checks, which focus each control in turn and could close a menu.
    const boxes = await page.evaluate(boxesOf, { ...OVERLAY_BOXES, ...(entry.boxes || {}) });
    const checks = await page.evaluate(checkPage);
    const viewer = await page.evaluate(viewerState);
    const url = screen ? `${entry.url.split("#")[0]}#${screen}` : entry.url;
    records.push({ ...record(id, url), theme, viewer, ...checks, boxes });
  }
  if (entry.clip) {
    // The checks may have closed the menu or dialog that held the focus.
    await focused.evaluate((element) => {
      if (element?.isConnected) element.focus?.();
    });
    records[0].clip = await shootClip(page, entry, out);
    records[0].console.push(...consoleErrors.slice(seenConsole));
    records[0].page_errors.push(...pageErrors.slice(seenPage));
  }
  return { records, loaded };
}

// The server an entry's shots share: the first address it loads, else its own page.
function serverOf(entry) {
  const address = (entry.via || [])[0] || entry.url;
  return /^https?:/.test(address) ? new URL(address).origin : address;
}

async function shootSafely(seat, entry, out) {
  try {
    return await shootOne(seat, entry, out);
  } catch (error) {
    await seat.discard();
    // One page that cannot be shot is recorded as failed; the other pages keep their records.
    const records = [
      {
        id: entry.id,
        file: null,
        url: entry.url,
        viewport: entry.viewport || [1280, 800],
        scheme: entry.scheme || "light",
        console: [],
        page_errors: [`shoot failed: ${error.message}`],
        viewer: null,
        contrast: [],
        nontext: [],
        targets: [],
        unmeasured: [],
        boxes: {},
      },
    ];
    return { records, loaded: false };
  }
}

// The log line of each shot, written as its entry finishes: the order is the shooting's.
function report(records) {
  for (const r of records) {
    const problems =
      r.page_errors.length +
      r.console.length +
      r.contrast.length +
      r.nontext.length +
      r.targets.length +
      (r.viewer && !r.viewer.ready ? 1 : 0);
    console.log(`${r.id}: ${r.file || "not loaded"}${problems ? `, ${problems} findings` : ""}`);
  }
}

async function shoot(manifest, out) {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.NANOPNP_CHROMIUM || undefined, args: ["--enable-unsafe-swiftshader"] });
  const results = new Array(manifest.length);
  const chains = new Map();
  manifest.forEach((entry, position) => {
    const key = serverOf(entry);
    if (!chains.has(key)) chains.set(key, []);
    chains.get(key).push(position);
  });
  const queue = [...chains.values()];
  const jobs = Math.max(1, Number(process.env.NANOPNP_SHOOT_JOBS) || DEFAULT_JOBS);
  const work = async () => {
    const seat = new Seat(browser);
    for (let chain = queue.shift(); chain; chain = queue.shift()) {
      for (const position of chain) {
        results[position] = await shootSafely(seat, manifest[position], out);
        report(results[position].records);
      }
    }
    await seat.discard();
  };
  try {
    await Promise.all(Array.from({ length: Math.min(jobs, queue.length) }, work));
  } finally {
    await browser.close();
  }
  const index = [];
  let failed = false;
  for (const { records, loaded } of results) {
    index.push(...records);
    failed = failed || !loaded;
  }
  fs.writeFileSync(path.join(out, "index.json"), JSON.stringify(index, null, 2) + "\n");
  return failed ? 2 : 0;
}

// The self-check's page: a WebGL2 canvas that draws one red triangle and reads back the pixel at its
// centre. It sets `window.__nanopnp_viewer` as a viewer page does: `ready` is true when that pixel is the
// triangle's colour, and otherwise `error` says why (no WebGL2 context, a failed shader, a wrong pixel).
const SELF_CHECK_PAGE = `<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>WebGL2 triangle</title></head>
<body style="margin:0">
<canvas id="c" width="256" height="256"></canvas>
<script>
(function () {
  function fail(error) {
    window.__nanopnp_viewer = { ready: false, error: error };
  }
  var gl = document.getElementById("c").getContext("webgl2");
  if (!gl) return fail("no WebGL2 context");
  function compile(type, source) {
    var shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    return gl.getShaderParameter(shader, gl.COMPILE_STATUS) ? shader : null;
  }
  var vertex = compile(gl.VERTEX_SHADER, "#version 300 es\\nin vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }");
  var fragment = compile(gl.FRAGMENT_SHADER, "#version 300 es\\nprecision mediump float; out vec4 c; void main() { c = vec4(1.0, 0.0, 0.0, 1.0); }");
  if (!vertex || !fragment) return fail("a shader did not compile");
  var program = gl.createProgram();
  gl.attachShader(program, vertex);
  gl.attachShader(program, fragment);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return fail("the program did not link");
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-0.8, -0.8, 0.8, -0.8, 0.0, 0.8]), gl.STATIC_DRAW);
  var at = gl.getAttribLocation(program, "p");
  gl.enableVertexAttribArray(at);
  gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  // The triangle's centroid is (0, -4/15) in clip space: pixel (128, 93) of 256 x 256, y up from the bottom.
  var pixel = new Uint8Array(4);
  gl.readPixels(128, 93, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
  var read = Array.prototype.join.call(pixel, ",");
  if (read === "255,0,0,255") window.__nanopnp_viewer = { ready: true, error: "" };
  else fail("the pixel at the triangle's centre read " + read + ", not 255,0,0,255");
})();
</script>
</body>
</html>
`;

// The self-check's second page, whose theme does not follow the browser's: its dark shot must fail, not come out light.
const LIGHT_PAGE = `<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>A page that stays light</title></head>
<body data-md-color-scheme="default" style="background: #fff">Light</body>
</html>
`;

// Whether a page in the wrong theme is refused, and the same page in its own theme is shot.
async function themeCheck(out) {
  const url = pathToFileURL(path.resolve(out, "light.html")).href;
  fs.writeFileSync(path.resolve(out, "light.html"), LIGHT_PAGE, "utf8");
  const status = await shoot(["light", "dark"].map((scheme) => ({ id: `theme-${scheme}`, url, scheme })), out);
  const [light, dark] = JSON.parse(fs.readFileSync(path.join(out, "index.json"), "utf8"));
  return status === 2 && light.theme === "light" && dark.file === null && /light theme/.test(dark.page_errors.join());
}

async function selfCheck(out) {
  fs.mkdirSync(out, { recursive: true });
  const themes = await themeCheck(out);
  const page = path.resolve(out, "triangle.html");
  fs.writeFileSync(page, SELF_CHECK_PAGE, "utf8");
  const status = await shoot(
    [{ id: "triangle", url: pathToFileURL(page).href, viewport: [800, 600], wait_ms: 1500 }],
    out,
  );
  const [record] = JSON.parse(fs.readFileSync(path.join(out, "index.json"), "utf8"));
  const drew = record.viewer !== null && record.viewer.ready;
  const ready = record.page_errors.length === 0 && status === 0 && drew && themes;
  const reasons = [
    ...record.page_errors,
    ...(themes ? [] : ["a page in the wrong theme was shot as if it were right"]),
    ...(drew ? [] : [`the scene did not draw: ${record.viewer ? record.viewer.error : "no flag"}`]),
  ];
  console.log(ready ? "self-check passed" : `self-check failed: ${reasons.join("; ")}`);
  return ready ? 0 : 1;
}

async function main(argv) {
  if (argv[0] === "--self-check" && argv.length === 2) return selfCheck(argv[1]);
  if (argv.length !== 2) {
    console.error("usage: shoot.cjs <manifest.json> <out-dir> | --self-check <out-dir>");
    return 64;
  }
  const manifest = JSON.parse(fs.readFileSync(argv[0], "utf8"));
  return shoot(manifest, argv[1]);
}

// kit.cjs (WP8.01) runs the same check in its states, and its frame phase the same steps.
module.exports = { checkPage, act };

if (require.main === module) {
  main(process.argv.slice(2)).then(
    (code) => process.exit(code),
    (error) => {
      console.error(error);
      process.exit(1);
    },
  );
}
