// The frame: six regions around the dock. It draws no view of its own.

import { useSyncExternalStore } from "react";
import { Button, Dialog, DialogTrigger, Group, Heading, Popover, ToggleButton, Toolbar } from "react-aria-components";
import { api, STATIC } from "../shared/api";
import { commands } from "../platform/commands";
import { KeysList, Palette, palette } from "../platform/Palette";
import { store } from "../platform/state";
import { ProjectTree } from "./ProjectTree";
import { Properties } from "./Properties";

const ICONS: Record<string, string> = {
  molecular: "M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z",
  meso: "M5 19V9l7-5 7 5v10M9 19v-6h6v6",
  continuum: "M12 4l8 15H4z",
  physics: "M4 12c3-7 5-7 8 0s5 7 8 0",
  study: "M5 5h10v10H5zM9 9h10v10H9z",
  analysis: "M3 13c3 0 3-7 6-7s3 12 6 12 3-7 6-7",
};
const SUITES = [
  { group: "Build", items: ["Molecular", "Meso", "Continuum", "Physics"] },
  { group: "Use", items: ["Study", "Analysis"] },
];

let commandTick = 0;
commands.onChange(() => void commandTick++);
const useCommandTick = () => useSyncExternalStore(commands.onChange, () => commandTick);

function Icon({ name }: { name: string }) {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">
      <path d={ICONS[name]} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
    </svg>
  );
}

function TitleBar({ dark }: { dark: boolean }) {
  return (
    <header data-region="title" className="titlebar">
      <span className="brand">nanopnp</span>
      <span className="doc">ClyA study</span>
      <span className="suite-name">Analysis</span>
      <span className="spacer" />
      {STATIC && (
        <Button className="button" onPress={() => api.simulateFinish()}>
          Simulate: run finishes
        </Button>
      )}
      <Button className="button palette-button" onPress={() => palette.open()}>
        Commands <kbd>{commands.format("Accel K")}</kbd>
      </Button>
      <DialogTrigger>
        <Button className="button">Key bindings</Button>
        <Popover className="popover" placement="bottom end">
          <Dialog className="dialog" aria-label="Key bindings">
            <KeysList />
          </Dialog>
        </Popover>
      </DialogTrigger>
      <ToggleButton className="button toggle" isSelected={dark} onChange={() => void commands.execute("app:toggle-theme")}>
        <span className="toggle-mark" aria-hidden="true" />
        Dark theme
      </ToggleButton>
    </header>
  );
}

function ActivityBar() {
  const say = (name: string) => store.set({ status: `${name} is not part of this trial. Only Analysis is live.` }, "status");
  return (
    <nav data-region="activity" className="activity" aria-label="Suites">
      <Toolbar orientation="vertical" aria-label="Suites" className="activity-toolbar">
        {SUITES.map(({ group, items }) => (
          <Group key={group} aria-labelledby={`suite-${group}`} className="activity-group">
            <div id={`suite-${group}`} className="activity-head">
              {group}
            </div>
            {items.map((name) => {
              const live = name === "Analysis";
              return (
                <Button
                  key={name}
                  className="suite"
                  data-live={live || undefined}
                  aria-current={live ? "page" : undefined}
                  onPress={() => !live && say(name)}
                >
                  <Icon name={name.toLowerCase()} />
                  <span>{name}</span>
                  {!live && <span className="sr-only">, not part of this trial</span>}
                </Button>
              );
            })}
          </Group>
        ))}
      </Toolbar>
    </nav>
  );
}

function BottomPanel() {
  const s = useSyncExternalStore(store.subscribe, store.get);
  const running = Object.values(s.runs).filter((r) => r === "running").length;
  const refused = s.plugins.filter((p) => p.error);
  return (
    <footer data-region="bottom" className="bottom" aria-label="Queue and log">
      <span className="queue">
        <strong>Queue</strong> {running} running · {Object.keys(s.runs).length - running} solved
      </span>
      <span className="last-event" role="status">
        {s.status}
      </span>
      <span className="spacer" />
      <DialogTrigger>
        <Button className="button quiet">
          Plugins: {s.plugins.length - refused.length} loaded{refused.length ? `, ${refused.length} refused` : ""}
        </Button>
        <Popover className="popover" placement="top end">
          <Dialog className="dialog">
            <Heading slot="title" className="dialog-title">
              Plugins
            </Heading>
            <ul className="plugin-list">
              {s.plugins.map((p) => (
                <li key={p.name} data-refused={p.error ? true : undefined}>
                  <span aria-hidden="true">{p.error ? "✕" : "✓"}</span> {p.name} {p.version}: {p.error ? `refused, ${p.error}` : "loaded"}
                </li>
              ))}
            </ul>
          </Dialog>
        </Popover>
      </DialogTrigger>
    </footer>
  );
}

export function App({ onWorkspace }: { onWorkspace: (element: HTMLElement) => void }) {
  const s = useSyncExternalStore(store.subscribe, store.get);
  useCommandTick();
  return (
    <div className="frame">
      <TitleBar dark={s.theme === "dark"} />
      <ActivityBar />
      <ProjectTree />
      <Properties />
      <main data-region="workspace" className="workspace" aria-label="Workspace" ref={(element) => void (element && onWorkspace(element))} />
      <BottomPanel />
      <Palette />
    </div>
  );
}
