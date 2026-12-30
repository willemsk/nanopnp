// The notices a plugin sends with `notify` (WB-52, rule 4): each shown at the foot of the frame for a while, its
// link a button that runs its command, and each kept in the log's tab, where a notice that went is read again.

import { useEffect, useState, useSyncExternalStore } from "react";
import { Button } from "react-aria-components";
import { commands } from "../platform/commands";
import { type Notice, notices } from "../platform/notices";
import { IconButton } from "./FormAction";

/** How long a notice stays, in milliseconds, unless a pointer or the focus is on it. */
const SHOWN_MS = 8000;

let snapshot: Notice[] = notices.list();
const kept = (): void => {
  snapshot = notices.list();
};
notices.on(kept);
notices.onReworded(kept);
/** Hear each notice sent and each reworded. */
const heard = (changed: () => void): (() => void) => {
  const off = [notices.on(changed), notices.onReworded(changed)];
  return () => {
    for (const each of off) each();
  };
};

/** Every notice the tab has been sent, in order. */
export function useNotices(): Notice[] {
  return useSyncExternalStore(heard, () => snapshot);
}

/** A notice's link, as a button that runs its command. */
export function NoticeLink({ link }: { link: NonNullable<Notice["link"]> }) {
  return (
    <Button
      className="np-Link"
      onPress={() => void commands.execute(link.command, link.args).catch((error: unknown) => console.warn(error))}
    >
      {link.label}
    </Button>
  );
}

/** The notices shown, less the one `id` names. */
const without =
  (id: number) =>
  (now: Notice[]): Notice[] =>
    now.filter((notice) => notice.id !== id);

export function Notices() {
  const [shown, setShown] = useState<Notice[]>([]);
  const [held, setHeld] = useState(false);
  // Closing withdraws it, so that its owner hears it closed.
  const close = (id: number): void => notices.withdraw(id);
  // A notice that stays, sent before this listened, as at the page's start, is shown too.
  useEffect(() => {
    const off = notices.on((notice) => setShown((now) => [...now, notice]));
    setShown((now) => [...now, ...notices.staying().filter((each) => !now.some((shown) => shown.id === each.id))]);
    return off;
  }, []);
  useEffect(() => notices.onWithdrawn((id) => setShown(without(id))), []);
  useEffect(
    () => notices.onReworded((notice) => setShown((now) => now.map((each) => (each.id === notice.id ? notice : each)))),
    [],
  );
  // The first notice that does not stay goes after a while; one that stays waits to be withdrawn or closed.
  const going = shown.find((notice) => !notice.stays);
  useEffect(() => {
    if (held || going === undefined) return;
    const timer = window.setTimeout(() => setShown(without(going.id)), SHOWN_MS);
    return () => window.clearTimeout(timer);
  }, [held, going]);
  return (
    <section
      className="np-Notices"
      aria-label="Notices"
      onPointerEnter={() => setHeld(true)}
      onPointerLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)}
      onBlur={() => setHeld(false)}
    >
      <div role="status">
        <ul>
          {shown.map((notice) => (
            <li key={notice.id} className="np-Notice" data-notice={notice.id}>
              <span className="np-NoticeText">{notice.text}</span>
              {notice.link && <NoticeLink link={notice.link} />}
              <IconButton
                icon="close"
                name="Close the notice"
                className="np-NoticeClose"
                onPress={() => close(notice.id)}
              />
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
