// A button that waits for what it runs. React Aria says such a button's name through a node of its own that points at
// the button and stays for 7 s; where the run takes the button off the page, as a dialog's does, that node would
// name nothing (WCAG 2.2 1.1.1), so it goes with the button.

import { useEffect, useId } from "react";
import { Button, type ButtonProps } from "react-aria-components";

// React Aria makes its first announcement this long after it is asked for one, maybe once the button is gone.
const FIRST_SAID_MS = 100;

const unsaid = (id: string): void => {
  for (const node of document.querySelectorAll(`[data-live-announcer] [aria-labelledby~="${CSS.escape(id)}"]`))
    node.remove();
};

/** React Aria's button for an action with `isPending`. */
export function PendingButton({ id: own, ...rest }: ButtonProps) {
  const made = useId();
  const id = own ?? made;
  useEffect(
    () => () => {
      unsaid(id);
      window.setTimeout(() => unsaid(id), FIRST_SAID_MS);
    },
    [id],
  );
  return <Button {...rest} id={id} />;
}
