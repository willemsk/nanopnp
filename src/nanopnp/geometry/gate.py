"""Stage 5's gate refusal: a region that fails a junction or naming criterion."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from nanopnp.core.errors import EXIT_GATE, NanopnpError, numbered

__all__ = ["RegionGateError", "at_point"]


class RegionGateError(NanopnpError):
    """Stage 5's region failed a junction criterion.

    Parameters
    ----------
    criterion
        The criterion that failed, e.g. ``"chord clearance"``.
    numbers
        What it measured, by name, a length in nm where the name ends ``_nm``.
    """

    exit_code = EXIT_GATE

    rule = ("FR-09", "§5.2.1")

    def __init__(
        self,
        criterion: str,
        measured: str,
        threshold: str,
        where: str,
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
        numbers: Mapping[str, float] | None = None,
    ) -> None:
        self.criterion = criterion
        self.numbers = numbered(numbers)
        self.measured = measured
        self.threshold = threshold
        self.where = where
        super().__init__(
            f"Stage 5 junction gate, {criterion}: {measured}, {where}. The gate asks for "
            f"{threshold}.",
            case_paths=case_paths,
            file=file,
            rule=rule,
        )


def at_point(r_nm: float, z_nm: float) -> str:
    """Return where a refusal is, as its message names a point."""
    return f"at (r, z) = ({r_nm:.4f}, {z_nm:.4f}) nm"
