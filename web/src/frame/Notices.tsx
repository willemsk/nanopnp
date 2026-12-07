// The notices a plugin sends with `notify` (WB-52, rule 4): each shown at the foot of the frame for a while, its
// link a button that runs its command, and each kept in the log's tab, where a notice that went is read again.

import { useEffect, useState, useSyncExternalStore } from "react";
import { Button } from "react-aria-components";
import { commands } from "../platform/commands";
import { type Notice, notices } from "../platform/notices";

/** How long a notice stays, in milliseconds, unless a pointer or the focus is on it. */
const SHOWN_MS = 8000;

let snapshot: Notice[] = notices.list();
notices.on(() => {
  snapshot = notices.list();
});

/** Every notice the tab has been sent, in order. */
export function useNotices(): Notice[] {
  return useSyncExternalStore(
    (changed) => notices.on(changed),
    () => snapshot,
  );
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

export function Notices() {
  const [shown, setShown] = useState<Notice[]>([]);
  const [held, setHeld] = useState(false);
  useEffect(() => notices.on((notice) => setShown((now) => [...now, notice])), []);
  useEffect(() => {
    if (held || shown.length === 0) return;
    const timer = window.setTimeout(() => setShown((now) => now.slice(1)), SHOWN_MS);
    return () => window.clearTimeout(timer);
  }, [held, shown]);
  const close = (id: number): void => setShown((now) => now.filter((notice) => notice.id !== id));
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
              <Button
                className="np-Button np-Quiet np-NoticeClose"
                aria-label="Close the notice"
                onPress={() => close(notice.id)}
              >
                <span aria-hidden="true">✕</span>
              </Button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
