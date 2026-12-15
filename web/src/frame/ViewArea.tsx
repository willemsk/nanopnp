// The view area: the dock; with no project open the start, in the dock's place where no view is open and
// above it otherwise; above it the banner of a suite no plugin has moved yet. The dock stays mounted, so
// that a view keeps its state. One menu serves every area's menu button: it splits, maximises and restores,
// and closes the area's other views.

import { useEffect, useRef, useState } from "react";
import { Button, Menu, MenuItem, Popover } from "react-aria-components";
import { commands } from "../platform/commands";
import { AREA_MENU } from "../platform/dock";
import { toolbox } from "../platform/tools";
import { workspace } from "../platform/workspace";
import { chordOf, SUITES } from "./commands";
import { CopyButton } from "./Form";
import { RecentProject } from "./Recent";
import { store, useFrame } from "./store";
import { Term } from "./Term";

const CLASSIC = "nanopnp gui --classic";

function Copy({ text }: { text: string }) {
  return (
    <span className="np-Copy">
      <code>{text}</code>
      <CopyButton text={text} name={`Copy the command ${text}`} />
    </span>
  );
}

function StartPage() {
  const { project } = useFrame();
  const recent = project?.recent ?? [];
  // The first action is the start's one primary; the others are drawn quieter (WB-66).
  const action = (id: string, title: string, text: string, primary = false) => (
    <li>
      <Button className="np-StartAction" data-primary={primary || undefined} onPress={() => void commands.execute(id)}>
        <span className="np-StartTitle">
          {title}
          {chordOf(id) && <kbd>{chordOf(id)}</kbd>}
        </span>
        <span className="np-Muted">{text}</span>
      </Button>
    </li>
  );
  return (
    <section className="np-StartPage" aria-labelledby="np-start-title" data-start="">
      <h1 id="np-start-title" className="np-StartHead">
        Start
      </h1>
      <div className="np-StartColumns">
        <div>
          <h2 className="np-SubHead">Begin</h2>
          <ul className="np-StartList">
            {action("app:new-project", "New project…", "An empty project in a new folder.", true)}
            {action("app:import-case", "New project from a case…", "A case file, its models and inputs, as a project.")}
            {action("app:open-project", "Open project…", "A project folder on this computer.")}
          </ul>
          <h2 className="np-SubHead">Guided route</h2>
          <p className="np-LaterPhase">
            <strong>
              <Term id="later-phase">Later phase</Term>.
            </strong>{" "}
            A path from a structure to a current through the <Term id="suite">suites</Term>: designed, not built yet.
          </p>
        </div>
        <div>
          <h2 className="np-SubHead">Recent projects</h2>
          {recent.length === 0 ? (
            <p className="np-Empty">
              None yet. A <Term id="project" /> you open or create is listed here.
            </p>
          ) : (
            <ul className="np-StartList">
              {recent.map((path) => (
                <li key={path}>
                  <RecentProject
                    path={path}
                    onPress={() => void store.write("open-project", { path }).catch(() => undefined)}
                  />
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}

function NotMoved({ title }: { title: string }) {
  return (
    <section className="np-Banner" role="status" data-not-moved="">
      <p>
        <strong>{title} has not moved to the new workbench yet.</strong> The complete workbench still has it:
      </p>
      <Copy text={CLASSIC} />
    </section>
  );
}

/** The area menu's entries: the command each runs, and its label. */
const AREA_ACTIONS = [
  ["workspace:split-right", "Split to the right"],
  ["workspace:split-down", "Split down"],
  ["workspace:maximise", "Maximise the area"],
  ["workspace:close-others", "Close the other views"],
] as const;

function AreaMenu() {
  const trigger = useRef<HTMLButtonElement | null>(null);
  const [open, setOpen] = useState(false);
  const [held, setHeld] = useState<string[]>([]);
  useEffect(
    () =>
      workspace.onMenu((button) => {
        // The menu acts on the active view: the area's shown view becomes it first.
        workspace.activateArea(button);
        const views = workspace.groups().find((group) => group.views.includes(workspace.activeView() ?? ""))?.views;
        const alone = (views?.length ?? 0) < 2;
        const one = workspace.groups().length < 2 && !workspace.maximised();
        setHeld([
          ...(alone ? ["workspace:split-right", "workspace:split-down", "workspace:close-others"] : []),
          ...(one ? ["workspace:maximise"] : []),
        ]);
        trigger.current = button;
        setOpen(true);
      }),
    [],
  );
  useEffect(() => {
    trigger.current?.setAttribute("aria-expanded", String(open));
  }, [open]);
  const maximised = workspace.maximised();
  return (
    <Popover
      className="np-Popover"
      triggerRef={trigger}
      isOpen={open}
      onOpenChange={setOpen}
      placement="bottom end"
      data-area-menu=""
    >
      <Menu
        className="np-Menu"
        aria-label={AREA_MENU}
        autoFocus="first"
        disabledKeys={held}
        onAction={(key) =>
          void commands
            .execute(String(key))
            // An action that lays the areas out again takes the menu's button with it: the focus goes to the tab.
            .then(() =>
              requestAnimationFrame(() => document.activeElement === document.body && workspace.focusActive()),
            )
            .catch((error: unknown) => console.warn(error))
        }
        onClose={() => setOpen(false)}
      >
        {AREA_ACTIONS.map(([id, label]) => (
          <MenuItem key={id} id={id} className="np-MenuItem" data-command={id}>
            {id === "workspace:maximise" && maximised ? "Restore the areas" : label}
            {chordOf(id) && <kbd>{chordOf(id)}</kbd>}
          </MenuItem>
        ))}
      </Menu>
    </Popover>
  );
}

export function ViewArea({ onWorkspace }: { onWorkspace: (element: HTMLElement) => void }) {
  const { project, suite } = useFrame();
  const [, tick] = useState(0);
  useEffect(() => {
    const again = (): void => tick((n) => n + 1);
    const stops = [toolbox.on(again), workspace.onLayout(again)];
    return () => {
      for (const stop of stops) stop();
    };
  }, []);
  const title = SUITES.find((each) => each.id === suite)?.title ?? suite;
  const start = project !== null && project.name == null;
  const notMoved = !start && toolbox.of(suite).length === 0;
  return (
    <div className="np-ViewArea" data-region="view-area" data-docked={!workspace.empty() || undefined}>
      {start && <StartPage />}
      {notMoved && <NotMoved title={title} />}
      <main
        className="np-Views"
        data-region="views"
        aria-label="Views"
        // A pane folded over the focus while no view stands gives the focus here, not to the page's body.
        tabIndex={-1}
        hidden={start && workspace.empty()}
        ref={(element) => void (element && onWorkspace(element))}
      />
      <AreaMenu />
    </div>
  );
}
