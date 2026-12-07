// The project rail: the project's items by kind as a tree, each with its kind's icon, its changed and
// blocked marks, and the open item marked. Folded, it is a strip of the kinds' icons with their counts and
// states (WB-39). A comparison is a Data node of Analysis's tree of results, not a project item (WB-54).

import { useSyncExternalStore } from "react";
import { Button, Tooltip, TooltipTrigger, Tree, TreeItem, TreeItemContent } from "react-aria-components";
import { state } from "../platform/state";
import { workspace } from "../platform/workspace";
import { ChangedOnlyNote } from "./ChangedOnly";
import { PaneHead } from "./PaneHead";
import { store, useFrame } from "./store";

export const KINDS: [string, string][] = [
  ["molecular", "Molecular models"],
  ["continuum", "Continuum models"],
  ["physics", "Physics models"],
  ["study", "Studies"],
];

// Each kind's icon: its suite's, drawn on a 24-unit square.
export const KIND_ICONS: Record<string, string> = {
  molecular: "M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z",
  continuum: "M12 4l8 15H4z",
  physics: "M4 12c3-7 5-7 8 0s5 7 8 0",
  study: "M5 5h10v10H5zM9 9h10v10H9z",
};

export function KindIcon({ kind, size = 14 }: { kind: string; size?: number }) {
  return (
    <svg className="np-KindIcon" viewBox="0 0 24 24" width={size} height={size} aria-hidden="true" focusable="false">
      <path d={KIND_ICONS[kind]} fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
    </svg>
  );
}

/**
 * The folded rail: one mark per branch, never per item, with its count and whether any item is changed or blocked,
 * and the branch's name on hover or focus (WB-68). The count is a muted figure under the icon; a state is a
 * coloured mark at its corner.
 */
export function FoldedRail() {
  const { project, frame } = useFrame();
  const unfold = (): void => store.set({ frame: { ...frame, rail_folded: false } });
  return (
    <nav className="np-FoldedRail" data-region="rail" aria-label="Project, folded">
      <Button className="np-FoldedButton" aria-label="Unfold the project tree" onPress={unfold}>
        <span aria-hidden="true">»</span>
      </Button>
      {project?.name != null &&
        KINDS.map(([kind, title]) => {
          const items = project.items[kind] ?? [];
          const changed = items.some((item) => item.changed);
          const blocked = items.some((item) => item.refused);
          return (
            <TooltipTrigger key={kind} delay={300}>
              <Button
                className="np-FoldedButton"
                data-kind={kind}
                aria-label={`${title}: ${items.length}${changed ? ", changed" : ""}${blocked ? ", blocked" : ""}`}
                onPress={unfold}
              >
                <KindIcon kind={kind} size={18} />
                <span className="np-FoldedCount">{items.length}</span>
                {blocked ? (
                  <span className="np-Refused np-FoldedState" aria-hidden="true">
                    ✕
                  </span>
                ) : changed ? (
                  <span className="np-Mark np-FoldedState" aria-hidden="true">
                    ◆
                  </span>
                ) : null}
              </Button>
              <Tooltip className="np-Tooltip" placement="end" offset={6}>
                {title}
                {blocked ? ", one or more blocked" : changed ? ", one or more changed" : ""}
              </Tooltip>
            </TooltipTrigger>
          );
        })}
    </nav>
  );
}

export function Rail({ head = true }: { head?: boolean }) {
  const { project, changedOnly } = useFrame();
  // The changed values' filter keeps the items with a changed value (WB-36).
  const itemsOf = (kind: string) => (project?.items[kind] ?? []).filter((item) => !changedOnly || item.changed);
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  return (
    <aside className="np-Rail" data-region="rail" aria-label="Project">
      {head && <PaneHead size="rail_px" title={project?.name ?? "Project"} />}
      {project?.name != null && <ChangedOnlyNote />}
      {project?.name == null ? (
        <p className="np-Empty">No project is open. Start one in the view area.</p>
      ) : (
        <Tree
          aria-label="Project items"
          className="np-Tree"
          selectionMode="single"
          // A pointer opens a row on its release over it, not on the press (WCAG 2.5.2).
          shouldSelectOnPressUp
          selectedKeys={selection ? [selection] : []}
          defaultExpandedKeys={KINDS.map(([kind]) => kind)}
          onSelectionChange={(keys) => {
            const [key] = [...keys];
            const id = key === undefined ? null : String(key);
            if (id === null || !id.includes("/")) return;
            state.select(id);
            workspace.showItem(id);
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
                  <span className="np-Count">{itemsOf(kind).length}</span>
                </span>
              </TreeItemContent>
              {itemsOf(kind).map((item) => {
                const id = `${kind}/${item.name}`;
                const open = project.current === id;
                return (
                  <TreeItem key={id} id={id} textValue={item.name}>
                    <TreeItemContent>
                      <span className="np-Row" data-item={id} data-open={open || undefined}>
                        <KindIcon kind={kind} />
                        <span className="np-RowLabel">{item.name}</span>
                        {open && <span className="sr-only">, open</span>}
                        {item.changed && (
                          <span className="np-Mark" title="Values changed from their defaults">
                            <span aria-hidden="true">◆</span>
                            <span className="sr-only">, changed</span>
                          </span>
                        )}
                        {item.refused && (
                          <span className="np-Refused" title="Blocked: see Problems">
                            <span aria-hidden="true">✕</span>
                            <span className="sr-only">, blocked</span>
                          </span>
                        )}
                      </span>
                    </TreeItemContent>
                  </TreeItem>
                );
              })}
            </TreeItem>
          ))}
        </Tree>
      )}
    </aside>
  );
}
