// The one form: every value a plugin or the frame shows, drawn by the host with its label, its unit, its
// default, its changed mark, its reset and its refusal; a field held with its reason, a hint under its box and
// a value set aside; a section's notes, tables of rows and actions.

import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { Button, Label } from "react-aria-components";
import { commands } from "../platform/commands";
import type { Field as FieldSpec, Form as FormSpec, Section } from "../workbench-api";
import { Actions, IconButton, refusalOf } from "./FormAction";
import { Control, FileControl, shownNumber } from "./FormControl";
import { FormNoteView } from "./FormNote";
import { FormTableView } from "./FormTable";
import { Info } from "./Info";
import { Icon } from "./icons";
import { Sentence } from "./Math";
import { onceReleased } from "./pointer";
import { useFrame } from "./store";
import { Marked } from "./Term";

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

/** Where the documentation's pages stand, which a term's page is a part of: the site's root has none of them. */
const DOCUMENTATION = "https://nanopnp.readthedocs.io/en/latest/";

/** Whether a field has anything to say behind the (i) symbol: its help, or the term that its label names. */
export const explained = (field: FieldSpec): boolean => Boolean(field.help || field.term);

/**
 * The (i) symbol by a field's name: its help, then the glossary's term that the label names over its meaning, and a
 * link to the documentation's page on it.
 */
export function Explanation({ field, id }: { field: FieldSpec; id: string }) {
  const { glossary } = useFrame();
  const term = glossary.find((each) => each.id === field.term);
  // The term itself is no marker over its own meaning; the other words are marked where they first stand.
  const others = (field.terms ?? []).filter((each) => each !== field.term);
  return (
    <Info name={field.label} id={id}>
      {field.help && (
        <span className="np-InfoPart">
          <Marked text={field.help} ids={others} />
        </span>
      )}
      {term && (
        <span className="np-InfoPart" data-meaning={term.id}>
          <span className="np-InfoTerm">{term.name}</span>
          <br />
          <Marked text={term.meaning} ids={field.help ? [] : others} />
        </span>
      )}
      {term?.page && (
        <a className="np-Link np-InfoMore" href={`${DOCUMENTATION}${term.page}`} target="_blank" rel="noreferrer">
          Read more<span className="sr-only"> about {term.name.toLowerCase()}, in a new tab</span>
        </a>
      )}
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
      explained(field) && helpId,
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
  const about = explained(field) && explainedBy === undefined && <Explanation field={field} id={helpId} />;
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
