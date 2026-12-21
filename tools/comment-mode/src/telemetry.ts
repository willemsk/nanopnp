// What the page did before a freeze, kept from the plugin's start: the last console warnings, errors and unhandled
// rejections, and the last failed requests. A request's address is kept without its launch token. A dropped event
// stream and a server restart are said by the frame's notices, which the freeze reads with the page's state.

export interface Logged {
  level: "warning" | "error" | "rejection";
  text: string;
  at: string;
}

export interface Failed {
  method: string;
  url: string;
  status: number | null;
  error: string | null;
  at: string;
}

const LOGGED_MOST = 50;
const FAILED_MOST = 25;
const TEXT_MOST = 2000;

const logged: Logged[] = [];
const failed: Failed[] = [];

const now = (): string => new Date().toISOString();

function keep<T>(list: T[], each: T, most: number): void {
  list.push(each);
  if (list.length > most) list.splice(0, list.length - most);
}

function said(values: unknown[]): string {
  const each = (value: unknown): string => {
    if (value instanceof Error) return `${value.name}: ${value.message}`;
    if (typeof value === "string") return value;
    try {
      return JSON.stringify(value) ?? String(value);
    } catch {
      return String(value);
    }
  };
  return values.map(each).join(" ").slice(0, TEXT_MOST);
}

/** The address without its launch token, which no bundle may hold. */
export function scrubbed(url: string): string {
  try {
    const parsed = new URL(url, window.location.href);
    parsed.searchParams.delete("token");
    return parsed.origin === window.location.origin ? `${parsed.pathname}${parsed.search}` : parsed.href;
  } catch {
    return url.replace(/token=[^&]*/g, "token=");
  }
}

let listening = false;

/** Start keeping what the page logs and which requests fail; once. */
export function listen(): void {
  if (listening) return;
  listening = true;
  for (const [method, level] of [
    ["warn", "warning"],
    ["error", "error"],
  ] as const) {
    const original = console[method].bind(console);
    console[method] = (...values: unknown[]) => {
      keep(logged, { level, text: said(values), at: now() }, LOGGED_MOST);
      original(...values);
    };
  }
  window.addEventListener("error", (event) => {
    keep(logged, { level: "error", text: said([event.error ?? event.message]), at: now() }, LOGGED_MOST);
  });
  window.addEventListener("unhandledrejection", (event) => {
    keep(logged, { level: "rejection", text: said([event.reason]), at: now() }, LOGGED_MOST);
  });
  const fetched = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
    const method = init?.method ?? (input instanceof Request ? input.method : "GET");
    const url = scrubbed(typeof input === "string" ? input : input instanceof URL ? input.href : input.url);
    try {
      const response = await fetched(input, init);
      if (!response.ok) keep(failed, { method, url, status: response.status, error: null, at: now() }, FAILED_MOST);
      return response;
    } catch (error) {
      // A request the page cancelled itself did not fail.
      if (!(error instanceof DOMException && error.name === "AbortError")) {
        keep(failed, { method, url, status: null, error: said([error]), at: now() }, FAILED_MOST);
      }
      throw error;
    }
  };
}

/** A copy of what is kept now. */
export function kept(): { console: Logged[]; failed: Failed[] } {
  return { console: [...logged], failed: [...failed] };
}
