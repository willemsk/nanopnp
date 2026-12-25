// DC-01, the map of the opening beside the first four verdicts. It ranks none of them.

import { stacked } from "./shared/map.js";

export default {
  schematic: true,
  draw: (_data, _state, view) => stacked(view, ["1", "2", "2b", "3"]),
};
