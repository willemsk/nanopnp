// The one form: every value a plugin or the frame shows, drawn by the host with its label, its unit, its
// default, its changed mark, its reset and its refusal.

import { useEffect, useId, useState } from "react";
import {
  Button,
  Input,
  Label,
  ListBox,
  ListBoxItem,
  NumberField,
  Popover,
  Select,
  SelectValue,
  Switch,
  TextField,
} from "react-aria-components";
import type { Field as FieldSpec, Form as FormSpec, Value } from "../workbench-api";
import { store } from "./store";
import { Marked } from "./Term";

const refusalOf = (error: unknown): string =>
  error && typeof error === "object" && "refusal" in error
    ? String((error as { refusal: unknown }).refusal)
    : error instanceof Error
      ? error.message
      : String(error);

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

function Control({ field, commit }: { field: FieldSpec; commit: (value: Value) => void }) {
  const unit = field.unit ? <span className="np-Unit">{field.unit}</span> : null;
  switch (field.kind) {
    case "number":
      return (
        <NumberField
          className="np-Number"
          value={Number(field.value)}
          step={field.step}
          isWheelDisabled
          formatOptions={field.digits === undefined ? undefined : { maximumFractionDigits: field.digits }}
          onChange={(value) => Number.isFinite(value) && commit(value)}
          aria-label={field.label}
        >
          <Input className="np-Input np-Num" />
          {unit}
        </NumberField>
      );
    case "toggle":
      return (
        <Switch className="np-Switch" isSelected={Boolean(field.value)} onChange={commit} aria-label={field.label}>
          <span className="np-Switch-track" aria-hidden="true" />
          {field.value ? "On" : "Off"}
        </Switch>
      );
    case "choice":
      return (
        <Select
          className="np-Select"
          selectedKey={String(field.value)}
          onSelectionChange={(key) => key !== null && commit(String(key))}
          aria-label={field.label}
        >
          <Button className="np-Button np-SelectButton">
            <SelectValue />
            <span aria-hidden="true">▾</span>
          </Button>
          <Popover className="np-Popover">
            <ListBox className="np-ListBox">
              {(field.choices ?? []).map((choice) => (
                <ListBoxItem key={choice.value} id={choice.value} className="np-Option">
                  {choice.label}
                </ListBoxItem>
              ))}
            </ListBox>
          </Popover>
        </Select>
      );
    default:
      return (
        <TextField className="np-Text" value={String(field.value)} onChange={commit} aria-label={field.label}>
          <Input className="np-Input" />
          {unit}
        </TextField>
      );
  }
}

/**
 * One field: its label, its control, its default and reset, and its refusal at it. `inline` puts the
 * label and the help on the left and the control on the right, as the settings show them.
 */
export function FieldRow({ field, inline = false }: { field: FieldSpec; inline?: boolean }) {
  const [refusal, setRefusal] = useState<string | null>(field.refusal ?? null);
  const id = useId();
  useEffect(() => setRefusal(field.refusal ?? null), [field.refusal]);
  const run = (work: () => void | Promise<void>): void => {
    Promise.resolve()
      .then(work)
      .then(() => setRefusal(null))
      .catch((error: unknown) => setRefusal(refusalOf(error)));
  };
  const shownDefault =
    field.default === undefined ? null : `${String(field.default)}${field.unit ? ` ${field.unit}` : ""}`;
  const label = (
    <Label className="np-Label" id={`${id}-label`}>
      {field.label}
      <Mark field={field} />
    </Label>
  );
  const control = (
    <div className="np-FieldControl">
      <Control field={field} commit={(value) => run(() => field.set?.(value))} />
      {field.reset && field.changed && (
        <Button
          className="np-Button np-Quiet"
          onPress={() =>
            store.askFirst({
              title: `Reset ${field.label}?`,
              text: `${field.label} goes back to ${shownDefault ?? "its default"}, and the value set is lost.`,
              action: "Reset",
              run: () => run(() => field.reset?.()),
            })
          }
        >
          Reset<span className="sr-only"> {field.label}</span>
        </Button>
      )}
    </div>
  );
  const notes = (
    <>
      {shownDefault !== null && field.changed && <p className="np-Default">Default {shownDefault}</p>}
      {field.help && (
        <p className="np-Help">
          <Marked text={field.help} ids={field.terms ?? []} />
        </p>
      )}
    </>
  );
  return (
    <div
      className={inline ? "np-Field np-Field-inline" : "np-Field"}
      data-field={field.id}
      data-refused={refusal ? true : undefined}
    >
      {inline ? (
        <>
          <div className="np-FieldText">
            {label}
            {notes}
          </div>
          {control}
        </>
      ) : (
        <>
          {label}
          {control}
          {notes}
        </>
      )}
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
    </div>
  );
}

/** A form's sections, each with its title, then its fields. */
export function FormView({ form, empty }: { form: FormSpec | null; empty: string }) {
  if (!form || form.sections.every((section) => section.fields.length === 0)) {
    return <p className="np-Empty">{empty}</p>;
  }
  return (
    <div className="np-Form">
      {form.sections.map((section, index) => (
        <section key={section.title ?? index} className="np-FormSection" aria-label={section.title}>
          {section.title && <h3 className="np-SubHead">{section.title}</h3>}
          {section.fields.map((field) => (
            <FieldRow key={field.id} field={field} />
          ))}
        </section>
      ))}
    </div>
  );
}
