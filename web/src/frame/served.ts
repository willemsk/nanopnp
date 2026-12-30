// A tool's form as the properties pane draws it: its pane's, or a served tool's, what its plugin's read returns,
// with a function for each value, reset and action, each sent through the tool's write naming the project this page
// laid out. The read's JSON writes an unset member as null; the form holds it as absent, but a field's value. A
// write is followed by one read of the form.

import { useEffect, useState } from "react";
import { commands } from "../platform/commands";
import { server } from "../platform/server";
import { toolbox } from "../platform/tools";
import type { Action, Field, Form, Note, Row, Section, Sending, Table, Tool } from "../workbench-api";
import { refusalOf } from "./FormAction";
import { onceReleased } from "./pointer";
import { onShownAgain, selectItem, takeEntry } from "./selecting";
import { store } from "./store";

/** The topic a change of the significant figures, the number style or the units names, which every form hears. */
export const NUMBERS = "frame:numbers";

type Raw = Record<string, unknown>;

const parts = (value: unknown): Raw[] => (Array.isArray(value) ? (value as Raw[]) : []);

// A served part with its nulls dropped, but those of `keep`.
function present(raw: Raw, keep: readonly string[] = []): Raw {
  return Object.fromEntries(Object.entries(raw).filter(([key, value]) => value !== null || keep.includes(key)));
}

/** A served form made drawable: each value, reset and action sent through the tool's `served.write`. */
function servedForm(raw: unknown, tool: Tool, item: string | null, written: () => void): Form {
  const served = tool.served;
  if (!served) throw new Error(`the tool ${tool.id} is not served`);
  const owner = toolbox.owner(tool.id) ?? tool.id.split(":")[0];
  // A write that answers `{select}` names the item it made, as a variant saved: the tree selects it; one that names
  // `tool` beside it shows that tool's suite and its row under the item.
  // The form is read again once a write is answered, unless the write names one of the tool's topics, whose event
  // reads it again.
  // A file of this computer goes as a part of the write, beside its values.
  const write = async (values: Raw, file?: { file: File; sending?: Sending }): Promise<void> => {
    const all = { root: store.laidOut(), item, tool: tool.id, ...values };
    const { value: answer, topics } =
      file === undefined
        ? await server.send<unknown>(owner, served.write, all)
        : await server.upload<unknown>(owner, served.write, all, { file: file.file }, file.sending);
    if (!topics.some((topic) => tool.topics?.includes(topic))) written();
    const select = (answer as Raw | null)?.select;
    const shows = (answer as Raw | null)?.tool;
    if (typeof select === "string" && select.includes("/")) {
      // The file is written: a tool that cannot be shown leaves the item selected, not the write refused.
      if (typeof shows === "string" && shows !== "") {
        await commands.execute("app:show-tool", { item: select, tool: shows }).catch(() => selectItem(select));
      } else selectItem(select);
    }
  };
  const action = (each: Raw): Action => {
    const id = String(each.id);
    const icon = each.icon === "remove" || each.icon === "delete" ? each.icon : undefined;
    const symbol = each.symbol === "python" || each.symbol === "notebook" ? each.symbol : undefined;
    const held = typeof each.held === "string" ? each.held : undefined;
    const confirm = typeof each.confirm === "string" ? each.confirm : undefined;
    const command = typeof each.command === "string" ? each.command : undefined;
    const args = each.args !== null && typeof each.args === "object" ? (each.args as Raw) : undefined;
    // A field of another item, given by the frame's own command, is drawn as the link a field of the form's item is.
    const there = command === "app:show-field" && typeof args?.path === "string" ? args.path : undefined;
    // So is a setting, by its name.
    const setting = command === "app:settings" && typeof args?.search === "string" ? args.search : undefined;
    const path = typeof each.field === "string" ? each.field : (there ?? setting);
    return {
      id,
      label: String(each.label),
      ...(icon && { icon }),
      ...(symbol && { symbol }),
      ...(each.primary === true && { primary: true }),
      ...(each.beside === true && { beside: true }),
      ...(held && { held }),
      ...(path && { field: path }),
      ...(confirm && { confirm }),
      run: command
        ? async () => {
            await commands.execute(command, args);
          }
        : path
          ? async () => {
              await commands.execute("app:show-field", { item, path });
            }
          : () => write({ action: id }),
    };
  };
  const field = (each: Raw): Field => {
    const { resets, choices, ...rest } = present(each, ["value"]);
    const id = String(rest.id);
    return {
      ...(rest as unknown as Field),
      value: (rest.value ?? null) as Field["value"],
      ...(Array.isArray(choices)
        ? { choices: parts(choices).map((choice) => present(choice)) as Field["choices"] }
        : {}),
      set: (value) => write({ field: id, value }),
      ...(rest.kind === "file"
        ? { send: (file: File, sending?: Sending) => write({ field: id }, { file, sending }) }
        : {}),
      ...(resets === true ? { reset: () => write({ field: id, reset: true }) } : {}),
    };
  };
  const note = (each: Raw): Note => ({
    ...(present(each) as unknown as Note),
    lines: parts(each.lines) as unknown as string[],
    ...(Array.isArray(each.detail) && { detail: each.detail.map(String) }),
    actions: parts(each.actions).map(action),
  });
  const row = (each: Raw): Row => ({
    ...(present(each) as unknown as Row),
    fields: parts(each.fields).map(field),
    ...(each.shown !== null && typeof each.shown === "object" && { shown: field(each.shown as Raw) }),
    actions: parts(each.actions).map(action),
  });
  const table = (each: Raw): Table => ({
    ...(present(each) as unknown as Table),
    rows: parts(each.rows).map(row),
    ...(each.next !== null && typeof each.next === "object" && { next: action(each.next as Raw) }),
  });
  const section = (each: Raw): Section => ({
    ...(present(each) as unknown as Section),
    notes: parts(each.notes).map(note),
    fields: parts(each.fields).map(field),
    tables: parts(each.tables).map(table),
    actions: parts(each.actions).map(action),
  });
  return { sections: parts((raw as Raw | null)?.sections).map(section) };
}

/** A tool's form for an item, as it was last read, or why its read was refused; null while the first read runs. */
export interface ToolForm {
  form: Form | null;
  refusal: string | null;
}

/**
 * The form of `tool` for `item`: its pane's at once where it gives one, else read, and read again after the
 * host's own write, on each of the tool's `topics` and on a change of how numbers are shown. A form read again
 * replaces the one shown only once it is in and no pointer is down, so that it moves no control between a press and
 * its release.
 */
export function useToolForm(tool: Tool, item: string | null): ToolForm | null {
  const [revision, setRevision] = useState(0);
  const [found, setFound] = useState<(ToolForm & { of: string }) | null>(null);
  const of = `${tool.id}\n${item ?? ""}`;
  const immediate = tool.served ? undefined : tool.pane?.(item);
  const reads = tool.served !== undefined || immediate instanceof Promise;
  useEffect(() => {
    const again = (): void => setRevision((n) => n + 1);
    const stops = [...(tool.topics ?? []), NUMBERS].map((topic) => server.on(topic, again));
    return () => {
      for (const stop of stops) stop();
    };
  }, [tool]);
  // The tool's `shown` hears of each item and tool the pane shows, so that views the tools share follow it, and of
  // the queue's entry whose line showed it (`app:show-tool`), even where the tool was shown already.
  useEffect(() => {
    const shown = tool.served?.shown;
    if (shown === undefined || item === null) return;
    const send = (): void => {
      const entry = takeEntry(item, tool.id);
      void server
        .write(toolbox.owner(tool.id) ?? tool.id.split(":")[0], shown, {
          root: store.laidOut(),
          item,
          tool: tool.id,
          ...(entry !== undefined && { entry }),
        })
        .catch(() => undefined);
    };
    send();
    return onShownAgain((again, at) => {
      if (again === tool && at === item) send();
    });
  }, [tool, item]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a form is read again on its revision alone
  useEffect(() => {
    if (!reads) return;
    let live = true;
    let drop = (): void => undefined;
    // The first form of a tool and item is drawn at once: nothing of it stands to be pressed.
    const show = (read: ToolForm): void => {
      if (!live) return;
      const change = (): void => setFound({ of, ...read });
      if (found?.of === of) drop = onceReleased(change);
      else change();
    };
    const again = (): void => setRevision((n) => n + 1);
    const served = tool.served;
    const reading: Promise<Form> = served
      ? server
          .read<unknown>(
            toolbox.owner(tool.id) ?? tool.id.split(":")[0],
            served.read,
            item === null ? { tool: tool.id } : { item, tool: tool.id },
          )
          .then((raw) => servedForm(raw, tool, item, again))
      : Promise.resolve(tool.pane?.(item) ?? { sections: [] });
    reading.then(
      (form) => show({ form, refusal: null }),
      (error: unknown) => show({ form: null, refusal: refusalOf(error) }),
    );
    return () => {
      live = false;
      drop();
    };
  }, [of, revision, reads]);
  if (!reads) return { form: (immediate as Form | undefined) ?? null, refusal: null };
  return found !== null && found.of === of ? found : null;
}
