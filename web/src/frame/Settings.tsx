// The settings: the declared list, by section, searched, each value in the host's form with its default,
// its source and its reset. A value is written to the user's file, or the project's where its scope allows.

import { useState } from "react";
import { Button, Dialog, Heading, Input, Modal, ModalOverlay, SearchField } from "react-aria-components";
import type { Field } from "../workbench-api";
import { FieldRow } from "./Form";
import { type SettingView, store, useFrame } from "./store";

function asField(setting: SettingView): Field {
  const write = (value: unknown) =>
    store.write("setting", { id: setting.id, value, scope: setting.source === "project" ? "project" : "user" });
  const kind: Field["kind"] = setting.choices
    ? "choice"
    : typeof setting.default === "boolean"
      ? "toggle"
      : typeof setting.default === "number"
        ? "number"
        : "text";
  const shown =
    typeof setting.value === "object" && setting.value !== null ? JSON.stringify(setting.value) : setting.value;
  return {
    id: setting.id,
    label: setting.title,
    kind,
    value: shown as Field["value"],
    default: (typeof setting.default === "object"
      ? JSON.stringify(setting.default)
      : setting.default) as Field["value"],
    choices: setting.choices ? Object.entries(setting.choices).map(([value, label]) => ({ value, label })) : undefined,
    changed: setting.source === "default" ? undefined : "value",
    help: `${setting.description}${setting.source === "project" ? " Set by the project." : ""}`,
    async set(value) {
      await write(kind === "text" && setting.id === "keys" ? JSON.parse(String(value)) : value);
    },
    async reset() {
      await write(null);
    },
  };
}

export function Settings() {
  const { dialog, settings, opening } = useFrame();
  const [text, setText] = useState(opening);
  const open = dialog === "settings";
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const found = settings.filter((each) =>
    words.every((word) => `${each.title} ${each.description} ${each.id}`.toLowerCase().includes(word)),
  );
  const sections = [...new Set(found.map((each) => each.section))];
  const close = (): void => store.set({ dialog: null, opening: "" });
  return (
    <ModalOverlay className="np-Overlay" isOpen={open} isDismissable onOpenChange={(isOpen) => !isOpen && close()}>
      <Modal className="np-Sheet">
        <Dialog className="np-Dialog" aria-labelledby="np-settings-title">
          <div className="np-DialogHead">
            <Heading slot="title" id="np-settings-title" className="np-DialogTitle">
              Settings
            </Heading>
            <Button className="np-Button" onPress={close}>
              Close
            </Button>
          </div>
          <SearchField aria-label="Search the settings" value={text} onChange={setText} autoFocus>
            <Input className="np-Input" placeholder="Search the settings" />
          </SearchField>
          <div className="np-SheetBody">
            {sections.length === 0 && <p className="np-Empty">No setting matches.</p>}
            {sections.map((section) => (
              <section key={section} aria-labelledby={`np-section-${section}`}>
                <h3 className="np-SubHead" id={`np-section-${section}`}>
                  {found.find((each) => each.section === section)?.section_title}
                </h3>
                {found
                  .filter((each) => each.section === section)
                  .map((each) => (
                    <FieldRow key={each.id} field={asField(each)} />
                  ))}
              </section>
            ))}
          </div>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
