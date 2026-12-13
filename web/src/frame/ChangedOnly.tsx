// The changed values' filter (WB-36: mark, filter and a dense table): set from the changed list or the palette,
// it keeps in the tree the items with a changed value and in the form the changed fields, each pane saying so.

import { Button } from "react-aria-components";
import type { Form } from "../workbench-api";
import { store, useFrame } from "./store";

/** Turn the filter on or off; with no argument, toggle it. */
export function setChangedOnly(on = !store.get().changedOnly): void {
  store.set({ changedOnly: on });
}

/** A form with its changed fields alone, its sections left empty dropped. */
export function changedFields(form: Form | null): Form | null {
  if (!form) return null;
  return {
    sections: form.sections
      .map((section) => ({ ...section, fields: section.fields.filter((field) => field.changed) }))
      .filter((section) => section.fields.length > 0),
  };
}

/** The line a filtered pane opens with: what it shows, and the way back to all. */
export function ChangedOnlyNote() {
  const { changedOnly } = useFrame();
  if (!changedOnly) return null;
  return (
    <p className="np-FilterNote" data-filter="changed">
      <span className="np-Mark" aria-hidden="true">
        ◆
      </span>{" "}
      Changed values only
      <Button className="np-Button np-Quiet" onPress={() => setChangedOnly(false)}>
        Show all
      </Button>
    </p>
  );
}
