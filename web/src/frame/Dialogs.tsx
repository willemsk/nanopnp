// The dialogs: open a project, with the recent ones first; a new project, with its name; a new study, over one
// model of each kind; a new continuum or physics model, a model's clone and its new name; import a case,
// its inputs copied or linked (FR-32), into the project open or a new one; export, with or without the
// store; a file for a form's file field; and the quit's question. The server lists the folders: the page
// reads no disk of its own.

import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import {
  Button,
  Dialog,
  Heading,
  Input,
  Label,
  ListBox,
  ListBoxItem,
  Modal,
  ModalOverlay,
  Popover,
  Radio,
  RadioGroup,
  Select,
  SelectValue,
  Switch,
  TextField,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { server } from "../platform/server";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import { dropAskedRoute, oneOf } from "./commands";
import { Info } from "./Info";
import { Icon } from "./icons";
import { PendingButton } from "./PendingButton";
import { RecentProject } from "./Recent";
import { Requests } from "./Requests";
import { copied } from "./RowStates";
import { selectItem } from "./selecting";
import { plainEntry, store, useFrame, type Dialog as Which } from "./store";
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
// A question closed unconfirmed, and a name not given, tell their callers, which may wait on the answer (`app:ask`).
const close = (): void => {
  const { asking, naming } = store.get();
  store.set({ dialog: null, asking: null, choosing: null, naming: null, viewing: null });
  asking?.cancel?.();
  naming?.(null);
};

/** Close a dialog that did nothing: the guided route, asked for with no project, goes with the project not made. */
const dismiss = (): void => {
  if (store.get().dialog === "new-project") dropAskedRoute();
  close();
};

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
 * action cannot run, what it waits for. It is a form, so that Enter in its boxes runs the action where it can run. */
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
  const [acting, setActing] = useState(false);
  const submit = (): void => {
    if (!ready || acting) return;
    setActing(true);
    void act()
      .then(close)
      .catch((error: unknown) => setRefusal(message(error)))
      .finally(() => setActing(false));
  };
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-ask-title">
      <form
        className="np-AskForm"
        onSubmit={(event) => {
          event.preventDefault();
          submit();
        }}
      >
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
          <Button className="np-Button" onPress={dismiss}>
            Cancel
          </Button>
          <PendingButton
            type="submit"
            className="np-Button np-Primary"
            isDisabled={!ready}
            isPending={acting}
            aria-describedby={ready ? undefined : "np-ask-why"}
          >
            {action}
          </PendingButton>
        </div>
      </form>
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
          Project folder: <code>{path}</code>
        </p>
      )}
    </Ask>
  );
}

/** The kinds of model a study pairs, each with its label in *New study*. */
const STUDY_MODELS: [string, string][] = [
  ["molecular", "Molecular model"],
  ["continuum", "Continuum model"],
  ["physics", "Physics model"],
];

/** A choice of the project's models of one kind, its label beside its box. */
function ModelChoice({
  kind,
  label,
  names,
  chosen,
  choose,
}: {
  kind: string;
  label: string;
  names: string[];
  chosen: string;
  choose: (name: string) => void;
}) {
  return (
    <Select
      className="np-Select np-Beside"
      data-model={kind}
      selectedKey={chosen === "" ? null : chosen}
      onSelectionChange={(key) => key !== null && choose(String(key))}
      isDisabled={names.length === 0}
      placeholder="None in the project"
    >
      <Label className="np-Label">{label}</Label>
      <Button className="np-Button np-SelectButton">
        <SelectValue />
        <span aria-hidden="true">▾</span>
      </Button>
      <Popover className="np-Popover">
        <ListBox className="np-ListBox">
          {names.map((name) => (
            <ListBoxItem key={name} id={name} className="np-Option" textValue={name}>
              {name}
            </ListBoxItem>
          ))}
        </ListBox>
      </Popover>
    </Select>
  );
}

/** A study over one model of each kind the project holds, the first of each chosen; it is selected once made. */
function NewStudy() {
  const { project } = useFrame();
  const namesOf = (kind: string): string[] => (project?.items[kind] ?? []).map((item) => item.name);
  const [name, setName] = useState("");
  const [chosen, setChosen] = useState<Record<string, string>>(() =>
    Object.fromEntries(STUDY_MODELS.map(([kind]) => [kind, namesOf(kind)[0] ?? ""])),
  );
  const missing = STUDY_MODELS.find(([kind]) => (chosen[kind] ?? "") === "");
  return (
    <Ask
      title="New study"
      action="Create study"
      ready={name !== "" && missing === undefined}
      why={
        name === ""
          ? "Name the study."
          : `The project has no ${missing?.[1].toLowerCase() ?? "model"}. Create one first.`
      }
      act={async () => {
        const answer = await store.write<{ select: string; tool: string }>("new-study", { name, ...chosen });
        await commands
          .execute("app:show-tool", { item: answer.select, tool: answer.tool })
          .catch(() => selectItem(answer.select));
      }}
    >
      <p className="np-Muted">
        A <Term id="study" /> combines a molecular, a continuum and a physics model.
      </p>
      <div className="np-Pairs">
        <TextField value={name} onChange={setName} className="np-Text np-Beside" autoFocus>
          <Label className="np-Label">Name</Label>
          <Input className="np-Input" placeholder="my-study" />
        </TextField>
        {STUDY_MODELS.map(([kind, label]) => (
          <ModelChoice
            key={kind}
            kind={kind}
            label={label}
            names={namesOf(kind)}
            chosen={chosen[kind] ?? ""}
            choose={(model) => setChosen({ ...chosen, [kind]: model })}
          />
        ))}
      </div>
    </Ask>
  );
}

/** A study's copy, over the same three models with no run; its Overview is shown once it is written. */
function CloneStudy() {
  const { opening } = useFrame();
  const [name, setName] = useState(`${opening}-copy`);
  return (
    <Ask
      title={`Duplicate the study “${opening}”`}
      action="Duplicate"
      ready={name !== "" && name !== opening}
      why={name === "" ? "Name the study." : "Enter a new name."}
      act={async () => {
        const answer = await store.write<{ select: string; tool: string }>("clone-study", { study: opening, name });
        await commands
          .execute("app:show-tool", { item: answer.select, tool: answer.tool })
          .catch(() => selectItem(answer.select));
      }}
    >
      <p className="np-Muted">
        The duplicate uses the same three models and has {opening}'s own values and sweep. It has no runs.
      </p>
      <TextField value={name} onChange={setName} className="np-Text np-Stacked" autoFocus>
        <Label className="np-Label">Name</Label>
        <Input className="np-Input" placeholder="my-study" />
      </TextField>
    </Ask>
  );
}

/**
 * An item's name: a new model's or plugin item's, a clone's, or an item's new name, worded by its kind's `one`. The
 * tree selects the item once it is written, or the command that waits for it takes it; an item renamed takes its views with it (WB-110).
 */
function NameModel({ dialog, opening }: { dialog: Which; opening: string }) {
  const making = dialog === "new-model";
  const kind = making ? opening : opening.slice(0, opening.indexOf("/"));
  const model = making ? "" : opening.slice(opening.indexOf("/") + 1);
  const [name, setName] = useState(dialog === "rename-model" ? model : dialog === "clone-model" ? `${model}-copy` : "");
  const words = oneOf(kind);
  const [title, action] =
    dialog === "rename-model"
      ? [`Rename the ${words} “${model}”`, "Rename"]
      : dialog === "clone-model"
        ? [`Duplicate the ${words} “${model}”`, "Duplicate"]
        : [`New ${words}`, "Create"];
  return (
    <Ask
      title={title}
      action={action}
      ready={name !== "" && name !== model}
      why={name === "" ? `Name the ${words}.` : "Enter a new name."}
      act={async () => {
        const answer = making
          ? await store.write<{ select: string }>("new-model", { kind, name })
          : await store.write<{ select: string }>(dialog ?? "", { item: opening, name });
        if (dialog === "rename-model") workspace.forget(opening);
        if (!making) copied(answer.select, opening);
        const { naming } = store.get();
        store.set({ naming: null });
        if (naming === null) selectItem(answer.select);
        else naming(answer.select);
      }}
    >
      {dialog === "clone-model" && <p className="np-Muted">The duplicate has {model}'s own values.</p>}
      <TextField value={name} onChange={setName} className="np-Text np-Stacked" autoFocus>
        <Label className="np-Label">Name</Label>
        <Input className="np-Input" placeholder={`my-${kind.slice(kind.indexOf(":") + 1)}`} />
      </TextField>
    </Ask>
  );
}

// Each model and kind named opens the dialog afresh, its name box filled for it.
function ModelDialog() {
  const { dialog, opening } = useFrame();
  return <NameModel key={`${dialog}\n${opening}`} dialog={dialog} opening={opening} />;
}

/** A dialog's choice with its (i) symbol beside it, not in it: a press on the symbol would else make the choice. */
function Explained({ name, help, children }: { name: string; help: string; children: (about: string) => ReactNode }) {
  const id = useId();
  return (
    <div className="np-LabelLine">
      {children(id)}
      <Info name={name} id={id}>
        {help}
      </Info>
    </div>
  );
}

function Inputs({ link, setLink }: { link: boolean; setLink: (link: boolean) => void }) {
  return (
    <RadioGroup className="np-Radios" value={link ? "link" : "copy"} onChange={(value) => setLink(value === "link")}>
      <Label className="np-Label">The case's input files</Label>
      <Explained name="Copy to project" help="Project is self-contained.">
        {(about) => (
          <Radio value="copy" className="np-Radio" aria-describedby={about}>
            Copy to project
          </Radio>
        )}
      </Explained>
      <Explained name="Link to originals" help="Links break if files move.">
        {(about) => (
          <Radio value="link" className="np-Radio" aria-describedby={about}>
            Link to originals
          </Radio>
        )}
      </Explained>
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
      title={into ? `Import a case into the project “${into}”` : "New project from a case"}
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
        A <Term id="case-file" /> describes one complete run. Its models and input files are added to the project.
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
      title={project ? `Export the project “${project.name}”` : "Export the project"}
      action="Export"
      ready={path !== ""}
      why="Choose the folder to export to."
      act={() => store.write("export", { path, store: withStore })}
    >
      <p className="np-Muted">
        A copy of the <Term id="project" /> with its inputs, run records and results.
      </p>
      <Browse label="Export to the new folder" path={path} setPath={setPath} autoFocus />
      <Explained name="Include the storage folder" help="Avoids computing results again.">
        {(about) => (
          <Switch className="np-Switch" isSelected={withStore} onChange={setWithStore} aria-describedby={about}>
            <span className="np-Switch-track" aria-hidden="true" />
            <span>Include the storage folder</span>
          </Switch>
        )}
      </Explained>
    </Ask>
  );
}

function Quit() {
  const { queue } = useFrame();
  const running = queue.entries.filter((entry) => entry.status === "running");
  return (
    <Dialog className="np-Dialog" role="alertdialog" aria-labelledby="np-quit-title">
      <Heading slot="title" id="np-quit-title" className="np-DialogTitle">
        Quit nanopnp?
      </Heading>
      <p>
        Stops nanopnp's server. This page then no longer works.
        {running.length > 0 && ` These running entries stop before they finish: ${running.map(plainEntry).join("; ")}.`}{" "}
        To keep the server and its runs going, close this tab instead, and open the same address again later.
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

/**
 * The question before an action Ctrl+Z cannot bring back, as a deletion, Cancel all, Reset layout, Quit or a
 * plugin's own, Cancel focused (WCAG 2.2 3.3.4); the setting `confirm` turns it off, but for a question asked always.
 */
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
      {!asking.always && (
        <p className="np-Muted">
          Turn this question off in Settings, <em>Ask before resetting or quitting</em>.
        </p>
      )}
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={close} autoFocus>
          Cancel
        </Button>
        <Button className={asking.danger ? "np-Button np-Danger" : "np-Button np-Primary"} onPress={confirm}>
          {asking.action}
        </Button>
      </div>
    </Dialog>
  );
}

/** A plugin's view in the dialog, as `app:dialog` names it: mounted outside the dock, its refused read said above it. */
function ShownView() {
  const { viewing } = useFrame();
  const host = useRef<HTMLDivElement>(null);
  const [reason, setReason] = useState<string | null>(null);
  useEffect(() => {
    if (viewing === null || host.current === null) return;
    setReason(null);
    return workspace.embed(host.current, "dialog", viewing.kind, viewing.subject, setReason);
  }, [viewing]);
  if (viewing === null) return null;
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-view-title">
      <Heading slot="title" id="np-view-title" className="np-DialogTitle">
        {viewing.icon !== "" && <Icon name={viewing.icon} size={16} />}
        {viewing.title}
      </Heading>
      <p className="np-ViewRefusal" role="alert" hidden={reason === null}>
        {reason}
      </p>
      <div ref={host} className="np-DialogView" data-view-kind={viewing.kind} />
    </Dialog>
  );
}

const DIALOGS: Partial<Record<Exclude<Which, null>, () => ReactNode>> = {
  "open-project": OpenProject,
  "new-project": NewProject,
  "new-study": NewStudy,
  "new-model": ModelDialog,
  "clone-model": ModelDialog,
  "clone-study": CloneStudy,
  "rename-model": ModelDialog,
  "import-case": ImportCase,
  export: Export,
  requests: Requests,
  quit: Quit,
  confirm: Confirm,
  file: ChooseFile,
  view: ShownView,
};

// The last focus outside a dialog and a menu. React Aria gives the focus back to what held it when a dialog opened;
// a dialog a menu's item opens finds that item gone, so the focus goes back to the menu's button, held here, and
// after a rename to the row then selected (WCAG 2.2 2.4.3). Opened from a row of the bottom panel that is gone by then,
// as a request that was answered, it goes to the panel's tab.
let before: HTMLElement | null = null;

function useFocusBack(open: boolean): void {
  useEffect(() => {
    const held = (event: FocusEvent): void => {
      const at = event.target;
      if (at instanceof HTMLElement && !at.closest(".np-Overlay, .np-Popover, [role='menu'], [role='dialog']")) {
        before = at;
      }
    };
    document.addEventListener("focusin", held, true);
    return () => document.removeEventListener("focusin", held, true);
  }, []);
  const opener = useRef<HTMLElement | null>(null);
  const inPanel = useRef(false);
  useEffect(() => {
    if (open) {
      opener.current = before;
      inPanel.current = before?.closest("[data-region='bottom']") != null;
      return;
    }
    const back = opener.current;
    opener.current = null;
    if (back === null) return;
    const inRail = back.closest("[data-region='rail']") !== null;
    const frame = requestAnimationFrame(() => {
      const at = document.activeElement;
      if (at !== null && at !== document.body) return;
      const row = inRail
        ? document.querySelector<HTMLElement>("[data-region='rail'] [role='row'][aria-selected='true']")
        : inPanel.current
          ? document.querySelector<HTMLElement>("[data-region='bottom'] [role='tab'][aria-selected='true']")
          : null;
      (back.isConnected ? back : row)?.focus();
    });
    return () => cancelAnimationFrame(frame);
  }, [open]);
}

export function Dialogs() {
  const { dialog } = useFrame();
  const Shown = dialog ? DIALOGS[dialog] : undefined;
  useFocusBack(Shown !== undefined);
  return (
    <ModalOverlay
      className="np-Overlay"
      isOpen={Shown !== undefined}
      isDismissable
      onOpenChange={(isOpen) => !isOpen && dismiss()}
    >
      <Modal className={dialog === "view" ? "np-Ask np-AskView" : "np-Ask"}>{Shown && <Shown />}</Modal>
    </ModalOverlay>
  );
}
