// The properties of the active view, every control from React Aria.

import { Button, Group, Input, Label, ListBox, ListBoxItem, NumberField, Popover, Select, SelectValue, Switch } from "react-aria-components";
import { SCALES, type Scale } from "./shared/plots";
import { mapSettings, quantityLabel, runLabel, store, update, useStore } from "./store";
import { openSibling } from "./Workspace";

export function Properties() {
  const s = useStore();
  if (!s.activeView) return <p className="empty">No active view. Open a quantity from the results tree to see its properties.</p>;
  const [kind, run, quantity] = s.activeView.split(":");
  const id = s.activeView, settings = mapSettings(id);
  const setMap = (patch: Partial<typeof settings>) => update({ maps: { ...store.maps, [id]: { ...settings, ...patch } } });
  return (
    <div className="props">
      <dl className="facts">
        <dt>View</dt><dd><code>{id}</code></dd>
        <dt>Run</dt><dd>{runLabel(run)} <span className="muted">({run})</span></dd>
        <dt>Quantity</dt><dd>{quantityLabel(quantity)}</dd>
      </dl>
      <NumberField
        className="field cut-z"
        value={s.cut[run] ?? 0}
        onChange={(z) => Number.isFinite(z) && update({ cut: { ...store.cut, [run]: z } })}
        minValue={-10}
        maxValue={10}
        formatOptions={{ maximumFractionDigits: 3 }}
      >
        <Label>Cut position z (nm)</Label>
        <Group className="number">
          <Button slot="decrement">−</Button>
          <Input />
          <Button slot="increment">+</Button>
        </Group>
      </NumberField>
      {kind === "map" && (
        <>
          <Select className="field" value={settings.scale} onChange={(scale) => scale && setMap({ scale: scale as Scale })}>
            <Label>Colour scale</Label>
            <Button className="select"><SelectValue /><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" /></svg></Button>
            <Popover className="popover">
              <ListBox>{SCALES.map((scale) => <ListBoxItem key={scale} id={scale}>{scale}</ListBoxItem>)}</ListBox>
            </Popover>
          </Select>
          <Switch className="switch" isSelected={settings.contours} onChange={(contours) => setMap({ contours })}>
            <span className="track" aria-hidden="true" />Contours
          </Switch>
        </>
      )}
      <div className="actions">
        <Button className="button" onPress={openSibling("cut")}>Open cut line</Button>
        <Button className="button" onPress={openSibling("table")}>Open table</Button>
      </div>
    </div>
  );
}
