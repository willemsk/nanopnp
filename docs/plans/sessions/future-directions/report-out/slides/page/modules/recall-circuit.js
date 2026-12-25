// The conclusion of Spike 2 recalls 2-b: the circuit of the corrected ion-specific model.
import { circuit } from "./shared/circuit.js";
import { done, sheet } from "./shared/kit.js";

export default {
  size: [400, 460],
  draw(_, state, view) {
    const s = sheet(view);
    circuit(s, [0, 0, 400, 460], "corrected", { half: 100, plain: true });
    return done(s);
  },
};
