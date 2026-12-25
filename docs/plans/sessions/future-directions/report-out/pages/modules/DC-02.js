// DC-02, the map of the opening beside the other four verdicts. It ranks none of them.

import { stacked } from "./shared/map.js";

export default {
  schematic: true,
  draw: (_data, _state, view) => stacked(view, ["4", "5a", "5b", "5c"]),
};
