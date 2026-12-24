// A table as LaTeX's `tabular`, in characters that pdfLaTeX takes: every sign the workbench writes beyond ASCII has a
// command here, and only a letter with an accent, which pdfLaTeX reads as UTF-8, stays as it is (WB-112).

// ASCII characters that LaTeX's text reads as commands.
const ESCAPED: Record<string, string> = {
  "\\": "\\textbackslash{}",
  "^": "\\textasciicircum{}",
  "~": "\\textasciitilde{}",
  "{": "\\{",
  "}": "\\}",
  "&": "\\&",
  "%": "\\%",
  "#": "\\#",
  $: "\\$",
  _: "\\_",
};

// Signs that LaTeX's text writes without mathematics.
const TEXT: Record<string, string> = {
  "\u00a0": "~",
  "\u00a7": "\\S{}",
  "\u00c5": "\\AA{}",
  "\u00e5": "\\aa{}",
  // The unit's own code point, which a text pasted by a user may hold.
  "\u212b": "\\AA{}",
  "\u2009": "\\,",
  "\u202f": "\\,",
  "\u200b": "",
  "\u2010": "-",
  "\u2011": "-",
  "\u2013": "--",
  "\u2014": "---",
  "\u2018": "`",
  "\u2019": "'",
  "\u201c": "``",
  "\u201d": "''",
  "\u2026": "\\ldots{}",
};

// Signs that only mathematics sets, each a command, a group or a sign, never a bare letter: one may follow a command.
// LaTeX's default font draws the first three as other signs in a text.
const MATHS: Record<string, string> = {
  "<": "<",
  ">": ">",
  "|": "|",
  "\u00ac": "\\neg",
  "\u00b1": "\\pm",
  "\u00b5": "\\mu",
  "\u00b7": "\\cdot",
  "\u00d7": "\\times",
  "\u00f7": "\\div",
  "\u2190": "\\leftarrow",
  "\u2192": "\\rightarrow",
  "\u2194": "\\leftrightarrow",
  "\u2202": "\\partial",
  "\u2207": "\\nabla",
  "\u2208": "\\in",
  "\u2212": "-",
  "\u221a": "\\surd",
  "\u221e": "\\infty",
  "\u222b": "\\int",
  "\u2248": "\\approx",
  "\u2260": "\\neq",
  "\u2264": "\\le",
  "\u2265": "\\ge",
  "\u22c5": "\\cdot",
  "\u2039": "<",
  "\u203a": ">",
  "\u25b6": "\\triangleright",
  "\u25c7": "\\diamond",
  "\u25cb": "\\circ",
  "\u25cf": "\\bullet",
  // A state's marks; a tick proper needs a package.
  "\u2713": "\\surd",
  "\u2715": "\\times",
  "\u27e8": "\\langle",
  "\u27e9": "\\rangle",
  "\u03d5": "\\phi",
  "\u03f5": "\\epsilon",
};

// Greek from alpha to omega, the final sigma among them; omicron has no command of its own.
const GREEK =
  "alpha beta gamma delta varepsilon zeta eta theta iota kappa lambda mu nu xi o pi rho varsigma sigma tau upsilon varphi chi psi omega";
for (const [at, name] of GREEK.split(" ").entries()) {
  MATHS[String.fromCharCode(0x3b1 + at)] = name === "o" ? "{o}" : `\\${name}`;
}
// The capitals; those that look as Latin ones do have no command. U+03A2 is no character.
const CAPITALS = "A B Gamma Delta E Z H Theta I K Lambda M N Xi O Pi P - Sigma T Upsilon Phi X Psi Omega";
for (const [at, name] of CAPITALS.split(" ").entries()) {
  if (name !== "-") MATHS[String.fromCharCode(0x391 + at)] = name.length === 1 ? `\\mathrm{${name}}` : `\\${name}`;
}

// Raised and lowered signs: a run of them is one exponent or one index.
const RAISED = "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b";
const LOWERED = "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089\u208a\u208b";
const SCRIPTS: Record<string, { script: "^" | "_"; sign: string }> = {
  "\u00b0": { script: "^", sign: "\\circ " },
  "\u2032": { script: "^", sign: "\\prime " },
  "\u2033": { script: "^", sign: "\\prime\\prime " },
  "\u207f": { script: "^", sign: "n" },
  "\u1d62": { script: "_", sign: "i" },
  "\u1d63": { script: "_", sign: "r" },
  "\u2099": { script: "_", sign: "n" },
};
for (const [at, sign] of [..."0123456789+-"].entries()) {
  SCRIPTS[RAISED[at]] = { script: "^", sign };
  SCRIPTS[LOWERED[at]] = { script: "_", sign };
}

/** Text outside `$` as LaTeX's, each run of signs that only mathematics sets between one pair of `$`. */
function escaped(text: string): string {
  let out = "";
  // The mathematics not yet written, and the exponent or index whose brace is still open in it.
  let maths = "";
  let open: "^" | "_" | null = null;
  const close = (): void => {
    if (open !== null) maths += "}";
    open = null;
  };
  const flush = (): void => {
    close();
    if (maths) out += `$${maths}$`;
    maths = "";
  };
  for (const each of text) {
    const scripted = SCRIPTS[each];
    if (scripted !== undefined) {
      if (open !== scripted.script) {
        // A second exponent on one sign is an error, so what follows a script stands on an empty sign of its own.
        const after = open === null ? "" : "{}";
        close();
        maths += `${after}${scripted.script}{`;
        open = scripted.script;
      }
      maths += scripted.sign;
    } else if (MATHS[each] !== undefined) {
      close();
      maths += MATHS[each];
    } else {
      flush();
      out += TEXT[each] ?? ESCAPED[each] ?? each;
    }
  }
  flush();
  return out;
}

/**
 * A sentence as LaTeX's text: its mathematics between `$` signs kept, and outside it every special character escaped
 * and every sign beyond ASCII written as its command. A `$` with no second one is a dollar sign.
 */
export function latexText(sentence: string): string {
  const parts = sentence.split("$");
  const alone = parts.length % 2 === 0 ? parts.pop() : undefined;
  const written = parts.map((part, index) => (index % 2 === 1 ? `$${part}$` : escaped(part)));
  return written.join("") + (alone === undefined ? "" : escaped(`$${alone}`));
}

/**
 * A table as LaTeX's `tabular`: its head, a rule, then its rows, each cell a sentence as `latexText` writes it. A row
 * that opens with a bracket or a star would be read as an option of the row's end before it, so an empty group stands
 * before either.
 */
export function tabular(head: string[], rows: string[][]): string {
  const line = (cells: string[]): string => {
    const text = cells.map(latexText).join(" & ");
    return `${/^\s*[[*]/.test(text) ? "{}" : ""}${text} \\\\`;
  };
  return [
    `\\begin{tabular}{${"l".repeat(Math.max(1, head.length))}}`,
    line(head),
    "\\hline",
    ...rows.map(line),
    "\\end{tabular}",
    "",
  ].join("\n");
}
