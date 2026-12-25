"""Every job of Spike 4, by name, as the runtime reads it."""

from __future__ import annotations

from itertools import product
from typing import Any

BULK_LENGTH_NS = {"water": (3, 10), "b1": (5, 40), "b01": (5, 40), "large": (1, 20)}
# A job runs under four hours: long replicas are cut in jobs that hand on their checkpoint.
PIECE_NS = {"water": 10, "b1": 20, "b01": 20, "large": 10}
WALL_REPLICAS, WALL_NS = 5, 10
STRESS_REPLICAS, STRESS_NS = 3, 5


def walls() -> dict[str, dict[str, Any]]:
    """Return the jobs of the three walls."""
    found: dict[str, dict[str, Any]] = {}

    def add(name: str, kind: str, **rest: object) -> None:
        found[name] = {"id": name, "kind": kind, **rest}

    own = [f"equil-M-{system}" for system in ("water", "b1", "b01")]
    first = "equil-wall-W2p"  # the waters are counted on it; W2 keeps the number within 1 %
    how: dict[str, dict[str, object]] = {
        "W2p": {"waters": 7600, "needs": own},
        "W1": {"waters_from": "W2p", "fixed": True, "needs": [*own, first]},
        "W2": {"waters_from": "W2p", "within": 0.01, "needs": [*own, first]},
    }
    for variant, given in how.items():
        add(f"equil-wall-{variant}", "wall-equilibrate", variant=variant, **given)
        for replica in range(WALL_REPLICAS):
            add(
                f"wall-{variant}-r{replica}",
                "wall",
                variant=variant,
                replica=replica,
                to_ns=WALL_NS,
                needs=[f"equil-wall-{variant}"],
            )
    return found


def jobs() -> dict[str, dict[str, Any]]:
    """Return the jobs of Stage 0 and of the production."""
    found: dict[str, dict[str, Any]] = {}

    def add(name: str, kind: str, **rest: object) -> None:
        found[name] = {"id": name, "kind": kind, **rest}

    for model in ("M", "O"):
        for system, (replicas, length) in BULK_LENGTH_NS.items():
            if system == "large" and model == "O":
                continue
            equil = f"equil-{model}-{system}"
            add(equil, "equilibrate", model=model, system=system)
            for replica in range(replicas):
                before = None
                for first in range(0, length, PIECE_NS[system]):
                    name = f"{system}-{model}-r{replica}-{first:02d}"
                    more = {"resume": before} if before else {}
                    add(
                        name,
                        "bulk",
                        model=model,
                        system=system,
                        replica=replica,
                        from_ns=first,
                        to_ns=first + PIECE_NS[system],
                        needs=[equil, before] if before else [equil],
                        **more,
                    )
                    before = name
    for replica in range(STRESS_REPLICAS):
        add(
            f"stress-M-r{replica}",
            "stress",
            model="M",
            system="water",
            replica=replica,
            to_ns=STRESS_NS,
            needs=["equil-M-water"],
        )

    found |= walls()
    timed = [("M", s) for s in BULK_LENGTH_NS] + [("O", s) for s in ("water", "b1", "b01")]
    for model, system in timed:
        add(f"time-{model}-{system}", "timing", model=model, system=system, alone=True)
    for model, system in (*timed[:3], *timed[4:]):  # the first five shared the GPU with a test
        add(f"again-{model}-{system}", "timing", model=model, system=system, alone=True)
    add("time-M-wall", "timing", model="M", system="wall-W1", waters=7600, alone=True)
    add("time-M-stress", "timing", model="M", system="water", stress=True, alone=True)
    add("time-M-b1-file", "timing", model="M", system="b1", pair_form="file", alone=True)
    add("time-M-b01-file", "timing", model="M", system="b01", pair_form="file", alone=True)
    for kind in ("pair", "mps"):  # two at once, without NVIDIA's MPS and with it
        for pair in range(2):
            for system in ("b1", "b01", "wall-W1"):
                add(
                    f"{kind}{pair}-{system}",
                    "timing",
                    model="M",
                    system=system,
                    waters=7600,
                    seconds=60,
                    **({"needs": ["again-M-water"]} if kind == "pair" else {}),
                )
    for system, pair in product(("b1", "b01", "wall-W1"), range(2)):  # the L4's gate, under MPS
        name = f"L4-mps{pair}-{system}"
        add(name, "timing", model="M", system=system, waters=7600, seconds=60)
    for gpu in ("L4", "G4", "A100"):
        add(f"time-{gpu}-large", "timing", model="M", system="large", alone=True)
    add("check", "check", alone=True)
    add("survival", "survival", model="M", seconds=7200, alone=True)
    add("survival-2", "survival", model="M", seconds=7200, alone=True)  # detached from the kernel
    add("survival-3", "survival", model="M", seconds=7200, alone=True)  # and a kernel call a poll
    add("smoke", "survival", model="M", seconds=60, alone=True)
    add("idle", "survival", model="M", seconds=3600, alone=True)
    add("restart", "restart", model="M", needs=["survival"], resume="survival", alone=True)
    return found


JOBS = jobs()
