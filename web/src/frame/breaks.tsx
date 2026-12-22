// Where a name or a path breaks over two lines: after a slash, a hyphen or an underscore, and in no word of it.

import { Fragment, type ReactNode } from "react";

/** After any hyphen or underscore, as a model's name breaks. */
export const NAME_BREAKS = /(?<=[_-])(?=[^\s_-])/;

/** In a sentence: after a path's slash or an underscore, not in a unit such as m/s; a hyphen between letters breaks of itself. */
const SENTENCE_BREAKS = /(?<=[\w.]{2}\/)(?=[\w.]{2})|(?<=_)(?=[^\s_])/;

/** A text that may break at `breaks`, as at a space. */
export function broken(text: string, breaks: RegExp = SENTENCE_BREAKS): ReactNode {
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
