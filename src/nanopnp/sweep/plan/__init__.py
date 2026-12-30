"""The sweep plan: the points, the warm-start forest, and every check made before a solve."""

from __future__ import annotations

from nanopnp.sweep.plan.checks import (
    MESH_ERROR,
    POINT_SCHEMA,
    SIZE_SCALE,
    SWEEP_ONLY_OUTPUTS,
    WARM_START_BARRIERS,
    Point,
    SweepPlanError,
)
from nanopnp.sweep.plan.checks import _identify as _identify
from nanopnp.sweep.plan.plan import (
    PLAN_FILENAME,
    Outline,
    SweepPlan,
    build_plan,
    outline_plan,
    plan_from_document,
    read_plan,
    write_plan,
)

__all__ = [
    "MESH_ERROR",
    "PLAN_FILENAME",
    "POINT_SCHEMA",
    "SIZE_SCALE",
    "SWEEP_ONLY_OUTPUTS",
    "WARM_START_BARRIERS",
    "Outline",
    "Point",
    "SweepPlan",
    "SweepPlanError",
    "build_plan",
    "outline_plan",
    "plan_from_document",
    "read_plan",
    "write_plan",
]
