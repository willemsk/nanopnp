// What the assistant said, drawn from its blocks: text nodes and the page's own elements alone, so that no link, image
// or HTML of a model's is ever drawn. A number that the workbench wrote opens what it was read from; any other carries
// a mark that says that it is not from the project (FR-57; RUL-P15.1-9).

import { Fragment, memo, type ReactNode } from "react";
import { Button, Dialog, DialogTrigger, Popover } from "react-aria-components";
import { commands } from "../../platform/commands";
import { notices } from "../../platform/notices";
import { reasonOf } from "../../platform/words";
import { Icon } from "../icons";
import type { Part, Source } from "./held";
import { type Block, blocks, type Inline, type Item } from "./markdown";

/** Run a command that a link of the column leads to, and say in a notice why it cannot. */
export function go(command: string, args: Record<string, unknown> = {}): void {
  void commands.execute(command, args).catch((error: unknown) => notices.notify("frame", reasonOf(error)));
}

/** The study and the folder's name of a run, `runs/<study>/<folder>`. */
function runOf(run: string): [string, string] {
  const [folder, study] = run.split("/").reverse();
  return [study ?? run, folder];
}

/** The study of a sweep's folder, `sweeps/<study>`. */
const studyOf = (sweep: string): string => sweep.split("/")[1] ?? sweep;

/** Show a sweep's points in its study. */
export const showSweep = (study: string): void => go("app:show-tool", { item: `study/${study}`, tool: "study:runs" });

/** What a source is called, and what holds it: `Run`, `tube-100mV, ff60e7e99772`. */
function held({ kind, names, path }: Source): [string, string][] {
  if (kind === "run")
    return names.map((run) => {
      const [study, folder] = runOf(run);
      return ["Run", `${study}, ${folder}`];
    });
  if (kind === "sweep") return names.map((sweep) => ["Sweep", studyOf(sweep)]);
  if (kind === "results") return [["Results", path ?? ""]];
  const [of, name] = names[0].split("/");
  return [[of === "study" ? "Study" : `${of.charAt(0).toUpperCase()}${of.slice(1)} model`, name ?? names[0]]];
}

/** What leads to a source: each run of a comparison has its own, two of one study by their folders too. */
function ways({ kind, names, path }: Source): [string, () => void][] {
  if (kind === "run") {
    const studies = new Set(names.map((run) => runOf(run)[0]));
    return names.map((run) => {
      const [study, folder] = runOf(run);
      const which = studies.size === names.length ? study : `${study}, ${folder}`;
      return [names.length === 1 ? "Open run" : `Open run of ${which}`, () => go("analysis:show-run", { run })];
    });
  }
  if (kind === "sweep") return names.map((sweep) => ["Open sweep", () => showSweep(studyOf(sweep))]);
  if (kind === "results") return [["Open Analysis", () => go("app:suite-analysis")]];
  return [["Show value", () => go("app:show-field", { item: names[0], path })]];
}

/** A number that the workbench wrote: a press shows it with every figure, and what leads to where it was read. */
function Linked({ part, of }: { part: Part; of: Source }) {
  const name = part.name ?? "Value";
  return (
    <>
      <DialogTrigger>
        <Button className="np-Linked" data-linked={part.text}>
          {part.shown}
        </Button>
        <Popover className="np-Popover np-LinkedBox" placement="bottom start">
          <Dialog className="np-LinkedDialog" aria-label={name}>
            {({ close }) => (
              <>
                <dl>
                  <dt>{name}</dt>
                  <dd className="np-Num">{part.stored}</dd>
                  {held(of).map(([what, holder]) => (
                    <Fragment key={holder}>
                      <dt>{what}</dt>
                      <dd>{holder}</dd>
                    </Fragment>
                  ))}
                </dl>
                {part.changed && <p>The value in the project has changed since.</p>}
                <div className="np-LinkedWays">
                  {ways(of).map(([label, lead]) => (
                    <Button
                      key={label}
                      className="np-Link"
                      onPress={() => {
                        close();
                        lead();
                      }}
                    >
                      {label}
                    </Button>
                  ))}
                </div>
              </>
            )}
          </Dialog>
        </Popover>
      </DialogTrigger>
      {part.changed && <span className="np-Since"> (changed since)</span>}
    </>
  );
}

const Marked = ({ text }: { text: string }) => (
  <span className="np-Marked" title="Written by the model, not read from a run or a setting.">
    {text}
    <span aria-hidden="true">?</span>
    <span className="sr-only"> (not from a run or a setting)</span>
  </span>
);

const TAGS = { strong: "strong", em: "em", code: "code" } as const;

/** The pieces of a line. */
function Pieces({ of }: { of: Inline[] }): ReactNode {
  return of.map((piece, index) => {
    // biome-ignore-start lint/suspicious/noArrayIndexKey: the pieces of one text that never changes, in their order
    if (typeof piece === "string") return <Fragment key={index}>{piece}</Fragment>;
    if ("mark" in piece) {
      const Tag = TAGS[piece.mark];
      return (
        <Tag key={index}>
          <Pieces of={piece.of} />
        </Tag>
      );
    }
    return piece.kind === "linked" && piece.of !== null ? (
      <Linked key={index} part={piece} of={piece.of} />
    ) : (
      <Marked key={index} text={piece.text} />
    );
    // biome-ignore-end lint/suspicious/noArrayIndexKey: as above
  });
}

const Items = ({ items }: { items: Item[] }) => (
  <ul>
    {items.map((item, index) => (
      // biome-ignore lint/suspicious/noArrayIndexKey: the items of one text that never changes, in their order
      <li key={index}>
        <Pieces of={item.of} />
        {item.under !== null && <Items items={item.under} />}
      </li>
    ))}
  </ul>
);

function Drawn({ block }: { block: Block }) {
  switch (block.kind) {
    case "paragraph":
      return (
        <p>
          <Pieces of={block.of} />
        </p>
      );
    // The column's own heads name its parts, so a head of a text stands as a bold line.
    case "heading":
      return (
        <p className="np-SaidHead">
          <Pieces of={block.of} />
        </p>
      );
    case "code":
      return (
        // biome-ignore lint/a11y/noNoninteractiveTabindex: a box that scrolls is reached by the keys
        <pre tabIndex={0}>
          <Pieces of={block.of} />
        </pre>
      );
    case "list":
      return <Items items={block.items} />;
    case "quote":
      return (
        <blockquote>
          <Blocks of={block.of} />
        </blockquote>
      );
    case "table": {
      const { align } = block;
      // biome-ignore-start lint/suspicious/noArrayIndexKey: a table of one text that never changes
      return (
        // biome-ignore lint/a11y/noNoninteractiveTabindex: a box that scrolls is reached by the keys
        <div className="np-SaidTable" tabIndex={0}>
          <table>
            <thead>
              <tr>
                {block.head.map((cell, place) => (
                  <th key={place} scope="col" data-align={align[place] ?? undefined}>
                    <Pieces of={cell} />
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {block.rows.map((row, at) => (
                <tr key={at}>
                  {row.map((cell, place) => (
                    <td key={place} data-align={align[place] ?? undefined}>
                      <Pieces of={cell} />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
      // biome-ignore-end lint/suspicious/noArrayIndexKey: as above
    }
  }
}

const Blocks = ({ of }: { of: Block[] }) =>
  // biome-ignore lint/suspicious/noArrayIndexKey: the blocks of one text that never changes, in their order
  of.map((block, index) => <Drawn key={index} block={block} />);

/** How many numbers of an answer the model wrote itself, in a sentence; null for none. */
function counted(parts: Part[]): string | null {
  const marked = parts.filter(({ kind }) => kind === "marked").length;
  if (marked === 0) return null;
  if (marked > 1 && !parts.some(({ kind }) => kind === "linked"))
    return `All ${marked} numbers were written by the model, not read from a run or a setting. Check them before you use them.`;
  if (marked === 1)
    return "1 number was written by the model, not read from a run or a setting. Check it before you use it.";
  return `${marked} numbers were written by the model, not read from a run or a setting. Check them before you use them.`;
}

/** One answer of the assistant's, drawn again only as its parts change, and not at each letter that the user types. */
export const Said = memo(function Said({ parts }: { parts: Part[] }) {
  const count = counted(parts);
  return (
    <div className="np-SaidText">
      <Blocks of={blocks(parts)} />
      {count !== null && (
        <p className="np-SaidCount">
          <Icon name="warning" size={14} />
          <span>{count}</span>
        </p>
      )}
    </div>
  );
});
