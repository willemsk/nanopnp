# Future directions for `nanopnp`

This folder collects the design, architecture and research documents for the next generation of `nanopnp` — from the *Living Nanopore Monograph* perspective inside the browser Workbench (`v1.0`) through true 3D solving and standalone protein analysis (`v1.5`), time-domain electrophysiology (`v2.0`), and bio–solid-state companion packages (`v2.5+`).

Nothing in this folder modifies `SPECIFICATION.md` or ships in the current release. Every document is a proposal for review; normative changes are staged separately in the [scope-amendment proposal](./scope-amendment-proposal.md).

## Documents

| Document | Purpose |
|---|---|
| [Vision report](./vision-report.md) | Plain-English overview of the *Living Nanopore Monograph*, the multi-fidelity ladder, the `v1.0 → v2.5+` roadmap, and the design choices with the alternatives rejected. |
| [Master design and architecture specification](./gui-next-design-spec.md) | Normative layout, colour and typography tokens, world-plane shader clipping, two-layer `⌘K` governance, measured latency budgets, roadmap exit gates, and the neural-surrogate spike charter (Appendix A). |
| [Scope-amendment proposal](./scope-amendment-proposal.md) | Clause-by-clause amendments to `SPECIFICATION.md` (`N1–N5`, `FR-`, `NUM-`, `PHY-`, `CON-`, `QR-`, `VER-`, `VAL-`, `RSK-`), pre-phase spikes and the consolidated work-package plan. |
| [Brand identity and Workbench unification guide](./branding-and-workbench-unification.md) | Reconciles the *Smoked Titanium* (dark) and *Warm Alabaster* (light) palettes, typography, assets and documentation theme with `docs/design/tokens.css`, `DESIGN.md`, `web/` and `src/nanopnp/plot/style.py`. |
| [Neural-surrogate SOTA report](./neural-surrogate-sota-report.md) | Literature survey, solver-timing grounding, positivity- and steric-bounded parameterisation analysis, non-ML baselines (`POD-DEIM`, nested iteration, WebGPU Debye–Hückel), and hard go/no-go gates for an isolated spike. |

### Supporting directories

- [`./images/`](./images/) — 7 prototype screenshots embedded across the reports (`3.5 MB` total).
- [`./prototype-v10/`](./prototype-v10/) — self-contained interactive WebGL2 prototype of the Monograph (`14 MB`, zero external network requests).

## Launching the interactive prototype

`prototype-v10/index.html` fetches three JSON bundles from `./data/` using `fetch()`, so it must be served over HTTP rather than opened directly as a `file://` URL.

From the repository root:

```bash
python3 -m http.server 8765 --directory future-directions/prototype-v10
```

Then open [http://localhost:8765/](http://localhost:8765/) in a browser with **WebGL2** enabled (current Chromium, Firefox or Safari). No build step, Node toolchain or internet connection is required.

> [!NOTE]
> The prototype runs on 24 stored `nanopnp` ePNP-NS solutions (six ClyA variants at −100, −50, +50 and +100 mV) with the `2WCD` (ClyA) and `1RX2` (DHFR) structures. It is a design artefact, not a production client: it still contains hard-coded PDE zone boxes and analytic GHK helpers that the production Workbench plugin replaces with server-computed `nanopnp` outputs (`QR-13`).

### Key controls to try

- **Perspective & lenses (top bar):** switch between `Specimen`, `Causality` and `Landscape` (or tap `Space` to lock `Landscape` open; hold `Space` to peek).
- **3D world-plane split-wipe:** drag one frame on the bottom Experiment Tape onto another (or `Shift`-click a second frame) to split `A | B` across the live 3D view; drag the hairline curtain, double-click for full-pore `Δ (B − A)`, or press `X` to blink between states.
- **Residue inspection:** left-click a 12-fold residue ring to open the Structural Lens; right-click (or `Shift`-click) for the radial quick-mutate wheel.
- **Theme, widgets & presentation:** toggle dark/light (`☀/☾`), pin `Compare Mini-Lens` or `Solver Outliner`, or enter `Presentation` mode (`Esc` to exit).
- **Command palette:** press `⌘K` (or `Ctrl+K`) for the local deterministic palette.

## Reading order

1. Start with the [vision report](./vision-report.md) for the narrative, screenshots and key trade-offs.
2. Read the [master design specification](./gui-next-design-spec.md) for the exact layout, solver ladder and release gates.
3. Use the [scope-amendment proposal](./scope-amendment-proposal.md), [branding and unification guide](./branding-and-workbench-unification.md), and [neural-surrogate report](./neural-surrogate-sota-report.md) for normative, visual-system and ML-research implementation detail.
