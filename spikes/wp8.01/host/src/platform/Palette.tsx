// The command palette: every registered command, the host's and the plugins', searched and run by
// Enter. And the list of key bindings the title bar opens.

import { useEffect, useState } from "react";
import { Autocomplete, Dialog, Input, Keyboard, Menu, MenuItem, Modal, ModalOverlay, SearchField, Text, useFilter } from "react-aria-components";
import { commands } from "./commands";
import { store } from "./state";

export const palette = { open: () => {} };

function run(id: string): void {
  commands.execute(id).catch((error) => store.set({ status: `${id}: ${error.message}` }, "status"));
}

export function Palette() {
  const [isOpen, setOpen] = useState(false);
  const { contains } = useFilter({ sensitivity: "base" });
  useEffect(() => void (palette.open = () => setOpen(true)), []);
  const entries = isOpen ? commands.entries() : [];
  return (
    <ModalOverlay className="palette-overlay" isOpen={isOpen} onOpenChange={setOpen} isDismissable>
      <Modal className="palette">
        <Dialog aria-label="Command palette" className="palette-dialog">
          <Autocomplete filter={contains}>
            <SearchField aria-label="Search commands" className="palette-search" autoFocus>
              <Input className="input" placeholder="Type a command" />
            </SearchField>
            <Menu
              className="palette-list"
              items={entries}
              disabledKeys={entries.filter((e) => !e.enabled).map((e) => e.id)}
              renderEmptyState={() => <p className="empty">No command matches.</p>}
              onAction={(id) => {
                setOpen(false);
                // After the dialog has gone, so the command may move focus.
                setTimeout(() => run(String(id)));
              }}
            >
              {(e) => (
                <MenuItem id={e.id} textValue={`${e.label} ${e.id}`} className="palette-item">
                  <Text slot="label">{e.label}</Text>
                  <Text slot="description" className="muted">
                    {e.id}
                  </Text>
                  {e.keys[0] && <Keyboard>{commands.format(e.keys[0])}</Keyboard>}
                </MenuItem>
              )}
            </Menu>
          </Autocomplete>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}

export function KeysList() {
  const bound = commands.entries().filter((c) => c.keys.length);
  return (
    <table className="keys">
      <caption>Key bindings</caption>
      <thead>
        <tr>
          <th scope="col">Command</th>
          <th scope="col">Keys</th>
        </tr>
      </thead>
      <tbody>
        {bound.map((c) => (
          <tr key={c.id}>
            <td>{c.label}</td>
            <td>
              {c.keys.map((k) => (
                <kbd key={k}>{commands.format(k)}</kbd>
              ))}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
