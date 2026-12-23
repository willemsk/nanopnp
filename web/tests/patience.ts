// The one limit of every wait of the component tests, which web/vitest.config.mjs reads too.

/**
 * How long a test waits for what the page comes to by itself. It says how slow a computer may be, and nothing of the
 * page: the pages of a run share one software renderer, so beside a molecule a frame of any page may take over 1 s.
 * Half a test's own limit, so that a wait that ends in vain names what it waited for.
 */
export const PATIENCE_MS = 30_000;
