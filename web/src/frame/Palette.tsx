// The command palette: every command by its label, searched as typed, each with its chord; one that does
// not apply now is listed and cannot run.

import { useMemo, useState } from "react";
import { Dialog, Input, ListBox, ListBoxItem, Modal, ModalOverlay, SearchField } from "react-aria-components";
import { commands } from "../platform/commands";
import { store, useFrame } from "./store";

export function Palette() {
  const { dialog, opening } = useFrame();
  const [text, setText] = useState(opening);
  const open = dialog === "palette";
  const listed = useMemo(() => {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean);
    return open
      ? commands
          .list()
          .filter((each) => words.every((word) => `${each.label} ${each.id}`.toLowerCase().includes(word)))
          .sort((a, b) => a.label.localeCompare(b.label))
      : [];
  }, [text, open]);
  const close = (): void => {
    setText("");
    store.set({ dialog: null, opening: "" });
  };
  return (
    <ModalOverlay className="np-Overlay" isOpen={open} isDismissable onOpenChange={(isOpen) => !isOpen && close()}>
      <Modal className="np-Palette">
        <Dialog className="np-Dialog" aria-label="Command palette">
          <SearchField aria-label="Search the commands" value={text} onChange={setText} autoFocus>
            <Input className="np-Input" placeholder="Type a command" />
          </SearchField>
          <ListBox
            aria-label="Commands"
            className="np-PaletteList"
            items={listed}
            renderEmptyState={() => <p className="np-Empty">No command matches.</p>}
            onAction={(key) => {
              close();
              void commands.execute(String(key)).catch((error: unknown) => console.warn(error));
            }}
          >
            {(each) => (
              <ListBoxItem
                id={each.id}
                textValue={each.label}
                className="np-PaletteItem"
                isDisabled={!commands.enabled(each.id)}
              >
                <span>{each.label}</span>
                <span className="np-PaletteId">{each.id}</span>
                {each.keys.length > 0 && <kbd>{each.keys[0]}</kbd>}
              </ListBoxItem>
            )}
          </ListBox>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
