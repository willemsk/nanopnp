"""The workbench's suites and the tools whose panes set a model's or a study's values."""

from __future__ import annotations

from dataclasses import dataclass

from nanopnp.io.project import Suite as SuiteId
from nanopnp.io.switches import SWITCHES

__all__ = ["CORRECTED", "SUITES", "Suite", "Tool"]


@dataclass(frozen=True)
class Tool:
    """One tool of a suite: its identifier, its title and the case values it sets.

    Parameters
    ----------
    id
        The tool's identifier within its suite.
    fields
        The dotted case paths the tool's pane sets, in the order it lists them.
    parts
        The case paths the tool sets through its parts, drawn as a list of parts opened one at a
        time or as a table with a row per part.
    conditional
        The case paths the tool's pane sets for some models alone, such as an idealised pore's
        radius, which a problem or a change naming them opens it at.
    """

    id: str
    title: str
    fields: tuple[str, ...] = ()
    parts: tuple[str, ...] = ()
    conditional: tuple[str, ...] = ()


@dataclass(frozen=True)
class Suite:
    """One suite of the frame and its tools (docs/design/workbench.md)."""

    id: SuiteId
    title: str
    tools: tuple[Tool, ...]


CORRECTED: tuple[str, ...] = ("diffusivity", "mobility", "viscosity", "permittivity", "density")
"""The properties an electrolyte corrects, each by a model with a concentration and a wall part."""


SUITES: tuple[Suite, ...] = (
    Suite(
        "molecular",
        "Molecular",
        (
            Tool(
                "prepare",
                "Prepare structure",
                (
                    "structure.source.path",
                    "structure.source.chains",
                    "structure.symmetry.point_group",
                    "structure.symmetry.axis",
                ),
            ),
            Tool(
                "ensemble",
                "Ensemble",
                (
                    "structure.ensemble.trajectory",
                    "structure.ensemble.frames.count",
                    "structure.ensemble.frames.last_ns",
                ),
            ),
            Tool(
                "protonation",
                "Protonation",
                ("charge.ph", "charge.forcefield", "charge.titration"),
            ),
            Tool("edit", "Charge edit", ("charge.edits",)),
            Tool("view", "View"),
            # A molecular model's exposed values are chosen here alone.
            Tool("exposed", "Exposed values"),
        ),
    ),
    Suite(
        "meso",
        "Meso",
        (
            Tool(
                "density",
                "Density",
                (
                    "geometry.density.grid_spacing_nm",
                    "geometry.density.sharpness",
                    "geometry.density.atoms",
                ),
            ),
            Tool(
                "outline",
                "Outline",
                (
                    "geometry.contour.isolevel",
                    "geometry.contour.smoothing",
                    "geometry.contour.spline",
                    "geometry.contour.simplify_tol_nm",
                ),
                conditional=("inputs.profile",),
            ),
            Tool("charge", "Charge map", ("charge.dielectric_transition_nm",)),
        ),
    ),
    Suite(
        "continuum",
        "Continuum",
        (
            Tool(
                "region",
                "Region",
                (
                    "geometry.membrane.thickness_nm",
                    "geometry.membrane.centre_z_nm",
                    "geometry.reservoir.radius_nm",
                    "charge.exclusion_offset_nm",
                ),
                conditional=("geometry.pore.radius_nm",),
            ),
            Tool(
                "mesh",
                "Mesh",
                ("numerics.mesh.backend", "numerics.mesh.size_scale"),
                (
                    "numerics.mesh.maxh_nm",
                    "numerics.mesh.sizes.protein_nm",
                    "numerics.mesh.sizes.electrolyte_nm",
                    "numerics.mesh.sizes.arc_nm",
                    "numerics.mesh.sizes.axis_in_pore_nm",
                    "numerics.mesh.wall_h_nm",
                ),
            ),
            # A continuum model's exposed values are chosen here alone.
            Tool("exposed", "Exposed values"),
        ),
    ),
    Suite(
        "physics",
        "Physics",
        (
            Tool(
                "equations",
                "Equations",
                (
                    "physics.model",
                    "physics.terms",
                    *(record.path for record in SWITCHES),
                    *(f"numerics.elements.{name}" for name in ("phi", "c", "u", "p")),
                    "numerics.stabilisation",
                ),
            ),
            Tool(
                "electrolyte",
                "Electrolyte",
                (
                    "electrolyte.parameters",
                    "electrolyte.species",
                    "electrolyte.concentration_M",
                    "electrolyte.trans_concentration_M",
                    "electrolyte.temperature_K",
                    "electrolyte.driver",
                ),
                (
                    *(
                        f"electrolyte.corrections.{name}.{part}"
                        for name in CORRECTED
                        for part in ("model", "concentration", "wall")
                    ),
                    "electrolyte.corrections.steric.model",
                    "electrolyte.corrections.steric.a_ion_nm",
                    "electrolyte.corrections.steric.a_water_nm",
                    "numerics.wall_distance.sources",
                    "numerics.wall_distance.max_distance_nm",
                ),
            ),
            Tool(
                "conditions",
                "Conditions",
                (
                    "boundary_conditions.bias_V",
                    "boundary_conditions.ground",
                    "boundary_conditions.walls.ion_flux",
                    "boundary_conditions.walls.slip",
                    "physics.solid_permittivities",
                ),
                conditional=("boundary_conditions.wall_charge_C_m2",),
            ),
            Tool("names", "Variable names", parts=("physics.names",)),
            Tool("exposed", "Exposed values"),
        ),
    ),
    Suite(
        "study",
        "Study",
        (
            Tool("overview", "Overview"),
            Tool(
                "setup",
                "Study setup",
                (
                    "models.molecular",
                    "models.continuum",
                    "models.physics",
                    "outputs",
                    "numerics.continuation",
                ),
            ),
            Tool("sweep", "Sweep"),
            Tool("runs", "Runs"),
        ),
    ),
    Suite(
        "analysis",
        "Analysis",
        # The Analysis suite serves its own views and has no tool here.
        (),
    ),
)
