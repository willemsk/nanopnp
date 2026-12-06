// The dialogs that ask for a folder or a file: open, new, import and export; and the quit's question.
// The server lists the folders: the page reads no disk of its own.

import { useEffect, useState } from "react";
import { Button, Dialog, Heading, Input, Label, Modal, ModalOverlay, TextField } from "react-aria-components";
import { server } from "../platform/server";
import { store, useFrame, type Dialog as Which } from "./store";

interface Folders {
  path: string;
  parent: string | null;
  folders: string[];
  files: string[];
  project: boolean;
}

const ASKS: Record<string, { title: string; action: string; write: string; file: boolean }> = {
  "open-project": { title: "Open project", action: "Open", write: "open-project", file: false },
  "new-project": { title: "New project", action: "Create", write: "new-project", file: false },
  "import-case": { title: "Import case", action: "Import", write: "import-case", file: true },
  export: { title: "Export project", action: "Export", write: "export", file: false },
};

const join = (folder: string, name: string): string => `${folder.replace(/[\\/]$/, "")}/${name}`;

function Ask({ which }: { which: Exclude<Which, null> }) {
  const ask = ASKS[which];
  const [path, setPath] = useState("");
  const [listed, setListed] = useState<Folders | null>(null);
  const [refusal, setRefusal] = useState<string | null>(null);
  const browse = (folder: string): void => {
    server
      .read<Folders>("frame", "folders", folder ? { path: folder } : {})
      .then((found) => {
        setListed(found);
        setPath(found.path);
        setRefusal(null);
      })
      .catch((error: unknown) => setRefusal(error instanceof Error ? error.message : String(error)));
  };
  // biome-ignore lint/correctness/useExhaustiveDependencies: the dialog lists the home folder once, as it opens
  useEffect(() => browse(""), []);
  const close = (): void => store.set({ dialog: null });
  const act = (): void => {
    store
      .write(ask.write, { path })
      .then(close)
      .catch((error: unknown) => setRefusal(error instanceof Error ? error.message : String(error)));
  };
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-ask-title">
      <Heading slot="title" id="np-ask-title" className="np-DialogTitle">
        {ask.title}
      </Heading>
      <TextField value={path} onChange={setPath} className="np-Text" autoFocus>
        <Label className="np-Label">{ask.file ? "Case file" : "Folder"}</Label>
        <Input className="np-Input" />
      </TextField>
      {listed && (
        <ul className="np-Folders" aria-label={`In ${listed.path}`}>
          {listed.parent && (
            <li>
              <Button className="np-Button np-Quiet" onPress={() => browse(listed.parent ?? "")}>
                ↑ Up
              </Button>
            </li>
          )}
          {listed.folders.map((name) => (
            <li key={name}>
              <Button className="np-Button np-Quiet" onPress={() => browse(join(listed.path, name))}>
                {name}/
              </Button>
            </li>
          ))}
          {ask.file &&
            listed.files
              .filter((name) => /\.ya?ml$/.test(name))
              .map((name) => (
                <li key={name}>
                  <Button className="np-Button np-Quiet" onPress={() => setPath(join(listed.path, name))}>
                    {name}
                  </Button>
                </li>
              ))}
        </ul>
      )}
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={close}>
          Cancel
        </Button>
        <Button className="np-Button np-Primary" onPress={act} isDisabled={!path}>
          {ask.action}
        </Button>
      </div>
    </Dialog>
  );
}

function Quit() {
  const { queue } = useFrame();
  const running = queue.entries.filter((entry) => entry.status === "running").map((entry) => entry.label);
  const close = (): void => store.set({ dialog: null });
  return (
    <Dialog className="np-Dialog" role="alertdialog" aria-labelledby="np-quit-title">
      <Heading slot="title" id="np-quit-title" className="np-DialogTitle">
        Quit the workbench?
      </Heading>
      <p>
        The workbench stops, and its page with it.
        {running.length > 0 && ` Running now, and stopped with it: ${running.join(", ")}.`}
      </p>
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={close} autoFocus>
          Cancel
        </Button>
        <Button className="np-Button np-Danger" onPress={() => void store.write("quit").catch(() => undefined)}>
          Quit
        </Button>
      </div>
    </Dialog>
  );
}

export function Dialogs() {
  const { dialog } = useFrame();
  const open = dialog !== null && (dialog in ASKS || dialog === "quit");
  return (
    <ModalOverlay
      className="np-Overlay"
      isOpen={open}
      isDismissable
      onOpenChange={(isOpen) => !isOpen && store.set({ dialog: null })}
    >
      <Modal className="np-Ask">
        {dialog === "quit" ? <Quit /> : dialog && dialog in ASKS ? <Ask which={dialog} /> : null}
      </Modal>
    </ModalOverlay>
  );
}
