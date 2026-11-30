"""The registrar: the one object an installed package registers through."""

from __future__ import annotations

import hashlib
import inspect
from collections.abc import Callable
from typing import ClassVar

from nanopnp.core import extensions
from nanopnp.materials import models as corrections
from nanopnp.mesh.meshers import MesherBuilder, register_mesher
from nanopnp.numerics.linear import SolverBuilder, register_solver
from nanopnp.physics import stabilisation
from nanopnp.physics.interface import ModelBuilder, ModelDeclaration
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.nernst_planck import StericForm
from nanopnp.physics.registry import coupled_variant, register_model
from nanopnp.physics.steric import register_steric_model
from nanopnp.pipeline.extension import code_digest
from nanopnp.post.outputs import Extractor, KeyParameters, Need, register_output

__all__ = ["Registrar", "handed_digest"]


def _class_functions(klass: type) -> list[Callable[..., object]]:
    found: list[Callable[..., object]] = []
    for name in sorted(vars(klass)):
        member = vars(klass)[name]
        if isinstance(member, staticmethod | classmethod):
            member = member.__func__
        if inspect.isfunction(member):
            found.append(member)
    return found


def handed_digest(*objects: object) -> str:
    """Return the sha256 over the code of each object handed to a door, in order.

    A function is digested by itself and a class by each function of its own namespace in
    name order; None is skipped, and anything else is refused, since its code cannot be keyed.
    """
    digest = hashlib.sha256()
    for handed in objects:
        if handed is None:
            continue
        functions = _class_functions(handed) if inspect.isclass(handed) else [handed]
        for function in functions:
            if not inspect.isfunction(function):
                raise TypeError(
                    f"{handed!r} has no code to key a result by; hand a Python function or a class"
                )
            digest.update(code_digest(function).encode())
    return digest.hexdigest()


def _term_code(term: KernelTerm) -> tuple[object, ...]:
    return (
        *(contribution.build for contribution in term.contributions),
        term.drift,
        term.force,
    )


class Registrar:
    """The doors through which one installed extension registers.

    ``API_VERSION`` is the version of the extension interface: its doors, the records a door
    takes and the arguments the library passes to a function handed through one. It rises by
    one with a change an extension written for it would not survive, any of these removed,
    renamed or changed in meaning; an addition raises nothing.

    Parameters
    ----------
    package
        The distribution that declared the entry point.
    entry_point
        The entry point as ``name = value``.
    """

    API_VERSION: ClassVar[int] = 1

    def __init__(self, package: str, version: str, entry_point: str) -> None:
        self.package = package
        self.version = version
        self.entry_point = entry_point
        self.declared = False

    def written_for(self, version: int) -> None:
        """Declare the interface version the extension was written for; another is refused."""
        if version != self.API_VERSION:
            raise ValueError(
                f"written for extension interface {version}; this nanopnp provides "
                f"{self.API_VERSION}"
            )
        self.declared = True

    def _open(self, door: str) -> None:
        if not self.declared:
            raise ValueError(f"{door} called before registrar.written_for({self.API_VERSION})")

    def _record(self, kind: str, name: str, digest: str) -> None:
        extensions.record(
            extensions.Registration(
                kind=kind,
                name=name,
                package=self.package,
                version=self.version,
                entry_point=self.entry_point,
                digest=digest,
            )
        )

    def model(self, name: str, builder: ModelBuilder, declaration: ModelDeclaration) -> None:
        """Register a physics model, selected by ``physics.model``."""
        self._open("model")
        self._register_model(name, builder, declaration)

    def _register_model(
        self, name: str, builder: ModelBuilder, declaration: ModelDeclaration
    ) -> None:
        terms = (_term_code(term) for term in declaration.kernel_terms)
        digest = handed_digest(builder, *(code for each in terms for code in each))
        register_model(name, builder, declaration)
        self._record("model", name, digest)

    def variant(self, name: str, of: str, add: tuple[KernelTerm, ...]) -> None:
        """Register a coupled model ``of`` with the terms ``add`` appended, as a model."""
        self._open("variant")
        builder, declaration = coupled_variant(name, of, tuple(add))
        self._register_model(name, builder, declaration)

    def correction_model(self, name: str, builder: corrections.ModelBuilder) -> None:
        """Register a correction model, selected by ``electrolyte.corrections.<p>.model``."""
        self._open("correction_model")
        digest = handed_digest(builder)
        if name in corrections.registered_models():
            raise ValueError(f"correction model {name!r} is already registered")
        corrections.register(name, builder)
        self._record("correction_model", name, digest)

    def steric_model(self, name: str, form: StericForm) -> None:
        """Register a steric form, selected by ``electrolyte.corrections.steric.model``."""
        self._open("steric_model")
        digest = handed_digest(form)
        register_steric_model(name, form)
        self._record("steric_model", name, digest)

    def stabilisation(self, name: str, builder: stabilisation.ModelBuilder) -> None:
        """Register a stabilisation mode, selected by ``numerics.stabilisation``."""
        self._open("stabilisation")
        digest = handed_digest(builder)
        stabilisation.register(name, builder)
        self._record("stabilisation", name, digest)

    def solver(self, name: str, builder: SolverBuilder) -> None:
        """Register a linear solver, selected by ``numerics.linear.solver``."""
        self._open("solver")
        digest = handed_digest(builder)
        register_solver(name, builder)
        self._record("solver", name, digest)

    def mesher(self, name: str, builder: MesherBuilder) -> None:
        """Register a mesher, selected by ``numerics.mesh.backend``."""
        self._open("mesher")
        digest = handed_digest(builder)
        register_mesher(name, builder)
        self._record("mesher", name, digest)

    def output(
        self,
        name: str,
        *,
        needs: frozenset[Need] | set[Need] = frozenset(),
        extract: Extractor | None = None,
        parameters: KeyParameters | None = None,
        export: bool = False,
        refusal: str | None = None,
    ) -> None:
        """Register an output, selected by an entry of ``outputs``."""
        self._open("output")
        digest = handed_digest(extract, parameters)
        register_output(
            name,
            needs=needs,
            extract=extract,
            parameters=parameters,
            export=export,
            refusal=refusal,
        )
        self._record("output", name, digest)
