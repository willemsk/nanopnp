"""Which picture each slide shows, how the slide is laid out, and where a formula is cut."""

from __future__ import annotations

ABOVE, BESIDE, ROW = "above", "beside", "above row"
"""The text above the picture, the text at its left, and the equation at the picture's side."""

VISUALS: dict[str, tuple[str, str]] = {
    "0-01": ("D0-01", BESIDE),
    "0-02": ("G3", ABOVE),
    "0-03": ("D0-03", ABOVE),
    "1-01": ("1-a", ABOVE),
    "1-02": ("D1-02", ABOVE),
    "1-03": ("S1-2", ABOVE),
    "1-04": ("A1-1", BESIDE),
    "1-05": ("recall-mesh", ""),
    "2-01": ("D2-01", BESIDE),
    "2-02": ("D2-02", ROW),
    "2-03": ("S2-1", ABOVE),
    "2-04": ("A2-1", ABOVE),
    "2-05": ("2-b", ABOVE),
    "2-06": ("S2b-1", ABOVE),
    "2-07": ("D2b-07", BESIDE),
    "2-08": ("S2b-2", ABOVE),
    "2-09": ("recall-circuit", ""),
    "3-01": ("3-a", BESIDE),
    "3-02": ("3-b", BESIDE),
    "3-03": ("I3-1", ABOVE),
    "3-04": ("S3-2", ABOVE),
    "3-05": ("recall-pore", ""),
    "4-01": ("D4-01", ABOVE),
    "4-02": ("4-b", BESIDE),
    "4-03": ("4-e", BESIDE),
    "4-04": ("S4-1", BESIDE),
    "4-05": ("S4-2", BESIDE),
    "4-06": ("4-c", ABOVE),
    "4-07": ("recall-ion", ""),
    "5a-01": ("D5a-01", BESIDE),
    "5a-02": ("D5a-02", ABOVE),
    "5a-03": ("S5a-2", BESIDE),
    "5a-04": ("5a-b", ABOVE),
    "5a-05": ("D5a-05", BESIDE),
    "5a-06": ("recall-rim", ""),
    "5b-01": ("5b-b", BESIDE),
    "5b-02": ("D5b-04", BESIDE),
    "5b-03": ("A5b-1", ABOVE),
    "5b-04": ("I5b-1", BESIDE),
    "5b-05": ("recall-friction", ""),
    "5c-01": ("D5c-01", BESIDE),
    "5c-02": ("S5c-1", BESIDE),
    "5c-03": ("5c-a", ABOVE),
    "5c-04": ("A5c-1", BESIDE),
    "5c-05": ("recall-reactions", ""),
}
"""The module of ``page/modules`` for each slide. A conclusion has a layout of its own."""

CUTS: dict[str, list[str | tuple[str, int]]] = {
    "1.3": [
        (r"\frac{\mathrm dJ}{\mathrm dp}", 0),
        "=",
        (r"\frac{\partial J}{\partial p}", 1),
        "+",
        (r"\boldsymbol\lambda^{\top}", 2),
        (r"\frac{\partial\mathbf R}{\partial p}", 3),
    ],
    "2.5": [
        ("G_i", 0),
        r"=\Bigl[",
        (r"\frac{L}{g_i}", 1),
        "+",
        (r"\frac{1}{2R\kappa_i}", 2),
        r"\Bigr]^{-1}",
    ],
    "3.2": [
        ("F(z)", 0),
        "=",
        (r"\gamma(z)", 1),
        r"\bigl[",
        (r"\bar u_z", 2),
        "+",
        (r"\mu_e\bar E_z", 3),
        r"\bigr]",
    ],
    "4.1": [
        ("D_i", 0),
        "=",
        (
            r"\frac16\,\frac{\mathrm d}{\mathrm dt}"
            r"\big\langle\lvert\Delta\mathbf r_i(t)\rvert^2\big\rangle",
            1,
        ),
        "+",
        (r"\frac{2.837\,k_BT}{6\pi\eta L}", 2),
    ],
    "5a.3": [
        (r"\mathbf{J}_i", 0),
        "=",
        (r"-\mu_i c_i\nabla\tilde\mu_i", 1),
        "+",
        (r"c_i\mathbf{u}", 2),
    ],
    "5b.1": [
        (r"-\frac{c_+}{RT}\nabla\tilde\mu_+", 0),
        "=",
        (r"\frac{\mathbf{N}_+}{\mathcal{D}_+}", 1),
        "+",
        (
            r"\frac{\xi}{\langle c\rangle}\left(c_-\mathbf{N}_+ - c_+\mathbf{N}_-\right)",
            2,
        ),
    ],
    "5c.5": [
        r"\nabla\cdot\bigl(",
        (r"\mathbf J_\mathrm{HB}+\mathbf J_\mathrm B", 0),
        r"\bigr) = 0,\qquad \nabla\cdot\bigl(",
        (r"\mathbf J_\mathrm H-\mathbf J_\mathrm{OH}+\mathbf J_\mathrm{HB}", 1),
        r"\bigr) = 0",
    ],
}
"""Each formula from left to right. A pair is a term with the place of its label in the writer's
list, and a term that no pair names stands with its label on a line below the formula."""
