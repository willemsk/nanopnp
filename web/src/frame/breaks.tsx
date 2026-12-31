// Where a name or a path breaks over two lines: after a slash, a hyphen or an underscore, and in no word of it. A date
// and time breaks after its `T` alone, and in a tree too narrow for that also before its offset (`frame.css`).

import { Fragment, type ReactNode } from "react";

/** After any hyphen or underscore, as a model's name breaks. */
export const NAME_BREAKS = /(?<=[_-])(?=[^\s_-])/;

/** In a sentence: after a path's slash or an underscore, not in a unit such as m/s; a hyphen between letters breaks of itself. */
const SENTENCE_BREAKS = /(?<=[\w.]{2}\/)(?=[\w.]{2})|(?<=_)(?=[^\s_])/;

/** A date and time in ISO form, to the second and with its offset, as the server writes a run's. */
const TIME = /(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d)/;

/** The length of the clock's part of one, before its offset. */
const CLOCK = "17:08:24".length;

function split(text: string, breaks: RegExp): ReactNode {
  const parts = text.split(breaks);
  if (parts.length === 1) return text;
  return parts.map((part, at) => (
    // biome-ignore lint/suspicious/noArrayIndexKey: a text's parts are its own, in their order
    <Fragment key={at}>
      {at > 0 && <wbr />}
      {part}
    </Fragment>
  ));
}

/** A text whose dates and times each break after the `T` and nowhere else, `rest` drawing what stands between them. */
export function timed(text: string, rest: (part: string) => ReactNode = (part) => part): ReactNode {
  const parts = text.split(TIME);
  if (parts.length === 1) return rest(text);
  return parts.map((part, at) => {
    // Split at its one group, the text holds a date and time at each odd place.
    const [date, time] = part.split("T");
    return (
      // biome-ignore lint/suspicious/noArrayIndexKey: a text's parts are its own, in their order
      <Fragment key={at}>
        {at % 2 === 0 ? (
          rest(part)
        ) : (
          <span className="np-Time">
            <span>{date}T</span>
            <wbr />
            <span>
              {time?.slice(0, CLOCK)}
              <wbr className="np-TimeOffset" />
              {time?.slice(CLOCK)}
            </span>
          </span>
        )}
      </Fragment>
    );
  });
}

/**
 * A text's words and its formulas between `$` signs, in turn: words at each even place, a formula at each odd one. A
 * last `$` that no other one ends is a sign, not the start of a formula, and stays in the words.
 */
export function mathParts(text: string): string[] {
  const parts = text.split("$");
  return parts.length % 2 === 1 ? parts : [...parts.slice(0, -2), `${parts.at(-2)}$${parts.at(-1)}`];
}

/** A text that may break at `breaks`, as at a space, and in a date and time after its `T` alone. */
export function broken(text: string, breaks: RegExp = SENTENCE_BREAKS): ReactNode {
  return timed(text, (part) => split(part, breaks));
}
