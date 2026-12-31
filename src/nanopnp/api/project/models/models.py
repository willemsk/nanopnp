"""The models of a project, made, edited, derived and built alone into cases."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectFolder
from nanopnp.api.project.models.cases import _ModelCases
from nanopnp.api.project.models.read import _ModelRead
from nanopnp.api.project.models.records import BuiltOn, Impact, ModelUsers, SentBack
from nanopnp.api.project.models.users import _ModelUse
from nanopnp.api.project.models.writing import _ModelWriting
from nanopnp.io.case import FieldValue
from nanopnp.io.models import ModelKind
from nanopnp.io.project import Layer
from nanopnp.io.runs import RunRecord, held_record


class ProjectModels:
    """The molecular, continuum and physics models of a project, and the cases built of them."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder
        self._reads = _ModelRead(folder)
        self._writing = _ModelWriting(folder, self._reads)
        self._uses = _ModelUse(folder, self._reads, self._writing)
        self._cases = _ModelCases(folder, self._reads, self._writing)

    def build_case(self, kind: ModelKind, name: str) -> Case:
        """Return the case that builds one model alone, up to ``BUILD_UPTO`` of its kind.

        The case is the model's own values over ``BUILD_LAYER`` and its parameter set's solid
        permittivities, merged as a study merges, so its stages key as they do in every study
        that names the model at 0.15 M NaCl. A continuum model is built over the values of the
        molecular model :meth:`molecular_for` names, unless it declares an idealised pore or
        supplies its outline or mesh.

        Raises
        ------
        ProjectError
            If a model of this kind is built only by its studies.
        CaseValidationError
            If the model's file is refused or its values form no case.
        """
        return self._cases.build_case(kind, name)

    def charge_case(self, name: str) -> Case:
        """Return the case that deposits the charge continuum model ``name`` is shown with.

        It is the model's build case to ``charge``: its values over ``BUILD_LAYER`` and the
        molecular model :meth:`molecular_for` names, layered under a supplied outline too, so
        stage 7 deposits that molecule's charge in the outline's frame.

        Raises
        ------
        ProjectError
            If the model draws an idealised pore or supplies its mesh, or the project holds no
            molecular model.
        CaseValidationError
            If the model's file is refused or its values form no case.
        """
        return self._cases.charge_case(name)

    def molecular_for(self, name: str) -> str | None:
        """Return the molecular model continuum model ``name`` is built alone over, or None.

        It is the one :meth:`set_built_with` chose; else the molecular model of the first study
        that names the continuum model with one; else the project's first molecular model.
        """
        return self._reads.molecular_for(name)

    def physics_case(self, name: str, study: str | None = None) -> Case:
        """Return the case physics model ``name`` is shown in.

        With ``study``, the study with this model in place of its own physics model and
        without the study's own values of the physics model's keys; without, the model over the
        project's current continuum model, else its first, and the molecular model that model
        is built alone over.

        Raises
        ------
        ProjectError
            If no study is given and the project holds no continuum model.
        CaseValidationError
            If the case is refused.
        """
        return self._cases.physics_case(name, study)

    def choose_physics(self, name: str, model: str) -> dict[str, FieldValue | None]:
        """Set physics model ``name``'s registered model, and every value it must change with it.

        Each switch the model does not honour takes the first value it honours, and each value
        it refuses is removed: a leaf it does not read set away from its default, the solid
        permittivities where it carries no solid, a wall charge where it takes none, and the
        list of terms, which is one model's, where the model is another. A fork
        holds its default instead, so that it does not read its source's. All are written at
        once; nothing is written if refused.

        Returns
        -------
        dict
            Each changed path's earlier value, None where the model's own file held none;
            :meth:`set_value` with
            each restores the model.

        Raises
        ------
        UnknownNameError
            If no model is registered as ``model``.
        CaseValidationError
            If the edited model is refused.
        """
        return self._cases.choose_physics(name, model)

    def set_built_with(self, name: str, molecular: str | None) -> None:
        """Choose the molecular model continuum model ``name`` is built alone over.

        ``None`` returns the choice to :meth:`molecular_for`'s default.

        Raises
        ------
        ProjectError
            If the project holds no such continuum or molecular model.
        """
        self._cases.set_built_with(name, molecular)

    def layers(self, name: str) -> list[Layer]:
        """Return the layers molecular model ``name`` is drawn in: its own, else one cartoon."""
        return self._cases.layers(name)

    def set_layers(self, name: str, layers: Sequence[Layer] | None) -> None:
        """Set the layers molecular model ``name`` is drawn in; ``None`` returns the default.

        Raises
        ------
        ProjectError
            If the project holds no such molecular model.
        InvalidValueError
            If the list holds no layer or more than :data:`MAX_LAYERS`.
        """
        self._cases.set_layers(name, layers)

    def new(self, kind: ModelKind, name: str) -> Path:
        """Create a model that exposes its kind's list; return its file.

        A physics model holds the validated corrections, since a correction that no file sets is
        off, and no other value; any other model holds no value yet.

        Raises
        ------
        ProjectError
            If the name is not an item name or the project holds a model of it.
        """
        return self._cases.new(kind, name)

    def rename(self, kind: ModelKind, old: str, new: str) -> Path:
        """Rename a model, and every name of it the project holds; return its new file.

        Each study's ``models.<kind>``, each value of a study's sweep over it and each variant's
        ``variant_of`` that names the model follows it, as do its pairing, its place among the
        open items and the current one. Its views leave the saved dock. The rename is noted
        beside the project file, so that a run that recorded the old name finds the model. Every
        file is read before any is written.

        Raises
        ------
        ProjectError
            If the project holds no such model, the new name is refused, or a file that may name
            the model cannot be read.
        """
        return self._uses.rename(kind, old, new)

    def delete(self, kind: ModelKind, name: str, *, check: bool = False) -> None:
        """Delete a model that nothing in the project names: its file and its index entry.

        Its own pairing goes, a copied variant of it keeps its values without its
        ``variant_of``, and it leaves the open items, the current one and the saved dock. With
        ``check``, the model is refused as its deletion would be, and nothing is deleted.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a study, a study's sweep, a linked variant
            or a continuum model's pairing names it; the refusal names each, and nothing is written.
        """
        self._uses.delete(kind, name, check=check)

    def used_by(self, kind: ModelKind, name: str) -> ModelUsers:
        """Return what uses a model: its studies, their sweeps, its forks and its pairings.

        A copy of the model holds every value itself, so it is no user.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a file that may name it cannot be read.
        """
        return self._uses.used_by(kind, name)

    def built_on(self, kind: ModelKind, name: str) -> BuiltOn:
        """Return what a model is built on: its source, its molecular model and its origin.

        Raises
        ------
        ProjectError
            If the project holds no such model.
        CaseValidationError
            If the model's file is refused.
        """
        return self._uses.built_on(kind, name)

    def studies_of(self, kind: ModelKind, name: str) -> tuple[str, ...]:
        """Return each study that names a model or a fork of it, itself or by its sweep.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a file that may name it cannot be read.
        """
        return self._uses.studies_of(kind, name)

    def studies_by_model(self) -> dict[tuple[ModelKind, str], tuple[str, ...]]:
        """Return what :meth:`studies_of` gives for every model of the project, in one read.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        return self._uses.studies_by_model()

    def impact(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue] | None = None,
    ) -> Impact:
        """Return the studies and the finished runs an edit of a model reaches; write nothing.

        The runs are those that recorded the model or a fork of it, a sweep's points among
        them, and are not yet out of date. With ``values``, each as :meth:`set_values` takes
        it, they are the ones those values would make out of date.

        Raises
        ------
        ProjectError
            If the project holds no such model, or another kind of model owns one of the paths.
        CaseValidationError
            If a value is refused.
        """
        return self._uses.impact(kind, name, values)

    def impacts(
        self, *, read: Callable[[Path], RunRecord | None] = held_record
    ) -> dict[tuple[ModelKind, str], Impact]:
        """Return what :meth:`impact` gives for every model of the project, reading each run once.

        A model whose runs do not all read is left out, as :meth:`impact` would raise for it.
        ``read`` reads each run folder's record.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        return self._uses.impacts(read=read)

    def unused(self) -> tuple[tuple[ModelKind, str], ...]:
        """Return the kind and name of each model not in use.

        A model is in use where a study or its sweep names it, a fork in use follows it, or a
        continuum model in use is paired with it.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        return self._uses.unused()

    def tidy(self, models: Sequence[tuple[ModelKind, str]], *, check: bool = False) -> None:
        """Delete the listed models in one step, or refuse them all.

        A model may be listed with the forks that follow it and the continuum models paired
        with it, as :meth:`unused` lists them. With ``check``, they are refused as their deletion
        would be, and nothing is deleted.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a study, a study's sweep, or a fork or a
            pairing of a model not listed names one; the refusal names each, and nothing is
            written.
        """
        self._uses.tidy(models, check=check)

    def set_value(self, kind: ModelKind, name: str, path: str, value: FieldValue) -> None:
        """Set one value of a model, or with ``None`` remove it; nothing is written if refused.

        On a fork, ``None`` removes the fork's own value, so that it follows its source again.

        Raises
        ------
        ProjectError
            If another kind of model owns the path, or the model sets no such value to remove.
        CaseValidationError
            If the edited model is refused, or its values no longer form a case.
        """
        self._writing.set_value(kind, name, path, value)

    def set_values(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue],
        *,
        defaults: Iterable[str] = (),
        resets: Iterable[str] = (),
    ) -> None:
        """Set several values of a model in one write, ``None`` removing one; all or none.

        Each value is checked as :meth:`set_value` checks it, and the model is checked once
        with every value in place, so a pair that forms a case only together, such as a first
        structure file and its point group, is written as one edit. A fork keeps no value equal
        to its source's. A model already refused for one of these values and for another is
        written too, still refused for the other.

        Parameters
        ----------
        defaults
            Paths the model is to read at their defaults, set or not. A fork whose source sets one
            holds the default itself; where there is no default, it follows its source again.
        resets
            Paths returned as ``defaults`` are, but that a fork which holds a value of its own at
            one loses that value and follows its source again, and that a correction which the
            model reads takes its validated value, written into the file, since one that no file
            sets is off.

        Raises
        ------
        ProjectError
            If another kind of model owns a path, the model sets no such value to remove, or a
            fork is to leave out a value that it reads from its source and that has no default.
        CaseValidationError
            If the edited model or a fork of it is refused, or its values no longer form a case.
        """
        self._writing.set_values(kind, name, values, defaults=defaults, resets=resets)

    def name_structure(
        self, name: str, values: Mapping[str, FieldValue], renamed: Callable[[str], str]
    ) -> None:
        """Set a molecular model's structure file, and rename its variants' chains with it.

        A linked variant that reads the file through the model keeps chains of its own in the
        file's names, also where it is refused for another value. Every file is written or none.

        Parameters
        ----------
        values
            The model's ``structure.source.path`` and its chains, as :meth:`set_values` takes them.
        renamed
            Gives a value of ``structure.source.chains`` in the names of the file set.

        Raises
        ------
        CaseValidationError
            If the edited model or a fork of it is refused; nothing is written.
        """
        self._writing.name_structure(name, values, renamed)

    def _edited(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue],
        body: dict[str, Any] | None = None,
        defaults: Iterable[str] = (),
        resets: Iterable[str] = (),
    ) -> dict[str, Any]:
        return self._writing._edited(kind, name, values, body, defaults, resets)

    def set_exposed(
        self,
        kind: ModelKind,
        name: str,
        path: str,
        on: bool,
        *,
        label: str | None = None,
        span: tuple[float | None, float | None] | None = None,
    ) -> None:
        """List a value of a model among those its studies see first, or take it off the list.

        An entry already listed for the path is replaced in its place.

        Parameters
        ----------
        label
            The entry's name; the last part of its path when None.
        span
            The entry's range, low then high, an open end None, written ``null``; the field's
            schema bounds when None.

        Raises
        ------
        ProjectError
            If another exposed value already has that name.
        CaseValidationError
            If the path is not a numeric value of this kind of model, or the range is refused,
            by the model's own value or by that of a fork that reads its list.
        """
        self._writing.set_exposed(kind, name, path, on, label=label, span=span)

    def save_variant(
        self,
        parent: str,
        name: str,
        edits: list[dict[str, Any]],
        *,
        copy: bool = False,
    ) -> Path:
        """Save a molecular model with residue edits as a variant of ``parent``; return its file.

        A linked variant is a :meth:`fork` that holds only ``edits`` and reads every other value
        from its parent, so a change to the parent reaches it. With ``copy`` the variant holds
        every value itself.

        Parameters
        ----------
        edits
            The whole ``charge.edits`` list of the variant, as a model file writes it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, or the project holds no such parent.
        CaseValidationError
            If the variant is refused, or its values form no case; nothing is written.
        """
        return self._writing.save_variant(parent, name, edits, copy=copy)

    def fork(
        self,
        kind: ModelKind,
        source: str,
        name: str,
        values: Mapping[str, FieldValue] | None = None,
    ) -> Path:
        """Fork a model: a new one that follows ``source`` and holds only what it changes.

        A fork of a fork follows the first one's source and holds the first one's own values.

        Parameters
        ----------
        values
            The values the fork changes, each as :meth:`set_values` sets it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, the project holds no such source, or
            another kind of model owns one of the paths.
        CaseValidationError
            If the fork is refused; nothing is written.
        """
        return self._writing.fork(kind, source, name, values)

    def fork_for_study(self, study: str, kind: ModelKind, name: str) -> Path:
        """Fork the model of ``kind`` a study names, and name the fork in the study.

        The study keeps its values and resolves as it did; its models stay as they were for
        every other study.

        Raises
        ------
        ProjectError
            If the project holds no such study, the study names no model of the kind that the
            project holds, or the new name is refused.
        CaseValidationError
            If the study or the fork is refused; nothing is written.
        """
        return self._writing.fork_for_study(study, kind, name)

    def send_back(self, kind: ModelKind, name: str, *, check: bool = False) -> SentBack:
        """Move every value a fork holds into the model it follows; return what that changes.

        The fork then holds no value and reads as it did. Its source and each other fork of it
        read the values, so their studies change with them. With ``check`` nothing is written.

        Raises
        ------
        ProjectError
            If the project holds no such model, or the model is no fork.
        CaseValidationError
            If the fork no longer reads, or the source or another fork of it is refused with the
            values; nothing is written.
        """
        return self._writing.send_back(kind, name, check=check)

    def derive(
        self,
        kind: ModelKind,
        parent: str,
        name: str,
        values: Mapping[str, FieldValue | None],
    ) -> Path:
        """Save a copy of ``parent`` with values set or removed as a new model; return its file.

        The copy holds the parent's own values, and a fork's with its source's, and the exposed
        list. Each entry of ``values`` sets its path, or with ``None`` removes it where the
        parent sets it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, the project holds no such parent, or
            another kind of model owns one of the paths.
        CaseValidationError
            If the derived model is refused: a molecular model whose values form no case, or a
            continuum model one of whose values is refused alone; nothing is written.
        """
        return self._writing.derive(kind, parent, name, values)

    def _held(self, kind: ModelKind, name: str) -> None:
        self._reads._held(kind, name)

    def _checked_write(
        self, kind: ModelKind, name: str, body: Mapping[str, Any], *, edited: tuple[str, ...] = ()
    ) -> Path:
        return self._writing._checked_write(kind, name, body, edited=edited)
