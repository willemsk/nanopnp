// The notices the host and the plugins send: each shown for a while, or one that stays until it is withdrawn, and
// each kept in the tab's list.

export interface Notice {
  id: number;
  text: string;
  owner: string;
  /** When it was sent, in seconds since the epoch, as the log's lines count it. */
  time: number;
  link?: { label: string; command: string; args?: Record<string, unknown> };
  /** Whether it stays shown until it is withdrawn, as the stream's loss does until it opens again. */
  stays?: boolean;
}

const kept: Notice[] = [];
const listeners = new Set<(notice: Notice) => void>();
const withdrawn = new Set<(id: number) => void>();
const reworded = new Set<(notice: Notice) => void>();
const gone = new Set<number>();
let serial = 0;

export const notices = {
  /** Send a notice of `owner`'s to whoever shows them. */
  notify(owner: string, text: string, link?: Notice["link"], stays = false): Notice {
    serial += 1;
    const notice: Notice = {
      id: serial,
      text,
      owner,
      time: Date.now() / 1000,
      ...(link ? { link: { ...link } } : {}),
      ...(stays && { stays }),
    };
    kept.push(notice);
    for (const listener of [...listeners]) {
      try {
        listener(notice);
      } catch (error) {
        console.error("a listener of the notices failed", error);
      }
    }
    return notice;
  },

  /** Stop showing a notice; the tab's list keeps it. */
  withdraw(id: number): void {
    gone.add(id);
    for (const listener of [...withdrawn]) {
      try {
        listener(id);
      } catch (error) {
        console.error("a listener of the notices failed", error);
      }
    }
  },

  /** Give a notice another text where it stands, in the tab's list too: what it tells of changed, and is not new. */
  reword(id: number, text: string): void {
    const notice = kept.find((each) => each.id === id);
    if (notice === undefined) return;
    notice.text = text;
    for (const listener of [...reworded]) {
      try {
        listener({ ...notice });
      } catch (error) {
        console.error("a listener of the notices failed", error);
      }
    }
  },

  onReworded(listener: (notice: Notice) => void): () => void {
    reworded.add(listener);
    return () => void reworded.delete(listener);
  },

  onWithdrawn(listener: (id: number) => void): () => void {
    withdrawn.add(listener);
    return () => void withdrawn.delete(listener);
  },

  list: (): Notice[] => kept.map((each) => ({ ...each })),

  /** The notices that stay and are not withdrawn, sent before whoever shows them listened among them. */
  staying: (): Notice[] => kept.filter((each) => each.stays && !gone.has(each.id)).map((each) => ({ ...each })),

  on(listener: (notice: Notice) => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};
