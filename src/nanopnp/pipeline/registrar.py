"""The registrar: the one object an installed package registers through."""

from __future__ import annotations

import functools
import hashlib
import inspect
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import ClassVar

from nanopnp.charge.fields import CHARGE_FORMS, Form, FormBuilder
from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable, CanonicalisationError, canonical
from nanopnp.core.plugins import (
    WORKBENCH_PLUGINS,
    Handler,
    PluginHolder,
    PluginKind,
    PluginSetting,
    PluginSuite,
    PluginTerm,
    WorkbenchPlugin,
)
from nanopnp.core.stages import descriptions, walk_order
from nanopnp.geometry.shapes import PORE_SHAPES, Drawing, Outline, PoreShape
from nanopnp.io.case import Pore
from nanopnp.materials import models as corrections
from nanopnp.mesh.meshers import MESHERS, MesherBuilder
from nanopnp.numerics.linear import SOLVERS, SolverBuilder
from nanopnp.physics import stabilisation
from nanopnp.physics.interface import ModelBuilder, ModelDeclaration
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.nernst_planck import StericForm
from nanopnp.physics.registry import (
    MODELS,
    TERMS,
    Model,
    coupled_variant,
    register_variant,
)
from nanopnp.physics.steric import STERIC_MODELS
from nanopnp.pipeline.extension import INSTALLED_STAGES, code_digest, function_stage
from nanopnp.post.outputs import OUTPUTS, Extractor, KeyParameters, Need, Output

__all__ = ["Registrar", "handed_digest"]


def _namespace(klass: type) -> dict[str, object]:
    # The class's members as an instance finds them, through its bases of the same package.
    home = klass.__module__.partition(".")[0]
    found: dict[str, object] = {}
    for base in reversed(klass.__mro__):
        if base.__module__.partition(".")[0] == home:
            found.update(vars(base))
    return found


def _class_code(klass: type) -> list[bytes]:
    # Each method's code, each property's accessors and each data attribute, in name order.
    parts: list[bytes] = []
    for name, member in sorted(_namespace(klass).items()):
        if isinstance(member, staticmethod | classmethod):
            member = member.__func__
        if isinstance(member, property):
            accessors = (member.fget, member.fset, member.fdel)
            parts += [code_digest(each).encode() for each in accessors if each is not None]
        elif isinstance(member, functools.cached_property):
            parts.append(code_digest(member.func).encode())
        elif inspect.isfunction(member):
            parts.append(code_digest(member).encode())
        elif not (name.startswith("__") and name.endswith("__")):
            try:
                parts.append(name.encode() + b"=" + canonical(member))
            except CanonicalisationError:
                # Like a global: an object with no canonical form is not keyed.
                continue
    return parts


def handed_digest(*objects: object) -> str:
    """Return the sha256 over the code of each object handed to a door, in order.

    A function is digested by its code and defaults. A class is digested by its methods, its
    properties' accessors and its data attributes in name order, its bases from the same
    package included. None is skipped, and anything else is refused, since its code cannot be
    keyed.
    """
    digest = hashlib.sha256()
    for handed in objects:
        if handed is None:
            continue
        if inspect.isclass(handed):
            for part in _class_code(handed):
                digest.update(part)
            continue
        if not inspect.isfunction(handed):
            raise InvalidValueError(
                f"{handed!r} has no code to key a result by. Hand a Python function or a class."
            )
        digest.update(code_digest(handed).encode())
    return digest.hexdigest()


def _term_code(term: KernelTerm) -> tuple[object, ...]:
    return (
        *(contribution.build for contribution in term.contributions),
        term.drift,
        term.force,
    )


def _model_digest(builder: ModelBuilder, declaration: ModelDeclaration) -> str:
    terms = (_term_code(term) for term in declaration.kernel_terms)
    return handed_digest(builder, *(code for each in terms for code in each))


def _shape_parameters(name: str, parameters: Iterable[str]) -> tuple[str, ...]:
    declared = tuple(parameters)
    for each in declared:
        # A name the pore's model holds, such as ``numbers`` or ``copy``, would read as that.
        taken = each == "shape" or hasattr(Pore, each)
        if not each.isidentifier() or taken or declared.count(each) > 1:
            raise InvalidValueError(
                f"The pore shape {name!r} declares the key {each!r}. A shape's key is an "
                "identifier, declared once, that names nothing the pore block holds itself, "
                "shape among them."
            )
    return declared


class Registrar:
    """The doors through which one installed extension registers.

    ``API_VERSION`` is the version of the extension interface: its doors, the records a door
    takes and the arguments the library passes to a function handed through one. Before v1.0
    it is 0 through every change; from v1.0 it rises by one with a change an extension written
    for it would not survive, any of these removed, renamed or changed in meaning, and an
    addition raises nothing.

    Parameters
    ----------
    package
        The distribution that declared the entry point.
    entry_point
        The entry point as ``name = value``.
    record
        Keeps each registration: the loading state's, the process's by default.
    """

    API_VERSION: ClassVar[int] = 0

    def __init__(
        self,
        package: str,
        version: str,
        entry_point: str,
        *,
        record: Callable[[extensions.Registration], None] = extensions.record,
    ) -> None:
        self.package = package
        self.version = version
        self.entry_point = entry_point
        self.declared = False
        self._keep = record

    def written_for(self, version: int) -> None:
        """Declare the interface version the extension was written for; another is refused."""
        if version != self.API_VERSION:
            raise InvalidValueError(
                f"The extension is written for extension interface {version}, and this nanopnp "
                f"provides {self.API_VERSION}."
            )
        self.declared = True

    def _open(self, door: str) -> None:
        if not self.declared:
            raise ValueError(f"{door} called before registrar.written_for({self.API_VERSION})")

    def _record(self, kind: str, name: str, digest: str) -> None:
        self._keep(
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
        digest = _model_digest(builder, declaration)
        MODELS.register(name, Model(builder, declaration))
        self._record("model", name, digest)

    def variant(self, name: str, of: str, add: tuple[KernelTerm, ...]) -> None:
        """Register a coupled model ``of`` with the terms ``add`` appended, as a model."""
        self._open("variant")
        builder, declaration = coupled_variant(name, of, tuple(add))
        digest = _model_digest(builder, declaration)
        register_variant(name, of, builder, declaration)
        self._record("model", name, digest)

    def term(self, term: KernelTerm) -> None:
        """Register one term, which a case adds to a coupled model by its name in ``physics.terms``.

        A case takes it only on a model with every slot it adds to; one that states a force
        needs the flow, and is out whole while the flow is off.
        """
        self._open("term")
        digest = handed_digest(*_term_code(term))
        TERMS.register(term.name, term)
        self._record("term", term.name, digest)

    def correction_model(self, name: str, builder: corrections.ModelBuilder) -> None:
        """Register a correction model, selected by ``electrolyte.corrections.<p>.model``."""
        self._open("correction_model")
        digest = handed_digest(builder)
        if name in corrections.CORRECTION_MODELS.names():
            # A shipped parameter file holds the name, though no builder is registered under it.
            raise InvalidValueError(f"The correction model {name!r} is already registered.")
        corrections.CORRECTION_MODELS.register(name, builder)
        self._record("correction_model", name, digest)

    def steric_model(self, name: str, form: StericForm) -> None:
        """Register a steric form, selected by ``electrolyte.corrections.steric.model``."""
        self._open("steric_model")
        digest = handed_digest(form)
        STERIC_MODELS.register(name, form)
        self._record("steric_model", name, digest)

    def stabilisation(self, name: str, builder: stabilisation.ModelBuilder) -> None:
        """Register a stabilisation mode, selected by ``numerics.stabilisation``."""
        self._open("stabilisation")
        digest = handed_digest(builder)
        stabilisation.STABILISATIONS.register(name, builder)
        self._record("stabilisation", name, digest)

    def solver(self, name: str, builder: SolverBuilder) -> None:
        """Register a linear solver, selected by ``numerics.linear.solver``."""
        self._open("solver")
        digest = handed_digest(builder)
        SOLVERS.register(name, builder)
        self._record("solver", name, digest)

    def mesher(self, name: str, builder: MesherBuilder) -> None:
        """Register a mesher, selected by ``numerics.mesh.backend``."""
        self._open("mesher")
        digest = handed_digest(builder)
        MESHERS.register(name, builder)
        self._record("mesher", name, digest)

    def pore_shape(self, name: str, outline: Outline, *, parameters: Iterable[str]) -> None:
        """Register a pore shape by its wall, selected by ``geometry.pore.shape``.

        Parameters
        ----------
        outline
            Called as ``outline(parameters=..., thickness_nm=...)`` with the case's numbers of
            the shape; returns the lumen wall as ``(r, z)`` points in nm from the trans mouth to
            the cis mouth, around which the library draws and names the region.
        parameters
            The keys of ``geometry.pore`` the shape reads, each a number.
        """
        self._open("pore_shape")
        digest = handed_digest(outline)
        PORE_SHAPES.register(name, PoreShape(_shape_parameters(name, parameters), outline=outline))
        self._record("pore_shape", name, digest)

    def pore_drawing(self, name: str, draw: Drawing, *, parameters: Iterable[str]) -> None:
        """Register a pore shape by its whole region, selected by ``geometry.pore.shape``.

        Parameters
        ----------
        draw
            Called as ``draw(parameters=..., thickness_nm=..., reservoir_radius_nm=...)``;
            returns one glued ``netgen.occ`` shape with one face each of ``electrolyte``,
            ``membrane``, ``cis`` and ``trans``, and every edge named as the faces it bounds
            admit, one of them ``wall``.
        parameters
            The keys of ``geometry.pore`` the shape reads, each a number.
        """
        self._open("pore_drawing")
        digest = handed_digest(draw)
        PORE_SHAPES.register(name, PoreShape(_shape_parameters(name, parameters), draw=draw))
        self._record("pore_shape", name, digest)

    def charge_form(
        self, name: str, builder: FormBuilder, *, charge_parameter: str | None = None
    ) -> None:
        """Register an analytic fixed-charge form, selected by ``inputs.charge.form.name``.

        Parameters
        ----------
        builder
            Called as ``builder(r_nm, z_nm, parameters)`` with the grid's two axes in nm and the
            case's parameters of the form; returns the SI density as an array ``[i_z, i_r]``.
        charge_parameter
            The parameter that states the form's charge in e, held to the sign of ``q_net_e``.
        """
        self._open("charge_form")
        digest = handed_digest(builder)
        CHARGE_FORMS.register(name, Form(builder, charge_parameter))
        self._record("charge_form", name, digest)

    def stage(
        self,
        function: Callable[..., Mapping[str, Canonicalisable]],
        *,
        name: str | None = None,
        manifest_group: str | None = None,
    ) -> None:
        """Register a stage every walk takes after the pipeline's own, numbered after them.

        Parameters
        ----------
        function
            Called with one artefact for each parameter, each named for a stage of the pipeline
            or an installed one before it; returns a mapping that becomes the stage's artefact.
        manifest_group
            The manifest group a run files the artefact's summary in, under ``stages`` and the
            stage's name; ``None`` files it in none.

        Raises
        ------
        InvalidValueError
            On any of ``Session.register_stage``'s refusals.
        """
        self._open("stage")
        digest = handed_digest(function)
        installed = INSTALLED_STAGES.order()
        stage = function_stage(
            function,
            name,
            known={*walk_order(), *installed},
            number=1 + max(each.number for each in descriptions()) + len(installed),
            manifest_group=manifest_group,
        )
        INSTALLED_STAGES.register(stage.name, stage)
        self._record("stage", stage.name, digest)

    def output(
        self,
        name: str,
        *,
        needs: frozenset[Need] | set[Need] = frozenset(),
        extract: Extractor | None = None,
        parameters: KeyParameters | None = None,
        export: bool = False,
        refusal: str | None = None,
        keys: frozenset[str] | set[str] = frozenset(),
    ) -> None:
        """Register an output, selected by an entry of ``outputs``; ``keys`` are those it writes."""
        self._open("output")
        digest = handed_digest(extract, parameters)
        OUTPUTS.register(
            name,
            Output(
                name=name,
                needs=frozenset(needs),
                extract=extract,
                parameters=parameters,
                export=export,
                refusal=refusal,
                keys=frozenset(keys),
            ),
        )
        self._record("output", name, digest)

    def workbench_plugin(  # noqa: PLR0913 - each part of a plugin a keyword
        self,
        name: str,
        folder: Path,
        *,
        api: int,
        module: str = "index.js",
        styles: Iterable[str] = (),
        reads: Mapping[str, Handler] | None = None,
        writes: Mapping[str, Handler] | None = None,
        title: str = "",
        suites: Iterable[PluginSuite] = (),
        kinds: Iterable[PluginKind] = (),
        settings: Iterable[PluginSetting] = (),
        terms: Iterable[PluginTerm] = (),
        holders: Iterable[PluginHolder] = (),
    ) -> None:
        """Register a plugin of the workbench: its front end's folder and its Python side.

        Parameters
        ----------
        name
            The plugin's name, ``[a-z][a-z0-9-]*``; its front end's ``Plugin.name``.
        folder
            The folder of its built front end, served as it is; nothing is read at registration.
        api
            The plugin interface version its front end is written for, ``WorkbenchApi.version``.
        module, styles
            Its ES module and its style sheets, relative to ``folder``.
        reads, writes
            Functions by name, each called as ``handler(context, **parameters)`` with a
            ``nanopnp.gui.workbench.interface.Context``; a write names what it changed by
            ``context.changed(topic)``.
        title
            The plugin's name in words, as Settings heads its section; ``name`` where empty.
        suites
            Its suites, ``<name>`` or ``<name>-<noun>``, after the workbench's own in the bar.
        kinds
            Its kinds of item, ``<name>:<noun>``: files of the project, as a model is.
        settings, terms
            Its settings, ``<name>.<setting>``, and its glossary terms, ``<name>:<term>``.
        holders
            The values its tools hold before saving, which the history undoes, as
            ``<name>:<holder>``.
        """
        self._open("workbench_plugin")
        reads = dict(reads or {})
        writes = dict(writes or {})
        digest = handed_digest(
            *(reads[each] for each in sorted(reads)), *(writes[each] for each in sorted(writes))
        )
        plugin = WorkbenchPlugin(
            name=name,
            package=self.package,
            version=self.version,
            folder=Path(folder),
            api=api,
            module=module,
            styles=tuple(styles),
            reads=reads,
            writes=writes,
            title=title,
            suites=tuple(suites),
            kinds=tuple(kinds),
            settings=tuple(settings),
            terms=tuple(terms),
            holders=tuple(holders),
        )
        WORKBENCH_PLUGINS.register(name, plugin)
        self._record("workbench_plugin", name, digest)
