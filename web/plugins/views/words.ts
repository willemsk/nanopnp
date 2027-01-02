// The shared views' copy of the host's words (src/platform/words.ts): a plugin imports no code of the host's.
// A value said in plain words, as a text a user reads says it: a list joined in words, an error by its message,
// never a value as JavaScript writes it, braces, brackets or `[object Object]` (the words' seventh rule, WB-81).

const NUMBER =
  /^−?(\d+(\.\d+)?(\u2009×\u200910[⁻⁰¹²³⁴-⁹]+)?|10[⁻⁰¹²³⁴-⁹]+)(°|\u202f[A-Za-zµμΩÅ%°][A-Za-zµμΩÅ°⁻⁰¹²³⁴-⁹/·]*)?$/u;

/** Whether a text is one number with at most its unit, as the server writes a value that stands alone on a line. */
export const isNumber = (text: string): boolean => NUMBER.test(text);

/** A list joined in words: `a`, `a and b`, `a, b and c`; `none` where it is empty. */
export function inWords(items: readonly string[], none = "none"): string {
  if (items.length === 0) return none;
  if (items.length === 1) return items[0];
  return `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`;
}

/**
 * Why a read, a write or an action failed, in words: a refusal's text, an error's message, a text as it is. A
 * value of another kind, which only a fault in a plugin throws, is not shown as JavaScript writes it.
 */
export function reasonOf(error: unknown): string {
  if (typeof error === "string") return error;
  if (error && typeof error === "object" && "refusal" in error) {
    const refusal = (error as { refusal: unknown }).refusal;
    if (typeof refusal === "string") return refusal;
  }
  if (error instanceof Error) return error.message;
  if (typeof error === "number" || typeof error === "boolean" || typeof error === "bigint") return String(error);
  console.warn("an error that is not an Error", error);
  return "An unknown error occurred. The browser's console has the details.";
}
