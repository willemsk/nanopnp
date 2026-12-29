"""Stage 5: CAD assembly of a pore profile into the tagged region (FR-09)."""

from __future__ import annotations

from nanopnp.geometry.gate import RegionGateError
from nanopnp.geometry.profile import profile_digest
from nanopnp.geometry.region.faces import (
    EXCLUSION,
    assemble_faces,
    best_chord,
    build_region,
    distance_to_loop,
    distance_to_segments,
    exclusion_shell,
    lumen_interval,
    name_region,
    protein_water_edges,
)
from nanopnp.geometry.region.graph import (
    GRAPH_AREA_RTOL,
    RegionGraph,
    check_junction,
    measure,
    membrane_radii,
    region_graph,
)
from nanopnp.geometry.region.record import (
    GRID_NM,
    MembraneRecord,
    RegionRecord,
    on_grid,
    read_idealised_region,
    read_region,
    to_model_frame,
    write_region,
)
from nanopnp.geometry.region.stage import (
    JUNCTION_CLEARANCE_NM,
    KEY_CONSTANTS,
    PAYLOAD_NAME,
    RegionStage,
    derive_idealised_region,
    derive_region,
)

__all__ = [
    "EXCLUSION",
    "GRAPH_AREA_RTOL",
    "GRID_NM",
    "JUNCTION_CLEARANCE_NM",
    "KEY_CONSTANTS",
    "PAYLOAD_NAME",
    "MembraneRecord",
    "RegionGateError",
    "RegionGraph",
    "RegionRecord",
    "RegionStage",
    "assemble_faces",
    "best_chord",
    "build_region",
    "check_junction",
    "derive_idealised_region",
    "derive_region",
    "distance_to_loop",
    "distance_to_segments",
    "exclusion_shell",
    "lumen_interval",
    "measure",
    "membrane_radii",
    "name_region",
    "on_grid",
    "profile_digest",
    "protein_water_edges",
    "read_idealised_region",
    "read_region",
    "region_graph",
    "to_model_frame",
    "write_region",
]
