# Neural Surrogates, Preconditioners, and Reduced-Order Models for `nanopnp`

**Executive Verdict:** **Conditional GO** for a narrow, hybrid *Δ-physics warm-starter* spike in `willemsk/nanopnp-spikes`, paired with a **NO-GO** for standalone black-box neural surrogates and learned linear-algebra (ILU/AMG) preconditioners.

Inspection of `nanopnp`'s benchmark timings ([`docs/project/speed-up.json`](../docs/project/speed-up.json)) and damped-Newton solver ([`src/nanopnp/numerics/newton.py`](../src/nanopnp/numerics/newton.py), [`gates.py`](../src/nanopnp/numerics/gates.py), [`iterative.py`](../src/nanopnp/numerics/iterative.py)) reveals a decisive structural fact: **90.4% (`1,326.9 s` of `1,468.5 s`) of a cold production solve is spent inside 61 sparse linear solves across 15 continuation rungs** (`33` full-system `1.0M`-DOF solves at `31.4–36.6 s` each; `20` of those solves, totalling `743.2 s`, belong solely to the four `9-salt` continuation rungs). Consequently, the highest-leverage ML target is **bypassing the cold continuation ladder** by predicting a **spectrally safe, `NUM-17`-admissible `P1`-vertex initial guess** directly at the target `(V, c_salt, pH, geometry)`—reducing `33` full-system Newton solves to `3–5`—while keeping deterministic FEM (`Rung 3`) as the sole authority for ionic current (`I_0`), cation transport number (`t+`), electro-osmotic flow (`Q_EOF`), and `FR-25` provenance.

Equally important, **two zero-ML baselines must be benchmarked first** because they challenge the return on investment of ML across most single-pore workflows:

1. **Online `POD-DEIM` / Continuous Empirical Cubature (`CECM`) in `ln c_i`** for single-pore parametric sweeps.
2. **Deterministic coarse-to-fine mesh continuation (`16k → 108k` cells)** paired with adaptive `NewtonSettings.initial_damping` (currently hardcoded to `0.2` at [`newton.py:31`](../src/nanopnp/numerics/newton.py#L31), which wastes three extra `~33 s` linear solves even from an exact warm start).

---

## 0. Measured Solver Bottlenecks and Engineering Constraints

Any surrogate or preconditioner targeting `nanopnp` must respect four concrete properties of the codebase and benchmark suite:

| Constraint or Measurement | Repository Evidence | Design Implication for ML / ROM |
|---|---|---|
| **Cold continuation dominates wall time** | [`docs/project/speed-up.json`](../docs/project/speed-up.json) (`whole`, `108,512` cells, `1,000,560` DOFs, UMFPACK, 4-core Xeon @ 2.10 GHz): `1,468.5 s` (`24.5 min`) solve time, `1,499.4 s` wall time, `8.0 GiB` peak RSS (`8,204.8 MiB`). `15` continuation rungs (`1-pb-linear`, `2-pb`, `3-equilibrium-pnp`, 5× `5-ramp-bias`, `6-flow`, `7-corrections`, `8-steric`, 4× `9-salt`) invoke `61` linear solves: `2` PB (`217,957` DOFs), `26` PNP (`581,897` DOFs), and `33` full ePNP-NS (`1,000,560` DOFs; first `36.6 s`, later median `32.7 s`, range `31.4–36.6 s`). `1-pb-linear` takes **`1.60 s`**. | **Bypass continuation, not Newton:** skipping intermediate rungs (`61` solves $\to$ `4–5` full solves) yields a **`5–8×`** wall-clock speed-up with machine-precision FEM accuracy. Moreover, `1-pb-linear` (`1.60 s`) is a nearly free physics baseline for **Δ-learning**. |
| **Hard pre-step `NUM-17` / `PHY-06` gates on `P2` nodes** | [`newton.py:209`](../src/nanopnp/numerics/newton.py#L209) calls `check_all(state_gates)` *before step 1*. [`gates.py`](../src/nanopnp/numerics/gates.py) (`FieldSampler._build_points`) checks `PositivityGate` (`c_i > 0`) and `PackingFractionGate` (`Φ = Σ N_A a_j³ c_j < 1.0`, warning at `0.8`) at **element corners, edge midpoints, and centroids** (pulled inward by `INTERIOR_OFFSET = 1e-4` when restricted to a material subset). | Unconstrained neural outputs or direct `P2` nodal predictions suffer mid-edge overshoots and trigger immediate `GateViolationError` cold-ladder restarts. **The output parameterisation must enforce `c_i > 0` and `Φ < 1` structurally on `P1` vertices prior to linear `P1 → P2` elevation.** |
| **Warm-start damping tax in `NewtonSettings`** | [`newton.py:31–35`](../src/nanopnp/numerics/newton.py#L31-L35): `initial_damping = 0.2`, `growth_factor = 2.0`. | Even an exact initial guess inside the quadratic Newton basin steps through `damping = 0.2 → 0.4 → 0.8 → 1.0` (three wasted `~33 s` factorisations, or `~100 s` of overhead). Any warm start (neural, ROM, or `NUM-18`) requires adaptive `initial_damping` (for example `0.8–1.0` when the initial residual is low and `PotentialIncrementGate` passes). |
| **Multi-scale stiffness and packaging (`CON-07`, `CON-15`)** | Debye length `λ_D = 0.14–4.3 nm` inside `R = 15–250 nm` reservoirs (`~10³` length-scale ratio; `h = 0.03 nm` at the wall to `20 nm` in the bulk). Python `3.12–3.14`, no C++ compiler or JIT on the end-user path (`CON-07`), no unsolicited outbound network calls (`CON-15`), CPU-only laptop target. | Uniform Cartesian FFT grids cannot resolve a `0.14 nm` electrical double layer (EDL) without aliasing. Inference must live strictly inside an optional companion package (`nanopnp-surrogate`) using **ONNX Runtime** rather than `torch` or JIT-based GPU frameworks (`Warp`, `JAX`). |

---

## 1. Neural Operator Architectures for Unstructured Multi-Scale PDEs

Biological nanopores combine three properties that break standard neural PDE benchmarks: (i) **extreme geometric anisotropy** (`h_wall = 0.03 nm` versus `h_bulk = 20 nm`), (ii) **sharp dielectric interfaces** ($\varepsilon_p = 20$ versus field- and concentration-dependent $\varepsilon_w \approx 78.5$), and (iii) **integral quantity-of-interest (QoI) sensitivity** (`Q_EOF` and `t+` depend on cancellations inside the sub-nanometre Stern/EDL layer).

### 1.1 Comparative Assessment

| Architecture and Primary Reference | Mechanism on Irregular Meshes | Sharp EDL Fidelity (`λ_D / R ~ 10⁻³`) | Estimated Latency (30k–100k vertices) | OOD Generalisation to Novel 3D Topologies | Training Corpus | Verdict for `nanopnp` |
|---|---|---|---|---|---|---|
| **Transolver / Transolver++**<br>Wu et al. (2024), [arXiv:2402.02366](https://arxiv.org/abs/2402.02366);<br>Luo et al. (2025), [arXiv:2502.02414](https://arxiv.org/abs/2502.02414) | Learnable **Physics-Attention** slices ($M \ll N$, e.g. $M = 32\text{–}64$) softly group mesh nodes by physical regime in $\mathcal{O}(N)$ complexity. *Transolver++* adds a local adaptive mechanism for million-scale meshes. | **Strongest candidate.** Soft slicing allocates capacity to the thin EDL (`d_wall < 3 λ_D`), constriction lumen, and bulk reservoir without Cartesian aliasing. Reported **13–22% lower relative $L_2$** than Geo-FNO/GNOT on unstructured PDE benchmarks. | **GPU:** `15–35 ms`<br>**CPU (ONNX, 30k `P1` verts):** `~120–250 ms` (target; to be measured in Spike 3) | **Moderate–high** when conditioned on local geometric invariants (`d_wall`, surface normal, `1-pb-linear` potential $\varphi_{\text{PB,lin}}$). | `200–500` diverse geometries for cross-pore warm starts; `50–100` for a single-pore family. | **Top ML candidate** (as a lightweight Δ-Transolver++ on `P1` vertices). |
| **Universal Physics Transformers (UPT)**<br>Alkin et al. (2024), [arXiv:2402.12365](https://arxiv.org/abs/2402.12365) | Supernode encoder compresses arbitrary meshes into fixed-size latent tokens; Transformer advances latent state; cross-attention decoder queries arbitrary continuous coordinates $(x, y, z)$. | **High**, provided supernode sampling is **wall-distance stratified** (uniform sampling starves the EDL of latent tokens). Continuous query decoder suits unfitted `ngsxfem` meshes cleanly. | **GPU:** `20–50 ms`<br>**CPU (ONNX):** `~200–450 ms` (estimate) | **Moderate–high** across variable point counts and topologies (mesh- and particle-free). | `300–1,000+` geometries (fixed latent bottleneck requires broad coverage). | **Strong runner-up** (especially for 3D unfitted-mesh / moving-analyte queries). |
| **GINO**<br>Li, Kovachki et al. (2023), [arXiv:2309.00583](https://arxiv.org/abs/2309.00583) | Graph Neural Operator encodes irregular surface/SDF onto a **uniform 3D Cartesian latent grid**, applies 3D FNO, and decodes via GNO. Up to `26,000×` faster than GPU CFD on external vehicle aerodynamics. | **Poor for nanopores (structural mismatch).** A uniform `64³` FFT grid spanning `100 nm` has `1.56 nm` spacing—**11× coarser than `λ_D = 0.14 nm`**. Resolving the EDL on a uniform FFT grid is memory-infeasible without aggressive coordinate stretching. | **GPU:** `25–80 ms`<br>**CPU:** `~400–1,200 ms` (estimate) | **High** on smooth bluff bodies; **poor** on sub-nanometre constrictions. | `500–1,000+` 3D geometries. | **No-Go** in vanilla form; uniform latent FFT grid aliases the double layer. |
| **BSMS-GNN**<br>Cao et al. (2023), [arXiv:2210.02573](https://arxiv.org/abs/2210.02573) | Hierarchical message passing with BFS **bi-stride pooling** directly on mesh topology (prevents spurious cross-wall edges across thin membranes or protein walls). | **High locally**; respects anisotropic boundary meshes without leaking across protein–water interfaces. | **GPU:** `40–150 ms`<br>**CPU:** `>800–2,500 ms` (estimate; irregular scatter/gather limits CPU SIMD) | **High** locally (relative edge features), weaker long-range coupling across `250 nm` reservoirs. | `100–300` meshes. | **Poor CPU fit** (exceeds `<250 ms` laptop budget and complicates ONNX export for variable sparse graphs). |
| **POD-DeepONet**<br>Lu et al. (2022), [arXiv:2111.05512](https://arxiv.org/abs/2111.05512) | Replaces the trunk network with precomputed SVD/POD spatial modes; an MLP branch predicts modal coefficients. | **Exact** within the snapshot mesh's EDL resolution (inherits FEM grading directly). | **GPU:** `<1 ms`<br>**CPU (NumPy/ONNX):** `<5 ms` | **Zero** across different pore meshes or topologies (fixed trunk modes). | `20–80` solves per fixed pore. | **Strictly dominated by physics-based `POD-CECM`** (fewer snapshots, certified residuals, zero ML weights). |
| **Geo-FNO**<br>Li, Huang, Liu, & Anandkumar (2023), [arXiv:2207.05209](https://arxiv.org/abs/2207.05209) | Learns a diffeomorphic map from irregular physical domain to a uniform latent FFT grid. | **Weak** on `1000:1` graded boundary layers; coordinate Jacobians distort near sharp pore necks. | **GPU:** `10–25 ms`<br>**CPU:** `~100–300 ms` (estimate) | **Fails on topology changes** (diffeomorphisms cannot map an open pore onto an analyte-blocked pore or different genus). | `500+` deformed domains. | **No-Go** (diffeomorphism assumption breaks on blocked pores and arbitrary PDB structures). |

### 1.2 Domain-Specific Input Enrichments

Standard neural operators supplied only with raw coordinates $(r, z)$ or $(x, y, z)$ suffer severe spectral bias inside the `0.14–4.3 nm` EDL. Two domain-specific input enrichments are essential for `nanopnp`:

1. **Multi-scale wall-distance features.** Supply $\big(d_{\text{wall}},\, \ln(d_{\text{wall}} + h_{\min}),\, d_{\text{wall}}/\lambda_D,\, e^{-d_{\text{wall}}/\lambda_D},\, \hat{\mathbf{n}}_{\text{wall}}\big)$ from `nanopnp`'s existing wall-distance field (`WallDistanceGate` in [`gates.py`](../src/nanopnp/numerics/gates.py)).
2. **Δ-learning anchored on `1-pb-linear`.** Rather than asking the network to learn $1/r$ atomic-charge singularities and macroscopic reservoir drops from scratch, execute `nanopnp`'s linear Poisson–Boltzmann solve (`1-pb-linear`: `0.17–0.23 s` on `16,562` cells and `1.60 s` on `108,512` cells in [`speed-up.json`](../docs/project/speed-up.json)) and train the operator to predict the **nonlinear ePNP-NS residual correction** $(\Delta\varphi,\, \boldsymbol{\zeta},\, \mathbf{u})$. This mirrors the Δ-learning pattern validated for biomolecular PB solvation by *DynaPB* ([arXiv:2612.14467](https://arxiv.org/abs/2612.14467)).

---

## 2. Hybrid Neural–FEM Acceleration vs. Learned Linear Preconditioners

### 2.1 Neural Warm Starts and the "Spectrally Safe" Trap

Recent numerical-analysis work has converged on **hybrid neural–Newton acceleration** rather than standalone black-box surrogates, while highlighting a failure mode directly analogous to `NUM-17`:

- **Neural Operator Warm Starts (`NOWS`):** Eshaghi et al. ([arXiv:2511.02481](https://arxiv.org/abs/2511.02481)) use neural operators to initialise classical FEM, FDM, FVM, and IGA iterative solvers, leaving existing discretisations intact and achieving up to **90% runtime reduction** while preserving classical convergence guarantees.
- **The "Spectrally Safe" Trap (`NUM-17` analogue):** Oh, Lee, Darbon, and Karniadakis ([arXiv:2606.21828](https://arxiv.org/abs/2606.21828)) prove that neural operators with $\mathcal{O}(10^{-3})$ relative $L_2$ test error still cause Krylov/Newton breakdown on multi-million-DOF 3D problems: average MSE permits localised pointwise physics violations (e.g. $\det F \le 0$ in hyperelasticity; $c_i \le 0$ or $\Phi \ge 1$ in `nanopnp`) that make the discrete Jacobian indefinite. A short, **label-free fine-tuning phase penalising the discrete variational energy** restores definiteness and delivers a **`5.4×` wall-clock speed-up** over incremental continuation on a **6.4M-DOF** 3D nonlinear hyperelasticity problem.
- **Unbalanced Nonlinearities (`NP-Newton` / `FPNO` and `NINO`):** Lee, Liu, Darbon, and Karniadakis ([arXiv:2511.08811](https://arxiv.org/abs/2511.08811)) tackle *unbalanced nonlinearities*—where a small fraction of DOFs (in `nanopnp`, the Stern/EDL layer where $\Phi \to 0.8\text{–}0.99$ and `PotentialIncrementGate` clips global damping) stalls global Newton progress—via a Fixed-Point Neural Operator (`FPNO`). Similarly, *Newton Informed Neural Operators* (`NINO`; Hao, Liu, & Yang, NeurIPS 2024, [arXiv:2405.14096](https://arxiv.org/abs/2405.14096)) train against Newton mappings to remain on the target solution branch with fewer supervised snapshots.

### 2.2 Learned Linear / Multigrid Preconditioners: Wrong Fit for `nanopnp`

Recent learned linear-solver preconditioners include:

- **HINTS** (Zhang et al., *Nature Machine Intelligence* 2024; [arXiv:2208.13273](https://arxiv.org/abs/2208.13273), [arXiv:2210.17392](https://arxiv.org/abs/2210.17392)), alternating DeepONet with classical relaxation;
- **Neural Preconditioning Operator (`NPO`)** (Li, Xiao, Lai, & Wang, 2025; [arXiv:2502.01337](https://arxiv.org/abs/2502.01337)), an AMG-structured Transformer trained with condition and residual losses;
- **Graph Neural Preconditioners (`GNP`)** (Chen, ICLR 2025; [arXiv:2406.00809](https://arxiv.org/abs/2406.00809)), approximating $A^{-1}$ via GNNs over sparse matrices; and
- **Learned Incomplete Factorisation** for GMRES (Häusner, Nieto Juscafresa, & Sjölund, NLDL 2025; [arXiv:2409.08262](https://arxiv.org/abs/2409.08262)) and CG (Häusner, Öktem, & Sjölund, 2023; [arXiv:2305.16368](https://arxiv.org/abs/2305.16368)).

**Engineering verdict:** Do **not** adopt learned linear preconditioners in `nanopnp`:

1. In 2D (`v1.0`), direct UMFPACK already solves each linear system exactly; cutting nonlinear continuation steps (`61 → 4–5`) yields `5–8×` speed-up without introducing learned-factor instability or CPU overhead.
2. In 3D (`v1.5`), `SplitGmres` ([`src/nanopnp/numerics/iterative.py`](../src/nanopnp/numerics/iterative.py)) already converges in **`21` GMRES iterations** for 3-field `pnp` (`212,466` DOFs, `9.02 s` and `0.64 GiB` vs `47.3 s` and `6.0 GiB` for UMFPACK) and **`27–29` iterations** for 5-field `pnp-ns` (`54.2 s` and `3.12 GiB` on `R/12`, `435,028` DOFs; see [`knowledge/06-numerics-fem/06-linear-solvers.md`](../knowledge/06-numerics-fem/06-linear-solvers.md)). Upgrading the coarse solve deterministically with **`PyAMG`** (MIT pure Python/Cython wheel) and wall-normal line-implicit smoothing (see [`./gui-next-design-spec.md`](./gui-next-design-spec.md)) handles arbitrary unseen 3D saddle-point Jacobians with zero training or OOD risk.
3. Conversely, **a single `SplitGmres._cycle(J)` sweep is ideal for OOD detection**: $P^{-1}\mathcal{R}(u_{\text{NN}})$ estimates a preconditioned dual-like residual norm directly using existing solver infrastructure.

### 2.3 Exact Positivity, Steric-Ceiling, and Divergence-Free Parameterisations (`NUM-17`, `PHY-06`)

Naive log-concentration surrogates ($c_j = c_0 e^{w_j}$) enforce `PositivityGate` ($c_j > 0$) **but do not enforce `PackingFractionGate` ($\Phi = \sum_{j=1}^K N_A a_j^3 c_j < 1$, `PHY-05`/`PHY-06`)**. Furthermore, even if nodal values satisfy $0 < \Phi < 1$, a **quadratic `P2` interpolant can overshoot outside $(0, 1)$ at edge midpoints and element centroids**, causing [`newton.py:209`](../src/nanopnp/numerics/newton.py#L209) (`FieldSampler`) to abort before Newton step 1.

**Exact-by-Construction Parameterisation:**

1. **Steric-Bounded Log-Simplex Head (at `P1` vertices only).**
   For $K$ ionic species with excluded molar volumes $v_j = N_A a_j^3$ (`excluded_volume_m3_per_mol` in [`gates.py:517`](../src/nanopnp/numerics/gates.py#L517); default $a_j = 0.5\text{ nm}$ per `PHY-05`), let the network output $K + 1$ unconstrained logits $(\zeta_0, \zeta_1, \dots, \zeta_K)$ at each mesh vertex $\mathbf{x}_v$, where $\zeta_0$ represents free solvent/void volume. Anchor each ionic logit to the linear PB Boltzmann offset $\zeta_{j,\text{PB}} = \ln(v_j c_{j,\text{bulk}}) - z_j \tilde{\varphi}_{\text{PB,lin}}$ (note the exact sign: for a cation $z_j = +1$ near a negative wall $\tilde{\varphi}_{\text{PB,lin}} < 0$, $-z_j \tilde{\varphi}_{\text{PB,lin}} > 0$). Choose a safety ceiling $\Phi_{\max} = 0.90$ (strictly below `PACKING_LIMIT = 1.0`, near `PACKING_WARNING = 0.8`), and set:
   $$\phi_j(\mathbf{x}_v) = \Phi_{\max}\,\frac{\exp(\zeta_j(\mathbf{x}_v))}{\exp(\zeta_0(\mathbf{x}_v)) + \sum_{m=1}^K \exp(\zeta_m(\mathbf{x}_v))}, \qquad c_j(\mathbf{x}_v) = \frac{\phi_j(\mathbf{x}_v)}{v_j}.$$
   At every vertex $v$, this guarantees both $c_j(\mathbf{x}_v) > 0$ (clamped in floating-point arithmetic above $c_{\min} = 10^{-12}\,c_{\text{bulk}}$ so $\ln c_j$ stays finite) and $\Phi(\mathbf{x}_v) = \sum_{j=1}^K \phi_j(\mathbf{x}_v) < \Phi_{\max} < 1$.

2. **Convex `P1 → P2` Elevation Theorem (eliminates midpoint and centroid overshoot).**
   Define the piecewise-linear interpolant $c_j^{(1)} \in V_{h,1}$ from the vertex values $\{c_j(\mathbf{x}_v)\}$ and embed it linearly into `nanopnp`'s `P2` space $V_{h,2}$ (all hierarchical edge/bubble DOFs set to `0`). For any point $\mathbf{x}$ in any simplex $K$—including corners, edge midpoints, centroids, and points pulled inward by `INTERIOR_OFFSET = 1e-4` in `FieldSampler._build_points()`—$\mathbf{x}$ is a convex combination of $K$'s vertices with barycentric weights $\lambda_v \ge 0$, $\sum_v \lambda_v = 1$:
   - *Primal concentration branch:* $c_j^{(1)}(\mathbf{x}) = \sum_v \lambda_v c_j(\mathbf{x}_v) \ge \min_{v \in K} c_j(\mathbf{x}_v) > 0$, and $\Phi(\mathbf{x}) = \sum_v \lambda_v \Phi(\mathbf{x}_v) \le \max_{v \in K} \Phi(\mathbf{x}_v) < \Phi_{\max} < 1$.
   - *Log-variable fallback branch (`NUM-02`, `numerics.log_variables`):* embed $w_j^{(1)} = \ln c_j^{(1)}$ on `P1` vertices instead. By convexity of $\exp(\cdot)$ (Jensen's inequality),
     $$\sum_{j=1}^K v_j \exp\!\big(w_j^{(1)}(\mathbf{x})\big) \le \sum_v \lambda_v \sum_{j=1}^K v_j c_j(\mathbf{x}_v) = \sum_v \lambda_v \Phi(\mathbf{x}_v) < \Phi_{\max} < 1,$$
     while the geometric-mean lower bound $\exp(w_j^{(1)}(\mathbf{x})) = \prod_v c_j(\mathbf{x}_v)^{\lambda_v} \ge \min_{v \in K} c_j(\mathbf{x}_v) > 0$ preserves strict positivity across the entire simplex.

   *Note:* For floating-point rounding safety, the softmax denominator should retain $\exp(\zeta_0) \ge \epsilon_0 > 0$ (e.g. via logit clamping) so $\Phi(\mathbf{x}_v)$ cannot saturate to exact `1.0` in float32.

3. **Divergence-Free Velocity Initialisation ($\nabla \cdot \mathbf{u} = 0$).**
   - *2D-axisymmetric (`v1.0`):* A Stokes stream function $\psi = r^2 \tilde{\psi}$ vanishing on the pore wall yields $u_r = -r\,\partial_z\tilde{\psi}$ and $u_z = 2\tilde{\psi} + r\,\partial_r\tilde{\psi}$, satisfying $\frac{1}{r}\partial_r(r u_r) + \partial_z u_z = 0$ identically. Note that obtaining an $H^1$-conforming continuous velocity from piecewise differentiation of $\tilde{\psi}$ requires either $C^1$ regularity or nodal averaging/projection (which slightly relaxes pointwise divergence-freeness).
   - *Practical ablation baseline:* Because EOF in biological nanopores operates deep in the Stokes regime ($Re \ll 10^{-2}$) and is linearly driven by $-\rho_e \nabla\varphi$, initialising $\mathbf{u}_0 = \mathbf{0}$ (or taking one uncoupled Stokes solve from the predicted body force) avoids velocity-network error altogether. Spike 1 explicitly ablates stream-function $\mathbf{u}_0$ against $\mathbf{u}_0 = \mathbf{0}$.

---

## 3. Physics-Based Non-ML Competitors

Before adopting any neural operator, ML must beat three zero-weight, physics-native baselines:

### 3.1 Online Parametric `POD-DEIM` / `CECM` in `ln c_i`

- **Reference:** Hernandez, Bravo, and Ares de Parga (2024), *"CECM: A continuous empirical cubature method with application to the dimensional hyperreduction of parameterized finite element models"*, *CMAME* **418**, 116552 ([arXiv:2308.03877](https://arxiv.org/abs/2308.03877), DOI: [10.1016/j.cma.2023.116552](https://doi.org/10.1016/j.cma.2023.116552)). Unlike classical DEIM (which can degrade stability on stiff nonlinear PDEs), `ECM`/`CECM` builds a sparse quadrature rule with **strictly positive weights**, preserving discrete variational structure while reducing residual assembly from `108k` elements to `~50–200` cubature points.
- **Packaging and Speed:** Pure NumPy/SciPy (`<500` lines of code, `0 MB` weights, fully `CON-07`/`CON-15` compliant). From `6–20` converged single-pore snapshots in `ln c_i`, a ROM evaluates fields in `<15 ms` on CPU with certified $H^{-1}$ dual-norm residuals computed from a small $r \times r$ Riesz Gram matrix.
- **Where Non-ML ROM Wins:** Single-pore parametric campaigns (`I–V` curves, `[salt]` sweeps, `pH` sweeps, fixed-mesh charge mutations), where `POD-CECM` requires `10–50×` fewer training solves than a neural operator and never drifts outside the governing equations.

### 3.2 Deterministic Coarse-to-Fine Mesh Continuation (Nested Iteration)

- In [`docs/project/speed-up.json`](../docs/project/speed-up.json), the full 15-rung continuation on `tube` (`16,562` cells, `154,230` full-system DOFs) takes **`165.6–240.4 s`** (`3.32–3.52 s` median per full-system linear solve), whereas `whole` (`108,512` cells, `1,000,560` DOFs) takes **`1,468.5 s`** (`32.7 s` median per full-system linear solve).
- Running the 15-rung ladder on a `~12k–16k`-cell coarse mesh, interpolating onto the `108k`-cell production mesh via convex `P1 → P2` projection, and running `4–5` fine-mesh Newton iterations (with adaptive `initial_damping = 0.8`) requires **zero training data, zero ML weights, and works on any unseen 2D or 3D PDB geometry with zero OOD risk**. On `speed-up.json` timings, that projects to **`~300–400 s` (`~3.7–4.9×` deterministic speed-up)**.
- **Benchmarking Rule:** Every neural warm-starter spike must beat **coarse-to-fine mesh continuation**, not merely cold continuation or `NUM-18` neighbour warm starts.

### 3.3 GPU / WebGPU Solvers

- **Browser WebGPU 3D Debye–Hückel:** Analytical Yukawa superposition evaluates in `<15 ms` for any uploaded PDB with zero OOD failure—well suited for instant visual onboarding (see [`./gui-next-design-spec.md`](./gui-next-design-spec.md)), but insufficient as a coupled ePNP-NS warm start (it omits dielectric jumps, steric crowding, bias drop, and EOF).
- **`NVIDIA Warp` / `JAX` GPU backends:** Incompatible with core `nanopnp` (`CON-07` forbids compilers/JIT on the end-user path, and XLA binaries dwarf the core wheel). Appropriate only as a future opt-in HPC extra, never as a laptop accelerator.

### 3.4 Division of Territory

| Query Regime | Winning Method | Rationale |
|---|---|---|
| **Single-pore parameter sweep** (`V`, `[salt]`, `pH`, fixed-geometry charge edits) | **Non-ML (`POD-CECM` ROM + `NUM-18` warm start)** | Needs only `6–20` snapshots, `<15 ms` CPU evaluation, certified $H^{-1}$ residual, zero ML dependencies. |
| **Unseen PDB geometry** (cold first solve, large structural mutations, moving 3D analyte) | **Head-to-head: Coarse-to-Fine FEM vs. Δ-Transolver++ Warm Start** | `POD-CECM` cannot transfer across meshes or topologies. Neural operators earn their keep *only* if Δ-Transolver++ beats coarse-to-fine continuation in CPU wall time without `NUM-17` aborts or OOD failures. |

---

## 4. Biomolecular PB and Nanopore Electrokinetics Literature

| System / Study | Authors, Venue, and Year | Method and Target | Reported Performance | Failure Mode and Lesson for `nanopnp` |
|---|---|---|---|---|
| **SPACIER** | Wu & Luo, *NeurIPS* (2025/2026) | Large-scale benchmark dataset for 3D atomic PB solvation potentials and energies. | Standardises GNN / U-Net / FNO evaluation for biomolecular PB. | Unweighted MSE under-resolves highly charged catalytic or pore residues; **charge- or flux-weighted loss in the lumen/EDL is mandatory**. |
| **PBML** | Chen, Xu, Yang, Cang, Geng, & Wei, *Biophysical Journal* (2024); [arXiv:2312.11482](https://arxiv.org/abs/2312.11482) | ML surrogate trained on `MIBPB` numerical PB solutions for electrostatic solvation free energies. | Generalised-Born-scale speed (`>100×` faster than `MIBPB`) on static structures. | Outputs scalar equilibrium solvation energies only; does not resolve non-equilibrium 3D fields, ion fluxes, or EOF. |
| **DynaPB** | *Preprint* (2026); [arXiv:2612.14467](https://arxiv.org/abs/2612.14467) | Transferable GNN **Δ-learning** correction anchored on analytical Generalised Born (GB) for dynamic PB solvation in MD. | Hundreds of times faster than serial numerical PB while preserving conformational energy differences and forces. | Confirms that **Δ-learning over a cheap physics baseline** (`1-pb-linear` in `nanopnp`) improves transferability over black-box end-to-end prediction. |
| **PINNs for Molecular PB** | Achondo, Chaudhry, & Cooper, *J. Chem. Theory Comput.* **21**(7), 3726–3744 (2025); DOI: [10.1021/acs.jctc.4c01747](https://doi.org/10.1021/acs.jctc.4c01747) | Multi-domain PINNs with Random Fourier Features, scaling layers, and adaptive loss balancing for linear molecular PB. | Relative error `10⁻²–10⁻³` on linear PBE with dielectric jumps. | Per-geometry training is far slower than `nanopnp`'s `1.60 s` linear PB FEM solve and struggles with nonlinear steric coupling. **No-Go for PINNs as interactive solvers.** |
| **PNPic** | Lee, Chao, Cobb, Liu, & Xie (2024); [arXiv:2401.17513](https://arxiv.org/abs/2401.17513) | Local neural network patches conditioned on **coarse-grid FEM input data** for PNP ion-channel models. | Rapidly maps geometry, charge, and concentration perturbations to PNP profiles. | Directly supports the coarse-FEM-plus-local-NN refinement pattern for ion channels; limited to 1D in the published study. |
| **Porous-DeepONet** | Huang, Leng, Lian, & Liu, *Engineering* **39**, 94–103 (2024) | CNN-branch DeepONet learning parametric solution operators for reactive transport and PNP in porous media. | **`~50×`** speed-up over FEM on fixed-domain parametric sweeps. | Assumes fixed spatial representation; does not generalise to arbitrary biomolecular surface meshes. |

**Electrokinetic Sensitivity Warning:** Unlike aerodynamics (where `2%` global pressure $L_2$ error translates roughly to `2%` drag error), nanopore **`Q_EOF`** and **`t+`** arise from cancellations between opposing co-ion and counter-ion currents inside the sub-nanometre constriction EDL. A smooth `2–5%` potential error in the constriction can produce **`20–50%` error in `Q_EOF`**—or even invert its sign near the isoelectric point. Consequently, **standalone neural predictions must never populate verified `FEM ✓` readouts**; they are scientifically valid only as verified warm starts or explicitly badged, OOD-gated previews.

---

## 5. Time-Boxed Spike Plan (`willemsk/nanopnp-spikes`)

Execute three time-boxed experiments (**10–11 working days total**) in `willemsk/nanopnp-spikes` before introducing any ML code into `nanopnp`.

### Spike 1 (3 days): Single-Pore Δ-Physics Warm Start vs. Non-ML Baselines

- **Question:** On `ClyA-AS`, does a bound-preserving **Δ-Transolver** warm-starter beat *both* `NUM-18` neighbour warm starts and zero-ML **coarse-to-fine mesh continuation** + **`POD-CECM`**?
- **Dataset (`~2 CPU-hours` on 4 cores):** `120` 2D-axisymmetric solves on a medium `ClyA-AS` mesh (`~25k` cells) via Latin Hypercube sampling over `V ∈ [−150, +150] mV`, `c_salt ∈ [0.05, 1.0] M`, `pH ∈ [5.0, 9.0]`, and `8` ring-charge perturbations (`±6 e` to `±24 e`). Hold out `20` production-mesh (`108,512` cells, `1.0M` DOFs) cases including high steric packing (`Φ ∈ [0.6, 0.92]`).
- **Model and Ablations:**
  - Lightweight **Δ-Transolver** (`4` Physics-Attention blocks, `M = 48` slices, `d = 96`, `~450k` parameters) operating on `P1` vertices (`~14k` training vertices; zero-shot evaluation on `~55k` production vertices).
  - Vertex inputs: `(r, z, d_wall, ln(d_wall + 0.02), d_wall / λ_D, exp(−d_wall / λ_D), ρ_fixed_smooth, φ_PB_lin, V, ln c_salt, pH)`.
  - Outputs: $\Delta\varphi$ plus the **Steric-Bounded Log-Simplex** $(\zeta_0, \zeta_{\text{Na}}, \zeta_{\text{Cl}})$ ($\Phi_{\max} = 0.90$) elevated linearly `P1 → P2`.
  - Ablations: (i) stream-function $\psi$ velocity head vs. $\mathbf{u}_0 = \mathbf{0}$; (ii) `initial_damping = 0.2` vs. adaptive `initial_damping = 0.8`; (iii) MSE vs. **EDL-weighted MSE + discrete residual penalty** ([arXiv:2606.21828](https://arxiv.org/abs/2606.21828)).
- **Baselines:** (A) Cold 15-rung continuation, (B) `NUM-18` neighbour warm start, (C) **coarse-to-fine mesh continuation (`16k → 108k` cells)**, (D) **`POD-CECM` ROM** (`15` snapshots).
- **Pass/Fail Gates:**
  - `0 / 20` `GateViolationError` (`NUM-17`) on entry and throughout Newton steps.
  - `≤ 5` fine-mesh Newton iterations (`≥ 3×` speed-up over cold continuation) **and** `≥ 1.5×` faster than coarse-to-fine FEM.
  - Pre-Newton preview median error `< 5%` on `I_0`, `< 0.03` absolute on `t+`, `< 15%` on `Q_EOF`.

### Spike 2 (4–5 days): Cross-Geometry OOD Generalisation and `SplitGmres` Residual Gate

- **Question:** Can a geometry-general Δ-Transolver++ warm-start **unseen biological pores (`FraC`, `αHL`)**, and does one `SplitGmres` preconditioner sweep reliably catch OOD failures?
- **Dataset (`~8–12 CPU-hours` on 8 cores):** `300` training solves (`~25k–30k` cells): `180` parametric synthetic pores (conical, hourglass, double-constriction; `r_min ∈ [0.5, 4.0] nm`, `L ∈ [4, 15] nm`, random multi-band wall charges) + `60` `ClyA-AS` + `60` `MspA`. Strict OOD hold-out: `30` solves on unseen **`FraC` (`4TSY`)** and **`αHL` (`7AHL`)** spanning `0.05–1.0 M` plus extreme `0.01 M` (thick EDL) and `2.0 M` (steric-dominated) regimes.
- **Model and OOD Detector:** Compare wall-distance-augmented **Δ-Transolver++** (`64` slices, `~1.5M` parameters) against **Δ-UPT** (`128` wall-stratified latent tokens). Compute the 1-sweep `SplitGmres` score from [`iterative.py`](../src/nanopnp/numerics/iterative.py):
  $$\eta_{\mathcal{R}} = \frac{\|P^{-1}\mathcal{R}(u_{\text{NN}})\|_2}{\|P^{-1}\mathcal{R}(u_{\text{PB,lin}})\|_2}$$
  and calibrate $\eta_{\text{crit}}$ to downgrade uncertain predictions to `OOD · Low Confidence` and fall back to coarse-to-fine FEM.
- **Pass/Fail Gates:**
  - `≥ 95%` recall detecting cases where pre-Newton error exceeds `10%` on `I_0`/`Q_EOF` (or `> 0.05` on `t+`) across held-out `FraC` and `αHL`; Spearman correlation $\rho(\eta_{\mathcal{R}}, \text{QoI error}) \ge 0.85$.
  - Within the calibrated salt/bias range on unseen `FraC` and `αHL`: `≤ 8` Newton steps, `0` `NUM-17` aborts, `≥ 2.5×` speed-up over cold continuation.

### Spike 3 (2–3 days): 3D Scaling, ONNX Runtime (`cp314`) Packaging, and Laptop Benchmark

- **Question:** Does the Spike 2 model scale to 3D meshes (`50k–150k` vertices $\approx$ `435k–1.3M` Taylor–Hood DOFs) within `<250 ms` on a CPU-only laptop while satisfying `CON-07` and `CON-15`?
- **Benchmark:** Export Δ-Transolver++ (`~1.5M` parameters, `~6 MB` FP32 / `~1.5 MB` INT8) to ONNX and benchmark **`onnxruntime`** (official `cp314` wheels ship from `v1.29.0` onwards; verify exact wheel size and target-platform coverage in `uv lock` at implementation time) against CPU `torch` on a 4-core CPU-only machine across `15k`, `55k`, and `150k` vertices.
- **Packaging Check:** Zero `onnxruntime` import in core `nanopnp`; optional `nanopnp-surrogate` registers via extension entry points; weights download *only* on explicit user command (`nanopnp surrogate fetch --verify-sha256`), with zero outbound network traffic during import or solve (`CON-15`).
- **Pass/Fail Gates:**
  - End-to-end CPU inference + `P1 → P2` elevation + 1-sweep residual check `< 250 ms` for `55k` 2D vertices (`< 750 ms` for `150k` 3D vertices).
  - Peak added RAM `≤ 512 MB`; cold import overhead `< 100 ms`; core `nanopnp` wheel delta **`0 bytes`**.

---

## 6. Strategic Go / No-Go Recommendation

1. **Immediate Core Win (`v1.0` / `v1.5` — zero ML, zero risk):** Ship **adaptive `initial_damping`** for warm-started Newton solves ([`newton.py`](../src/nanopnp/numerics/newton.py)) and **coarse-to-fine mesh continuation (`16k → 108k` cells)** in core `nanopnp`. Projected from [`docs/project/speed-up.json`](../docs/project/speed-up.json), this reduces cold production solves from `~24.5 min` to **`~5–7 min`** across every pore geometry with zero OOD risk, zero new dependencies, and full `FR-25` reproducibility.
2. **Keep Rung 2 (`v2.0`) Non-ML (`POD-CECM` in `ln c_i`):** For single-pore parameter sweeps and interactive scrubbing, online `POD-CECM` strictly outperforms neural operators on data efficiency (`6–20` snapshots), CPU latency (`<15 ms`), packaging (`0 MB` weights), and certified $H^{-1}$ residuals.
3. **Conditional GO for `nanopnp-surrogate` (`v2.5+` companion package):**
   - **GO** only if Spikes 1–3 clear **all** pass gates—specifically proving that a `P1`-vertex, steric-simplex **Δ-Transolver++** (anchored on `1-pb-linear`, exported to `onnxruntime`, gated by `SplitGmres` $\eta_{\mathcal{R}}$) beats coarse-to-fine mesh continuation by `≥ 1.5×` on unseen biological pores (`FraC`, `αHL`) with `0%` `NUM-17` aborts and `≥ 95%` OOD recall.
   - **NO-GO** (archive the spike cleanly in `willemsk/nanopnp-spikes`) if coarse-to-fine FEM + `POD-CECM` matches or outperforms Δ-Transolver++ on unseen pores, or if cross-pore generalisation demands `>1,000` expensive 3D training solves.

---

## 7. Primary Bibliography

1. **Wu, H., Luo, H., Wang, H., Wang, J., & Long, M.** (2024). *Transolver: A Fast Transformer Solver for PDEs on General Geometries.* ICML 2024. [arXiv:2402.02366](https://arxiv.org/abs/2402.02366)
2. **Luo, H., Wu, H., Zhou, H., Xing, L., Di, Y., Wang, J., & Long, M.** (2025). *Transolver++: An Accurate Neural Solver for PDEs on Million-Scale Geometries.* [arXiv:2502.02414](https://arxiv.org/abs/2502.02414)
3. **Li, Z., Kovachki, N., Choy, C., Li, B., Kossaifi, J., Otta, S. P., Nabian, M. A., Stadler, M., Hundt, C., Azizzadenesheli, K., & Anandkumar, A.** (2023). *Geometry-Informed Neural Operator for Large-Scale 3D PDEs (GINO).* NeurIPS 2023. [arXiv:2309.00583](https://arxiv.org/abs/2309.00583)
4. **Alkin, B., Fürst, A., Schmid, S., Gruber, L., Holzleitner, M., & Brandstetter, J.** (2024). *Universal Physics Transformers: A Framework For Efficiently Scaling Neural Operators (UPT).* NeurIPS 2024. [arXiv:2402.12365](https://arxiv.org/abs/2402.12365)
5. **Cao, Y., Chai, M., Li, M., & Jiang, C.** (2023). *Efficient Learning of Mesh-Based Physical Simulation with Bi-Stride Multi-Scale Graph Neural Network (BSMS-GNN).* ICML 2023. [arXiv:2210.02573](https://arxiv.org/abs/2210.02573)
6. **Lu, L., Meng, X., Cai, S., Mao, Z., Goswami, S., Zhang, Z., & Karniadakis, G. E.** (2022). *A comprehensive and fair comparison of two neural operators (with practical extensions) based on FAIR data* (POD-DeepONet). *CMAME*, **393**, 114778. [arXiv:2111.05512](https://arxiv.org/abs/2111.05512)
7. **Li, Z., Huang, D. Z., Liu, B., & Anandkumar, A.** (2023). *Fourier Neural Operator with Learned Deformations for PDEs on General Geometries (Geo-FNO).* [arXiv:2207.05209](https://arxiv.org/abs/2207.05209)
8. **Oh, J., Lee, Y., Darbon, J., & Karniadakis, G. E.** (2026). *Spectrally Safe Neural Operator Warm-Starts for Large-Scale Newton Solvers.* [arXiv:2606.21828](https://arxiv.org/abs/2606.21828)
9. **Eshaghi, M. S., Anitescu, C., Valizadeh, N., Wang, Y., Zhuang, X., & Rabczuk, T.** (2025). *NOWS: Neural Operator Warm Starts for Accelerating Iterative Solvers.* [arXiv:2511.02481](https://arxiv.org/abs/2511.02481)
10. **Lee, Y., Liu, S., Darbon, J., & Karniadakis, G. E.** (2025). *A Neural-Operator Preconditioned Newton Method for Accelerated Nonlinear Solvers (NP-Newton / FPNO).* [arXiv:2511.08811](https://arxiv.org/abs/2511.08811)
11. **Hao, W., Liu, X., & Yang, Y.** (2024). *Newton Informed Neural Operator for Computing Multiple Solutions of Nonlinear Partial Differential Equations (NINO).* NeurIPS 2024. [arXiv:2405.14096](https://arxiv.org/abs/2405.14096)
12. **Zhang, E., Kahana, A., Kopaničáková, A., Turkel, E., Ranade, R., Pathak, J., & Karniadakis, G. E.** (2024). *Blending neural operators and relaxation methods in PDE numerical solvers (HINTS).* *Nature Machine Intelligence*. [arXiv:2208.13273](https://arxiv.org/abs/2208.13273)
13. **Kahana, A., Zhang, E., Goswami, S., Karniadakis, G. E., Ranade, R., & Pathak, J.** (2022). *On the Geometry Transferability of the Hybrid Iterative Numerical Solver for Differential Equations.* [arXiv:2210.17392](https://arxiv.org/abs/2210.17392)
14. **Li, Z., Xiao, D., Lai, Z., & Wang, W.** (2025). *Neural Preconditioning Operator for Efficient PDE Solves (NPO).* [arXiv:2502.01337](https://arxiv.org/abs/2502.01337)
15. **Chen, J.** (2025). *Graph Neural Preconditioners for Iterative Solutions of Sparse Linear Systems (GNP).* ICLR 2025. [arXiv:2406.00809](https://arxiv.org/abs/2406.00809)
16. **Häusner, P., Nieto Juscafresa, A., & Sjölund, J.** (2025). *Learning incomplete factorization preconditioners for GMRES.* NLDL 2025. [arXiv:2409.08262](https://arxiv.org/abs/2409.08262)
17. **Häusner, P., Öktem, O., & Sjölund, J.** (2023). *Neural incomplete factorization: learning preconditioners for the conjugate gradient method.* [arXiv:2305.16368](https://arxiv.org/abs/2305.16368)
18. **Hernandez, J. A., Bravo, J. R., & Ares de Parga, S.** (2024). *CECM: A continuous empirical cubature method with application to the dimensional hyperreduction of parameterized finite element models.* *CMAME*, **418**, 116552. [arXiv:2308.03877](https://arxiv.org/abs/2308.03877), DOI: [10.1016/j.cma.2023.116552](https://doi.org/10.1016/j.cma.2023.116552)
19. **Achondo, M. A., Chaudhry, J. H., & Cooper, C. D.** (2025). *An Investigation of Physics Informed Neural Networks to Solve the Poisson–Boltzmann Equation in Molecular Electrostatics.* *J. Chem. Theory Comput.*, **21**(7), 3726–3744. DOI: [10.1021/acs.jctc.4c01747](https://doi.org/10.1021/acs.jctc.4c01747)
20. **Chen, J., Xu, Y., Yang, X., Cang, Z., Geng, W., & Wei, G.-W.** (2024). *Poisson-Boltzmann based machine learning (PBML) model for electrostatic analysis.* *Biophysical Journal*. [arXiv:2312.11482](https://arxiv.org/abs/2312.11482)
21. **Wu, Y., & Luo, R.** (2025/2026). *Spacier: A Dataset for Modeling Electrostatic Poisson–Boltzmann Atomic Solvation Potentials.* NeurIPS.
22. **DynaPB** (2026). *Training on sampled conformations brings learned Poisson-Boltzmann solvation to molecular dynamics.* Preprint. [arXiv:2612.14467](https://arxiv.org/abs/2612.14467)
23. **Lee, H., Chao, Z., Cobb, H., Liu, Y., & Xie, D.** (2024). *A PNP ion channel deep learning solver with local neural network and finite element input data.* [arXiv:2401.17513](https://arxiv.org/abs/2401.17513)
24. **Huang, P., Leng, Y., Lian, C., & Liu, H.** (2024). *Porous-DeepONet: Learning the Solution Operators of Parametric Reactive Transport Equations in Porous Media.* *Engineering*, **39**, 94–103.
25. **Willems, K., Ruić, D., Lucas, F. L. R., Barman, U., Verellen, N., Hofkens, J., Maglia, G., & Van Dorpe, P.** (2020). *Engineering and Modeling the Electrophoretic Trapping of a Single Protein Inside a Nanopore.* *Nanoscale*, **12**, 16775–16795.
