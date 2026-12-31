"""The Analysis suite's view-model: a project's runs, their fields, maps, cuts and comparisons."""

from __future__ import annotations

from nanopnp.core.quantities import recorded_name
from nanopnp.gui.web.analysis.charts import (
    GlobalDataset,
    GlobalRun,
    GlobalSweep,
    cut_chart,
    cut_extremes,
    global_chart,
    group_words,
    iv_chart,
    point_chart,
    probe_quantities,
    row_name,
    section_chart,
    section_current_chart,
    stacked,
    swept_in,
    swept_units,
)
from nanopnp.gui.web.analysis.maps import (
    MAP_CELLS,
    Positive,
    dark_palette,
    field_title,
    map_palette,
    quantities_of,
)
from nanopnp.gui.web.analysis.model import UNKNOWN_DEVIATIONS, AnalysisModel, RunChoice

__all__ = [
    "MAP_CELLS",
    "UNKNOWN_DEVIATIONS",
    "AnalysisModel",
    "GlobalDataset",
    "GlobalRun",
    "GlobalSweep",
    "Positive",
    "RunChoice",
    "cut_chart",
    "cut_extremes",
    "dark_palette",
    "field_title",
    "global_chart",
    "group_words",
    "iv_chart",
    "map_palette",
    "point_chart",
    "probe_quantities",
    "quantities_of",
    "recorded_name",
    "row_name",
    "section_chart",
    "section_current_chart",
    "stacked",
    "swept_in",
    "swept_units",
]
