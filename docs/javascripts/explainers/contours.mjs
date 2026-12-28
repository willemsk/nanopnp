// The lines on which a quantity on a regular grid has one value.

/**
 * The segments of a level as an SVG path, in steps of the grid from its first point; a cell with a corner that has no
 * value is left out.
 * @param {ArrayLike<number>} values @param {number} columns @param {number} level
 */
export function contour(values, columns, level) {
  const rows = values.length / columns;
  let path = "";
  for (let row = 0; row + 1 < rows; row += 1) {
    for (let column = 0; column + 1 < columns; column += 1) {
      const at = row * columns + column;
      // The corners in turn about the cell, each with the next.
      const corners = [
        [column, row, values[at]],
        [column + 1, row, values[at + 1]],
        [column + 1, row + 1, values[at + columns + 1]],
        [column, row + 1, values[at + columns]],
      ];
      if (corners.some(([, , value]) => Number.isNaN(value))) continue;
      const crossed = corners.flatMap(([x, y, value], side) => {
        const [x2, y2, next] = corners[(side + 1) % 4];
        if (value < level === next < level) return [];
        const share = (level - value) / (next - value);
        return [`${(x + share * (x2 - x)).toFixed(2)} ${(y + share * (y2 - y)).toFixed(2)}`];
      });
      for (let pair = 0; pair + 1 < crossed.length; pair += 2) path += `M${crossed[pair]}L${crossed[pair + 1]}`;
    }
  }
  return path;
}

/** The step of 1, 2, 2.5 or 5 times a power of ten that is nearest above `least`. @param {number} least */
export function round(least) {
  const power = 10 ** Math.floor(Math.log10(least));
  return power * ([1, 2, 2.5, 5].find((each) => each * power >= least * 0.999) ?? 10);
}
