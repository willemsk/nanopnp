"""A stage of one's own: a Python function keyed by its code and the artefacts it reads."""

from __future__ import annotations

import hashlib
import inspect
import re
from collections.abc import Callable, Collection, Mapping
from types import CodeType

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable, CanonicalisationError, canonical
from nanopnp.core.registry import Registry
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    report,
    walk_order,
)
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.io.manifest import STAGE_GROUPS, ManifestRecord

__all__ = ["INSTALLED_STAGES", "FunctionStage", "code_digest", "function_stage", "walked"]

_STAGE_NAME = re.compile(r"[a-z][a-z0-9_-]*")


def _stable_repr(value: object) -> str:
    # A set's order follows the string hash, which each process seeds anew; sorted, it keys alike.
    if isinstance(value, frozenset | set):
        if not value:
            return f"{type(value).__name__}()"
        return f"{type(value).__name__}({{{', '.join(sorted(map(_stable_repr, value)))}}})"
    if type(value) is tuple:
        items = [_stable_repr(each) for each in value]
        return f"({items[0]},)" if len(items) == 1 else f"({', '.join(items)})"
    return repr(value)


def _code_bytes(code: CodeType) -> bytes:
    parts = [code.co_code, repr(code.co_names).encode(), repr(code.co_varnames).encode()]
    for constant in code.co_consts:
        parts.append(
            _code_bytes(constant)
            if isinstance(constant, CodeType)
            else _stable_repr(constant).encode()
        )
    return b"\x00".join(parts)


def code_digest(function: Callable[..., object]) -> str:
    """Return the digest of a function's code and defaults; an edited body is another digest."""
    code = getattr(function, "__code__", None)
    if not isinstance(code, CodeType):
        raise InvalidValueError(
            f"{function!r} has no code to key a stage by. Give a Python function."
        )
    digest = hashlib.sha256(_code_bytes(code))
    digest.update(_stable_repr(getattr(function, "__defaults__", None)).encode())
    keywords = getattr(function, "__kwdefaults__", None)
    if keywords:
        # Added only where there are some, so the digest of a function with none is unchanged.
        digest.update(_stable_repr(tuple(sorted(keywords.items()))).encode())
    return digest.hexdigest()


class FunctionStage:
    """A stage that calls a function on the artefacts named by its parameters.

    Parameters
    ----------
    function
        Called with one artefact per parameter, each parameter named for the stage it reads;
        returns a mapping that becomes the artefact's summary.
    name
        The stage's name; the function's name when ``None``.
    number
        The stage's place after the pipeline's own.
    manifest_group
        The manifest group the artefact's summary is filed in, under ``stages`` and the stage's
        name; ``None`` files it nowhere.

    Raises
    ------
    InvalidValueError
        If ``manifest_group`` names no group a stage of one's own files in.
    """

    def __init__(
        self,
        function: Callable[..., Mapping[str, Canonicalisable]],
        *,
        name: str | None = None,
        number: int,
        manifest_group: str | None = None,
    ) -> None:
        self.function = function
        self.name = name if name is not None else function.__name__
        if manifest_group is not None and manifest_group not in STAGE_GROUPS:
            raise InvalidValueError(
                f"The stage {self.name!r} names the manifest group {manifest_group!r}. A stage of "
                f"one's own files its summary in one of {', '.join(STAGE_GROUPS)}. Name one of "
                "these, or none."
            )
        self.number = number
        self.manifest_group = manifest_group
        self.parameters = tuple(inspect.signature(function).parameters)
        self.digest = code_digest(function)

    @property
    def schema(self) -> str:
        """The schema of the artefacts this stage emits."""
        return f"nanopnp/stage/{self.name}/v0.8"

    def describe(self) -> StageDescription:
        """Return this stage's description."""
        return StageDescription(
            name=self.name,
            number=self.number,
            title=self.name,
            inputs=self.parameters,
            outputs=("the function's mapping",),
            artefact_schema=self.schema,
            takes_workspace=False,
            takes_store=False,
            key_is_artefact=False,
            weight=0.01,
            needs_section=None,
            optional_inputs=(),
        )

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the artefact's summary filed under the stage's manifest group, if it has one."""
        if self.manifest_group is None:
            return ManifestRecord()
        summary = dict(inputs.require(self.name).summary)
        return ManifestRecord(stages={self.manifest_group: {self.name: summary}})

    def key(self, inputs: StageInputs) -> Artefact:
        """Return the artefact ``run`` will produce, without its summary."""
        return Artefact(
            schema=self.schema,
            parameters={"code": self.digest},
            inputs={parameter: inputs.require(parameter).hash for parameter in self.parameters},
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Artefact:
        """Call the function and return its mapping as the artefact's summary."""
        check_cancelled(cancel, self.name)
        report(progress, 0.0, f"calling {self.name}")
        found = self.function(
            **{parameter: inputs.require(parameter) for parameter in self.parameters}
        )
        if not isinstance(found, Mapping):
            raise InvalidValueError(
                f"The stage {self.name!r} returned a {type(found).__name__}. A stage returns a "
                "mapping of names to numbers, text, lists and mappings."
            )
        try:
            canonical(dict(found))
        except CanonicalisationError as error:
            raise InvalidValueError(
                f"The stage {self.name!r} returned a value that cannot be kept: {error}"
            ) from None
        report(progress, 1.0, f"{self.name} done")
        key = self.key(inputs)
        return Artefact(
            schema=key.schema, parameters=key.parameters, inputs=key.inputs, summary=dict(found)
        )


INSTALLED_STAGES: Registry[FunctionStage] = Registry("installed stage", door="stage")
"""The stages installed packages add, walked after the pipeline's in every run."""


def function_stage(
    function: Callable[..., Mapping[str, Canonicalisable]],
    name: str | None,
    *,
    known: Collection[str],
    number: int,
    manifest_group: str | None = None,
) -> FunctionStage:
    """Return the stage of a function, its parameters each naming a stage in ``known``.

    Raises
    ------
    InvalidValueError
        If the name is a stage of the pipeline or not of the form ``[a-z][a-z0-9_-]*``, a
        parameter is variadic or names no stage in ``known``, or ``manifest_group`` names no
        group a stage of one's own files in.
    """
    label = name if name is not None else function.__name__
    if label in walk_order():
        raise InvalidValueError(
            f"{label!r} is a stage of the pipeline. Give your own stage another name."
        )
    if _STAGE_NAME.fullmatch(label) is None:
        raise InvalidValueError(
            f"{label!r} is not a stage name. A stage's name names its artefact schema and its "
            "place in the store, so it has the form [a-z][a-z0-9_-]*."
        )
    variadic = [
        parameter.name
        for parameter in inspect.signature(function).parameters.values()
        if parameter.kind
        in (parameter.VAR_POSITIONAL, parameter.VAR_KEYWORD, parameter.KEYWORD_ONLY)
    ]
    if variadic:
        raise InvalidValueError(
            f"The stage {label!r} takes {', '.join(map(repr, variadic))} as a keyword-only or "
            "variadic parameter. Each parameter names one stage that it reads and receives that "
            "stage's artefact. Make it an ordinary parameter."
        )
    stage = FunctionStage(function, name=label, number=number, manifest_group=manifest_group)
    unknown = [parameter for parameter in stage.parameters if parameter not in known]
    if unknown:
        raise InvalidValueError(
            f"The stage {label!r} reads {', '.join(map(repr, unknown))}, which is no stage "
            f"registered before it. Its parameters are named for the stages it reads: "
            f"{', '.join(sorted(known))}."
        )
    return stage


def walked(stages: Mapping[str, FunctionStage] | None = None) -> dict[str, FunctionStage]:
    """Return the installed stages, then ``stages``, in the order a walk takes them."""
    return {**dict(INSTALLED_STAGES.items()), **(stages or {})}
