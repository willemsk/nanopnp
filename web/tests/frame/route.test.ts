// VER-126 (l): the guided route's layer over the charged tube's recorded project, whose study has all but its run. And
// VER-118 (l): the tab's id, as a reload, a duplicate and a page hidden or kept whole leave it.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import type { RouteStep, RouteView } from "../../src/frame/store";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { all, button, eventually, first, focused, found, pressed, settled } from "./frame";

const CARD = "[data-route-card]";
const RING = "[data-route-ring]";
const READS = ["frame/route?study=", "frame/route?study=charged-tube"];
/** The control each step names, as the page draws it. */
const LIT: Record<string, string> = {
  structure: "[data-tool='molecular:prepare'] [data-field='structure.source.path']",
  charges: "[data-tool='molecular:protonation'] [data-field='charge.ph']",
  mesh: "[data-tool='continuum:mesh'] [data-action='build']",
  salt: "[data-tool='physics:electrolyte'] [data-field='electrolyte.concentration_M']",
  bias: "[data-tool='study:setup'] [data-field='boundary_conditions.bias_V']",
  run: "[data-tool='study:runs'] [data-action='run']",
  queue: "[data-region='bottom']",
  conductance: "[data-region='bottom']",
};
const STEPS = Object.keys(LIT);

let page: OpenPage;
let recorded: RouteView;
beforeAll(async () => {
  page = await openPage("project/charged-tube");
  recorded = structuredClone(page.answers[READS[0]]) as RouteView;
});
beforeEach(async () => {
  answer(() => ({}));
  await page.fresh();
  await userEvent.click(document.body, { position: { x: 1, y: 1 } });
});

/** Answer the route with each step changed as `change` says, the first step not done being the one it stands at. */
function answer(change: (step: RouteStep) => Partial<RouteStep>): void {
  const steps = recorded.steps.map((step) => ({ ...step, ...change(step) }));
  const at = steps.find((step) => !step.done)?.id ?? "conductance";
  for (const read of READS) page.answers[read] = { ...recorded, at, steps };
}
/** Answer the route as it stands at `id`: each step before it done, each from it on not, and none held but by `held`. */
const standing = (id: string, held: string | null = null): void =>
  answer((step) => ({
    done: STEPS.indexOf(step.id) < STEPS.indexOf(id),
    held: step.id === id ? held : null,
  }));

const step = (): string | undefined => all("[data-route]")[0]?.dataset.route;
const box = (selector: string): DOMRect => first(selector).getBoundingClientRect();

async function opened(): Promise<void> {
  await page.execute("app:route");
  await found(CARD);
  await settled(page);
}

/** The lit box, once the ring and the page stand still. */
async function lit(): Promise<DOMRect> {
  await found(RING);
  const { x, y, width, height } = JSON.parse(await still(() => JSON.stringify(box(RING)))) as DOMRect;
  return new DOMRect(x + 4, y + 4, width - 8, height - 8);
}

const within = (inner: DOMRect, outer: DOMRect): boolean =>
  inner.left >= outer.left - 1 &&
  inner.top >= outer.top - 1 &&
  inner.right <= outer.right + 1 &&
  inner.bottom <= outer.bottom + 1;

const RINGED = "test_ver126_l_the_ring_stands_round_the_control_that_the_step_names[%s]";
/** The steps whose screens draw a molecule or a mesh, slower than the others'. */
const DRAWN = ["structure", "charges", "mesh"];

test.each(DRAWN)(RINGED, { tags: ["ci"] }, (id) => ringed(id));
test.each(STEPS.filter((id) => !DRAWN.includes(id)))(RINGED, (id) => ringed(id));

async function ringed(id: string): Promise<void> {
  standing(id);
  await opened();
  expect(step()).toBe(id);
  const ring = await lit();
  const control = box(LIT[id]);
  expect(within(ring, control), `${JSON.stringify(ring)} in ${JSON.stringify(control)}`).toBe(true);
  // A form's control is lit whole; of the bottom panel, its shown tab.
  if (id !== "queue" && id !== "conductance") expect(within(control, ring)).toBe(true);
  expect(first(CARD).getAttribute("role")).toBe("dialog");
  expect(first(CARD).textContent).toContain(`step ${STEPS.indexOf(id) + 1} of 8`);
}

test.each([
  [1440, 900],
  [900, 700],
  [720, 450],
  [320, 256],
])("test_ver126_l_the_card_never_covers_the_lit_control[%i by %i]", { tags: ["ci"] }, async (width, height) => {
  await window_.viewport(width, height);
  for (const id of STEPS) {
    standing(id);
    await opened();
    const ring = await lit();
    const card = box(CARD);
    // Its buttons show at once, however short the window is.
    for (const each of all("button", first(".np-RouteActions"))) {
      const own = each.getBoundingClientRect();
      expect(within(own, card), `${id}: ${each.textContent} at ${JSON.stringify(own)}`).toBe(true);
    }
    const said = `${id}: ring ${JSON.stringify(ring)}, card ${JSON.stringify(card)}`;
    expect(within(ring, new DOMRect(0, 0, width, height)), said).toBe(true);
    expect(within(card, new DOMRect(0, 0, width, height)), said).toBe(true);
    for (const x of [ring.left + 1, (ring.left + ring.right) / 2, ring.right - 1])
      for (const y of [ring.top + 1, (ring.top + ring.bottom) / 2, ring.bottom - 1])
        expect(document.elementFromPoint(x, y)?.closest("[data-route]"), said).toBeNull();
    await pressed("[data-route-leave]");
    await eventually(step).toBeUndefined();
  }
});

test("test_ver153_h_a_step_finds_its_control_in_the_properties_with_the_assistants_column_open", async () => {
  await window_.viewport(1280, 800);
  await page.execute("app:toggle-assistant");
  await eventually(() => all(LIT.bias).some((each) => each.checkVisibility())).toBe(false);
  standing("bias");
  await opened();
  const ring = await lit();
  expect(within(ring, box(LIT.bias))).toBe(true);
  expect(first("[data-region='assistant']").checkVisibility()).toBe(true);
});

test("test_ver126_l_every_control_of_the_page_stays_usable_by_the_pointer_and_the_keyboard", async () => {
  await opened();
  await lit();
  const card = first(CARD);
  const over = all("button, input, a[href], [role='tab'], [role='treeitem'], [role='row']").filter((control) => {
    if (card.contains(control) || !control.checkVisibility()) return false;
    const { left, top, width, height } = control.getBoundingClientRect();
    const at = document.elementFromPoint(left + width / 2, top + height / 2);
    return at?.closest("[data-route-ring]") != null;
  });
  expect(over).toEqual([]);
  expect(all("[inert], [aria-hidden='true'] button").length).toBe(0);

  // A dimmed control takes a real press, and the card stays.
  await pressed("[data-region='views'] [role='tab']");
  await button("Help", ".np-TitleBar");
  await eventually(() => all("[role='menu']").length).toBe(1);
  // The menu stands over the dimmed page and the card.
  const menu = box("[role='menu']");
  expect(document.elementFromPoint(menu.left + 20, menu.top + 20)?.closest("[role='menu']")).not.toBeNull();
  await userEvent.keyboard("{Escape}");
  await eventually(() => all("[role='menu']").length).toBe(0);
  expect(step()).toBe("run");

  // The focus is held in no part: Tab from the card's last button leaves it, and Shift+Tab from its first does.
  await focused("[data-route-leave]");
  await userEvent.tab();
  expect(document.activeElement?.closest(CARD)).toBeNull();
  await focused("[data-route-back]");
  await userEvent.tab({ shift: true });
  await userEvent.tab({ shift: true });
  expect(document.activeElement?.closest(CARD)).toBeNull();
});

test("test_ver126_l_the_drawers_button_is_lit_and_then_the_control_in_the_open_drawer", { tags: ["ci"] }, async () => {
  await window_.viewport(900, 700);
  await opened();
  await lit();
  expect(within(box("[data-drawer]"), box(RING))).toBe(true);
  expect(first(CARD).textContent).toContain("Press Project and properties first");
  await pressed("[data-route-show]");
  await eventually(() => document.activeElement === first("[data-drawer]")).toBe(true);
  await pressed("[data-drawer]");
  await found(`.np-DrawerOverlay ${LIT.run}`);
  await still(() => JSON.stringify(box(LIT.run)));
  await eventually(() => all(RING).length > 0 && within(box(LIT.run), box(RING))).toBe(true);
  // Both stand over the drawer, the control still pressed through the ring.
  const [control, card] = [box(LIT.run), box(CARD)];
  const at = (each: DOMRect): Element | null =>
    document.elementFromPoint(each.left + each.width / 2, each.top + each.height / 2);
  expect(at(control)?.closest("[data-action='run']")).not.toBeNull();
  expect(at(card)?.closest(CARD)).not.toBeNull();
  // The card is used with the drawer open: the next control is lit in it.
  await pressed("[data-route-back]");
  await eventually(step).toBe("bias");
  await found(`.np-DrawerOverlay ${LIT.bias}`);
  await eventually(() => within(box(RING), box(".np-Drawer"))).toBe(true);
  await pressed("[data-route-leave]");
  await eventually(step).toBeUndefined();
  await userEvent.keyboard("{Escape}");
  await eventually(() => all(".np-DrawerOverlay").length).toBe(0);
});

test("test_ver126_l_the_card_takes_no_press_before_it_has_its_place", async () => {
  // The step's screen is answered only once its card has stood for ten frames. The clock stands still meanwhile, so
  // that a slow computer never reaches the time after which the card shows without its control.
  const clock = vi.spyOn(performance, "now").mockReturnValue(performance.now());
  onTestFinished(() => clock.mockRestore());
  const form = "study/pane?item=study/charged-tube&tool=study:runs";
  const answered = page.answers[form];
  expect(answered).toBeDefined();
  let answerForm = (): void => {};
  const asking = new Promise<void>((done) => {
    answerForm = done;
  });
  page.answers[form] = () => asking.then(() => answered);
  const places = new Set<string>();
  let unplaced = 0;
  const look = (): void => {
    const [leave] = all("[data-route-leave]");
    if (leave !== undefined) {
      const { left, top, width, height } = leave.getBoundingClientRect();
      if (all(LIT.run).length === 0) unplaced += 1;
      if (unplaced === 10) answerForm();
      if (leave.contains(document.elementFromPoint(left + width / 2, top + height / 2))) places.add(`${left}, ${top}`);
    }
    asked = requestAnimationFrame(look);
  };
  let asked = requestAnimationFrame(look);
  onTestFinished(() => cancelAnimationFrame(asked));
  await opened();
  await lit();
  expect(unplaced).toBeGreaterThanOrEqual(10);
  await eventually(() => places.size).toBeGreaterThan(0);
  expect([...places]).toHaveLength(1);
  // Placed once, it still takes a press where its control goes for a moment, within the time that it waited for it.
  // A request under way keeps the control looked for.
  const { server } = await import("../../src/platform/server");
  const underWay = vi.spyOn(server, "pending").mockReturnValue(1);
  onTestFinished(() => underWay.mockRestore());
  first("[data-route-show]").click();
  await eventually(() => document.activeElement?.closest(CARD) ?? null).toBeNull();
  const { sections, actions, ...bare } = answered as Record<string, unknown>;
  page.answers[form] = { ...bare, sections: [], actions: [] };
  page.changed("study:study");
  await eventually(() => all(LIT.run).length).toBe(0);
  await eventually(() => first(CARD).dataset.alone).toBeDefined();
  expect(first(CARD).dataset.waits).toBeUndefined();
});

test("test_ver126_l_the_card_takes_no_press_while_the_pane_still_moves_its_control", async () => {
  // The run's button stands at the pane's foot, under the active view's form: the view opens twenty frames after the
  // last request under way, as at the first load of its kind, and its form is drawn three frames later. The clock stands
  // still, so that a slow computer never reaches the time the card waits at most.
  const clock = vi.spyOn(performance, "now").mockReturnValue(performance.now());
  const { server } = await import("../../src/platform/server");
  const { workspace } = await import("../../src/platform/workspace");
  const { commands } = await import("../../src/platform/commands");
  const form = vi.spyOn(workspace, "properties").mockReturnValue(null);
  const opening = vi.spyOn(workspace, "opening").mockReturnValue(true);
  const underWay = vi.spyOn(server, "pending").mockReturnValue(1);
  onTestFinished(() => {
    for (const each of [clock, form, opening, underWay]) each.mockRestore();
  });
  const controls = new Set<number>();
  const places = new Set<string>();
  let stood = 0;
  const look = (): void => {
    const [run] = all(LIT.run);
    if (run !== undefined) {
      controls.add(run.getBoundingClientRect().top);
      stood += 1;
      if (stood === 20) underWay.mockRestore();
      if (stood === 40) opening.mockRestore();
      if (stood === 43) {
        form.mockRestore();
        workspace.changed(workspace.activeView() as string);
      }
    }
    const [leave] = all("[data-route-leave]");
    if (leave !== undefined) {
      const { left, top, width, height } = leave.getBoundingClientRect();
      if (leave.contains(document.elementFromPoint(left + width / 2, top + height / 2))) places.add(`${left}, ${top}`);
    }
    asked = requestAnimationFrame(look);
  };
  let asked = requestAnimationFrame(look);
  onTestFinished(() => cancelAnimationFrame(asked));
  await commands.execute("app:route");
  await eventually(() => controls.size).toBeGreaterThan(1);
  await eventually(() => places.size).toBeGreaterThan(0);
  await settled(page);
  expect([...places]).toHaveLength(1);
  await pressed("[data-route-leave]");
  await eventually(step).toBeUndefined();
});

test("test_ver126_l_the_card_shows_after_4_s_where_the_view_above_its_control_never_opens", async () => {
  // It has the focus while it is unseen, so a user would type on a card that they cannot see.
  const start = performance.now();
  const clock = vi.spyOn(performance, "now").mockReturnValue(start);
  const { workspace } = await import("../../src/platform/workspace");
  const { commands } = await import("../../src/platform/commands");
  const opening = vi.spyOn(workspace, "opening").mockReturnValue(true);
  onTestFinished(() => {
    for (const each of [clock, opening]) each.mockRestore();
  });
  await commands.execute("app:route");
  await found(RING);
  clock.mockReturnValue(start + 3_900);
  for (let frame = 0; frame < 20; frame += 1) await new Promise(requestAnimationFrame);
  expect(first(CARD).dataset.waits).toBeDefined();
  clock.mockReturnValue(start + 4_100);
  await eventually(() => first(CARD).dataset.waits).toBeUndefined();
});

test("test_ver126_l_next_is_held_with_the_refusals_words_until_the_project_answers_otherwise", async () => {
  const words = "No concentration is set. Type one: 0 < c ≤ 5.3 M.";
  standing("salt", words);
  await opened();
  const next = first<HTMLButtonElement>("[data-route-next]");
  expect(next.disabled).toBe(true);
  expect(first("[data-route-held]").textContent).toBe(words);
  // The words are said as they come, and name why the button waits.
  expect(first("[data-route-held]").closest("[role='status']")).not.toBeNull();
  expect(next.getAttribute("aria-describedby")).toBe(first("[data-route-held]").id);

  answer((each) => ({ done: STEPS.indexOf(each.id) <= STEPS.indexOf("salt"), held: null }));
  page.changed("study:study");
  await eventually(() => first<HTMLButtonElement>("[data-route-next]").disabled).toBe(false);
  // What is done moves no card by itself: the user goes on by *Next*.
  expect(step()).toBe("salt");
  await pressed("[data-route-next]");
  await eventually(step).toBe("bias");
  await eventually(() => document.activeElement === first(CARD)).toBe(true);
  await pressed("[data-route-back]");
  await eventually(step).toBe("salt");
});

test("test_ver126_l_the_refusals_button_leads_where_its_words_say", async () => {
  answer((each) => ({
    held: each.id === "run" ? "The study has no mesh." : each.held,
    link:
      each.id === "run"
        ? ({
            label: "Open Mesh",
            command: "app:show-tool",
            args: { item: "continuum/charged-tube", tool: "continuum:mesh" },
          } as RouteStep["link"])
        : null,
  }));
  await opened();
  await lit();
  await pressed("[data-route-link]");
  await found("[data-region='properties'] [data-tool='continuum:mesh']");
  // The user who went elsewhere is left there; *Show it* leads back and gives the control the focus.
  await settled(page);
  expect(all(LIT.run).length).toBe(0);
  expect(step()).toBe("run");
  await pressed("[data-route-show]");
  await found(LIT.run);
  await eventually(() => document.activeElement?.closest("[data-action='run']") != null).toBe(true);
});

test.each([
  () => new WheelEvent("wheel", { bubbles: true }),
  () => new Event("touchmove", { bubbles: true }),
  () => new PointerEvent("pointerdown", { bubbles: true }),
  () => new KeyboardEvent("keydown", { key: "PageDown", bubbles: true }),
])("test_ver126_l_a_control_found_after_the_user_moved_on_takes_no_focus[%#]", async (moves) => {
  // The control asked for is not drawn yet; the user goes on; a later answer brings another.
  const lost = { ...(recorded.steps.find((each) => each.id === "run") as RouteStep).target, action: "none-such" };
  answer((each) => (each.id === "run" ? { target: lost } : {}));
  await opened();
  await pressed("[data-route-show]");
  await settled(page);
  expect(all(RING).length).toBe(0);
  document.body.dispatchEvent(moves());
  const [held] = [document.activeElement];
  answer(() => ({}));
  page.changed("study:study");
  await lit();
  await settled(page);
  expect(document.activeElement).toBe(held);
  expect(document.activeElement?.closest("[data-action='run']") ?? null).toBeNull();
});

test("test_ver126_l_the_route_is_left_at_any_step", { tags: ["ci"] }, async () => {
  for (const id of STEPS) {
    standing(id);
    await opened();
    expect(step()).toBe(id);
    if (STEPS.indexOf(id) % 2 === 0) await pressed("[data-route-leave]");
    else {
      await focused(CARD);
      await userEvent.keyboard("{Escape}");
    }
    await eventually(step).toBeUndefined();
    expect(all(RING).length).toBe(0);
  }
  // The last step's own button ends it too.
  standing("conductance");
  await opened();
  expect(first("[data-route-next]").textContent).toBe("Finish");
  await pressed("[data-route-next]");
  await eventually(step).toBeUndefined();
});

test("test_ver126_l_the_help_menu_opens_the_route_and_a_reload_keeps_it", async () => {
  await button("Help", ".np-TitleBar");
  await pressed(
    () => all("[role='menuitem']").find((each) => each.textContent?.includes("Step-by-step guide")) as Element,
  );
  await eventually(step).toBe("run");
  const kept = (): unknown =>
    JSON.parse(window.sessionStorage.getItem("nanopnp/workbench/v0") ?? "{}").shared?.frame?.route;
  expect(kept()).toEqual({ root: "/project", mark: null });
  await pressed("[data-route-leave]");
  await eventually(step).toBeUndefined();
  expect(kept()).toBeNull();
  onTestFinished(() => page.execute("app:route").then(() => pressed("[data-route-leave]")));
});

test("test_ver126_l_the_dimmed_page_keeps_the_contrast_of_its_text_and_its_controls_edges", async () => {
  // The page stays in use under the dimming, which the kit's own check does not see: it reads each colour as set.
  standing("bias");
  await opened();
  const [red, green, blue, alpha] = (getComputedStyle(first(RING)).boxShadow.match(/[\d.]+/g) ?? []).map(Number);
  expect([red, green, blue]).toEqual([0, 0, 0]);
  expect(alpha).toBeGreaterThan(0);
  const root = document.documentElement;
  const { theme: before, accent: accented } = root.dataset;
  onTestFinished(() => {
    if (before === undefined) delete root.dataset.theme;
    else root.dataset.theme = before;
    if (accented === undefined) delete root.dataset.accent;
    else root.dataset.accent = accented;
  });
  const dimmed = (token: string): number => {
    const hex = getComputedStyle(root).getPropertyValue(`--${token}`).trim();
    const [r, g, b] = [1, 3, 5].map((at) => {
      const share = (Number.parseInt(hex.slice(at, at + 2), 16) / 255) * (1 - alpha);
      return share <= 0.04045 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const ratio = (one: string, other: string): number => {
    const [low, high] = [dimmed(one), dimmed(other)].sort((a, b) => a - b);
    return (high + 0.05) / (low + 0.05);
  };
  for (const [theme, accent] of [
    ["light", "violet"],
    ["dark", "violet"],
    ["light", "amber"],
    ["dark", "amber"],
  ]) {
    root.dataset.theme = theme;
    if (accent === "violet") delete root.dataset.accent;
    else root.dataset.accent = accent;
    const where = `${theme}, ${accent}`;
    for (const ground of ["panel", "bg", "sel"])
      for (const text of ["ink", "muted", "accent", "ok", "warn", "err", "info", "changed"])
        expect(ratio(text, ground), `${text} on ${ground}, ${where}`).toBeGreaterThanOrEqual(4.5);
    expect(ratio("accent-ink", "accent"), where).toBeGreaterThanOrEqual(4.5);
    for (const ground of ["panel", "bg"]) expect(ratio("control-edge", ground), where).toBeGreaterThanOrEqual(3);
  }
});

test("test_ver118_l_a_copied_tab_takes_an_id_of_its_own_and_a_reloaded_one_keeps_its_own", async () => {
  const [ID, MARK] = ["nanopnp/workbench/tab", "nanopnp/workbench/tab-live"];
  const storage = window.sessionStorage;
  const forget = (): void =>
    [ID, MARK].forEach((key) => {
      storage.removeItem(key);
    });
  forget();
  onTestFinished(forget);
  let loads = 0;
  /** The id of a page that loads now: the module run again, as each page runs it. */
  const loaded = async (): Promise<string> => {
    loads += 1;
    return (await import(/* @vite-ignore */ `/src/platform/tab.ts?load=${loads}`)).tabId;
  };
  const says = (event: string): void => void window.dispatchEvent(new PageTransitionEvent(event));
  const id = await loaded();
  expect([storage.getItem(ID), storage.getItem(MARK)]).toEqual([id, "1"]);
  // The page lives, so its mark is set, and a page that starts from a copy of its storage is another tab.
  const copy = await loaded();
  expect(copy).not.toBe(id);
  expect(storage.getItem(ID)).toBe(copy);
  // A reload unloads the page first.
  says("pagehide");
  expect(storage.getItem(MARK)).toBeNull();
  expect(await loaded()).toBe(copy);
  // A page behind another tab lives on, and one that *Back* shows whole again lives again.
  document.dispatchEvent(new Event("visibilitychange"));
  expect(storage.getItem(MARK)).toBe("1");
  says("pagehide");
  says("pageshow");
  expect(storage.getItem(MARK)).toBe("1");
  expect(await loaded()).not.toBe(copy);
});
