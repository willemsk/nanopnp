// The properties of the active view: its run and quantity, the run's cut position, the numbers the view
// gives (ViewHandle.properties), each in the host's own field, and its commands.

import { useSyncExternalStore } from "react";
import { Button, Group, Input, Label, NumberField } from "react-aria-components";
import { commands } from "../platform/commands";
import { store } from "../platform/state";
import { setCut, Z_RANGE } from "../platform/workbench";
import { workspace } from "../platform/workspace";

export function Properties() {
  const s = useSyncExternalStore(store.subscribe, store.get);
  const view = s.active ? workspace.active() : null;
  const run = s.tree?.projects.flatMap((p) => p.runs).find((r) => r.id === view?.run);
  const quantity = run?.quantities.find((q) => q.id === view?.quantity);
  const actions = commands.entries().filter((c) => c.group === "view" && c.enabled);
  const own = view ? workspace.properties() : [];
  return (
    <aside data-region="properties" className="properties" aria-label="Properties">
      <h2 className="pane-head">{view ? `${quantity?.label ?? view.quantity} · ${view.kind}` : "Properties"}</h2>
      {view ? (
        <>
          <dl className="facts">
            <dt>Run</dt>
            <dd>
              {run?.label ?? view.run} <span className="muted">{view.run}</span>
            </dd>
            <dt>Quantity</dt>
            <dd>
              {quantity?.label ?? view.quantity} <span className="muted">{quantity?.unit}</span>
            </dd>
          </dl>
          <NumberField
            className="field"
            data-cut
            value={s.cuts[view.run] ?? 0}
            minValue={Z_RANGE[0]}
            maxValue={Z_RANGE[1]}
            step={0.1}
            formatOptions={{ maximumFractionDigits: 2 }}
            onChange={(z) => setCut(view.run, z)}
          >
            <Label>Cut position z (nm)</Label>
            <Group className="field-box">
              <Input className="input num" />
            </Group>
          </NumberField>
          {own.map((p) => (
            <NumberField
              key={`${view.id}:${p.id}`}
              className="field"
              data-property={p.id}
              value={p.value}
              step={p.step ?? 0.01}
              formatOptions={{ maximumFractionDigits: p.digits ?? 3 }}
              onChange={(value) => Number.isFinite(value) && p.set(value)}
            >
              <Label>{p.label}</Label>
              <Group className="field-box">
                <Input className="input num" />
              </Group>
            </NumberField>
          ))}
          <h3 className="pane-sub">Actions</h3>
          <div className="actions">
            {actions.map((c) => (
              <Button key={c.id} className="button" onPress={() => commands.execute(c.id).catch((e) => store.set({ status: e.message }, "status"))}>
                {c.label}
              </Button>
            ))}
          </div>
        </>
      ) : (
        <p className="empty">No view is open. Choose a quantity in the results tree and press Enter.</p>
      )}
    </aside>
  );
}
