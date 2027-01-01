// The settings: a window over the tool (WB-39), the sections listed on the left with the search above them
// and the one in view marked, the settings on the right, each title and description beside its control
// (WB-37), searched by their titles, descriptions and keywords, and with *Modified only* pressed filtered to those set
// away from their defaults (FR-34). A setting a project may hold says, while a project
// is open, whether a change is the user's or the project's. The keys are a list of the commands, each with its
// chord, *Change*, *Unbind* and *Reset*. The section *Assistant* is a part of its own, about the open project alone
// (RUL-15.05-9).

import { CommandRegistry } from "@lumino/commands";
import { useEffect, useRef, useState } from "react";
import {
  Button,
  ColorField,
  ColorSwatch,
  Dialog,
  Heading,
  Input,
  Label,
  Modal,
  ModalOverlay,
  SearchField,
  ToggleButton,
  ToggleButtonGroup,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { keys } from "../platform/keys";
import { server } from "../platform/server";
import type { Field } from "../workbench-api";
import { AssistantSetup, SETUP_WORDS } from "./assistant/Service";
import { chordOf } from "./commands";
import { FieldRow } from "./Form";
import { IconButton } from "./FormAction";
import { Info } from "./Info";
import { type SettingView, store, type ThemeView, useFrame } from "./store";

type Scope = "user" | "project";

function asField(setting: SettingView, scope: Scope): Field {
  const write = (value: unknown) => store.write("setting", { id: setting.id, value, scope });
  const kind: Field["kind"] = setting.choices
    ? "choice"
    : typeof setting.default === "boolean"
      ? "toggle"
      : typeof setting.default === "number"
        ? "number"
        : "text";
  return {
    id: setting.id,
    label: setting.title,
    kind,
    value: setting.value as Field["value"],
    default: setting.default as Field["default"],
    choices: setting.choices ? Object.entries(setting.choices).map(([value, label]) => ({ value, label })) : undefined,
    changed: setting.source === "default" ? undefined : "value",
    help: setting.description,
    hint:
      [setting.hint, setting.source === "project" ? "Set by the project." : ""].filter(Boolean).join(" ") || undefined,
    terms: setting.terms,
    unit: setting.unit ?? undefined,
    held: setting.held ?? undefined,
    async set(value) {
      await write(value);
    },
    async reset() {
      await write(null);
    },
  };
}

// The modifier Lumino reads `Accel` as here: Cmd on a Mac, Ctrl elsewhere.
const ACCEL = CommandRegistry.normalizeKeystroke("Accel");
const ORDER = ["Accel", "Ctrl", "Cmd", "Alt", "Shift"];

// A key press as a chord in Lumino's notation, read as Lumino reads the press that runs it: the key by its code,
// so Shift+1 is `Shift 1`, not `!`, and `Accel` for the modifier it means here, Ctrl on a Mac kept apart. Null for
// a modifier alone; for a key that types text, with Shift or without, which a chord of the frame's may not take
// (`commands.register`); and for the comma, which separates a sequence's chords.
function chordOfEvent(event: KeyboardEvent): string | null {
  const parts = CommandRegistry.keystrokeForKeydownEvent(event)
    .split(/\s+/)
    .filter((part) => part !== "");
  const key = parts.pop();
  if (key === undefined || ORDER.includes(key) || key === ",") return null;
  const modifiers = parts.map((part) => (part === ACCEL ? "Accel" : part));
  if (modifiers.every((part) => part === "Shift") && !/^F([1-9]|1[0-9]|2[0-4])$/.test(key)) return null;
  modifiers.sort((a, b) => ORDER.indexOf(a) - ORDER.indexOf(b));
  return [...modifiers, key].join(" ");
}

/** Whose file a change of a setting a project may hold is written to: the user's or the project's. */
function ScopeChoice({ setting, scope, choose }: { setting: SettingView; scope: Scope; choose: (to: Scope) => void }) {
  return (
    <div className="np-Scope" data-scope={setting.id}>
      <span className="np-Muted" aria-hidden="true">
        Set for
      </span>
      <ToggleButtonGroup
        className="np-ScopeChoice"
        selectionMode="single"
        disallowEmptySelection
        selectedKeys={[scope]}
        onSelectionChange={(keys) => {
          const [chosen] = [...keys];
          if (chosen === "user" || chosen === "project") choose(chosen);
        }}
        aria-label={`Set ${setting.title} for`}
      >
        <ToggleButton id="user" className="np-Button np-Quiet">
          You
        </ToggleButton>
        <ToggleButton id="project" className="np-Button np-Quiet">
          This project
        </ToggleButton>
      </ToggleButtonGroup>
    </div>
  );
}

/**
 * The chosen theme's colours, folded under *Colours*: the system's choice says how to see them, a shipped theme's
 * are read-only with *Duplicate this theme*, and a user's own are each edited in a field of their own.
 */
function ThemeColours({ chosen, theme }: { chosen: string; theme: ThemeView | null }) {
  const [open, setOpen] = useState(false);
  const [refusal, setRefusal] = useState<string | null>(null);
  // A colour box's text that is not a colour, which the box puts back to the colour it held: said under the box.
  const [unread, setUnread] = useState<{ token: string; text: string } | null>(null);
  const shown = useRef<HTMLDivElement>(null);
  // *Duplicate this theme* goes as the copy is chosen: the focus moves on to the copy's first colour, not to the
  // sheet's start (WCAG 2.2 2.4.3).
  const copied = useRef(false);
  useEffect(() => {
    if (!copied.current || !theme?.editable) return;
    copied.current = false;
    shown.current?.querySelector<HTMLInputElement>(".np-ColourField input")?.focus();
  }, [theme?.editable]);
  // Read before the box's own handlers, which put its colour back: the text is gone after them.
  const check = (token: string, target: EventTarget): void => {
    const typed = target instanceof HTMLInputElement ? target.value.trim() : "";
    if (typed !== "" && !HEX.test(typed)) setUnread({ token, text: typed });
  };
  const write = (name: string, values: Record<string, unknown>): void => {
    setRefusal(null);
    store
      .write(name, values)
      .catch((error: unknown) => setRefusal(error instanceof Error ? error.message : String(error)));
  };
  return (
    <div className="np-ThemeColours" data-theme-colours="" ref={shown}>
      {/* A plain button, not a quiet one: a quiet button under the pointer is told by its fill alone, 1.07:1 on the
          sheet, whereas a control's edge reaches 3:1 (WCAG 2.2 1.4.11). */}
      <Button className="np-Button" aria-expanded={open} onPress={() => setOpen(!open)}>
        Colours
      </Button>
      {open && theme === null && (
        <p className="np-Help">
          {chosen === "system"
            ? "Choose a theme to see its colours."
            : `The theme ${chosen} could not be loaded. The system theme is used instead.`}
        </p>
      )}
      {open && theme !== null && !theme.editable && (
        <>
          <p className="np-Help">Read-only. Duplicate it to edit the colours.</p>
          <Button
            className="np-Button"
            onPress={() => {
              copied.current = true;
              write("theme-duplicate", { name: theme.name });
            }}
          >
            Duplicate this theme
          </Button>
          <ul className="np-Colours">
            {theme.colours.map((each) => (
              <li key={each.token} className="np-Colour" data-colour={each.token}>
                <ColorSwatch className="np-Swatch" color={each.value} aria-hidden="true" />
                <span>{each.title}</span>
                <code className="np-Muted">{each.value}</code>
              </li>
            ))}
          </ul>
        </>
      )}
      {open && theme?.editable && (
        <ul className="np-Colours">
          {theme.colours.map((each) => (
            <li
              key={each.token}
              className="np-Colour"
              data-colour={each.token}
              onBlurCapture={(event) => check(each.token, event.target)}
              onKeyDownCapture={(event) => event.key === "Enter" && check(each.token, event.target)}
            >
              <ColorSwatch className="np-Swatch" color={each.value} aria-hidden="true" />
              <ColorField
                className="np-ColourField"
                value={each.value}
                onChange={(color) => {
                  const value = color?.toString("hex").toLowerCase();
                  if (value) setUnread(null);
                  if (value && value !== each.value.toLowerCase())
                    write("theme-colour", { name: theme.name, token: each.token, value });
                }}
              >
                <Label>{each.title}</Label>
                <Input
                  className="np-Input"
                  aria-invalid={unread?.token === each.token || undefined}
                  aria-describedby={unread?.token === each.token ? `np-unread-${each.token}` : undefined}
                />
              </ColorField>
              {unread?.token === each.token && (
                <p className="np-Refusal" role="alert" id={`np-unread-${each.token}`}>
                  {unread.text} is not a colour, so {each.title} keeps its own. Write # and six hex digits, such as
                  #5b3fd6.
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
      {refusal !== null && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
    </div>
  );
}

/** The text a colour box reads: # and three or six hex digits, the # optional. */
const HEX = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i;

/** The project's store, as the frame's read `store` gives it; null with no project. */
interface StoreView {
  entries: number;
  total_bytes: number;
  kept_bytes: number;
  total: string;
  kept: string;
  unused: string;
  /** The deleted studies whose runs are kept, those runs, and what removing them frees. */
  deleted: number;
  deleted_runs: number;
  deleted_size: string;
}

type Clean = "unused" | "deleted" | "every";

/** The clean-up whose question is open, so that its button takes the focus back as the settings open again. */
let asked: Clean | null = null;

// A clean-up's refusal, kept outside the block: the question unmounts the block that asked, so the refusal goes to
// the block the settings open again with.
let cleanRefusal: string | null = null;
const refusalHeard = new Set<(text: string | null) => void>();
function refuseClean(text: string | null): void {
  cleanRefusal = text;
  for (const each of refusalHeard) each(text);
}

const counted = (count: number, one: string, many: string): string => `${count} ${count === 1 ? one : many}`;

/** Each clean-up's question, with the write it sends. */
const CLEANS: Record<
  Clean,
  { title: string; text: (usage: StoreView) => string; write: string; values: object; danger?: true }
> = {
  unused: {
    title: "Delete unused results?",
    text: (usage) => `Deletes unused results. Frees about ${usage.unused}.`,
    write: "store-clean",
    values: { everything: false },
  },
  deleted: {
    title: "Delete the runs of deleted studies?",
    text: (usage) =>
      usage.deleted === 0
        ? "No deleted study has runs left, so there is nothing to delete."
        : `Deletes ${usage.deleted_runs === 0 ? "what is left" : counted(usage.deleted_runs, "run", "runs")} of ${counted(usage.deleted, "deleted study", "deleted studies")} and frees about ${usage.deleted_size}. This cannot be undone.`,
    write: "clear-deleted",
    values: {},
    danger: true,
  },
  every: {
    title: "Delete every stored result?",
    text: (usage) => `Deletes every stored result and frees about ${usage.total}. They are solved again when needed.`,
    write: "store-clean",
    values: { everything: true },
    danger: true,
  },
};

/**
 * *The store*, at the end of *Runs and storage*: its size and the part the project keeps, read as the settings open and again on
 * `frame:store` alone, and the three clean-ups, each asked first whatever the confirmations setting says.
 */
function StoreBlock() {
  const [usage, setUsage] = useState<StoreView | null | undefined>(undefined);
  // A block opened by the question's answer shows its refusal; one opened afresh starts clear.
  const [refusal, setRefusal] = useState<string | null>(() => (asked === null ? null : cleanRefusal));
  useEffect(() => {
    refusalHeard.add(setRefusal);
    return () => void refusalHeard.delete(setRefusal);
  }, []);
  const shown = useRef<HTMLDivElement>(null);
  // The question replaces the settings, which open again at their start: the focus goes back to the button that
  // asked, once the store is read (WCAG 2.2 2.4.3).
  useEffect(() => {
    if (usage === undefined || asked === null) return;
    const which = asked;
    asked = null;
    if (usage) shown.current?.querySelector<HTMLButtonElement>(`[data-clean="${which}"]`)?.focus();
  }, [usage]);
  useEffect(() => {
    let live = true;
    const again = (): void =>
      void server.read<StoreView | null>("frame", "store").then(
        (found) => live && setUsage(found),
        () => undefined,
      );
    again();
    const stop = server.on("frame:store", again);
    return () => {
      live = false;
      stop();
    };
  }, []);
  const ask = (which: Clean, now: StoreView): void => {
    const { title, text, write, values, danger } = CLEANS[which];
    asked = which;
    refuseClean(null);
    store.set({
      dialog: "confirm",
      asking: {
        title,
        text: text(now),
        action: "Delete",
        always: true,
        danger,
        run: () => {
          store.set({ dialog: "settings" });
          return store.write(write, { ...values }).then(
            () => undefined,
            (error: unknown) => refuseClean(error instanceof Error ? error.message : String(error)),
          );
        },
        cancel: () => store.set({ dialog: "settings" }),
      },
    });
  };
  return (
    <div className="np-StoreBlock" data-store="" ref={shown}>
      <div className="np-LabelLine">
        <h4 className="np-SubHead np-Flush">Stored results</h4>
        <Info name="Stored results" id="np-about-stored">
          The project keeps its stored results in the storage folder, so that they can be used again.
        </Info>
      </div>
      {usage === null && <p className="np-Help">Open a project to see its stored results.</p>}
      {usage && (
        <>
          <p className="np-Help" role="status" data-store-usage="">
            Total: {usage.total} ({counted(usage.entries, "result", "results")}). In use: {usage.kept}.
          </p>
          <div className="np-StoreActions">
            <Button className="np-Button" data-clean="unused" onPress={() => ask("unused", usage)}>
              Delete unused results…
            </Button>
            <Button className="np-Button np-Danger" data-clean="deleted" onPress={() => ask("deleted", usage)}>
              Delete the runs of deleted studies…
            </Button>
            <Button className="np-Button np-Danger" data-clean="every" onPress={() => ask("every", usage)}>
              Delete every result…
            </Button>
          </div>
        </>
      )}
      {refusal !== null && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
    </div>
  );
}

function writeKeys(next: Record<string, string>): void {
  void store.write("setting", { id: "keys", value: next, scope: "user" }).catch(() => undefined);
}

/** The keys: each command with its chord now, and the means to change, unbind or reset it. */
function KeyList({ words }: { words: string[] }) {
  const [listening, setListening] = useState<string | null>(null);
  const chosen = keys.chosen();
  const listed = commands
    .list()
    .filter((each) => commands.get(each.id)?.hidden !== true)
    .filter((each) => words.every((word) => `${each.label} keys shortcuts`.toLowerCase().includes(word)))
    .sort((a, b) => a.label.localeCompare(b.label));
  useEffect(() => {
    if (listening === null) return;
    const take = (event: KeyboardEvent): void => {
      // Tab leaves the listening and moves on, so that no key press can keep the focus where it is.
      if (event.key === "Tab" && !event.ctrlKey && !event.altKey && !event.metaKey) {
        setListening(null);
        return;
      }
      event.preventDefault();
      event.stopPropagation();
      if (event.key === "Escape") {
        setListening(null);
        return;
      }
      const chord = chordOfEvent(event);
      if (chord === null) return;
      setListening(null);
      writeKeys({ ...keys.chosen(), [listening]: chord });
    };
    window.addEventListener("keydown", take, { capture: true });
    return () => window.removeEventListener("keydown", take, { capture: true });
  }, [listening]);
  if (listed.length === 0) return null;
  return (
    <table className="np-Table np-KeyTable" aria-describedby="np-about-keys">
      <thead>
        <tr>
          <th scope="col">Command</th>
          <th scope="col">Keys</th>
          <th scope="col">
            <span className="sr-only">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {listed.map((each) => {
          const chord = chordOf(each.id);
          const own = each.id in chosen;
          return (
            <tr key={each.id} data-command={each.id}>
              <td>
                {each.label}
                {own && (
                  <span className="np-Mark" title="Changed from its default">
                    <span aria-hidden="true"> ◆</span>
                    <span className="sr-only">, changed</span>
                  </span>
                )}
              </td>
              <td aria-live="polite">
                {listening === each.id ? (
                  <span className="np-Muted">Press the new keys with Ctrl or Alt. Escape cancels.</span>
                ) : chord ? (
                  <kbd>{chord}</kbd>
                ) : (
                  <span className="np-Muted">None</span>
                )}
              </td>
              <td className="np-KeyActions">
                <IconButton
                  icon="keys"
                  name={`Change the keys of ${each.label}`}
                  onPress={() => setListening(each.id)}
                />
                {chord ? (
                  <IconButton
                    icon="unbind"
                    name={`Unbind ${each.label}`}
                    onPress={() => writeKeys({ ...chosen, [each.id]: "" })}
                  />
                ) : (
                  <span className="np-ResetSlot" aria-hidden="true" />
                )}
                {own ? (
                  <IconButton
                    icon="reset"
                    name={`Reset the keys of ${each.label}`}
                    onPress={() => {
                      const { [each.id]: _, ...rest } = chosen;
                      writeKeys(rest);
                    }}
                  />
                ) : (
                  <span className="np-ResetSlot" aria-hidden="true" />
                )}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

/** The section of the assistant's service, which holds no setting of the server's list. */
const ASSISTANT = "assistant";

export function Settings() {
  const { dialog, settings, opening, project, theme, assistant } = useFrame();
  const [text, setText] = useState(opening);
  const [modifiedOnly, setModifiedOnly] = useState(false);
  // The scope each setting a project may hold is written to, where chosen; else the project's where it holds one.
  const [scopes, setScopes] = useState<Record<string, Scope>>({});
  const scopeOf = (setting: SettingView): Scope =>
    setting.scope === "user" || project?.name == null
      ? "user"
      : (scopes[setting.id] ?? (setting.source === "project" ? "project" : "user"));
  const [inView, setInView] = useState<string | null>(null);
  const body = useRef<HTMLDivElement>(null);
  const open = dialog === "settings";
  // Each opening starts from its own text: a search left from the last time is not kept. It is set as the settings are
  // drawn, and not after, so that a link to one section draws no other, whose parts would read what they show.
  const [drawn, setDrawn] = useState<string | null>(null);
  const asks = open ? opening : null;
  if (asks !== drawn) {
    setDrawn(asks);
    if (asks !== null) setText(asks);
  }
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const found = settings.filter(
    (each) =>
      each.id !== "keys" &&
      (!modifiedOnly || each.source !== "default") &&
      words.every((word) =>
        [each.title, each.description, each.hint ?? "", each.id, ...(each.keywords ?? [])]
          .join(" ")
          .toLowerCase()
          .includes(word),
      ),
  );
  const keysSetting = settings.find((each) => each.id === "keys");
  const sections = [...new Set(found.map((each) => each.section))];
  const keysSection = keysSetting?.section ?? "keys";
  const showKeys =
    keysSetting !== undefined &&
    (!modifiedOnly || keysSetting.source !== "default") &&
    commands
      .list()
      .some(
        (each) =>
          commands.get(each.id)?.hidden !== true &&
          words.every((word) => `${each.label} keys shortcuts`.toLowerCase().includes(word)),
      );
  if (showKeys && !sections.includes(keysSection)) sections.push(keysSection);
  const showAssistant =
    (!modifiedOnly || assistant?.service != null) && words.every((word) => SETUP_WORDS.includes(word));
  if (showAssistant) {
    // After the workbench's own sections, and before those of the plugins.
    const plugins = sections.findIndex((each) => each.startsWith("plugin:"));
    sections.splice(plugins < 0 ? sections.length : plugins, 0, ASSISTANT);
  }
  const titleOf = (section: string): string =>
    section === ASSISTANT ? "Assistant" : (settings.find((each) => each.section === section)?.section_title ?? section);
  const current = inView && sections.includes(inView) ? inView : (sections[0] ?? null);
  const close = (): void => store.set({ dialog: null, opening: "" });
  const go = (section: string): void => {
    document.getElementById(`np-section-${section}`)?.scrollIntoView({ block: "start" });
    setInView(section);
  };
  const scrolled = (): void => {
    const top = body.current?.getBoundingClientRect().top ?? 0;
    const passed = sections.filter(
      (section) => (document.getElementById(`np-section-${section}`)?.getBoundingClientRect().top ?? 0) - top < 40,
    );
    setInView(passed[passed.length - 1] ?? sections[0] ?? null);
  };
  return (
    <ModalOverlay className="np-Overlay" isOpen={open} isDismissable onOpenChange={(isOpen) => !isOpen && close()}>
      <Modal className="np-Sheet np-SettingsSheet">
        <Dialog className="np-Dialog np-SettingsDialog" aria-labelledby="np-settings-title">
          <div className="np-DialogHead">
            <Heading slot="title" id="np-settings-title" className="np-DialogTitle">
              Settings
            </Heading>
            <Button className="np-Button" onPress={close}>
              Close
            </Button>
          </div>
          <div className="np-SettingsBody">
            <nav className="np-SettingsNav" aria-label="Settings sections">
              <SearchField aria-label="Search the settings" value={text} onChange={setText} autoFocus>
                <Input className="np-Input" placeholder="Search the settings" />
              </SearchField>
              <ToggleButton
                className="np-Button np-Quiet np-ModifiedOnly"
                data-control="modified-only"
                isSelected={modifiedOnly}
                onChange={setModifiedOnly}
              >
                Modified only
              </ToggleButton>
              <ul>
                {sections.map((section) => (
                  <li key={section}>
                    <Button
                      className="np-NavItem"
                      aria-current={section === current ? "location" : undefined}
                      onPress={() => go(section)}
                    >
                      {titleOf(section)}
                    </Button>
                  </li>
                ))}
              </ul>
            </nav>
            <div className="np-SheetBody" ref={body} onScroll={scrolled}>
              {/* Always there, so that a list emptied by *Modified only* or the search is said (WCAG 2.2 4.1.3). */}
              <div role="status">
                {sections.length === 0 && (
                  <p className="np-Empty">
                    {modifiedOnly && words.length === 0 ? "No modified settings." : "No setting matches."}
                  </p>
                )}
              </div>
              {sections.map((section) => (
                <section key={section} aria-labelledby={`np-section-${section}`} className="np-SettingsSection">
                  <h3 className="np-SectionHead" id={`np-section-${section}`}>
                    {titleOf(section)}
                  </h3>
                  {section === ASSISTANT && <AssistantSetup />}
                  {found
                    .filter((each) => each.section === section)
                    .map((each) => (
                      <div key={each.id} className="np-SettingRow">
                        <FieldRow field={asField(each, scopeOf(each))} inline />
                        {each.scope !== "user" && project?.name != null && (
                          <ScopeChoice
                            setting={each}
                            scope={scopeOf(each)}
                            choose={(to) => setScopes({ ...scopes, [each.id]: to })}
                          />
                        )}
                        {each.id === "theme" && <ThemeColours chosen={String(each.value)} theme={theme} />}
                      </div>
                    ))}
                  {section === "runs" && <StoreBlock />}
                  {showKeys && section === keysSection && (
                    <>
                      <div className="np-LabelLine">
                        <h4 className="np-SubHead np-Flush">Keyboard shortcuts</h4>
                        <Info name="Keyboard shortcuts" id="np-about-keys">
                          {keysSetting?.description} To change them, press the keyboard button, then Ctrl or Alt with a
                          key, or a function key. Ctrl is ⌘ on a Mac.
                        </Info>
                      </div>
                      <KeyList words={words} />
                    </>
                  )}
                </section>
              ))}
            </div>
          </div>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
