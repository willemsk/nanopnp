// A field's control: beside a number, a text, a choice, a toggle and a file, a slider, a range, a multiple choice, a code
// box or a colour (D9).

import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from "react";
import {
  Button,
  Checkbox,
  CheckboxGroup,
  ColorField,
  ColorSwatch,
  ComboBox,
  Input,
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
  useFilter,
} from "react-aria-components";
import type { Field as FieldSpec, Sending, Value } from "../workbench-api";
import { timed } from "./breaks";
import { Icon } from "./icons";
import { store } from "./store";

/**
 * A file: its name, *Browse…*, the frame's listing of the workbench's computer, and *From this computer…*, the
 * system's picker, whose file is sent as it is, of any size, with the share sent and *Cancel*, which writes nothing.
 */
export function FileControl({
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

/** A number as its box shows it: empty where unset, never 0, to `digits` decimals at most where given, and its minus
 * U+2212, as the workbench writes every number. */
export function shownNumber(value: FieldSpec["value"], digits: number | undefined): string {
  if (value === null || value === "") return "";
  if (typeof value !== "number") return String(value);
  return String(digits === undefined ? value : Number(value.toFixed(digits))).replace(/-/g, "\u2212");
}

/** A list of values as its box shows it: the minus of each number, and of its power of ten, U+2212. */
const shownList = (text: string): string => text.replace(/(?<=^|[\s,(]|\d[eE])-(?=[\d.])/g, "\u2212");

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

export function Control({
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
                return isPlaceholder || label === undefined ? defaultChildren : <span>{timed(label)}</span>;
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
                  {timed(choice.label)}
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
      {/* The box is one line, typed in: a choice longer than it is whole in its tooltip. */}
      <Input
        ref={box}
        id={inputId}
        className="np-Input"
        title={text || undefined}
        placeholder={held ? "None" : "Type to find one"}
      />
      <Button className="np-Button np-ComboButton" aria-label={`Show every ${field.label.toLowerCase()}`}>
        <span aria-hidden="true">▾</span>
      </Button>
      <Popover className="np-Popover">
        <ListBox className="np-ListBox" renderEmptyState={() => <span className="np-Option">None matches.</span>}>
          {(field.choices ?? []).map((choice) => (
            <ListBoxItem key={choice.value} id={choice.value} className="np-Option" textValue={choice.label}>
              {timed(choice.label)}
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
// A number's minus, and that of each number of a list, is shown U+2212 and sent as the hyphen-minus every reader of a
// number parses. A value read again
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
  const text0 = field.value === null ? "" : String(field.value);
  const given = number ? shownNumber(field.value, field.digits) : field.lists ? shownList(text0) : text0;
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
    else if (!number) commit(withUnit(field.lists ? now.replace(/\u2212/g, "-") : now, field.reads, true));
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
