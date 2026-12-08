// A form's table: one box of shaded rows under its columns' heads. A row holds its label and its sentences, its
// own fields and its actions; a row that is a toggle draws its label as a button, pressed where the row stands
// for what is picked, that runs its first action.

import type { CSSProperties } from "react";
import { ToggleButton } from "react-aria-components";
import type { Row, Table } from "../workbench-api";
import { Actions, FieldRow, runAction } from "./Form";
import { Sentence } from "./Math";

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

function TableRowView({ row }: { row: Row }) {
  const rest = row.pressed === undefined ? (row.actions ?? []) : (row.actions ?? []).slice(1);
  return (
    <li className="np-TableRow" data-row={row.id} data-pressed={row.pressed === true || undefined}>
      <div className="np-TableCell np-TableFirst">
        <RowLabel row={row} />
        {(row.lines ?? []).map((line, index) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: a row's sentences are its own, in their order
          <p key={index} className="np-TableLine">
            <Sentence text={line} />
          </p>
        ))}
      </div>
      {row.fields.map((field) => (
        <div key={field.id} className="np-TableCell">
          <FieldRow field={field} compact />
        </div>
      ))}
      {rest.length > 0 && (
        <div className="np-TableCell np-TableActions">
          <Actions actions={rest} label={row.label.replaceAll("$", "")} />
        </div>
      )}
    </li>
  );
}

/** One table of a form's section. */
export function FormTableView({ table }: { table: Table }) {
  const columns = Math.max(1, table.columns.length);
  return (
    <div className="np-FormTable" data-table={table.id}>
      {table.title && <h4 className="np-TableTitle">{table.title}</h4>}
      {table.rows.length === 0 ? (
        <p className="np-Empty">{table.empty ?? "None."}</p>
      ) : (
        <div className="np-TableBox" style={{ "--np-columns": columns } as CSSProperties}>
          {table.columns.length > 0 && (
            <div className="np-TableHeads" aria-hidden="true">
              {table.columns.map((column) => (
                <span key={column} className="np-TableHead">
                  {column}
                </span>
              ))}
            </div>
          )}
          <ul className="np-TableRows" aria-label={table.title ?? table.columns.join(", ")}>
            {table.rows.map((row) => (
              <TableRowView key={row.id} row={row} />
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
