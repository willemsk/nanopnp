// The actions a form, a note or a row offers: each run, asked first where it names a `confirm`, its refusal told in a
// notice, and their buttons, with those drawn as an icon alone.

import { useEffect, useId, useState } from "react";
import { Button, Tooltip, TooltipTrigger } from "react-aria-components";
import { notices } from "../platform/notices";
import { reasonOf } from "../platform/words";
import type { Action } from "../workbench-api";
import { Icon } from "./icons";
import { PendingButton } from "./PendingButton";
import { store } from "./store";

/** Why a write or an action failed, in words. */
export const refusalOf = reasonOf;

/**
 * A button drawn as an icon alone: `name` is its accessible name, in the button for a reader and in a
 * tooltip on hover and on the keyboard's focus.
 */
export function IconButton({
  icon,
  name,
  onPress,
  className,
  data,
  pending = false,
}: {
  icon: string;
  name: string;
  onPress: () => void;
  className?: string;
  data?: Record<string, string>;
  pending?: boolean;
}) {
  return (
    <TooltipTrigger delay={300}>
      <PendingButton
        className={`np-Button np-Quiet np-IconButton ${className ?? ""}`.trim()}
        onPress={onPress}
        isPending={pending}
        {...data}
      >
        <Icon name={icon} size={16} />
        <span className="sr-only">{name}</span>
      </PendingButton>
      <Tooltip className="np-Tooltip" offset={4}>
        {name}
      </Tooltip>
    </TooltipTrigger>
  );
}

/**
 * Copy `text`, a name a user types elsewhere, as a case path or a command: an icon button named `name`, whose
 * icon and tooltip say *Copied* for a while once it has copied.
 */
export function CopyButton({ text, name }: { text: string; name: string }) {
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    if (!copied) return;
    const timer = window.setTimeout(() => setCopied(false), COPIED_MS);
    return () => window.clearTimeout(timer);
  }, [copied]);
  return (
    <IconButton
      icon={copied ? "copied" : "copy"}
      name={copied ? "Copied" : name}
      className="np-CopyButton"
      onPress={() =>
        // A page served without a secure context has no clipboard: the throw reaches the notice too.
        void Promise.resolve()
          .then(() => navigator.clipboard.writeText(text))
          .then(() => setCopied(true))
          .catch(() => notices.notify("frame", "The browser did not let the page copy. Select the text and copy it."))
      }
    />
  );
}

/** How long a copy button says *Copied*, in milliseconds. */
const COPIED_MS = 2000;

/** How many actions this page has started and ended, and the last one's id: a table tells by them a row it added. */
export const ran = { started: 0, ended: 0, last: "" };

/**
 * Run an action of a form, a note or a row, first asking its `confirm` where it names one; a refusal is told in a
 * notice, which the log keeps too. `busy` hears the run start and end, once it is confirmed.
 */
export function runAction(action: Action, busy?: (running: boolean) => void): void {
  const run = (): Promise<void> => {
    busy?.(true);
    ran.started += 1;
    ran.last = action.id;
    return Promise.resolve()
      .then(() => action.run?.())
      .catch((error: unknown) => {
        notices.notify("frame", `${action.label}: ${refusalOf(error)}`);
      })
      .finally(() => {
        ran.ended += 1;
        busy?.(false);
      });
  };
  if (action.confirm === undefined) {
    void run();
    return;
  }
  const word = action.label.replace(/…$/, "");
  store.askFirst({ title: `${word}?`, text: action.confirm, action: word, run });
}

/** Buttons that run a form's actions; `label` names what they act on for a reader. An action with an icon is
 * drawn as the icon alone, its label in a tooltip. The held reason of an action `quiet` names, said above, is for
 * a reader alone. An action is pending, its button kept from a second press, while its run has not ended. */
export function Actions({ actions, label, quiet }: { actions: Action[]; label?: string; quiet?: ReadonlySet<string> }) {
  const id = useId();
  const [running, setRunning] = useState<ReadonlySet<string>>(() => new Set());
  if (actions.length === 0) return null;
  const press = (action: Action): void => {
    if (running.has(action.id)) return;
    runAction(action, (on) =>
      setRunning((now) => {
        const next = new Set(now);
        if (on) next.add(action.id);
        else next.delete(action.id);
        return next;
      }),
    );
  };
  return (
    <div className="np-Actions" data-actions>
      {actions.map((action) =>
        action.icon ? (
          <IconButton
            key={action.id}
            icon={action.icon}
            name={label ? `${action.label}, ${label}` : action.label}
            onPress={() => press(action)}
            pending={running.has(action.id)}
            data={{ "data-action": action.id }}
          />
        ) : action.field ? (
          <Button
            key={action.id}
            className="np-Link"
            data-action={action.id}
            data-field-link={action.field}
            onPress={() => press(action)}
          >
            {action.label}
          </Button>
        ) : (
          <span key={action.id} className="np-ActionSlot">
            <PendingButton
              className={action.primary ? "np-Button np-Primary" : "np-Button"}
              data-action={action.id}
              data-primary={action.primary || undefined}
              isDisabled={Boolean(action.held)}
              isPending={running.has(action.id)}
              aria-describedby={action.held ? `${id}-${action.id}-held` : undefined}
              onPress={() => press(action)}
            >
              {action.symbol && <Icon name={action.symbol} size={16} />}
              {action.label}
              {label && <span className="sr-only"> {label}</span>}
            </PendingButton>
            {action.held && (
              <p
                className={quiet?.has(action.id) ? "np-Held sr-only" : "np-Held"}
                data-held
                id={`${id}-${action.id}-held`}
              >
                {action.held}
              </p>
            )}
          </span>
        ),
      )}
    </div>
  );
}
