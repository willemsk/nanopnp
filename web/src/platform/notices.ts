// The notices the host and the plugins send: each shown for a while, and each kept in the tab's list.

export interface Notice {
  id: number;
  text: string;
  owner: string;
  /** When it was sent, in seconds since the epoch, as the log's lines count it. */
  time: number;
  link?: { label: string; command: string; args?: Record<string, unknown> };
}

const kept: Notice[] = [];
const listeners = new Set<(notice: Notice) => void>();
let serial = 0;

export const notices = {
  /** Send a notice of `owner`'s to whoever shows them. */
  notify(owner: string, text: string, link?: Notice["link"]): Notice {
    serial += 1;
    const notice: Notice = { id: serial, text, owner, time: Date.now() / 1000, ...(link ? { link: { ...link } } : {}) };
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

  list: (): Notice[] => kept.map((each) => ({ ...each })),

  on(listener: (notice: Notice) => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};
