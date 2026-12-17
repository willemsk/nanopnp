// The page's bus (D8): a plugin publishes values on its own topics, `<plugin>:<name>`, and any plugin's views listen.
// Nothing reaches the server and nothing is kept, so a listener added later hears only what is published after it.

const listeners = new Map<string, Set<(value: unknown) => void>>();

const TOPIC = /^[a-z][a-z0-9-]*:[a-z0-9][a-z0-9-]*$/;

export const bus = {
  /** Give each listener of `topic`, one of `owner`'s, the value; a listener that throws is logged and passed over. */
  publish(topic: string, value: unknown, owner: string): void {
    if (!topic.startsWith(`${owner}:`) || !TOPIC.test(topic)) {
      throw new Error(`the topic "${topic}" is not ${owner}:<name>`);
    }
    for (const listener of [...(listeners.get(topic) ?? [])]) {
      try {
        listener(value);
      } catch (error) {
        console.error(`a listener of ${topic} failed`, error);
      }
    }
  },

  /** Listen for `topic`; returns the function that stops listening. */
  on(topic: string, listener: (value: unknown) => void): () => void {
    if (!TOPIC.test(topic)) throw new Error(`the topic "${topic}" is not <plugin>:<name>`);
    const heard = listeners.get(topic) ?? new Set();
    listeners.set(topic, heard);
    // Each listening is its own, so that one stopped leaves another of the same function listening.
    const own = (value: unknown): void => listener(value);
    heard.add(own);
    return () => {
      heard.delete(own);
      if (heard.size === 0 && listeners.get(topic) === heard) listeners.delete(topic);
    };
  },
};
