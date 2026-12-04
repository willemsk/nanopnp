// The results tree: project, run, quantity. React Aria's Tree gives the WAI-ARIA treegrid, arrow keys,
// Home, End and type-ahead; Enter on a quantity opens its map.

import { Button, Tree, TreeItem, TreeItemContent, type Key } from "react-aria-components";
import { update, useStore } from "./store";
import { openView } from "./Workspace";

function Content({ label, note, noteClass }: { label: string; note?: string; noteClass?: string }) {
  return (
    <TreeItemContent>
      {({ hasChildItems }) => (
        <>
          {hasChildItems ? <Button slot="chevron" className="chevron" aria-label={`Expand ${label}`}><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 4l4 4-4 4" /></svg></Button> : <span className="chevron" />}
          <span className="label">{label}</span>
          {note && <span className={`note ${noteClass ?? ""}`}>{note}</span>}
        </>
      )}
    </TreeItemContent>
  );
}

export function ResultsTree() {
  const s = useStore();
  const projects = s.tree?.projects ?? [];
  const disabled = projects.flatMap((p) => p.runs.filter((r) => r.status === "running").flatMap((r) => r.quantities.map((q) => `${r.id}:${q.id}`)));
  const act = (key: Key) => {
    const [run, quantity] = String(key).split(":");
    if (quantity) openView("map", run, quantity);
    else update({ expanded: s.expanded.includes(run) ? s.expanded.filter((k) => k !== run) : [...s.expanded, run] });
  };
  return (
    <Tree
      aria-label="Results"
      className="tree"
      selectionMode="single"
      selectionBehavior="replace"
      disallowEmptySelection
      selectedKeys={s.selection ? [s.selection] : []}
      onSelectionChange={(keys) => keys !== "all" && update({ selection: keys.size ? String([...keys][0]) : null })}
      expandedKeys={s.expanded}
      onExpandedChange={(keys) => update({ expanded: [...keys].map(String) })}
      disabledKeys={disabled}
      onAction={act}
      renderEmptyState={() => <p className="empty">Loading results…</p>}
    >
      {projects.map((project) => (
        <TreeItem key={project.id} id={project.id} textValue={project.label}>
          <Content label={project.label} note={`${project.runs.length} runs`} />
          {project.runs.map((run) => (
            <TreeItem key={run.id} id={run.id} textValue={run.label}>
              <Content label={run.label} note={run.status} noteClass={run.status} />
              {run.quantities.map((q) => (
                <TreeItem key={q.id} id={`${run.id}:${q.id}`} textValue={q.label}>
                  <Content label={q.label} note={run.status === "running" ? "unavailable" : q.unit} />
                </TreeItem>
              ))}
            </TreeItem>
          ))}
        </TreeItem>
      ))}
    </Tree>
  );
}
