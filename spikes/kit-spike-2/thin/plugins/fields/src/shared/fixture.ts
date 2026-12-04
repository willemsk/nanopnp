// The demo build's data: the same analytic fields as shared/server.py, computed in the page, so the
// demo needs no server. The measured build never imports this through a live path (see api.ts).

export const R_MAX_NM = 10, Z_MAX_NM = 10;
const VOLTS: Record<string, number> = { r1: 0.15, r2: 0.05, r3: -0.1 };
export const QUANTITIES = [
  { id: "potential", label: "Electric potential", unit: "V" },
  { id: "cation", label: "Cation concentration", unit: "M" },
  { id: "anion", label: "Anion concentration", unit: "M" },
  { id: "speed", label: "Water speed", unit: "m/s" },
];
const PROJECTS: [string, string][] = [["p1", "ClyA pore (2WCD)"], ["p2", "Charged tube"]];
export const RUNNING = "p2-r3";

export const FRAMES = 8;

export function field(run: string, quantity: string, r: number, z: number, scale = 1.0): number {
  const [project, key] = run.split("-");
  const volts = VOLTS[key] * (project === "p1" ? 1.0 : 0.6) * scale;
  const ramp = Math.tanh(z / 3.0);
  const well = Math.exp(-((r - 2.5) ** 2 + z * z) / (project === "p1" ? 4.0 : 9.0));
  if (quantity === "potential") return volts * (0.5 + 0.5 * ramp) - 0.04 * well;
  if (quantity === "cation") return 0.15 * (1.0 + 0.6 * well - 2.0 * volts * ramp);
  if (quantity === "anion") return 0.15 * (1.0 - 0.5 * well + 2.0 * volts * ramp);
  return (0.02 * Math.abs(volts)) / 0.15 * Math.exp((-r * r) / 8.0) / (1.0 + (z / 4.0) ** 2);
}

export const unitOf = (quantity: string) => QUANTITIES.find((q) => q.id === quantity)!.unit;

export function tree(finished: boolean) {
  return {
    projects: PROJECTS.map(([pid, label]) => ({
      id: pid,
      label,
      runs: Object.entries(VOLTS).map(([key, volts]) => {
        const id = `${pid}-${key}`;
        const mv = Math.round(volts * 1000);
        return {
          id,
          label: `${mv > 0 ? "+" : ""}${mv} mV`,
          status: id === RUNNING && !finished ? "running" : "solved",
          quantities: QUANTITIES,
        };
      }),
    })),
  };
}
