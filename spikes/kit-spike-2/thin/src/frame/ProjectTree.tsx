// The project rail: the results tree (project, run, quantity). Enter on a quantity opens its map.

import { useSyncExternalStore } from "react";
import type { Key } from "react-aria-components";
import { Button, Tree, TreeItem, TreeItemContent } from "react-aria-components";
import { commands } from "../platform/commands";
import { store } from "../platform/state";

function Row({ label, detail, children }: { label: string; detail?: React.ReactNode; children?: boolean }) {
  return (
    <TreeItemContent>
      {({ hasChildItems }) => (
        <div className="row">
          {hasChildItems || children ? (
            <Button slot="chevron" className="chevron">
              <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
                <path d="M4 2.5 7.5 6 4 9.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
              </svg>
            </Button>
          ) : (
            <span className="chevron-space" />
          )}
          <span className="row-label">{label}</span>
          {detail}
        </div>
      )}
    </TreeItemContent>
  );
}

function Status({ status }: { status: "running" | "solved" }) {
  return (
    <span className="status" data-status={status}>
      <span aria-hidden="true">{status === "running" ? "●" : "✓"}</span> {status}
    </span>
  );
}

export function ProjectTree() {
  const s = useSyncExternalStore(store.subscribe, store.get);
  const open = (key: Key) => {
    const [run, quantity] = String(key).split(":");
    if (!quantity) return;
    commands.execute("fields:open-map", { run, quantity }).catch((error) => store.set({ status: `Cannot open the map: ${error.message}` }, "status"));
  };
  return (
    <aside data-region="tree" className="rail" aria-label="Project">
      <h2 className="rail-head">Results</h2>
      {s.tree ? (
        <Tree
          aria-label="Results"
          className="tree"
          selectionMode="single"
          selectionBehavior="replace"
          selectedKeys={s.selection ? [s.selection] : []}
          onSelectionChange={(keys) => {
            const key = keys === "all" ? null : ([...keys][0] ?? null);
            store.set({ selection: key === null ? null : String(key) }, "selection");
          }}
          expandedKeys={s.expanded}
          onExpandedChange={(keys) => store.set({ expanded: [...keys].map(String) })}
          onAction={open}
        >
          {s.tree.projects.map((project) => (
            <TreeItem key={project.id} id={project.id} textValue={project.label}>
              <Row label={project.label} />
              {project.runs.map((run) => (
                <TreeItem key={run.id} id={run.id} textValue={`${run.label} ${run.id}`}>
                  <Row label={run.label} detail={<Status status={s.runs[run.id] ?? run.status} />} />
                  {run.quantities.map((q) => (
                    <TreeItem key={q.id} id={`${run.id}:${q.id}`} textValue={q.label}>
                      <Row label={q.label} detail={<span className="unit">{q.unit}</span>} />
                    </TreeItem>
                  ))}
                </TreeItem>
              ))}
            </TreeItem>
          ))}
        </Tree>
      ) : (
        <p className="empty">Loading the results.</p>
      )}
    </aside>
  );
}
