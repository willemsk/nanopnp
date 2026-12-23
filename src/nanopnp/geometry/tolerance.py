"""The geometric tolerance the analytic geometries and the analyte share."""

from __future__ import annotations

# Its own module so mesh.primitives and geometry.analyte avoid loading pydantic and yaml.
TOL_NM = 1e-9

ARC_RTOL = 1e-9
"""How far a point of a reservoir's arc may lie from it, relative to the reservoir's radius."""
