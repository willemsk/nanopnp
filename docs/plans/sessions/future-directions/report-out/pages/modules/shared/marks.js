// The list of marks M1 to M5 beside a ranking, which Spikes 2 and 2b share. A mark is judged here,
// so pass and fail have a colour as well as their word.

import { FAIL, MUTED, PASS } from "./draw.js";

const SHOWN = { "G/V0": "G/V0", "t+": "t₊", Q: "Q" };

/** Return the words of an observable, with its subscript. */
export const observableName = (name) => SHOWN[name] ?? name;

const outcome = (number) => (number.fails === null ? "" : number.fails ? "fail" : "pass");

/** Draw the marks, one number to a line with its limit and its outcome; return the y below. */
export function marksList(sheet, marks, { x, y, wide, dense, judged = true }) {
  const size = sheet.size;
  const step = size * (dense ? 1.21 : 1.32);
  const [value, limit, word] = [x + wide * 0.65, x + wide * 0.81, x + wide];
  let top = y;
  sheet.text(x, top, "Mark", { weight: 650 });
  sheet.text(value, top, "value", { anchor: "end", fill: MUTED });
  sheet.text(limit, top, "limit", { anchor: "end", fill: MUTED });
  for (const { mark, observable, numbers } of marks) {
    top += size * (dense ? 0.22 : 0.35);
    for (const [i, number] of numbers.entries()) {
      top += step;
      if (i === 0) sheet.text(x, top, mark, { weight: 650 });
      const name = number.name.replace("t+", "t₊").replace("95 % ", "");
      const of = i === 0 && observable ? `${name}, ${observableName(observable)}` : name;
      sheet.text(x + size * 2.1, top, of);
      const fails = number.fails === true;
      // An interval is long and its name short, so it stands clear of its limit.
      const end = number.text.startsWith("[") && number.limit ? Math.min(value, limit - sheet.measure(number.limit) - size * 0.45) : value;
      sheet.text(end, top, number.text.replaceAll("-", "−"), { anchor: "end", weight: fails ? 700 : undefined });
      if (number.limit) sheet.text(limit, top, number.limit, { anchor: "end", fill: MUTED });
      const said = outcome(number);
      if (!said && number.limit && judged) sheet.text(word, top, "reported", { anchor: "end", fill: MUTED });
      if (said) sheet.text(word, top, said, { anchor: "end", weight: 650, fill: fails ? FAIL : PASS });
    }
  }
  return top + size * 0.6;
}

/** Return the marks of several models as rows of the text alternative. */
export function marksRows(marks, title) {
  const rows = [];
  for (const [model, found] of Object.entries(marks)) {
    for (const { mark, observable, numbers } of found) {
      for (const number of numbers) {
        rows.push([model, mark, observableName(observable), number.name.replace("t+", "t₊"), number.text.replaceAll("-", "−"), number.limit ?? "", outcome(number)]);
      }
    }
  }
  return { title, columns: ["Model", "Mark", "Observable", "Number", "Value", "Limit", "Outcome"], rows };
}
