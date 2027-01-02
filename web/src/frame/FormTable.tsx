// A form's table: one box of shaded rows. A row holds its label and its sentences, its own fields and its
// actions; a row that is a toggle draws its label as a button, pressed where the row stands for what is picked,
// that runs its first action. A row's sentences take the table's width. A table whose rows hold one field or
// none stands under its columns' heads. In a table whose rows hold two fields or more, a row is a small form of
// its own: its label beside its first field, then its other fields, each named by its column's head, or by its own
// label where the table has no column for it, and its actions, on a line that wraps. A table that folds has its title as a button that folds its rows away, which stay
// in the page, hidden, so that a link to a field finds them and unfolds the table. A run of rows of one group stands
// under a header that folds them the same way, and a link to a field among them unfolds the group (WB-106). A row that
// folds is one line, whose chevron opens its fields under it as a section draws them (WB-163). A row whose one field is
// a list of values has its box under its name, as wide as the row (WB-120).

import { type CSSProperties, type ReactNode, useId, useLayoutEffect, useRef, useState } from "react";
import { Button, ToggleButton, Tooltip, TooltipTrigger } from "react-aria-components";
import { inWords, isNumber } from "../platform/words";
import type { Action, Field, Row, Table } from "../workbench-api";
import { Explanation, explained, FieldRow } from "./Form";
import { Actions, ran, runAction } from "./FormAction";
import { Icon } from "./icons";
import { Sentence } from "./Math";

/** One of a row's further fields: its name, with its (i) symbol where it has help, then its box. */
function TablePart({ name, field }: { name: string; field: Field }) {
  const id = useId();
  const key = (
    <span className="np-TableKey" aria-hidden="true">
      {name}
    </span>
  );
  return (
    <div className={field.lists ? "np-TablePart np-ListBox np-ListPart" : "np-TablePart"}>
      {explained(field) ? (
        <div className="np-LabelLine">
          {key}
          <Explanation field={field} id={id} />
        </div>
      ) : (
        key
      )}
      <FieldRow field={field} compact explainedBy={id} />
    </div>
  );
}

function RowLabel({ row }: { row: Row }) {
  const [first] = row.actions ?? [];
  if (row.pressed === undefined || first === undefined) {
    return (
      <span className="np-TableLabel">
        <Sentence text={row.label} />
      </span>
    );
  }
  return (
    <ToggleButton
      className="np-TableLabel np-TableToggle"
      isSelected={row.pressed}
      onChange={() => runAction(first)}
      aria-label={row.label.replaceAll("$", "")}
    >
      <Sentence text={row.label} />
    </ToggleButton>
  );
}

/** A row's actions, less the first where its label is a toggle that runs it. */
const restOf = (row: Row) => (row.pressed === undefined ? (row.actions ?? []) : (row.actions ?? []).slice(1));

/** A row whose one field is a list of values: its name, its (i) and its actions on one line, over a box of its width. */
function ListRow({
  row,
  field,
  rest,
  marks,
  held,
  lines,
}: {
  row: Row;
  field: Field;
  rest: Action[];
  marks: Record<string, unknown>;
  held: ReactNode;
  lines: ReactNode;
}) {
  const id = useId();
  return (
    <li className="np-TableRow" {...marks}>
      <div className="np-TableCell np-TableSpan np-ListLine">
        <div className="np-LabelLine">
          <RowLabel row={row} />
          {explained(field) && <Explanation field={field} id={id} />}
        </div>
        <Actions actions={rest} label={row.label.replaceAll("$", "")} />
      </div>
      <div className="np-TableCell np-TableSpan np-ListBox">
        <FieldRow field={field} compact explainedBy={id} />
      </div>
      {held}
      {lines}
    </li>
  );
}

// One of a row's lines; one that is a number alone is set in the numbers' face.
function TableLine({ text }: { text: string }) {
  return (
    <p className={isNumber(text) ? "np-TableLine np-Num" : "np-TableLine"}>
      <Sentence text={text} />
    </p>
  );
}

function TableRowView({
  row,
  columns,
  stacked,
  acted,
  quiet,
}: {
  row: Row;
  columns: string[];
  stacked: boolean;
  acted: boolean;
  quiet: boolean;
}) {
  const rest = restOf(row);
  const named = row.label.replaceAll("$", "");
  const lines = (row.lines ?? []).length > 0 && (
    <div className="np-TableCell np-TableSpan np-TableLines">
      {(row.lines ?? []).map((line, index) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: a row's sentences are its own, in their order
        <TableLine key={index} text={line} />
      ))}
    </div>
  );
  // Why the row's fields are held, each reason once, across the row's width; none where the section's note says it.
  const reasons = quiet
    ? []
    : [...new Set(row.fields.map((field) => field.held).filter((held): held is string => Boolean(held)))];
  const held = reasons.length > 0 && (
    <div className="np-TableCell np-TableSpan" aria-hidden="true">
      {reasons.map((reason) => (
        <p key={reason} className="np-Held">
          {reason}
        </p>
      ))}
    </div>
  );
  const marks = { "data-row": row.id, "data-pressed": row.pressed === true || undefined };
  const list = !stacked && row.fields.length === 1 && row.fields[0].lists ? row.fields[0] : null;
  if (list !== null) return <ListRow row={row} field={list} rest={rest} marks={marks} held={held} lines={lines} />;
  if (stacked) {
    const [first, ...others] = row.fields;
    return (
      <li className="np-TableRow np-TableStack" {...marks} data-toggle={row.pressed !== undefined || undefined}>
        <div className="np-TableCell np-TableFirst">
          <RowLabel row={row} />
        </div>
        <div className="np-TableCell">{first && <FieldRow field={first} compact />}</div>
        {acted && (
          <div className="np-TableCell np-TableActions">
            <Actions actions={rest} label={named} />
          </div>
        )}
        {lines}
        {others.length > 0 && (
          <div className="np-TableSpan np-TableMore">
            {others.map((field, index) => {
              const head = columns[index + 2];
              // Rows whose fields differ share no column: a reader hears the field's label with its row's.
              const read = head === undefined ? { ...field, label: `${field.label}, ${named}` } : field;
              return <TablePart key={field.id} name={head ?? field.label} field={read} />;
            })}
          </div>
        )}
        {held}
      </li>
    );
  }
  return (
    <li className="np-TableRow" {...marks} data-toggle={row.pressed !== undefined || undefined}>
      <div className="np-TableCell np-TableFirst">
        <RowLabel row={row} />
      </div>
      {row.fields.map((field) => (
        <div key={field.id} className="np-TableCell">
          <FieldRow field={field} compact />
        </div>
      ))}
      {acted && (
        <div className="np-TableCell np-TableActions">
          <Actions actions={rest} label={named} />
        </div>
      )}
      {held}
      {lines}
    </li>
  );
}

/**
 * A row of one line that opens in place: its switch, its swatch, its label with its lines and the chevron that shows
 * its fields under it, then its actions, which would take the label's room in the line. A field's link finds the
 * fields, which stay in the page, and opens the row.
 */
function FoldingRow({ row, open, turn, quiet }: { row: Row; open: boolean; turn: () => void; quiet: boolean }) {
  const id = useId();
  const named = row.label.replaceAll("$", "");
  const settings = `Settings of ${named}`;
  // A held reason is said once a row, at its first field.
  const said = new Set<string>();
  const repeated = (held: string | undefined): boolean => {
    if (!held || quiet || said.has(held)) return true;
    said.add(held);
    return false;
  };
  // In words, since the row has room for them under its fields; its reason is quiet where a field said it.
  const actions = restOf(row).map((action) => ({ ...action, icon: undefined }));
  return (
    <li
      className="np-TableRow np-TableFolds"
      data-row={row.id}
      data-pressed={row.pressed === true || undefined}
      data-folded={open ? undefined : true}
      data-off={row.shown?.value === false || undefined}
    >
      <div className="np-FoldLine">
        {row.shown && <FieldRow field={row.shown} compact />}
        {row.swatch && (
          <span className="np-RowSwatch" data-swatch aria-hidden="true">
            {row.swatch.map((colour, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a swatch's stripes are its own, in their order
              <span key={index} className="np-RowStripe" style={{ background: colour }} />
            ))}
          </span>
        )}
        <div className="np-FoldText">
          <RowLabel row={row} />
          {(row.lines ?? []).map((line, index) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: a row's sentences are its own, in their order
            <TableLine key={index} text={line} />
          ))}
        </div>
        <TooltipTrigger delay={300}>
          <Button
            className="np-Button np-Quiet np-IconButton"
            aria-expanded={open}
            aria-controls={id}
            data-expanded={open || undefined}
            data-fold
            onPress={turn}
          >
            <span className="np-Chevron" aria-hidden="true">
              <Icon name="chevron" size={14} />
            </span>
            <span className="sr-only">{settings}</span>
          </Button>
          <Tooltip className="np-Tooltip" offset={4}>
            {settings}
          </Tooltip>
        </TooltipTrigger>
      </div>
      {/* biome-ignore lint/a11y/useSemanticElements: a fieldset would draw its own box round the row's fields */}
      <div className="np-FoldBody" role="group" aria-label={named} id={id} hidden={!open}>
        {row.fields.map((field) => (
          <FieldRow key={field.id} field={field} repeated={repeated(field.held)} />
        ))}
        <Actions
          actions={actions}
          label={named}
          quiet={new Set(actions.filter(({ held }) => repeated(held)).map(({ id }) => id))}
        />
      </div>
    </li>
  );
}

/**
 * The table's folding rows that are open, by their ids, and the function that turns one. A read leaves them as they
 * are. A row that an action of this page added opens, and one that an action of its own took away hands no state to
 * the row that takes its id, since the rows of a list are named by their places.
 */
function useOpenRows(table: Table): [ReadonlySet<string>, (id: string) => void] {
  const [open, setOpen] = useState<ReadonlySet<string>>(new Set());
  const last = useRef(table.rows);
  // The actions already accounted for: a row read after a later one is that action's.
  const heard = useRef(ran.ended);
  useLayoutEffect(() => {
    const [before, rows] = [last.current, table.rows];
    last.current = rows;
    const had = new Set(before.map((row) => row.id));
    if (rows.length === before.length && rows.every((row) => had.has(row.id))) {
      heard.current = ran.ended;
      return;
    }
    const own = ran.started > heard.current;
    heard.current = ran.started;
    const taken =
      own && rows.length === before.length - 1
        ? before.findIndex((row) => row.actions?.some((action) => action.id === ran.last))
        : -1;
    const left = taken < 0 ? rows.map((row) => row.id) : before.toSpliced(taken, 1).map((row) => row.id);
    setOpen(
      (now) =>
        new Set(rows.filter((row, at) => now.has(left[at] ?? "") || (own && !had.has(row.id))).map((row) => row.id)),
    );
  }, [table.rows]);
  const turn = (id: string): void =>
    setOpen((now) => {
      const next = new Set(now);
      if (!next.delete(id)) next.add(id);
      return next;
    });
  return [open, turn];
}

/** The table's rows in runs: each run of rows of one group together, a row in none a run of its own. */
function runsOf(rows: Row[]): { group: string | null; rows: Row[] }[] {
  const runs: { group: string | null; rows: Row[] }[] = [];
  for (const row of rows) {
    const group = row.group ?? null;
    const last = runs[runs.length - 1];
    if (group !== null && last !== undefined && last.group === group) last.rows.push(row);
    else runs.push({ group, rows: [row] });
  }
  return runs;
}

/** A run of one group's rows under its header, a button that folds them away and shows them again. */
function GroupRun({
  group,
  rows,
  shut,
  fold,
  children,
}: {
  group: string;
  rows: Row[];
  shut: boolean;
  fold: () => void;
  children: ReactNode;
}) {
  return (
    <li className="np-TableGroup" data-group={group} data-folded={shut || undefined}>
      <div className="np-TableGroupHead">
        <Button
          className="np-TableFold np-TableGroupFold"
          aria-expanded={!shut}
          data-expanded={!shut || undefined}
          data-fold
          onPress={fold}
        >
          <span className="np-Chevron" aria-hidden="true">
            <Icon name="chevron" size={14} />
          </span>
          {group}
          {shut && <span className="np-TableCount">{rows.length}</span>}
        </Button>
      </div>
      <ul className="np-TableRows" aria-label={group} hidden={shut}>
        {children}
      </ul>
    </li>
  );
}

/**
 * One table of a form's section; its title is left out where the section's says the same. `quiet` keeps its rows'
 * held reasons for a reader alone, as a folding section's note says why.
 */
export function FormTableView({ table, section, quiet = false }: { table: Table; section?: string; quiet?: boolean }) {
  // A folding row lays out its own line, so it asks for no column.
  const celled = table.rows.filter((row) => !row.folds);
  const stacked = celled.some((row) => row.fields.length > 1);
  const acted = celled.some((row) => restOf(row).length > 0);
  const [opened, turn] = useOpenRows(table);
  // A row of several fields: its label, then its first field at that field's own width, then its actions.
  // A column of boxes never narrows below its widest box's own minimum, a number of seven figures, and the labels'
  // column beside it below its longest word; the table scrolls sideways where the pane is narrower (WB-120).
  const boxed = (index: number) =>
    index > 0 && celled.some((row) => ["number", "text"].includes(row.fields[index - 1]?.kind ?? ""));
  const boxes = !stacked && table.columns.some((_, index) => boxed(index));
  const tracks = stacked
    ? ["minmax(4em, 1fr)", "auto"]
    : table.columns.map((_, index) =>
        boxed(index) || (boxes && index === 0) ? "minmax(min-content, 1fr)" : "minmax(0, 1fr)",
      );
  if (tracks.length === 0) tracks.push("minmax(0, 1fr)");
  if (acted) tracks.push("max-content");
  const titled = table.title && table.title.toLowerCase() !== section?.toLowerCase();
  const [open, setOpen] = useState(!table.folded);
  // The groups folded, each by its name; every group opens unfolded.
  const [shut, setShut] = useState<ReadonlySet<string>>(new Set());
  const foldGroup = (group: string) =>
    setShut((now) => {
      const next = new Set(now);
      if (next.has(group)) next.delete(group);
      else next.add(group);
      return next;
    });
  const folds = Boolean(table.folds && table.title);
  const shown = open || !folds;
  const title = folds ? (
    <h4 className="np-TableTitle">
      <Button
        className="np-TableFold"
        aria-expanded={shown}
        data-expanded={shown || undefined}
        data-fold
        onPress={() => setOpen(!open)}
      >
        <span className="np-Chevron" aria-hidden="true">
          <Icon name="chevron" size={14} />
        </span>
        {table.title}
        {!shown && <span className="np-TableCount">{table.rows.length}</span>}
      </Button>
    </h4>
  ) : (
    titled && <h4 className="np-TableTitle">{table.title}</h4>
  );
  return (
    <div
      className="np-FormTable"
      data-table={table.id}
      data-stacked={stacked || undefined}
      data-folded={shown ? undefined : true}
    >
      {title}
      {table.rows.length === 0 ? (
        <div className="np-TableEmpty" hidden={!shown}>
          <p className="np-Empty">{table.empty ?? "None."}</p>
          {table.next && <Actions actions={[table.next]} />}
        </div>
      ) : (
        <div
          className="np-TableBox"
          data-boxes={boxes || undefined}
          hidden={!shown}
          style={{ "--np-tracks": tracks.join(" ") } as CSSProperties}
        >
          {!stacked && table.columns.length > 0 && (
            <div className="np-TableHeads" aria-hidden="true">
              {table.columns.map((column) => (
                <span key={column} className="np-TableHead">
                  {column}
                </span>
              ))}
              {acted && <span className="np-TableHead" />}
            </div>
          )}
          <ul className="np-TableRows" aria-label={table.title ?? inWords(table.columns)}>
            {runsOf(table.rows).map((run) => {
              const views = run.rows.map((row) =>
                row.folds ? (
                  <FoldingRow
                    key={row.id}
                    row={row}
                    open={opened.has(row.id)}
                    turn={() => turn(row.id)}
                    quiet={quiet}
                  />
                ) : (
                  <TableRowView
                    key={row.id}
                    row={row}
                    columns={table.columns}
                    stacked={stacked}
                    acted={acted}
                    quiet={quiet}
                  />
                ),
              );
              if (run.group === null) return views;
              const group = run.group;
              return (
                <GroupRun
                  key={`group:${run.rows[0]?.id ?? group}`}
                  group={group}
                  rows={run.rows}
                  shut={shut.has(group)}
                  fold={() => foldGroup(group)}
                >
                  {views}
                </GroupRun>
              );
            })}
          </ul>
        </div>
      )}
    </div>
  );
}
