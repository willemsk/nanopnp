// The title bar: the product, its menus with their chords, *View*'s ending with the shown suite's other layouts,
// *Edit*'s naming the steps of the project's history, each menu ending with the plugins' commands it lists after a
// separator (D8), the project open and the suite shown, the count of values
// changed from their defaults (WB-03, WB-28), the button of the assistant's column, and the palette's door. It is drawn again as a command is added, removed
// or rebound and as the layout changes, so that its chords and the commands that apply are now's.

import { useEffect, useReducer } from "react";
import {
  Button,
  Menu,
  MenuItem,
  MenuTrigger,
  Popover,
  Separator,
  Tooltip,
  TooltipTrigger,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { suitebox } from "../platform/suites";
import { workspace } from "../platform/workspace";
import type { Command } from "../workbench-api";
import { toldOnButton } from "./assistant/held";
import { chordOf } from "./commands";
import { Icon } from "./icons";
import { layoutCommandsOf } from "./layouts";
import { type FrameState, folds, type HistoryView, setFrame, useFrame } from "./store";

// Each menu's commands in order, by the name a plugin's command gives it; `-` a separator.
const MENUS: [string, NonNullable<Command["menu"]>, string[]][] = [
  [
    "File",
    "file",
    [
      "app:new-project",
      "app:open-project",
      "-",
      "app:import-case",
      "app:export",
      "-",
      "app:requests",
      "app:settings",
      "-",
      "app:quit",
    ],
  ],
  ["Edit", "edit", ["app:undo", "app:redo"]],
  [
    "View",
    "view",
    [
      "app:palette",
      "-",
      "app:toggle-rail",
      "app:toggle-bottom",
      "app:toggle-assistant",
      "app:bottom-taller",
      "app:bottom-shorter",
      "app:show-changes",
      "app:show-problems",
      "app:show-queue",
      "app:show-requests",
      "app:show-log",
      "-",
      "workspace:split-right",
      "workspace:split-down",
      "workspace:move-to-next",
      "workspace:next-group",
      "workspace:maximise",
      "workspace:close-view",
      "workspace:close-others",
      "workspace:grow-area",
      "workspace:shrink-area",
      "workspace:reset-layout",
    ],
  ],
  // *Back*, then the suites' commands, in the bar's order, as the listing declares them.
  ["Go", "go", []],
  ["Help", "help", ["app:help", "app:route", "app:glossary", "workspace:show-plugins"]],
];

// The history's commands, each named in the menu with the step it would undo or redo (WB-107).
const STEPS: Record<string, keyof HistoryView> = { "app:undo": "undo", "app:redo": "redo" };

function CommandMenu({ title, ids, history }: { title: string; ids: string[]; history: HistoryView }) {
  const listed = commands.list();
  const labelOf = (id: string): string => {
    const label = listed.find((each) => each.id === id)?.label ?? id;
    const named = id in STEPS ? history[STEPS[id]] : null;
    return named ? `${label}: ${named}` : label;
  };
  return (
    <MenuTrigger>
      <Button className="np-MenuButton">{title}</Button>
      <Popover className="np-Popover" placement="bottom start">
        <Menu
          className="np-Menu"
          aria-label={title}
          disabledKeys={ids.filter((id) => id !== "-" && !commands.enabled(id))}
          onAction={(key) => void commands.execute(String(key)).catch((error: unknown) => console.warn(error))}
        >
          {ids.map((id, index) =>
            id === "-" ? (
              // biome-ignore lint/suspicious/noArrayIndexKey: a separator has no id of its own
              <Separator key={`-${index}`} className="np-MenuSeparator" />
            ) : (
              <MenuItem key={id} id={id} className="np-MenuItem" textValue={labelOf(id)}>
                <span>{labelOf(id)}</span>
                {chordOf(id) && <kbd>{chordOf(id)}</kbd>}
              </MenuItem>
            ),
          )}
        </Menu>
      </Popover>
    </MenuTrigger>
  );
}

/** What the button's dot stands for, in its name and its tooltip, and as a screen reader says it once. */
const TOLD = {
  waits: ["Assistant, waits for you", "The assistant waits for you."],
  answered: ["Assistant, has answered", "The assistant has answered."],
} as const;

/**
 * The button that opens and folds the assistant's column. While the column is folded, a dot on it tells of what waits
 * for the user and of an answer that came since (RUL-15.05-5).
 */
function AssistantButton({ state }: { state: FrameState }) {
  const chord = chordOf("app:toggle-assistant");
  const open = !folds(state.frame).assistant;
  const told = toldOnButton(state);
  const [name, said] = told === null ? [undefined, ""] : TOLD[told];
  return (
    <>
      <TooltipTrigger delay={300}>
        <Button
          className="np-Button np-AssistantButton"
          data-assistant-button=""
          data-told={told ?? undefined}
          aria-label={name}
          aria-expanded={open}
          onPress={() => void commands.execute("app:toggle-assistant").catch((error: unknown) => console.warn(error))}
        >
          <Icon name="assistant" size={14} />
          Assistant
        </Button>
        <Tooltip className="np-Tooltip" offset={4}>
          {said !== "" ? `${said} Open it` : open ? "Fold the assistant" : "Open the assistant"}
          {chord && <kbd>{chord}</kbd>}
        </Tooltip>
      </TooltipTrigger>
      <span className="sr-only" role="status">
        {said}
      </span>
    </>
  );
}

export function TitleBar() {
  const state = useFrame();
  const [, redraw] = useReducer((n: number) => n + 1, 0);
  useEffect(() => {
    const unheard = [commands.onChange(redraw), workspace.onLayout(redraw)];
    return () => {
      for (const each of unheard) each();
    };
  }, []);
  const suite = suitebox.get(state.suite);
  const changed = state.changes.reduce((sum, group) => sum + (group.changes?.length ?? 0), 0);
  return (
    <header className="np-TitleBar" data-region="title">
      <span className="np-Brand">nanopnp</span>
      <nav className="np-Menus" aria-label="Menus">
        {MENUS.map(([title, menu, ids]) => {
          // The shown suite's other layouts follow *Reset layout* (WB-113).
          const own =
            menu === "view"
              ? [...ids, ...layoutCommandsOf(state.suite)]
              : menu === "go"
                ? ["app:back", "-", ...suitebox.all().map(({ id }) => `app:suite-${id}`)]
                : ids;
          const added = commands.ofMenu(menu);
          return (
            <CommandMenu
              key={title}
              title={title}
              ids={own.length > 0 && added.length > 0 ? [...own, "-", ...added] : [...own, ...added]}
              history={state.history}
            />
          );
        })}
      </nav>
      <span className="np-Where">
        <span className="np-Project">{state.project?.name ?? "No project"}</span>
        {suite && <span className="np-SuiteName">{suite.title}</span>}
      </span>
      {/* The two wrap together where the bar has no room for them beside its menus. */}
      <span className="np-TitleEnd">
        {state.project?.name != null && (
          <Button
            className="np-Button np-Changed"
            data-changed-count={changed}
            aria-label={`${changed} changed from the defaults: show the list`}
            onPress={() => setFrame({ bottom_folded: false, bottom_tab: "changes" })}
          >
            <span className="np-Mark" aria-hidden="true">
              ◆
            </span>
            {changed} changed
          </Button>
        )}
        {state.project?.name != null && <AssistantButton state={state} />}
        <Button className="np-Button np-PaletteButton" onPress={() => void commands.execute("app:palette")}>
          Commands
          <kbd>{chordOf("app:palette") ?? ""}</kbd>
        </Button>
      </span>
    </header>
  );
}
