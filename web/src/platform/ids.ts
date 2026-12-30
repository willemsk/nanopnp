// The ids of the views, by which the workspace, a saved arrangement and the page's address name them.

/**
 * A view's id: its kind, then `?` and its subject as sorted `key=value` pairs joined by `&`, each key and
 * value URI-encoded, so that a value holding `&` or `=` names no other subject.
 */
export function viewId(kind: string, subject: Record<string, string>): string {
  const pairs = Object.keys(subject)
    .sort()
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(subject[key])}`);
  return pairs.length > 0 ? `${kind}?${pairs.join("&")}` : kind;
}

/** The kind and subject of a view's id; the inverse of `viewId`. */
export function parseViewId(id: string): { kind: string; subject: Record<string, string> } {
  const [kind, query = ""] = id.split("?", 2);
  const subject: Record<string, string> = {};
  for (const pair of query ? query.split("&") : []) {
    const [key, value = ""] = pair.split("=", 2);
    subject[decodeURIComponent(key)] = decodeURIComponent(value);
  }
  return { kind, subject };
}
