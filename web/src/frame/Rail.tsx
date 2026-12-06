// The project rail: the project's items by kind as a tree, each with its changed and refused marks; with
// no project, the start: new, open and the recent projects.

import { useSyncExternalStore } from "react";
import { Button, Tree, TreeItem, TreeItemContent } from "react-aria-components";
import { commands } from "../platform/commands";
import { state } from "../platform/state";
import { store, useFrame } from "./store";

const KINDS: [string, string][] = [
  ["molecular", "Molecular models"],
  ["continuum", "Continuum models"],
  ["physics", "Physics models"],
  ["study", "Studies"],
  ["comparison", "Comparisons"],
];

function Start() {
  const { project } = useFrame();
  return (
    <div className="np-Start">
      <p className="np-Empty">No project is open.</p>
      <div className="np-Actions">
        <Button className="np-Button" onPress={() => void commands.execute("app:new-project")}>
          New project…
        </Button>
        <Button className="np-Button" onPress={() => void commands.execute("app:open-project")}>
          Open project…
        </Button>
      </div>
      {(project?.recent.length ?? 0) > 0 && (
        <>
          <h3 className="np-SubHead">Recent projects</h3>
          <ul className="np-Recent">
            {project?.recent.map((path) => (
              <li key={path}>
                <Button
                  className="np-Button np-Quiet"
                  onPress={() => void store.write("open-project", { path }).catch(() => undefined)}
                >
                  {path}
                </Button>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

export function Rail() {
  const { project } = useFrame();
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  return (
    <aside className="np-Rail" data-region="rail" aria-label="Project">
      <h2 className="np-PaneHead">{project?.name ?? "Project"}</h2>
      {project?.name == null ? (
        <Start />
      ) : (
        <Tree
          aria-label="Project items"
          className="np-Tree"
          selectionMode="single"
          selectedKeys={selection ? [selection] : []}
          defaultExpandedKeys={KINDS.map(([kind]) => kind)}
          onSelectionChange={(keys) => {
            const [key] = [...keys];
            const id = key === undefined ? null : String(key);
            if (id === null || !id.includes("/")) return;
            state.select(id);
            void store.write("open-item", { item: id }).catch(() => undefined);
          }}
        >
          {KINDS.map(([kind, title]) => (
            <TreeItem key={kind} id={kind} textValue={title}>
              <TreeItemContent>
                <span className="np-Row np-RowHead">
                  <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide ${title}`}>
                    <span aria-hidden="true">›</span>
                  </Button>
                  {title}
                  <span className="np-Count">{project.items[kind]?.length ?? 0}</span>
                </span>
              </TreeItemContent>
              {(project.items[kind] ?? []).map((item) => (
                <TreeItem key={`${kind}/${item.name}`} id={`${kind}/${item.name}`} textValue={item.name}>
                  <TreeItemContent>
                    <span className="np-Row" data-item={`${kind}/${item.name}`}>
                      <span className="np-RowLabel">{item.name}</span>
                      {item.changed && (
                        <span className="np-Mark" title="Values changed from their defaults">
                          <span aria-hidden="true">◆</span>
                          <span className="sr-only">, changed</span>
                        </span>
                      )}
                      {item.refused && (
                        <span className="np-Refused" title="Refused: see Problems">
                          <span aria-hidden="true">✕</span>
                          <span className="sr-only">, refused</span>
                        </span>
                      )}
                    </span>
                  </TreeItemContent>
                </TreeItem>
              ))}
            </TreeItem>
          ))}
        </Tree>
      )}
    </aside>
  );
}
