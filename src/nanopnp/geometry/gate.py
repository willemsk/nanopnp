"""Stage 5's gate refusal: a region that fails a junction or naming criterion."""

from __future__ import annotations

from collections.abc import Sequence

from nanopnp.core.errors import EXIT_GATE, NanopnpError

__all__ = ["RegionGateError", "at_point"]


class RegionGateError(NanopnpError):
    """Stage 5's region failed a junction criterion.

    Parameters
    ----------
    criterion
        The criterion that failed, e.g. ``"chord clearance"``.
    """

    exit_code = EXIT_GATE

    def __init__(
        self,
        criterion: str,
        measured: str,
        threshold: str,
        where: str,
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
    ) -> None:
        self.criterion = criterion
        self.measured = measured
        self.threshold = threshold
        self.where = where
        super().__init__(
            f"Stage 5 junction gate, {criterion}: {measured}, {where}. The gate asks for "
            f"{threshold} (section 5.2.1 NOTE on the membrane junction on any profile, FR-09).",
            case_paths=case_paths,
            file=file,
        )


def at_point(r_nm: float, z_nm: float) -> str:
    """Return where a refusal is, as its message names a point."""
    return f"at (r, z) = ({r_nm:.4f}, {z_nm:.4f}) nm"
