// The one form: every value a plugin or the frame shows, drawn by the host with its label, its unit, its
// default, its changed mark, its reset and its refusal; a field held with its reason, a hint under its box and
// a value set aside; a section's notes, tables of rows and actions.

import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import {
  Button,
  Input,
  Label,
  ListBox,
  ListBoxItem,
  Popover,
  ProgressBar,
  Select,
  SelectValue,
  Switch,
  TextField,
  Tooltip,
  TooltipTrigger,
} from "react-aria-components";
import { notices } from "../platform/notices";
import { reasonOf } from "../platform/words";
import type { Action, Field as FieldSpec, Form as FormSpec, Section, Value } from "../workbench-api";
import { FormNoteView } from "./FormNote";
import { FormTableView } from "./FormTable";
import { Icon } from "./icons";
import { Sentence } from "./Math";
import { store } from "./store";
import { Marked } from "./Term";

/** Why a write or an action failed, in words. */
export const refusalOf = reasonOf;

/**
 * A button drawn as an icon alone: `name` is its accessible name, in the button for a reader and in a
 * tooltip on hover and on the keyboard's focus.
 */
export function IconButton({
  icon,
  name,
  onPress,
  className,
  data,
  pending = false,
}: {
  icon: string;
  name: string;
  onPress: () => void;
  className?: string;
  data?: Record<string, string>;
  pending?: boolean;
}) {
  return (
    <TooltipTrigger delay={300}>
      <Button
        className={`np-Button np-Quiet np-IconButton ${className ?? ""}`.trim()}
        onPress={onPress}
        isPending={pending}
        {...data}
      >
        <Icon name={icon} size={16} />
        <span className="sr-only">{name}</span>
      </Button>
      <Tooltip className="np-Tooltip" offset={4}>
        {name}
      </Tooltip>
    </TooltipTrigger>
  );
}

/**
 * Copy `text`, a name a user types elsewhere, as a case path or a command: an icon button named `name`, whose
 * icon and tooltip say *Copied* for a while once it has copied.
 */
export function CopyButton({ text, name }: { text: string; name: string }) {
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    if (!copied) return;
    const timer = window.setTimeout(() => setCopied(false), COPIED_MS);
    return () => window.clearTimeout(timer);
  }, [copied]);
  return (
    <IconButton
      icon={copied ? "copied" : "copy"}
      name={copied ? "Copied" : name}
      className="np-CopyButton"
      onPress={() =>
        // A page served without a secure context has no clipboard: the throw reaches the notice too.
        void Promise.resolve()
          .then(() => navigator.clipboard.writeText(text))
          .then(() => setCopied(true))
          .catch(() => notices.notify("frame", "The browser did not let the page copy. Select the text and copy it."))
      }
    />
  );
}

/** How long a copy button says *Copied*, in milliseconds. */
const COPIED_MS = 2000;

/**
 * Run an action of a form, a note or a row, first asking its `confirm` where it names one; a refusal is told in a
 * notice, which the log keeps too. `busy` hears the run start and end, once it is confirmed.
 */
export function runAction(action: Action, busy?: (running: boolean) => void): void {
  const run = (): Promise<void> => {
    busy?.(true);
    return Promise.resolve()
      .then(() => action.run?.())
      .catch((error: unknown) => {
        notices.notify("frame", `${action.label}: ${refusalOf(error)}`);
      })
      .finally(() => busy?.(false));
  };
  if (action.confirm === undefined) {
    void run();
    return;
  }
  const word = action.label.replace(/…$/, "");
  store.askFirst({ title: `${word}?`, text: action.confirm, action: word, run });
}

function Mark({ field }: { field: FieldSpec }) {
  if (!field.changed) return null;
  const word = field.changed === "override" ? "overrides its model's value" : "changed from its default";
  return (
    <span className="np-Mark" data-changed={field.changed} title={word}>
      <span aria-hidden="true">{field.changed === "override" ? "◇" : "◆"}</span>
      <span className="sr-only">, {word}</span>
    </span>
  );
}

/** The most a file sent from this computer may hold, in bytes. */
const FILE_MOST_BYTES = 64 * 1024 * 1024;

/**
 * A file: its name, *Browse…*, the frame's listing of the workbench's computer, and *From this computer…*, the
 * system's picker, whose file is sent as base64 where it holds at most 64 MB.
 */
function FileControl({
  field,
  commit,
  send,
  refuse,
  described,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  send: (file: { name: string; data: string }) => Promise<void>;
  refuse: (text: string) => void;
  described?: string;
}) {
  const input = useRef<HTMLInputElement>(null);
  // A file read in the browser, its percentage read, then null while the write takes it.
  const [upload, setUpload] = useState<{ name: string; read: number | null } | null>(null);
  const held = Boolean(field.held) || upload !== null;
  const path = field.value === null || field.value === "" ? null : String(field.value);
  const take = (file: File): void => {
    if (file.size > FILE_MOST_BYTES) {
      refuse("A file over 64 MB is not sent. Put it on the workbench's computer and browse to it.");
      return;
    }
    const reader = new FileReader();
    reader.onprogress = (event) => {
      if (event.lengthComputable && event.total > 0) {
        setUpload({ name: file.name, read: Math.round((100 * event.loaded) / event.total) });
      }
    };
    reader.onload = () => {
      const url = String(reader.result);
      setUpload({ name: file.name, read: null });
      void send({ name: file.name, data: url.slice(url.indexOf(",") + 1) }).finally(() => setUpload(null));
    };
    reader.onerror = () => {
      setUpload(null);
      refuse(`The browser could not read ${file.name}.`);
    };
    setUpload({ name: file.name, read: 0 });
    reader.readAsDataURL(file);
  };
  return (
    // biome-ignore lint/a11y/useSemanticElements: a group of a name and two buttons, which no fieldset frames
    <div className="np-File" role="group" aria-label={field.label} aria-describedby={described}>
      <span className="np-FileName" data-file-name title={path ?? undefined}>
        {path === null ? "None" : path.split(/[\\/]/).pop()}
      </span>
      <Button
        className="np-Button"
        isDisabled={held}
        data-browse
        onPress={() =>
          store.set({
            dialog: "file",
            choosing: { label: field.label, accepts: field.accepts, folder: field.folder, choose: commit },
          })
        }
      >
        Browse…
      </Button>
      <Button className="np-Button" isDisabled={held} data-upload onPress={() => input.current?.click()}>
        From this computer…
      </Button>
      <input
        ref={input}
        type="file"
        hidden
        tabIndex={-1}
        accept={field.accepts?.join(",")}
        data-file-input
        onChange={(event) => {
          const file = event.target.files?.[0];
          event.target.value = "";
          if (file) take(file);
        }}
      />
      {upload !== null && (
        <ProgressBar
          className="np-Progress"
          value={upload.read ?? 100}
          isIndeterminate={upload.read === null}
          aria-label={upload.read === null ? `Sending ${upload.name}` : `Reading ${upload.name}`}
        >
          <span className="np-ProgressTrack" aria-hidden="true">
            {upload.read === null ? (
              <span className="np-ProgressFill" data-unknown />
            ) : (
              <span className="np-ProgressFill" style={{ width: `${upload.read}%` }} />
            )}
          </span>
        </ProgressBar>
      )}
    </div>
  );
}

/**
 * A title whose Greek symbols keep their case under a head's capitals: an uppercased φ would read as Φ, another
 * symbol. Each run of Greek letters stands in a span that the capitals pass over.
 */
function symbolsKept(title: string): ReactNode {
  const parts = title.split(/([\u0370-\u03ff]+)/u);
  if (parts.length === 1) return title;
  return parts.map((part, index) =>
    index % 2 === 1 ? (
      // biome-ignore lint/suspicious/noArrayIndexKey: a title's parts never move
      <span key={index} className="np-Symbol">
        {part}
      </span>
    ) : (
      part
    ),
  );
}

/** A number as its box shows it: empty where unset, never 0, to `digits` decimals at most where given, and its minus
 * U+2212, as the workbench writes every number. */
function shownNumber(value: FieldSpec["value"], digits: number | undefined): string {
  if (value === null || value === "") return "";
  if (typeof value !== "number") return String(value);
  return String(digits === undefined ? value : Number(value.toFixed(digits))).replace(/-/g, "\u2212");
}

function Control({
  field,
  commit,
  kept,
  described,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value | null) => void;
  kept: () => void;
  described?: string;
  inputId: string;
}) {
  const unit = field.unit ? <span className="np-Unit">{field.unit}</span> : null;
  const held = Boolean(field.held);
  switch (field.kind) {
    case "toggle":
      return (
        <Switch
          id={inputId}
          className="np-Switch"
          isSelected={Boolean(field.value)}
          isDisabled={held}
          onChange={commit}
          aria-label={field.label}
          aria-describedby={described}
        >
          <span className="np-Switch-track" aria-hidden="true" />
          <span className="np-SwitchWord">{field.value ? "On" : "Off"}</span>
        </Switch>
      );
    case "choice":
      return (
        <Select
          id={inputId}
          className="np-Select"
          selectedKey={field.value === null ? null : String(field.value)}
          onSelectionChange={(key) => key !== null && commit(String(key))}
          isDisabled={held}
          // A choice with no value never says the library's "Select an item": a held one asks for none and says
          // *None*, another asks for a choice.
          placeholder={held ? "None" : "Choose one"}
          disabledKeys={(field.choices ?? []).filter((choice) => choice.held).map((choice) => choice.value)}
          aria-label={field.label}
          aria-describedby={described}
        >
          <Button className="np-Button np-SelectButton">
            {/* The box shows the choice's label alone: a held choice's reason stands in the list, and its
                words in the box were not the box's name (WCAG 2.2 2.5.3). */}
            <SelectValue>
              {({ isPlaceholder, defaultChildren }) =>
                isPlaceholder
                  ? defaultChildren
                  : ((field.choices ?? []).find((choice) => choice.value === String(field.value))?.label ??
                    defaultChildren)
              }
            </SelectValue>
            <span aria-hidden="true">▾</span>
          </Button>
          <Popover className="np-Popover">
            <ListBox className="np-ListBox">
              {(field.choices ?? []).map((choice) => (
                <ListBoxItem
                  key={choice.value}
                  id={choice.value}
                  className="np-Option"
                  textValue={choice.held ? `${choice.label}, ${choice.held}` : choice.label}
                >
                  {choice.label}
                  {choice.held && (
                    <>
                      <span className="sr-only">, </span>
                      <span className="np-OptionHeld">{choice.held}</span>
                    </>
                  )}
                </ListBoxItem>
              ))}
            </ListBox>
          </Popover>
        </Select>
      );
    default:
      return (
        <TypedControl field={field} commit={commit} kept={kept} described={described} unit={unit} inputId={inputId} />
      );
  }
}

// A text or a number box keeps what is typed and commits it on Enter or on leaving the box: a served write lands only
// once the form is read again, so a commit per key would lose the keys typed meanwhile. A number is sent as typed,
// `1e-6` or `100 mM`, for the library to read in the field's unit, and an emptied number as null, which removes it.
// The text last committed is kept, so leaving the box after Enter writes nothing again; text typed back to the value
// the box holds writes nothing, and a refusal of what was typed before no longer stands. Escape puts the value back.
// A number's minus is shown U+2212 and sent as the hyphen-minus every reader of a number parses.
function TypedControl({
  field,
  commit,
  kept,
  described,
  unit,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value | null) => void;
  kept: () => void;
  described?: string;
  unit: ReactNode;
  inputId: string;
}) {
  const number = field.kind === "number";
  const given = number ? shownNumber(field.value, field.digits) : field.value === null ? "" : String(field.value);
  const [typed, setTyped] = useState(given);
  const sent = useRef(given);
  useEffect(() => {
    setTyped(given);
    sent.current = given;
  }, [given]);
  const done = (): void => {
    if (typed === sent.current) return;
    sent.current = typed;
    if (typed === given) kept();
    else if (!number) commit(typed);
    else commit(typed.trim() === "" ? null : typed.replace(/\u2212/g, "-"));
  };
  return (
    <TextField
      id={inputId}
      className={number ? "np-Text np-Number" : "np-Text"}
      value={typed}
      isDisabled={Boolean(field.held)}
      onChange={setTyped}
      onBlur={done}
      onKeyDown={(event) => {
        if (event.key === "Enter") done();
        else if (event.key === "Escape" && typed !== given) {
          setTyped(given);
          sent.current = given;
          kept();
        } else event.continuePropagation();
      }}
      aria-label={field.label}
      aria-describedby={described}
    >
      <Input className={number ? "np-Input np-Num" : "np-Input"} inputMode={number ? "decimal" : undefined} />
      {unit}
    </TextField>
  );
}

/** A refusal at its field: one that stops a build as an alert, one that only warns in the warning colour with ●. */
function Refusal({ text, tone, id }: { text: string; tone: FieldSpec["tone"]; id: string }) {
  if (tone === "preview") {
    return (
      <p className="np-Refusal" data-tone="preview" role="status" id={id}>
        <span aria-hidden="true">●</span> <span className="sr-only">Warning: </span>
        {text}
      </p>
    );
  }
  return (
    <p className="np-Refusal" data-tone="blocks" role="alert" id={id}>
      {text}
    </p>
  );
}

/**
 * One field: its label, its control, its default and reset, and its refusal at it. The label stands beside
 * its control where the form is wide enough, and the words under them take the form's width. `inline` puts
 * the label and the help on the left and the control on the right, as the settings show them; `compact`, as
 * a table's row holds it, keeps the label for a reader alone, the column's head naming it. `repeated` keeps
 * a held reason that the form said above for a reader alone.
 */
export function FieldRow({
  field,
  inline = false,
  compact = false,
  repeated = false,
}: {
  field: FieldSpec;
  inline?: boolean;
  compact?: boolean;
  repeated?: boolean;
}) {
  const [refusal, setRefusal] = useState<string | null>(field.refusal ?? null);
  const [tone, setTone] = useState<FieldSpec["tone"]>(field.tone);
  const id = useId();
  // A value read again brings its own refusal; a commit refused keeps its refusal shown until then.
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new value is a new reading, whose refusal is shown
  useEffect(() => {
    setRefusal(field.refusal ?? null);
    setTone(field.tone);
  }, [field.refusal, field.tone, field.value]);
  const run = (work: () => void | Promise<void>): Promise<void> =>
    Promise.resolve()
      .then(work)
      .then(() => setRefusal(null))
      .catch((error: unknown) => {
        setRefusal(refusalOf(error));
        setTone("blocks");
      });
  // A switch's default in the switch's own words.
  const defaultText =
    field.kind === "toggle" && typeof field.default === "boolean"
      ? field.default
        ? "on"
        : "off"
      : String(field.default);
  const shownDefault = field.default === undefined ? null : `${defaultText}${field.unit ? ` ${field.unit}` : ""}`;
  // The words under a control describe it: its hint, why it is held, a value set aside, its help and its refusal.
  const described =
    [
      field.hint && `${id}-hint`,
      field.held && `${id}-held`,
      field.aside && `${id}-aside`,
      field.help && `${id}-help`,
      refusal && `${id}-refusal`,
    ]
      .filter(Boolean)
      .join(" ") || undefined;
  // The label names its box and, pressed, focuses it; a file's group has no box, and a choice's button, which a
  // label's press would open, is focused by the label's own press.
  const boxId = `${id}-box`;
  const label = (
    <Label
      className={compact ? "np-Label sr-only" : "np-Label"}
      id={`${id}-label`}
      htmlFor={field.kind === "file" || field.kind === "choice" ? undefined : boxId}
      onClick={field.kind === "choice" ? () => document.getElementById(boxId)?.focus() : undefined}
    >
      {field.label}
      {!compact && <Mark field={field} />}
    </Label>
  );
  const control = (
    <div className="np-FieldControl">
      {compact && <Mark field={field} />}
      {field.kind === "file" ? (
        <FileControl
          field={field}
          commit={(value) => void run(() => field.set?.(value))}
          send={(file) => run(() => field.send?.(file))}
          refuse={(text) => {
            setRefusal(text);
            setTone("blocks");
          }}
          described={described}
        />
      ) : (
        <Control
          field={field}
          inputId={boxId}
          commit={(value) => void run(() => field.set?.(value))}
          kept={() => {
            setRefusal(field.refusal ?? null);
            setTone(field.tone);
          }}
          described={described}
        />
      )}
      {field.reset && field.changed && !field.held ? (
        <IconButton
          icon="reset"
          name={`Reset ${field.label}`}
          // A reset asks nothing: Ctrl+Z brings the value back (WB-107).
          onPress={() => void run(() => field.reset?.())}
        />
      ) : (
        // A box keeps the reset's place, so that the boxes of a form are of one width.
        !inline &&
        !compact &&
        (field.kind === "number" || field.kind === "text") && <span className="np-ResetSlot" aria-hidden="true" />
      )}
    </div>
  );
  const notes = (
    <>
      {field.hint && (
        <p className="np-Hint" data-hint id={`${id}-hint`}>
          <Sentence text={field.hint} />
        </p>
      )}
      {field.held && (
        // In a table's cell the reason is for a reader alone: the row says it once, under its fields. A reason
        // the form said above is for a reader alone too.
        <p className={compact || repeated ? "np-Held sr-only" : "np-Held"} data-held id={`${id}-held`}>
          {field.held}
        </p>
      )}
      {field.aside && (
        <p className="np-Aside" data-aside id={`${id}-aside`}>
          <span aria-hidden="true">◇</span> <span className="sr-only">Set aside: </span>
          <Sentence text={field.aside} />
        </p>
      )}
      {/* In a table's cell the row's line says the default, across the row. */}
      {shownDefault !== null && field.changed && !compact && <p className="np-Default">Default {shownDefault}</p>}
      {field.help && (
        <p className="np-Help" id={`${id}-help`}>
          <Marked text={field.help} ids={field.terms ?? []} />
        </p>
      )}
    </>
  );
  return (
    <div
      className={inline ? "np-Field np-Field-inline" : compact ? "np-Field np-Field-compact" : "np-Field"}
      data-field={field.id}
      data-refused={refusal ? (tone ?? "blocks") : undefined}
      data-held={field.held ? true : undefined}
    >
      {inline ? (
        <>
          <div className="np-FieldText">
            {label}
            {notes}
          </div>
          {control}
        </>
      ) : compact ? (
        <>
          {label}
          {control}
          {notes}
        </>
      ) : (
        <>
          <div className="np-FieldHead">
            {label}
            {control}
          </div>
          {notes}
        </>
      )}
      {refusal && <Refusal text={refusal} tone={tone} id={`${id}-refusal`} />}
    </div>
  );
}

/** Buttons that run a form's actions; `label` names what they act on for a reader. An action with an icon is
 * drawn as the icon alone, its label in a tooltip. The held reason of an action `quiet` names, said above, is for
 * a reader alone. An action is pending, its button kept from a second press, while its run has not ended. */
export function Actions({ actions, label, quiet }: { actions: Action[]; label?: string; quiet?: ReadonlySet<string> }) {
  const id = useId();
  const [running, setRunning] = useState<ReadonlySet<string>>(() => new Set());
  if (actions.length === 0) return null;
  const press = (action: Action): void => {
    if (running.has(action.id)) return;
    runAction(action, (on) =>
      setRunning((now) => {
        const next = new Set(now);
        if (on) next.add(action.id);
        else next.delete(action.id);
        return next;
      }),
    );
  };
  return (
    <div className="np-Actions" data-actions>
      {actions.map((action) =>
        action.icon ? (
          <IconButton
            key={action.id}
            icon={action.icon}
            name={label ? `${action.label}, ${label}` : action.label}
            onPress={() => press(action)}
            pending={running.has(action.id)}
            data={{ "data-action": action.id }}
          />
        ) : action.field ? (
          <Button
            key={action.id}
            className="np-Link"
            data-action={action.id}
            data-field-link={action.field}
            onPress={() => press(action)}
          >
            {action.label}
          </Button>
        ) : (
          <span key={action.id} className="np-ActionSlot">
            <Button
              className={action.primary ? "np-Button np-Primary" : "np-Button"}
              data-action={action.id}
              data-primary={action.primary || undefined}
              isDisabled={Boolean(action.held)}
              isPending={running.has(action.id)}
              aria-describedby={action.held ? `${id}-${action.id}-held` : undefined}
              onPress={() => press(action)}
            >
              {action.label}
              {label && <span className="sr-only"> {label}</span>}
            </Button>
            {action.held && (
              <p
                className={quiet?.has(action.id) ? "np-Held sr-only" : "np-Held"}
                data-held
                id={`${id}-${action.id}-held`}
              >
                {action.held}
              </p>
            )}
          </span>
        ),
      )}
    </div>
  );
}

/** Whether a section holds anything to draw. */
const filled = (section: Section): boolean =>
  section.fields.length > 0 ||
  (section.notes?.length ?? 0) > 0 ||
  (section.tables?.length ?? 0) > 0 ||
  (section.actions?.length ?? 0) > 0;

/** A form's sections, each with its title, then its notes, its fields, its tables and its actions. A held
 * reason is said once a form, at its first field or action: a later one that repeats it is for a reader alone. */
export function FormView({ form, empty }: { form: FormSpec | null; empty: string }) {
  if (!form?.sections.some(filled)) {
    return <p className="np-Empty">{empty}</p>;
  }
  const sections = form.sections.filter(filled);
  // Read in the order the form draws them: a section's fields, then its actions.
  const said = new Set<string>();
  const repeated = (held: string | null | undefined): boolean => {
    if (!held) return false;
    if (said.has(held)) return true;
    said.add(held);
    return false;
  };
  const quiet = sections.map((section) => ({
    fields: section.fields.map((field) => repeated(field.held)),
    actions: new Set((section.actions ?? []).filter((action) => repeated(action.held)).map((action) => action.id)),
  }));
  return (
    <div className="np-Form">
      {sections.map((section, index) => (
        <section key={section.title ?? index} className="np-FormSection" aria-label={section.title}>
          {section.title && <h3 className="np-SubHead">{symbolsKept(section.title)}</h3>}
          {(section.notes ?? []).map((note) => (
            <FormNoteView key={note.id} note={note} />
          ))}
          {section.fields.map((field, at) => (
            <FieldRow key={field.id} field={field} repeated={quiet[index]?.fields[at]} />
          ))}
          {(section.tables ?? []).map((table) => (
            <FormTableView key={table.id} table={table} section={section.title} />
          ))}
          <Actions actions={section.actions ?? []} quiet={quiet[index]?.actions} />
        </section>
      ))}
    </div>
  );
}
