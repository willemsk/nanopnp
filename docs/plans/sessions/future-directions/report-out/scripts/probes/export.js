// Draw one figure's opening state in the harness and return it as an SVG document.
async ({ id, alternative, width, size }) => {
  const { load, opening, typefaces } = await import("/modules/shared/figure.js");
  const { strip } = await import("/modules/shared/animation.js");
  await typefaces();
  const { figure, data } = await load(id);
  const view = { width, size, height: null, title: id, description: alternative };
  const box = document.getElementById("box");
  let drawing;
  if (figure.frames) {
    drawing = strip(figure, data, figure.stripFrames(data), view, figure.stripAcross);
  } else {
    drawing = figure.draw(data, opening(figure, data), view);
  }
  box.replaceChildren(drawing);
  if (drawing instanceof SVGElement) {
    for (const each of drawing.querySelectorAll("[data-tip]")) each.removeAttribute("data-tip");
    return new XMLSerializer().serializeToString(drawing);
  }
  const height = Math.ceil(box.getBoundingClientRect().height);
  const sheet = [...document.styleSheets].find((each) => each.href);
  const rules = [...sheet.cssRules].filter((rule) => !(rule instanceof CSSFontFaceRule)).map((rule) => rule.cssText).join("\n");
  const inner = new XMLSerializer().serializeToString(drawing);
  const words = (tag, text) => `<${tag}>${text.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</${tag}>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" role="img" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`
    + words("title", id) + words("desc", alternative)
    + `<foreignObject width="${width}" height="${height}"><style xmlns="http://www.w3.org/1999/xhtml">${rules.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</style>${inner}</foreignObject></svg>`;
}
