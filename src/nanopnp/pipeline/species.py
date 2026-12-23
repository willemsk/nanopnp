"""The case check of the species against the correction files the case names."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from nanopnp.core.errors import listed
from nanopnp.core.paths import reads_a_file
from nanopnp.io.case import CaseValidationError, Electrolyte
from nanopnp.materials.corrections import load_corrections
from nanopnp.materials.models import SPECIES_PROPERTIES


def check_species_held(electrolyte: Electrolyte, files: Mapping[str, Path]) -> None:
    """Refuse a species that a correction file the block reads for each ion does not hold.

    Parameters
    ----------
    files
        The files of the corrections named by a path, by case key.
    """
    named = {"electrolyte.parameters": electrolyte.parameters}
    for prop in sorted(SPECIES_PROPERTIES):
        named[f"electrolyte.corrections.{prop}.model"] = getattr(
            electrolyte.corrections, prop
        ).model
    readers: dict[str, list[str]] = {}
    for key, name in named.items():
        # ``none`` and an installed package's model read no file.
        if reads_a_file(name):
            readers.setdefault(name, []).append(key)
    problems: list[str] = []
    paths: list[str] = []
    for name, keys in readers.items():
        held = load_corrections(files.get(keys[0], name)).species
        for index, species in enumerate(electrolyte.species):
            if species.name in held:
                continue
            # The file's keys first: the workbench sets the file, and shows the ions it gives.
            paths += [*keys, f"electrolyte.species.{index}.name"]
            problems.append(
                f"electrolyte.species[{index}].name is {species.name!r}, but the correction file "
                f"{name!r} has no such species. It has {listed(sorted(held))}. "
                f"The case names this file in {listed(keys)}. Use a species that the file has, "
                f"or name a correction file that has {species.name!r}."
            )
    if problems:
        raise CaseValidationError(
            " ".join(problems), case_paths=tuple(dict.fromkeys(paths)), rule=("§5.3.1",)
        )
