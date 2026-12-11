// The dialogs: open a project, with the recent ones first; a new project, with its name; import a case,
// its inputs copied or linked (FR-32), into the project open or a new one; export, with or without the
// store; a file for a form's file field; and the quit's question. The server lists the folders: the page
// reads no disk of its own.

import { type ReactNode, useEffect, useRef, useState } from "react";
import {
  Button,
  Dialog,
  Heading,
  Input,
  Label,
  Modal,
  ModalOverlay,
  Radio,
  RadioGroup,
  Switch,
  TextField,
} from "react-aria-components";
import { server } from "../platform/server";
import { reasonOf } from "../platform/words";
import { plainEntry } from "./BottomPanel";
import { RecentProject } from "./Recent";
import { store, useFrame, type Dialog as Which } from "./store";
import { Term } from "./Term";

interface Folders {
  path: string;
  parent: string | null;
  folders: string[];
  files: string[];
  project: boolean;
}

const join = (folder: string, name: string): string => `${folder.replace(/[\\/]$/, "")}/${name}`;
const message = reasonOf;
const close = (): void => store.set({ dialog: null, asking: null, choosing: null });

/** The suffixes of a case file. */
const CASE_FILES = [".yaml", ".yml"];

/** Whether a file's name ends in one of `accepts`, in any letter case; every name where `accepts` is empty. */
const accepted = (name: string, accepts: readonly string[]): boolean =>
  accepts.length === 0 || accepts.some((suffix) => name.toLowerCase().endsWith(suffix.toLowerCase()));

/** What a listing with no folder and no file to show says. */
function nothingHere(files: readonly string[] | undefined): string {
  if (files === undefined) return "No folder here.";
  if (files === CASE_FILES) return "No folder or case file here.";
  return files.length > 0 ? `No folder or ${files.join(" or ")} file here.` : "No folder or file here.";
}

/**
 * A path field with the server's listing of its folder under it, opened in `folder` or the home folder; `files`
 * lists the files whose names end in one of its suffixes too, every file where it is empty.
 */
function Browse({
  label,
  path,
  setPath,
  files,
  folder = "",
  autoFocus = false,
}: {
  label: string;
  path: string;
  setPath: (path: string) => void;
  files?: readonly string[];
  folder?: string;
  autoFocus?: boolean;
}) {
  const [listed, setListed] = useState<Folders | null>(null);
  const [refusal, setRefusal] = useState<string | null>(null);
  // A path the listing chose shows its tail, the folder's or the case file's name, in the field.
  const field = useRef<HTMLInputElement>(null);
  const [chosenAt, setChosenAt] = useState(0);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the field scrolls once per choice, after it is drawn
  useEffect(() => {
    if (field.current) field.current.scrollLeft = field.current.scrollWidth;
  }, [chosenAt]);
  const choose = (next: string): void => {
    setPath(next);
    setChosenAt((n) => n + 1);
  };
  const browse = (folder: string): void => {
    server
      .read<Folders>("frame", "folders", folder ? { path: folder } : {})
      .then((found) => {
        setListed(found);
        choose(found.path);
        setRefusal(null);
      })
      .catch((error: unknown) => setRefusal(message(error)));
  };
  // biome-ignore lint/correctness/useExhaustiveDependencies: the field lists its first folder once, as it opens
  useEffect(() => browse(folder), []);
  const cases = files ? (listed?.files ?? []).filter((name) => accepted(name, files)) : [];
  return (
    <div className="np-Browse">
      <TextField value={path} onChange={setPath} className="np-Text np-Stacked" autoFocus={autoFocus}>
        <Label className="np-Label">{label}</Label>
        <Input className="np-Input" ref={field} />
      </TextField>
      {listed && (
        <ul className="np-Folders" aria-label={`In ${listed.path}`}>
          {listed.parent && (
            <li>
              <Button className="np-Button np-Quiet" onPress={() => browse(listed.parent ?? "")}>
                ↑ Up to {listed.parent.split(/[\\/]/).pop() || listed.parent}
              </Button>
            </li>
          )}
          {listed.folders.map((name) => (
            <li key={name}>
              <Button className="np-Button np-Quiet" onPress={() => browse(join(listed.path, name))}>
                <span aria-hidden="true">▸</span> {name}
              </Button>
            </li>
          ))}
          {cases.map((name) => {
            const chosen = path === join(listed.path, name);
            return (
              <li key={name}>
                <Button
                  className="np-Button np-Quiet"
                  data-chosen={chosen || undefined}
                  aria-current={chosen || undefined}
                  onPress={() => choose(join(listed.path, name))}
                >
                  <span aria-hidden="true">≡</span> {name}
                  {chosen && <span className="np-Muted"> chosen</span>}
                </Button>
              </li>
            );
          })}
          {listed.folders.length === 0 && cases.length === 0 && <li className="np-Muted">{nothingHere(files)}</li>}
        </ul>
      )}
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
    </div>
  );
}

/** A dialog's frame: its title, its body, the refusal of its action, and Cancel beside the action; while the
 * action cannot run, what it waits for. */
function Ask({
  title,
  action,
  ready,
  why,
  act,
  children,
}: {
  title: string;
  action: string;
  ready: boolean;
  why: string;
  act: () => Promise<unknown>;
  children: ReactNode;
}) {
  const [refusal, setRefusal] = useState<string | null>(null);
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-ask-title">
      <Heading slot="title" id="np-ask-title" className="np-DialogTitle">
        {title}
      </Heading>
      {children}
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <div className="np-DialogActions">
        {!ready && (
          <p className="np-Muted np-Why" id="np-ask-why">
            {why}
          </p>
        )}
        <Button className="np-Button" onPress={close}>
          Cancel
        </Button>
        <Button
          className="np-Button np-Primary"
          isDisabled={!ready}
          aria-describedby={ready ? undefined : "np-ask-why"}
          onPress={() =>
            void act()
              .then(close)
              .catch((error: unknown) => setRefusal(message(error)))
          }
        >
          {action}
        </Button>
      </div>
    </Dialog>
  );
}

function OpenProject() {
  const { project } = useFrame();
  const [path, setPath] = useState("");
  const recent = project?.recent ?? [];
  return (
    <Ask
      title="Open project"
      action="Open"
      ready={path !== ""}
      why="Choose a project folder."
      act={() => store.write("open-project", { path })}
    >
      <h3 className="np-SubHead np-Flush">Recent projects</h3>
      {recent.length === 0 ? (
        <p className="np-Muted">None yet.</p>
      ) : (
        <ul className="np-StartList">
          {recent.map((folder, index) => (
            <li key={folder}>
              <RecentProject
                path={folder}
                chosen={path === folder}
                autoFocus={index === 0}
                onPress={() => setPath(folder)}
              />
            </li>
          ))}
        </ul>
      )}
      <h3 className="np-SubHead np-Flush">Another folder</h3>
      <Browse label="Project folder" path={path} setPath={setPath} autoFocus={recent.length === 0} />
    </Ask>
  );
}

function NewProject() {
  const [name, setName] = useState("");
  const [folder, setFolder] = useState("");
  const path = name ? join(folder, name) : "";
  return (
    <Ask
      title="New project"
      action="Create project"
      ready={name !== "" && folder !== ""}
      why={name === "" ? "Name the project." : "Choose the folder to create it in."}
      act={() => store.write("new-project", { path, name })}
    >
      <TextField value={name} onChange={setName} className="np-Text np-Stacked" autoFocus>
        <Label className="np-Label">Name</Label>
        <Input className="np-Input" placeholder="my-pore" />
      </TextField>
      <Browse label="Create it in" path={folder} setPath={setFolder} />
      {path && (
        <p className="np-Muted">
          The project's folder: <code>{path}</code>
        </p>
      )}
    </Ask>
  );
}

function Inputs({ link, setLink }: { link: boolean; setLink: (link: boolean) => void }) {
  return (
    <RadioGroup className="np-Radios" value={link ? "link" : "copy"} onChange={(value) => setLink(value === "link")}>
      <Label className="np-Label">The case's input files</Label>
      <Radio value="copy" className="np-Radio">
        <span>Copy them into the project</span>
        <span className="np-Help">The project then stands alone.</span>
      </Radio>
      <Radio value="link" className="np-Radio">
        <span>Link them where they lie</span>
        <span className="np-Help">Nothing is copied. A file moved later breaks its link.</span>
      </Radio>
    </RadioGroup>
  );
}

function ImportCase() {
  const { project } = useFrame();
  const [path, setPath] = useState("");
  const [link, setLink] = useState(false);
  const [folder, setFolder] = useState("");
  const into = project?.name ?? null;
  const name = path
    .split(/[\\/]/)
    .pop()
    ?.replace(/\.ya?ml$/, "");
  return (
    <Ask
      title={into ? `Import a case into ${into}` : "New project from a case"}
      action={into ? "Import" : "Create project"}
      ready={/\.ya?ml$/.test(path) && (into !== null || folder !== "")}
      why={/\.ya?ml$/.test(path) ? "Choose the folder to create the project in." : "Choose a case file."}
      act={() =>
        into
          ? store.write("import-case", { path, link })
          : store.write("new-project", { path: join(folder, name ?? "project"), name, case: path, link })
      }
    >
      <p className="np-Muted">
        A <Term id="case-file" /> describes one complete run; its models and inputs come into the project.
      </p>
      <Browse label="Case file" path={path} setPath={setPath} files={CASE_FILES} autoFocus />
      <Inputs link={link} setLink={setLink} />
      {!into && <Browse label="Create the project in" path={folder} setPath={setFolder} />}
    </Ask>
  );
}

function Export() {
  const { project } = useFrame();
  const [path, setPath] = useState("");
  const [withStore, setWithStore] = useState(false);
  return (
    <Ask
      title={`Export ${project?.name ?? "the project"}`}
      action="Export"
      ready={path !== ""}
      why="Choose the folder to export to."
      act={() => store.write("export", { path, store: withStore })}
    >
      <p className="np-Muted">
        A copy of the <Term id="project" /> with every input it names, and each run's record and results, to share or
        archive.
      </p>
      <Browse label="Export to the new folder" path={path} setPath={setPath} autoFocus />
      <Switch className="np-Switch" isSelected={withStore} onChange={setWithStore}>
        <span className="np-Switch-track" aria-hidden="true" />
        <span>
          Include the store
          <span className="np-Help">Every stage's artefact comes along, so nothing is computed again.</span>
        </span>
      </Switch>
    </Ask>
  );
}

function Quit() {
  const { queue } = useFrame();
  const running = queue.entries.filter((entry) => entry.status === "running").map((entry) => entry.label);
  return (
    <Dialog className="np-Dialog" role="alertdialog" aria-labelledby="np-quit-title">
      <Heading slot="title" id="np-quit-title" className="np-DialogTitle">
        Quit the workbench?
      </Heading>
      <p>
        The workbench's server stops, and this page stops answering.
        {running.length > 0 && ` These stop before they finish: ${running.map(plainEntry).join("; ")}.`} To leave the
        server and its runs going, close this tab instead, and open its address again later.
      </p>
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={close} autoFocus>
          Cancel
        </Button>
        <Button
          className={`np-Button ${running.length > 0 ? "np-Danger" : "np-Primary"}`}
          onPress={() => void store.write("quit").catch(() => undefined)}
        >
          Quit
        </Button>
      </div>
    </Dialog>
  );
}

/** A file for a form's file field, chosen in the server's listing of the workbench's computer. */
function ChooseFile() {
  const { choosing } = useFrame();
  const [path, setPath] = useState("");
  if (choosing === null) return null;
  const accepts = choosing.accepts ?? [];
  const named = accepts.length > 0 ? `a ${accepts.join(" or ")} file` : "a file";
  return (
    <Ask
      title={`Choose a file: ${choosing.label}`}
      action="Choose"
      ready={path !== "" && accepted(path, accepts)}
      why={`Choose ${named}.`}
      act={async () => choosing.choose(path)}
    >
      <Browse label="File" path={path} setPath={setPath} files={accepts} folder={choosing.folder} autoFocus />
    </Ask>
  );
}

/** The question before a reset, Cancel focused (WCAG 2.2 3.3.4); the setting `confirm` turns it off. */
function Confirm() {
  const { asking } = useFrame();
  if (asking === null) return null;
  const confirm = (): void => {
    store.set({ dialog: null, asking: null });
    void Promise.resolve(asking.run()).catch(() => undefined);
  };
  return (
    <Dialog
      className="np-Dialog"
      role="alertdialog"
      aria-labelledby="np-confirm-title"
      aria-describedby="np-confirm-text"
    >
      <Heading slot="title" id="np-confirm-title" className="np-DialogTitle">
        {asking.title}
      </Heading>
      <p id="np-confirm-text">{asking.text}</p>
      <p className="np-Muted">
        The setting <em>Ask before resetting or quitting</em>, under Keyboard and editing guards, turns this question
        off.
      </p>
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={close} autoFocus>
          Cancel
        </Button>
        <Button className="np-Button np-Primary" onPress={confirm}>
          {asking.action}
        </Button>
      </div>
    </Dialog>
  );
}

const DIALOGS: Partial<Record<Exclude<Which, null>, () => ReactNode>> = {
  "open-project": OpenProject,
  "new-project": NewProject,
  "import-case": ImportCase,
  export: Export,
  quit: Quit,
  confirm: Confirm,
  file: ChooseFile,
};

export function Dialogs() {
  const { dialog } = useFrame();
  const Shown = dialog ? DIALOGS[dialog] : undefined;
  return (
    <ModalOverlay
      className="np-Overlay"
      isOpen={Shown !== undefined}
      isDismissable
      onOpenChange={(isOpen) => !isOpen && close()}
    >
      <Modal className="np-Ask">{Shown && <Shown />}</Modal>
    </ModalOverlay>
  );
}
