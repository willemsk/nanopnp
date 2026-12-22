// Where a name or a path breaks over two lines: after a slash, a hyphen or an underscore, and in no word of it.

import { Fragment, type ReactNode } from "react";

/** A text whose paths and names may break after `/`, `-` and `_`, as at a space. */
export function broken(text: string): ReactNode {
  const parts = text.split(/(?<=[/_-])(?=[^\s/_-])/);
  if (parts.length === 1) return text;
  return parts.map((part, at) => (
    // biome-ignore lint/suspicious/noArrayIndexKey: a text's parts are its own, in their order
    <Fragment key={at}>
      {at > 0 && <wbr />}
      {part}
    </Fragment>
  ));
}
