// Python's syntax coloured, for the console's sources (WB-124): keywords, strings with their prefixes and triple
// quotes, numbers, comments, builtins and the name a `def` or a `class` gives. A small tokenizer, not Python's own: a
// source is shown as typed, and a token it does not know is left plain.

/** A token's kind, the class `np-code-<kind>` that colours it. */
export type CodeKind = "keyword" | "string" | "number" | "comment" | "builtin" | "name";

const KEYWORDS = new Set([
  "False",
  "None",
  "True",
  "and",
  "as",
  "assert",
  "async",
  "await",
  "break",
  "class",
  "continue",
  "def",
  "del",
  "elif",
  "else",
  "except",
  "finally",
  "for",
  "from",
  "global",
  "if",
  "import",
  "in",
  "is",
  "lambda",
  "nonlocal",
  "not",
  "or",
  "pass",
  "raise",
  "return",
  "try",
  "while",
  "with",
  "yield",
]);

const BUILTINS = new Set([
  "abs",
  "all",
  "any",
  "bool",
  "bytes",
  "callable",
  "chr",
  "dict",
  "dir",
  "divmod",
  "enumerate",
  "filter",
  "float",
  "format",
  "frozenset",
  "getattr",
  "hasattr",
  "help",
  "id",
  "input",
  "int",
  "isinstance",
  "issubclass",
  "iter",
  "len",
  "list",
  "map",
  "max",
  "min",
  "next",
  "object",
  "open",
  "ord",
  "pow",
  "print",
  "range",
  "repr",
  "reversed",
  "round",
  "set",
  "setattr",
  "slice",
  "sorted",
  "str",
  "sum",
  "super",
  "tuple",
  "type",
  "vars",
  "zip",
  "self",
  "cls",
]);

// A comment; a string with its prefix, triple-quoted or not, unended strings run to the line's end (or the source's,
// for a triple quote); a name; a number, with its fraction, exponent and imaginary mark.
const TOKEN = new RegExp(
  [
    String.raw`(?<comment>#[^\n]*)`,
    String.raw`(?<string>(?:[rRbBuUfFtT]{1,2})?(?:'''[\s\S]*?(?:'''|$)|"""[\s\S]*?(?:"""|$)|'(?:\\[\s\S]|[^'\\\n])*(?:'|(?=\n)|$)|"(?:\\[\s\S]|[^"\\\n])*(?:"|(?=\n)|$)))`,
    String.raw`(?<word>[\p{L}_][\p{L}\p{N}_]*)`,
    String.raw`(?<number>(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?[jJ]?))`,
  ].join("|"),
  "gu",
);

/** `source` split into its pieces in order: each a text and its kind, null where it is plain. */
export function tokens(source: string): [string, CodeKind | null][] {
  const pieces: [string, CodeKind | null][] = [];
  let at = 0;
  // A `def` or a `class` names what follows it.
  let naming = false;
  TOKEN.lastIndex = 0;
  for (let found = TOKEN.exec(source); found !== null; found = TOKEN.exec(source)) {
    if (found[0] === "") {
      TOKEN.lastIndex += 1;
      continue;
    }
    const between = source.slice(at, found.index);
    if (between !== "") {
      pieces.push([between, null]);
      if (between.trim() !== "") naming = false;
    }
    const { comment, string, word } = found.groups ?? {};
    let kind: CodeKind | null;
    if (comment !== undefined) kind = "comment";
    else if (string !== undefined) kind = "string";
    else if (word !== undefined) {
      kind = naming ? "name" : KEYWORDS.has(word) ? "keyword" : BUILTINS.has(word) ? "builtin" : null;
      naming = word === "def" || word === "class";
      pieces.push([word, kind]);
      at = found.index + word.length;
      continue;
    } else kind = "number";
    naming = false;
    pieces.push([found[0], kind]);
    at = found.index + found[0].length;
  }
  if (at < source.length) pieces.push([source.slice(at), null]);
  return pieces;
}

/** `source` as nodes to append: a coloured token in a span of its kind, the rest as text. */
export function highlighted(source: string): Node[] {
  return tokens(source).map(([text, kind]) => {
    if (kind === null) return document.createTextNode(text);
    const span = document.createElement("span");
    span.className = `np-code-${kind}`;
    span.textContent = text;
    return span;
  });
}
