// Read a JSON list of equations from standard input and write their HTML as a JSON list.
// Each is { tex, display }. KaTeX is the copy in vendor/katex, so the build needs no network.
const katex = require("./vendor/katex/katex.min.js");

const chunks = [];
process.stdin.on("data", (chunk) => chunks.push(chunk));
process.stdin.on("end", () => {
  const made = JSON.parse(Buffer.concat(chunks).toString("utf8")).map(({ tex, display }) => {
    try {
      return { html: katex.renderToString(tex, { displayMode: display, output: "htmlAndMathml", throwOnError: true, strict: "ignore" }) };
    } catch (error) {
      return { error: error.message };
    }
  });
  process.stdout.write(JSON.stringify(made));
});
