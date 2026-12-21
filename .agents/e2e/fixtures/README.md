# The QA scenarios' states and projects

Draft (status: planned). The design is `docs/plans/sessions/dev-tooling-and-qa.md` (D5).

The scenarios add no fixture files of their own. They open what the workbench and its tests already use, so that the
exploratory pass and the browser suite (VER-78) exercise the same projects, and a change to a fixture reaches both.

## Fixture states

`uv run nanopnp gui --state <state>` imports its case into a project in the server's temporary work folder
(`src/nanopnp/gui/web/states.py`):

| State | What it holds | Used by |
|---|---|---|
| `empty` | No project: the start page | 01 |
| `uncharged` | The dielectric tube, walked to a stage 7 that carries no charge | 01 |
| `charged-tube` | The two-atom charged tube (a four-vertex parallelogram profile, 1 M, `bias_V` 0.05 V, `size_scale` 5), walked to its charge | 02 |
| `refused` | The charged tube with a continuum model the schema refuses (`radius_nm: wide`) | 02 |
| `solved` | The charged tube solved at 0.05 V, a sweep of its bias over −0.05 and 0.05 V, and comparison `tube-bias` of the two runs | 05 |

The tube is not a cylinder: its profile comes from `src/nanopnp/validation/charged_tube.py`.

## Projects from the examples

Scenarios 03, 04 and 06 import the quickstart cylinder (`examples/01-quickstart/quickstart.case.yaml`: radius 2 nm,
membrane 6 nm, reservoir 10 nm, 0.1 M NaCl, `bias_V` 0.05 V, `epnp-ns`, `maxh_nm` 4, `wall_h_nm` 0.35) into a project
inside the QA run's folder, so that every write stays under the feedback root:

```bash
uv run nanopnp project import examples/01-quickstart/quickstart.case.yaml .nanopnp/feedback/qa-<timestamp>/projects/quickstart
```

Its mesh is the 392-element mesh of the idealised-pore recipe
(`specification/05-software-design/02-pipeline-stages.md:555-567`), and its solve takes about 9 s
(`docs/project/speed-up.json`).

## The reference is the run record

Physical sanity is judged against the run's own record, not against padded bounds written in advance: every quantity
the screen shows must equal the value under `runs/<study>/<run>/` to the figures displayed, in the record's units
(`current_A`, `conductance_S`, `currents_A`), shown as nA and nS. Signs follow the specification:

- PHY-09: cis is grounded and `bias_V` is applied on trans (or on cis under `ground: trans`).
- NUM-24 and its NOTEs: the current is referenced to cis, positive from trans to cis, so `G = I/V_bias > 0` at either
  sign of the bias (VER-17); under `ground: trans` every quantity records the cis-referenced bias, `−bias_V`.

Whether the values agree with theory or with experiment is Tier 2's and Tier 3's work, not the QA pass's.
