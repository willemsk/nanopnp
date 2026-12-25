// Read a JSON list of LaTeX pieces from standard input and write their HTML as a JSON list.
// KaTeX is the copy that the report's page is built with, so the build needs no network.
const katex = require("../../paper/scripts/vendor/katex/katex.min.js");

const chunks = [];
process.stdin.on("data", (chunk) => chunks.push(chunk));
process.stdin.on("end", () => {
  const made = JSON.parse(Buffer.concat(chunks).toString("utf8")).map(({ tex, display }) => {
    try {
      const html = katex.renderToString(display ? `\\displaystyle ${tex}` : tex, { output: "htmlAndMathml", throwOnError: true, strict: "ignore" });
      return { html };
    } catch (error) {
      return { error: error.message };
    }
  });
  process.stdout.write(JSON.stringify(made));
});
