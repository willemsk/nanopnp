// S1-1, the error of the adjoint gradient in every direction, state and quantity.

import { EDGE, FRAME, INK, MUTED, PANEL, SERIES, Sheet, heading, legend, logarithmic, power, wrapped } from "./shared/draw.js";
import { notes } from "./shared/plot.js";

const DIRECTIONS = {
  C1: ["Parameters of the charge", [
    ["q1", "the wall's charge"],
    ["q2", "its slope along the wall"],
    ["q3", "the ring's charge"],
    ["q4", "the ring's axial position"],
    ["q5", "the ring's radial position"],
    ["q6", "the ring's width"],
    ["charge combination", "all six together"],
  ]],
  S1: ["Parameters of the shape", [
    ["s1", "the radius"],
    ["s2", "a taper"],
    ["s3", "a constriction at the centre"],
    ["s4", "a bump at the cis mouth"],
    ["s5", "the membrane's thickness"],
    ["shape combination", "all five together"],
  ]],
};
const STATES = [["0.1M+100mV", "0.1 M, +100 mV"], ["0.1M-100mV", "0.1 M, −100 mV"], ["1M+100mV", "1 M, +100 mV"]];
const QUANTITIES = { I: ["the current", "circle"], I_Na: ["the Na⁺ current", "square"], Q: ["the flow", "diamond"] };

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  s4: "a bump at the cis mouth",
  C1: "Parameters of the charge",
  S1: "Parameters of the shape",
  axis: "relative error of the gradient",
  limit: "limit",
  slope: "gradient",
  status: "registered, marks C1 and S1",
};

/** Write an error as 1.0 × 10⁻⁷. */
const small = (value) => {
  const [digits, exponent] = value.toExponential(1).split("e");
  return `${digits} × ${power(Number(exponent))}`;
};

const results = (size) => Object.values(QUANTITIES).map(([name, shape]) => ({ name, swatch: size, draw: (s, x, at) => s.marker(shape, x + size / 2, at, size * 0.34, { fill: "none", stroke: MUTED, "stroke-width": 1.8 }) }));
const states = (size) => STATES.map(([, name], i) => ({ name: `${name}, ${["upper", "middle", "lower"][i]} line`, swatch: size, draw: (s, x, at) => s.rect(x, at - size * 0.4, size, size * 0.8, { fill: SERIES[i] }) }));

/** Say what the ring stands round, and what its value is taken against. */
function told(data, { slope, s4 }) {
  const { worst } = data;
  const [, state] = STATES.find(([key]) => key === worst.state);
  const [key, along] = DIRECTIONS[worst.mark][1].find(([each]) => each === worst.direction);
  return `Ringed is the largest of the ${data.rows.length}: ${QUANTITIES[worst.quantity][0]} along ${key === "s4" ? s4 : along} at ${state.replace(",", " and")}, ${small(worst.error)}. It is taken against a floor on the ${slope}'s size, which is used where the central difference is smaller. Against the derivative itself it is ${small(worst.against_derivative)}.`;
}

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    if (view.height) return beside(sheet, data, words, view.height);
    let y = heading(sheet, "S1-1", words.status);
    y = legend(sheet, [...results(size), ...states(size)], 0, y + size * 0.9, width);

    const narrow = width < 700;
    const x0 = narrow ? 8 : size * 15.5;
    const x1 = width - size * 1.4;
    const at = logarithmic([3e-12, 3e-6], [x0, x1]);
    const step = size * (narrow ? 3.4 : 2.3);
    const label = narrow ? size * 1.3 : 0;
    const first = y + size * 0.4;
    y = first;
    let worst;
    let row = 0;
    const later = [];
    for (const [mark, [, directions]] of Object.entries(DIRECTIONS)) {
      y += size * 1.6;
      later.push([words[mark], y]);
      y += size * 0.5;
      for (const [key, name] of directions) {
        if (row % 2 === 0) sheet.rect(0, y, x1, step, { fill: FRAME });
        row += 1;
        sheet.text(narrow ? 4 : size * 0.6, narrow ? y + size * 1.15 : y + step / 2 + size * 0.35, words[key] ?? name);
        const line = (i) => y + label + (step - label) * (0.22 + 0.28 * i);
        for (const each of data.rows.filter((one) => one.mark === mark && one.direction === key)) {
          const i = STATES.findIndex(([state]) => state === each.state);
          later.push([at(each.error), line(i), QUANTITIES[each.quantity][1], SERIES[i]]);
          if (key === data.worst.direction && each.state === data.worst.state && each.quantity === data.worst.quantity) worst = [at(each.error), line(i)];
        }
        y += step;
      }
    }
    for (let e = -11; e <= -6; e += 1) {
      const x = at(10 ** e);
      sheet.line(x, first + size * 0.4, x, y, { stroke: e === -6 ? INK : "#d9dce3", "stroke-width": e === -6 ? 2 : 1, "stroke-dasharray": e === -6 ? "10 4" : undefined });
      sheet.line(x, y, x, y + 4, { stroke: EDGE });
      sheet.text(x, y + 6 + size, power(e), { anchor: "middle", fill: MUTED });
    }
    for (const each of later) {
      if (each.length === 2) sheet.text(0, each[1], each[0], { weight: 650 });
      else sheet.marker(each[2], each[0], each[1], size * 0.3, { fill: "none", stroke: each[3], "stroke-width": 1.7 });
    }
    sheet.text(at(data.bound) - 6, first + size * 1.6, `${words.limit} ${power(Math.log10(data.bound))}`, { anchor: "end" });
    sheet.marker("circle", worst[0], worst[1], size * 0.62, { fill: "none", stroke: INK, "stroke-width": 1.6 });
    sheet.text(worst[0] + size * 0.9, worst[1] + size * 0.35, small(data.worst.error), { weight: 650 });
    sheet.line(x0, y, x1, y, { stroke: EDGE });
    sheet.text((x0 + x1) / 2, y + 10 + size * 2.3, words.axis, { anchor: "middle" });
    y += 10 + size * 2.7;
    return sheet.finish(notes(sheet, y, [told(data, words)]));
  },
};

/** Draw both kinds of parameter side by side, each group of rows over an axis of its own. */
function beside(sheet, data, words, high) {
  const { width, size } = sheet;
  const headed = (x, y, name, entries) => {
    sheet.text(x, y, name, { weight: 650 });
    return legend(sheet, entries, x + sheet.measure(name, { weight: 650 }) + size * 0.9, y, width);
  };
  headed(0, size, words.result, results(size));
  sheet.text(width, size, words.over, { anchor: "end", fill: MUTED });
  const y = headed(0, size * 2.5, words.state, states(size)) + size * 0.9;
  const gap = size * 2.2;
  const wide = (width - gap) / 2;
  const label = size * 13.4;
  const foot = high - size * 7.6;
  const step = (foot - y - size * 0.7) / 7;
  Object.entries(DIRECTIONS).forEach(([mark, [, directions]], g) => {
    const left = g * (wide + gap);
    const [x0, x1] = [left + label, left + wide - size * 0.4];
    const at = logarithmic([3e-12, 3e-6], [x0, x1]);
    sheet.text(left, y, words[mark], { weight: 650 });
    const first = y + size * 0.6;
    const end = first + step * directions.length;
    directions.forEach((_, i) => i % 2 === 0 && sheet.rect(left, first + i * step, x1 - left, step, { fill: FRAME }));
    for (let e = -11; e <= -6; e += 1) {
      const last = e === -6;
      sheet.line(at(10 ** e), first, at(10 ** e), end, { stroke: last ? INK : "#d9dce3", "stroke-width": last ? 2 : 1, "stroke-dasharray": last ? "10 4" : undefined });
      sheet.text(at(10 ** e), end + 4 + size, power(e), { anchor: "middle", fill: MUTED });
    }
    sheet.line(x0, end, x1, end, { stroke: EDGE });
    sheet.text((x0 + x1) / 2, end + 6 + size * 2.3, words.axis, { anchor: "middle" });
    sheet.text(at(data.bound) + size, first - size * 0.4, `${words.limit} ${power(Math.log10(data.bound))}`, { anchor: "end" });
    directions.forEach(([key, name], i) => {
      const top = first + i * step;
      sheet.text(left + size * 0.4, top + step / 2 + size * 0.35, words[key] ?? name);
      for (const each of data.rows.filter((one) => one.mark === mark && one.direction === key)) {
        const k = STATES.findIndex(([state]) => state === each.state);
        const line = top + step * (0.2 + 0.3 * k);
        sheet.marker(QUANTITIES[each.quantity][1], at(each.error), line, size * 0.27, { fill: "none", stroke: SERIES[k], "stroke-width": 1.7 });
        const { worst } = data;
        if (key !== worst.direction || each.state !== worst.state || each.quantity !== worst.quantity) continue;
        sheet.marker("circle", at(each.error), line, size * 0.56, { fill: "none", stroke: INK, "stroke-width": 1.6 });
        sheet.text(at(each.error), line - size * 0.8, small(worst.error), { weight: 650, anchor: "middle", halo: PANEL });
      }
    });
  });
  sheet.lines(0, high - size * 2.9, wrapped(told(data, words), size, width), { fill: MUTED });
  sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
  return sheet.finish(high);
}
