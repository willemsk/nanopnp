// The one form: every value a plugin or the frame shows, drawn by the host with its label, its unit, its
// default, its changed mark, its reset and its refusal; a field held with its reason, a hint under its box and
// a value set aside; a section's notes, tables of rows and actions. Beside a number, a text, a choice, a toggle and
// a file, a field is a slider, a range, a multiple choice, a code box or a colour (D9).

import { type ReactNode, useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import {
  Button,
  Checkbox,
  CheckboxGroup,
  ColorField,
  ColorSwatch,
  ComboBox,
  Input,
  Label,
  ListBox,
  ListBoxItem,
  Popover,
  ProgressBar,
  Select,
  SelectValue,
  Slider,
  SliderOutput,
  SliderThumb,
  SliderTrack,
  Switch,
  TextArea,
  TextField,
  Tooltip,
  TooltipTrigger,
  useFilter,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { reasonOf } from "../platform/words";
import type { Action, Field as FieldSpec, Form as FormSpec, Section, Sending, Value } from "../workbench-api";
import { FormNoteView } from "./FormNote";
import { FormTableView } from "./FormTable";
import { Info } from "./Info";
import { Icon } from "./icons";
import { Sentence } from "./Math";
import { PendingButton } from "./PendingButton";
import { onceReleased } from "./pointer";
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
      <PendingButton
        className={`np-Button np-Quiet np-IconButton ${className ?? ""}`.trim()}
        onPress={onPress}
        isPending={pending}
        {...data}
      >
        <Icon name={icon} size={16} />
        <span className="sr-only">{name}</span>
      </PendingButton>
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

/**
 * A file: its name, *Browse…*, the frame's listing of the workbench's computer, and *From this computer…*, the
 * system's picker, whose file is sent as it is, of any size, with the share sent and *Cancel*, which writes nothing.
 */
function FileControl({
  field,
  commit,
  send,
  described,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  send: (file: File, sending: Sending) => Promise<void>;
  described?: string;
}) {
  const input = useRef<HTMLInputElement>(null);
  const fromHere = useRef<HTMLButtonElement>(null);
  const cancel = useRef<HTMLButtonElement>(null);
  // A file being sent: its name, the percentage sent, and what cancels it.
  const [upload, setUpload] = useState<{ name: string; sent: number; stop: AbortController } | null>(null);
  // *Cancel* goes with the upload it ends: the focus it held passes to *From this computer…*, not to the page.
  const refocus = useRef(false);
  useEffect(() => {
    if (upload !== null || !refocus.current) return;
    refocus.current = false;
    fromHere.current?.focus();
  }, [upload]);
  const held = Boolean(field.held) || upload !== null;
  const path = field.value === null || field.value === "" ? null : String(field.value);
  const take = (file: File): void => {
    const stop = new AbortController();
    const mine = (now: typeof upload): boolean => now?.stop === stop;
    setUpload({ name: file.name, sent: 0, stop });
    const progress = (sent: number): void =>
      setUpload((now) => (now !== null && mine(now) ? { ...now, sent: Math.round(100 * sent) } : now));
    void send(file, { progress, signal: stop.signal }).finally(() => {
      refocus.current = cancel.current !== null && cancel.current === document.activeElement;
      setUpload((now) => (mine(now) ? null : now));
    });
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
      <Button ref={fromHere} className="np-Button" isDisabled={held} data-upload onPress={() => input.current?.click()}>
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
        <div className="np-Progress" data-sending>
          <span className="np-ProgressLine">
            <span>{`Sending ${upload.name}, ${upload.sent} %`}</span>
            <Button ref={cancel} className="np-Button" data-cancel-upload onPress={() => upload.stop.abort()}>
              Cancel
            </Button>
          </span>
          <ProgressBar value={upload.sent} aria-label={`Sending ${upload.name}`}>
            <span className="np-ProgressTrack" aria-hidden="true">
              <span className="np-ProgressFill" style={{ width: `${upload.sent}%` }} />
            </span>
          </ProgressBar>
        </div>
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

/** A choice's label as a keyboard types it, for the search a list makes of what is typed: its minus is U+2212, which no
 * keyboard has. */
const typable = (label: string): string => label.replace(/\u2212/g, "-");

/** A value as the field holds it while the user moves it, the field's own again whenever a read brings another. */
function useHeld<T>(given: T): [T, (value: T) => void] {
  const [now, setNow] = useState(given);
  const key = JSON.stringify(given);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a value read again is told by its text alone
  useEffect(() => setNow(given), [key]);
  return [now, setNow];
}

/** A number of a slider or a range as its words show it, to `digits` decimals where given, its minus U+2212. */
const sliderNumber = (value: number, field: FieldSpec): string =>
  `${shownNumber(value, field.digits)}${field.unit ? ` ${field.unit}` : ""}`;

/**
 * A slider, or a range's two thumbs, *Low* and *High*, between `min` and `max`: the value is written beside it and
 * sent once the thumb is let go, or at each step of the arrow keys.
 */
function SliderControl({
  field,
  commit,
  described,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  described?: string;
}) {
  const low = field.min ?? 0;
  const high = field.max ?? 100;
  const range = field.kind === "range";
  const given: number | number[] = range
    ? Array.isArray(field.value) && field.value.length === 2
      ? (field.value as number[])
      : [low, high]
    : typeof field.value === "number"
      ? field.value
      : low;
  const [now, setNow] = useHeld<number | number[]>(given);
  const words = Array.isArray(now)
    ? `${sliderNumber(now[0], field)} to ${sliderNumber(now[1], field)}`
    : sliderNumber(now, field);
  return (
    <Slider
      className="np-Slider"
      value={now}
      minValue={low}
      maxValue={high}
      step={field.step ?? 1}
      isDisabled={Boolean(field.held)}
      onChange={setNow}
      onChangeEnd={(value) => commit(value)}
      aria-label={field.label}
      aria-describedby={described}
    >
      <SliderTrack className="np-SliderTrack">
        {({ state }) =>
          state.values.map((_, index) => (
            <SliderThumb
              // biome-ignore lint/suspicious/noArrayIndexKey: a thumb is its place, low or high
              key={index}
              index={index}
              className="np-SliderThumb"
              aria-label={range ? (index === 0 ? "Low" : "High") : undefined}
            />
          ))
        }
      </SliderTrack>
      <SliderOutput className="np-SliderOutput">{words}</SliderOutput>
    </Slider>
  );
}

/**
 * A multiple choice: a box per choice, a held one disabled with its reason, the values ticked sent at each tick. A box
 * keeps its tick until a read shows it, since the read of an earlier tick may land after it; where none does, the
 * second read once no commit is out and no refusal stands gives the box back what the field holds.
 */
function MultiControl({
  field,
  commit,
  keep,
  described,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  keep: boolean;
  described?: string;
}) {
  const given = Array.isArray(field.value) ? field.value.map(String) : [];
  const [ticks, setTicks] = useState<ReadonlyMap<string, boolean>>(new Map());
  const passed = useRef(false);
  // biome-ignore lint/correctness/useExhaustiveDependencies: each read brings a field of its own
  useEffect(() => {
    const left = passed.current && !keep ? [] : [...ticks].filter(([value, on]) => given.includes(value) !== on);
    passed.current = left.length > 0 && !keep;
    if (left.length < ticks.size) setTicks(new Map(left));
  }, [field]);
  const now = [
    ...given.filter((value) => ticks.get(value) !== false),
    ...[...ticks].filter(([value, on]) => on && !given.includes(value)).map(([value]) => value),
  ];
  return (
    <CheckboxGroup
      className="np-Multi"
      data-columns={field.columns}
      value={now}
      isDisabled={Boolean(field.held)}
      onChange={(value) => {
        const turned = [...now, ...value].filter((each) => now.includes(each) !== value.includes(each));
        setTicks(new Map([...ticks, ...turned.map((each) => [each, value.includes(each)] as const)]));
        passed.current = false;
        commit(value);
      }}
      aria-label={field.label}
      aria-describedby={described}
    >
      {(field.choices ?? []).map((choice) => (
        <Checkbox key={choice.value} value={choice.value} className="np-Checkbox" isDisabled={Boolean(choice.held)}>
          <span className="np-CheckboxBox" aria-hidden="true">
            <Icon name="copied" size={12} />
          </span>
          {choice.label}
          {choice.held && (
            <>
              <span className="sr-only">, </span>
              <span className="np-OptionHeld">{choice.held}</span>
            </>
          )}
        </Checkbox>
      ))}
    </CheckboxGroup>
  );
}

/**
 * A code box: a plain fixed-width text of `lines` rows, 6 where absent, sent on leaving it where it changed; Enter
 * starts a new line, Tab moves on, and Escape puts the value back.
 */
function CodeControl({
  field,
  commit,
  kept,
  described,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  kept: () => void;
  described?: string;
  inputId: string;
}) {
  const given = field.value === null ? "" : String(field.value);
  const [typed, setTyped] = useState(given);
  // The box's text as last set, as `TypedControl` keeps it: left between a value read and its next draw, the box would
  // send the text that it still shows over that value.
  const text = useRef(given);
  const put = (next: string): void => {
    text.current = next;
    setTyped(next);
  };
  const sent = useRef(given);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a value read again is told by its text alone
  useEffect(() => {
    put(given);
    sent.current = given;
  }, [given]);
  return (
    <TextField
      id={inputId}
      className="np-Text np-CodeField"
      value={typed}
      isDisabled={Boolean(field.held)}
      onChange={put}
      onBlur={() => {
        const now = text.current;
        if (now === sent.current) return;
        sent.current = now;
        if (now === given) kept();
        else commit(now);
      }}
      onKeyDown={(event) => {
        if (event.key === "Escape" && text.current !== given) {
          put(given);
          sent.current = given;
          kept();
        } else event.continuePropagation();
      }}
      aria-label={field.label}
      aria-describedby={described}
    >
      <TextArea className="np-Input np-Code" rows={field.lines ?? 6} spellCheck={false} />
    </TextField>
  );
}

/** The text a colour box reads: # and three or six hex digits, the # optional. */
const HEX = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i;

/**
 * A colour, as the settings draw a theme's: its swatch and its box of `#rrggbb`, sent once a colour is read; a text
 * that is no colour is refused at the field, and the box keeps the colour it held.
 */
function ColourControl({
  field,
  commit,
  refuse,
  described,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value) => void;
  refuse: (reason: string) => void;
  described?: string;
  inputId: string;
}) {
  const given = typeof field.value === "string" && field.value !== "" ? field.value : null;
  // Read before the box's own handlers, which put its colour back: the text is gone after them.
  const check = (target: EventTarget): void => {
    const typed = target instanceof HTMLInputElement ? target.value.trim() : "";
    if (typed !== "" && !HEX.test(typed)) {
      refuse(`${typed} is not a colour. Write # and six hex digits, such as #5b3fd6.`);
    }
  };
  return (
    <span
      className="np-ColourControl"
      onBlurCapture={(event) => check(event.target)}
      onKeyDownCapture={(event) => event.key === "Enter" && check(event.target)}
    >
      {given !== null && <ColorSwatch className="np-Swatch" color={given} aria-hidden="true" />}
      <ColorField
        id={inputId}
        className="np-ColourField"
        value={given}
        isDisabled={Boolean(field.held)}
        onChange={(color) => {
          const value = color?.toString("hex").toLowerCase();
          if (value && value !== given?.toLowerCase()) commit(value);
        }}
        aria-label={field.label}
        aria-describedby={described}
      >
        <Input className="np-Input" />
      </ColorField>
    </span>
  );
}

function Control({
  field,
  commit,
  kept,
  keep = false,
  refuse,
  described,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value | null) => void;
  kept: () => void;
  /** Whether the box keeps its text over a value read again: its commit is out, or refused. */
  keep?: boolean;
  refuse: (reason: string) => void;
  described?: string;
  inputId: string;
}) {
  const unit = field.unit ? <span className="np-Unit">{field.unit}</span> : null;
  const held = Boolean(field.held);
  switch (field.kind) {
    case "slider":
    case "range":
      return <SliderControl field={field} commit={commit} described={described} />;
    case "multi":
      return <MultiControl field={field} commit={commit} keep={keep} described={described} />;
    case "code":
      return <CodeControl field={field} commit={commit} kept={kept} described={described} inputId={inputId} />;
    case "colour":
      return <ColourControl field={field} commit={commit} refuse={refuse} described={described} inputId={inputId} />;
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
      if (field.search) return <SearchControl field={field} commit={commit} described={described} inputId={inputId} />;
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
              {({ isPlaceholder, defaultChildren }) => {
                const label = (field.choices ?? []).find((choice) => choice.value === String(field.value))?.label;
                // A label the box cuts short is whole in its tooltip, as a name in the tree is.
                return isPlaceholder || label === undefined ? defaultChildren : <span title={label}>{label}</span>;
              }}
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
                  textValue={typable(choice.held ? `${choice.label}, ${choice.held}` : choice.label)}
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
        <TypedControl
          field={field}
          commit={commit}
          kept={kept}
          keep={keep}
          described={described}
          unit={unit}
          inputId={inputId}
        />
      );
  }
}

// A choice found by typing: a box that filters its choices as the user types, by a "contains" match, and the list's
// button beside it. Only a listed choice is taken; a text that names none goes back to the choice held on leaving.
// The box holds its choice from its first draw: React Aria reads the choice's text off a list that it builds after that
// draw, and a box that takes the focus empty has the text written unselected, before what is typed. A value read while
// a text is typed waits until the text is taken or left, since the box writes a new value over the text. One read into
// a box that has the focus and nothing typed is selected, as Tab selects it, so that the keys replace it.
function SearchControl({
  field,
  commit,
  described,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value | null) => void;
  described?: string;
  inputId: string;
}) {
  const held = Boolean(field.held);
  const { contains } = useFilter({ sensitivity: "base" });
  const read = field.value === null ? null : String(field.value);
  const [typing, setTyping] = useState(false);
  const [shown, setShown] = useState(read);
  if (!typing && shown !== read) setShown(read);
  const box = useRef<HTMLInputElement>(null);
  const sent = useRef<string | null>(null);
  // The value is in the box only from the draw after the one that brings it, so that draw is asked for with it.
  const [written, setWritten] = useState(0);
  useEffect(() => {
    // The box's own choice, read back, leaves the caret where the user has it.
    if (shown !== sent.current) setWritten((count) => count + 1);
    sent.current = null;
  }, [shown]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a text typed since is left as it stands
  useLayoutEffect(() => {
    if (written > 0 && !typing && document.activeElement === box.current) box.current?.select();
  }, [written]);
  const text = field.choices?.find((choice) => choice.value === shown)?.label ?? "";
  return (
    <ComboBox
      className="np-ComboBox"
      defaultFilter={(label, typed) => contains(typable(label), typable(typed))}
      defaultInputValue={text}
      onInputChange={(typed) => setTyping(typed !== text)}
      selectedKey={shown}
      onSelectionChange={(key) => {
        if (key === null) return;
        setTyping(false);
        sent.current = String(key);
        commit(String(key));
      }}
      isDisabled={held}
      menuTrigger="input"
      disabledKeys={(field.choices ?? []).filter((choice) => choice.held).map((choice) => choice.value)}
      aria-label={field.label}
      aria-describedby={described}
    >
      <Input ref={box} id={inputId} className="np-Input" placeholder={held ? "None" : "Type to find one"} />
      <Button className="np-Button np-ComboButton" aria-label={`Show every ${field.label.toLowerCase()}`}>
        <span aria-hidden="true">▾</span>
      </Button>
      <Popover className="np-Popover">
        <ListBox className="np-ListBox" renderEmptyState={() => <span className="np-Option">None matches.</span>}>
          {(field.choices ?? []).map((choice) => (
            <ListBoxItem key={choice.value} id={choice.value} className="np-Option" textValue={choice.label}>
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
    </ComboBox>
  );
}

const BARE = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/;

/** A typed text as it is sent: `reads` after a number alone, and after each such number of a `list`. */
function withUnit(typed: string, reads: string | undefined, list: boolean): string {
  // A bracket makes the text one expression, whose own commas part no values.
  if (reads === undefined || typed.includes("(")) return typed;
  return (list ? typed.split(",") : [typed])
    .map((part) => (BARE.test(part.trim()) ? `${part.trimEnd()} ${reads}` : part))
    .join(",");
}

// A text or a number box keeps what is typed and commits it on Enter or on leaving the box: a served write lands only
// once the form is read again, so a commit per key would lose the keys typed meanwhile. A number is sent as typed,
// `1e-6` or `100 mM`, for the library to read in the field's unit, and an emptied number as null, which removes it.
// The text last committed is kept, so leaving the box after Enter writes nothing again; text typed back to the value
// the box holds writes nothing, and a refusal of what was typed before no longer stands. Escape puts the value back.
// A number's minus is shown U+2212 and sent as the hyphen-minus every reader of a number parses. A value read again
// takes the box's place, unless `keep` says it is the field's own earlier write landing after a refusal of what was
// typed since, or while its commit is out: the text stays with its refusal, or until the commit is answered. Text
// typed and not yet sent stays too, until it is sent or Escape puts the value back. A field that names the unit a bare
// number is read in has it written after the number sent, so the server reads the number in the unit the box shows.
function TypedControl({
  field,
  commit,
  kept,
  keep,
  described,
  unit,
  inputId,
}: {
  field: FieldSpec;
  commit: (value: Value | null) => void;
  kept: () => void;
  keep: boolean;
  described?: string;
  unit: ReactNode;
  inputId: string;
}) {
  const number = field.kind === "number";
  const given = number ? shownNumber(field.value, field.digits) : field.value === null ? "" : String(field.value);
  const [typed, setTyped] = useState(given);
  // The box's text as last set, which `typed` holds only from the next draw: a box left between the two is told from
  // this, or the text sent would look typed anew, be sent twice, and hold the box against every later value.
  const text = useRef(given);
  const put = (next: string): void => {
    text.current = next;
    setTyped(next);
  };
  const sent = useRef(given);
  // The value the box last took; one read while it keeps its text, or while what is typed is not yet sent, is taken
  // once neither holds.
  const taken = useRef(given);
  // biome-ignore lint/correctness/useExhaustiveDependencies: text typed and not sent is read as it stands
  useEffect(() => {
    if (keep || text.current !== sent.current || given === taken.current) return;
    taken.current = given;
    put(given);
    sent.current = given;
  }, [given, keep]);
  const done = (): void => {
    const now = text.current;
    if (now === sent.current) return;
    sent.current = now;
    if (now === given) kept();
    else if (!number) commit(withUnit(now, field.reads, true));
    else commit(now.trim() === "" ? null : withUnit(now.replace(/\u2212/g, "-"), field.reads, false));
  };
  return (
    <TextField
      id={inputId}
      className={number ? "np-Text np-Number" : "np-Text"}
      value={typed}
      isDisabled={Boolean(field.held)}
      onChange={put}
      onBlur={done}
      onKeyDown={(event) => {
        if (event.key === "Enter") done();
        else if (event.key === "Escape" && text.current !== given) {
          put(given);
          sent.current = given;
          kept();
        } else event.continuePropagation();
      }}
      aria-label={field.label}
      aria-describedby={described}
    >
      {field.lists ? (
        // A list of values wraps onto more lines, so that none is cut; Enter sends it, and breaks no line (WB-120).
        <TextArea
          className="np-Input np-List"
          rows={1}
          spellCheck={false}
          onKeyDown={(event) => event.key === "Enter" && event.preventDefault()}
        />
      ) : (
        <Input className={number ? "np-Input np-Num" : "np-Input"} inputMode={number ? "decimal" : undefined} />
      )}
      {unit}
    </TextField>
  );
}

/** The (i) symbol that holds a field's help, by the field's name. */
export function Explanation({ field, id }: { field: FieldSpec; id: string }) {
  return (
    <Info name={field.label} id={id}>
      <Marked text={field.help ?? ""} ids={field.terms ?? []} />
    </Info>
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
 * a held reason that the form said above for a reader alone. `explainedBy` is the id of the field's `Explanation` where
 * the caller draws it, by a name of its own.
 */
export function FieldRow({
  field,
  inline = false,
  compact = false,
  repeated = false,
  explainedBy,
}: {
  field: FieldSpec;
  inline?: boolean;
  compact?: boolean;
  repeated?: boolean;
  explainedBy?: string;
}) {
  const [refusal, setRefusal] = useState<string | null>(field.refusal ?? null);
  const [tone, setTone] = useState<FieldSpec["tone"]>(field.tone);
  const id = useId();
  const helpId = explainedBy ?? `${id}-help`;
  // Whether the refusal shown is of a commit of this row, whose text the box keeps.
  const [refusedHere, setRefusedHere] = useState(false);
  // The commits of this row not yet answered.
  const [sending, setSending] = useState(0);
  // A value read again brings its own refusal; a commit refused keeps its refusal shown until the field's value differs
  // from the value it was refused at, the value the server held. The value is told by its text, as a range's or a
  // multiple choice's list is a new array at each read. The server holds the field's own last write once it is taken,
  // though the read that shows it may land after a later commit is refused: that read leaves the refusal, and the text
  // refused, standing.
  const valueKey = JSON.stringify(field.value ?? null);
  const shownKey = useRef(valueKey);
  // The value shown while the field's last write was taken, until a read brings another: that read is the write's.
  const wroteAt = useRef<string | null>(null);
  const ownLanding =
    valueKey !== shownKey.current && wroteAt.current === shownKey.current && refusedHere && !field.refusal;
  // The box keeps what was typed while its commit is out, and while that commit's refusal stands.
  const keep = sending > 0 || (refusedHere && (valueKey === shownKey.current || ownLanding));
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new value is a new reading, whose refusal is shown
  useEffect(() => {
    const own = ownLanding;
    if (valueKey !== shownKey.current) wroteAt.current = null;
    shownKey.current = valueKey;
    if (own) return;
    setRefusal(field.refusal ?? null);
    setTone(field.tone);
    setRefusedHere(false);
  }, [field.refusal, field.tone, valueKey]);
  // A refusal is a line under the control, so each change of it here waits for the release of a pointer that is down.
  const run = (work: () => void | Promise<void>): Promise<void> => {
    const sentAt = shownKey.current;
    const committed = commands.committing();
    setSending((n) => n + 1);
    return Promise.resolve()
      .then(work)
      .then(() => {
        // Taken before a read showed it: the next value read is this write's.
        if (shownKey.current === sentAt) wroteAt.current = sentAt;
        committed();
        onceReleased(() => {
          setRefusal(null);
          setRefusedHere(false);
          setSending((n) => n - 1);
        });
      })
      .catch((error: unknown) => {
        onceReleased(() => {
          setRefusal(refusalOf(error));
          setTone("blocks");
          setRefusedHere(true);
          setSending((n) => n - 1);
        });
      });
  };
  // A default in its control's own words: a switch's on or off, a range's two ends, a multiple choice's labels, an
  // empty text's word.
  const labelOf = (value: string): string => field.choices?.find((choice) => choice.value === value)?.label ?? value;
  const defaultText =
    field.kind === "toggle" && typeof field.default === "boolean"
      ? field.default
        ? "on"
        : "off"
      : field.kind === "range" && Array.isArray(field.default)
        ? `${shownNumber(field.default[0], field.digits)} to ${shownNumber(field.default[1], field.digits)}`
        : field.kind === "multi" && Array.isArray(field.default)
          ? field.default.length === 0
            ? "none"
            : field.default.map((value) => labelOf(String(value))).join(", ")
          : field.default === ""
            ? "empty"
            : String(field.default);
  const shownDefault = field.default === undefined ? null : `${defaultText}${field.unit ? ` ${field.unit}` : ""}`;
  // The words under a control describe it: its hint, why it is held, a value set aside, its help and its refusal.
  const described =
    [
      field.hint && `${id}-hint`,
      field.held && `${id}-held`,
      field.aside && `${id}-aside`,
      field.help && helpId,
      refusal && `${id}-refusal`,
    ]
      .filter(Boolean)
      .join(" ") || undefined;
  // The label names its box and, pressed, focuses it; a file's, a slider's, a range's and a multiple choice's group
  // has no one box, and a choice's button, which a label's press would open, is focused by the label's own press.
  const boxId = `${id}-box`;
  const grouped = ["file", "choice", "slider", "range", "multi"].includes(field.kind);
  const label = (
    <Label
      className={compact ? "np-Label sr-only" : "np-Label"}
      id={`${id}-label`}
      htmlFor={grouped ? undefined : boxId}
      onClick={field.kind === "choice" ? () => document.getElementById(boxId)?.focus() : undefined}
    >
      {field.label}
      {!compact && <Mark field={field} />}
    </Label>
  );
  const about = field.help && explainedBy === undefined && <Explanation field={field} id={helpId} />;
  const named = about ? (
    <div className="np-LabelLine">
      {label}
      {about}
    </div>
  ) : (
    label
  );
  const control = (
    <div className="np-FieldControl">
      {compact && <Mark field={field} />}
      {field.kind === "file" ? (
        <FileControl
          field={field}
          commit={(value) => void run(() => field.set?.(value))}
          send={(file, sending) =>
            run(async () => {
              try {
                await field.send?.(file, sending);
              } catch (error) {
                // A cancelled upload wrote nothing, and is no refusal.
                if (sending.signal?.aborted) return;
                throw error;
              }
            })
          }
          described={described}
        />
      ) : (
        <Control
          field={field}
          inputId={boxId}
          keep={keep}
          commit={(value) => void run(() => field.set?.(value))}
          kept={() =>
            onceReleased(() => {
              setRefusal(field.refusal ?? null);
              setTone(field.tone);
              setRefusedHere(false);
            })
          }
          refuse={(reason) =>
            onceReleased(() => {
              setRefusal(reason);
              setTone("blocks");
              setRefusedHere(false);
            })
          }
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
      {compact && about}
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
            {named}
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
            {named}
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
            <PendingButton
              className={action.primary ? "np-Button np-Primary" : "np-Button"}
              data-action={action.id}
              data-primary={action.primary || undefined}
              isDisabled={Boolean(action.held)}
              isPending={running.has(action.id)}
              aria-describedby={action.held ? `${id}-${action.id}-held` : undefined}
              onPress={() => press(action)}
            >
              {action.symbol && <Icon name={action.symbol} size={16} />}
              {action.label}
              {label && <span className="sr-only"> {label}</span>}
            </PendingButton>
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

/**
 * One section: its title, then its notes, its fields, its tables and its actions. A section that folds has its title
 * as a button that folds away all but its notes, which stay in the page, hidden, so that a link to a field finds them
 * and unfolds the section; it opens folded where it says so, and folds again where a read folds it anew. Its notes say
 * why its controls are held, so each held reason is for a reader alone.
 */
function SectionView({
  section,
  of,
  quiet,
}: {
  section: Section;
  of: string;
  quiet: { fields: boolean[]; actions: ReadonlySet<string> } | undefined;
}) {
  const folds = Boolean(section.folds && section.title);
  const [open, setOpen] = useState(!section.folded);
  useEffect(() => setOpen(!section.folded), [section.folded]);
  const shown = open || !folds;
  const said = folds && (section.notes?.length ?? 0) > 0;
  const title = section.title && (
    <h3 className="np-SubHead">
      {folds ? (
        <Button
          className="np-TableFold np-SectionFold"
          aria-expanded={shown}
          data-expanded={shown || undefined}
          data-fold
          onPress={() => setOpen(!open)}
        >
          <span className="np-Chevron" aria-hidden="true">
            <Icon name="chevron" size={14} />
          </span>
          {symbolsKept(section.title)}
        </Button>
      ) : (
        symbolsKept(section.title)
      )}
    </h3>
  );
  const allQuiet = new Set((section.actions ?? []).map((action) => action.id));
  // A section of notes alone draws no body: an empty block past its last note's margin stands below the section's
  // box, and SnapDOM, taking the section for one whose height its content does not fill, fixes that height in the
  // window's picture, which then draws all below it a margin higher than the screen (VER-103 (y)).
  const bodied = section.fields.length > 0 || (section.tables?.length ?? 0) > 0 || (section.actions?.length ?? 0) > 0;
  return (
    <section
      className="np-FormSection"
      aria-label={section.title}
      data-folds={folds || undefined}
      data-folded={shown ? undefined : true}
    >
      {title}
      {(section.notes ?? []).map((note) => (
        <FormNoteView key={note.id} note={note} />
      ))}
      {bodied && (
        <div className="np-SectionBody" hidden={!shown}>
          {section.fields.map((field, at) => (
            <FieldRow key={`${of}\n${field.id}`} field={field} repeated={said || quiet?.fields[at]} />
          ))}
          {(section.tables ?? []).map((table) => (
            <FormTableView key={`${of}\n${table.id}`} table={table} section={section.title} quiet={said} />
          ))}
          <Actions actions={section.actions ?? []} quiet={said ? allQuiet : quiet?.actions} />
        </div>
      )}
    </section>
  );
}

/** A form's sections, each with its title, then its notes, its fields, its tables and its actions. A held
 * reason is said once a form, at its first field or action: a later one that repeats it is for a reader alone. `of`
 * names what the form is of, where one place shows the forms of several: a box holds the text typed for its own, and
 * its refusal, and the next one's box starts from its value. */
export function FormView({ form, empty, of = "" }: { form: FormSpec | null; empty: string; of?: string }) {
  const sections = form?.sections.filter(filled) ?? [];
  if (sections.length === 0) return <p className="np-Empty">{empty}</p>;
  // Read in the order the form draws them: a section's fields, then its actions. A folding section's note says its
  // reasons, which then count as said.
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
        <SectionView key={section.title ?? index} section={section} of={of} quiet={quiet[index]} />
      ))}
    </div>
  );
}
