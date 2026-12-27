"""The geometry, mesh and prepare commands."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.cli.common import _common, _destination, _emit, _positive_nm, _refuse
from nanopnp.core.errors import EXIT_OK, InvalidValueError, NanopnpError
from nanopnp.mesh.defaults import (
    DEFAULT_CYLINDER_MEMBRANE_THICKNESS_NM,
    DEFAULT_CYLINDER_RESERVOIR_RADIUS_NM,
    DEFAULT_CYLINDER_WALL_H_NM,
    DEFAULT_MAXH_NM,
    DEFAULT_PORE_RADIUS_NM,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable


def _geometry(args: argparse.Namespace) -> int:
    from nanopnp.geometry.region import derive_idealised_region, write_region
    from nanopnp.io.case import Membrane, Pore, Reservoir

    out = _destination(args, ".yaml")
    if args.pore_radius_nm >= args.reservoir_radius_nm:
        args.parser.error(
            f"--pore-radius-nm {args.pore_radius_nm:g} must be smaller than "
            f"--reservoir-radius-nm {args.reservoir_radius_nm:g}."
        )
    record = derive_idealised_region(
        Pore(shape="cylinder", radius_nm=args.pore_radius_nm),
        Membrane(thickness_nm=args.membrane_thickness_nm),
        Reservoir(radius_nm=args.reservoir_radius_nm),
    )
    write_region(record, out)
    faces = ", ".join(
        f"{name} {area:.4g} nm^2" for name, area in sorted(record.face_areas_nm2.items())
    )
    payload: dict[str, Canonicalisable] = {"path": str(out), **record.summary()}
    lines = [
        f"region    {out}",
        f"faces     {faces}",
        "",
        "geometry:",
        f"  pore: {{shape: cylinder, radius_nm: {args.pore_radius_nm:g}}}",
        f"  membrane: {{thickness_nm: {args.membrane_thickness_nm:g}}}",
        f"  reservoir: {{radius_nm: {args.reservoir_radius_nm:g}}}",
    ]
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK


def _mesh(args: argparse.Namespace) -> int:
    from nanopnp.mesh.idealised import write_gated_msh

    out = _destination(args, ".msh")
    if out.suffix.lower() != ".msh":
        args.parser.error(
            f"--out {out.name}: the mesh is written in Gmsh's format, whatever the file is called. "
            "Give it a name that ends in .msh."
        )
    if args.source == "reference":
        for flag, value in (("--maxh-nm", args.maxh_nm), ("--wall-h-nm", args.wall_h_nm)):
            if value is not None:
                args.parser.error(
                    # §5.2.2
                    f"{flag} sizes an idealised pore's mesh. The reference geometry is meshed "
                    "at its preset, which these flags do not move."
                )
        from nanopnp.mesh.reference import ReferenceGeometry

        generated = ReferenceGeometry.from_fixture().generate(check_quality=False)
    else:
        from nanopnp.geometry.region import read_idealised_region
        from nanopnp.mesh.idealised import generate_idealised

        try:
            record = read_idealised_region(Path(args.source))
        except (OSError, InvalidValueError, ValueError) as error:
            _refuse(
                args,
                "Only an idealised pore's geometry file, which `nanopnp geometry` writes, is "
                f"meshed here. Mesh a structure's region by running its case: {error}",
            )
        generated = generate_idealised(
            record,
            maxh_nm=args.maxh_nm if args.maxh_nm is not None else DEFAULT_MAXH_NM,
            wall_h_nm=args.wall_h_nm if args.wall_h_nm is not None else DEFAULT_CYLINDER_WALL_H_NM,
        )
    mapped, quality, groups = write_gated_msh(generated, out)
    flow = "{" + ", ".join(f"{key}: {value}" for key, value in sorted(groups.items())) + "}"
    payload: dict[str, Canonicalisable] = {
        "path": str(out),
        "format": "msh41",
        "content_hash": mapped.content_hash,
        "groups": dict(sorted(groups.items())),
        "elements": mapped.element_count,
        "vertices": mapped.vertex_count,
        "materials": list(mapped.materials),
        "boundaries": list(mapped.boundaries),
        "min_sicn": quality.min_sicn,
        "min_gamma": quality.min_gamma,
    }
    lines = [
        f"mesh      {out}",
        f"hash      {mapped.content_hash}",
        f"elements  {mapped.element_count} ({mapped.vertex_count} vertices)",
        f"quality   min SICN {quality.min_sicn:.3f}, min gamma {quality.min_gamma:.3f}",
        f"domains   {', '.join(mapped.materials)}",
        f"groups    {flow}",
        "",
        "inputs:",
        "  mesh:",
        f"    path: {out}",
        "    format: msh41",
        f"    groups: {flow}",
    ]
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK


def _prepare(args: argparse.Namespace) -> int:
    from nanopnp.core.stages import MissingExtraError
    from nanopnp.io.resolved import parse_chains
    from nanopnp.structure.orient import orient_pore

    out = _destination(args, ".pdb")
    try:
        written = orient_pore(
            Path(args.source),
            chains=args.chains,
            cis_end=args.cis_end,
            registration_residues=args.registration,
            centroid_z_nm=args.centroid_z_nm,
            keep_height=args.keep_height,
            axis=args.axis,
            out=out,
        )
    except MissingExtraError:
        raise
    except (NanopnpError, ValueError) as error:
        _refuse(args, str(error))
    record = written.with_suffix(".prepare.json")
    payload: dict[str, Canonicalisable] = json.loads(record.read_text(encoding="utf-8"))
    axis = ", ".join(f"{value:.4f}" for value in payload["axis"])
    kept_height = payload["height"] == "file"
    lines = [
        f"structure {written}",
        f"record    {record}",
        f"axis      ({axis}) by {payload['method']}, {payload['tilt_deg']:.2f} degrees from z",
        f"cis end   the {payload['cis_end']} one, now +z",
        f"centroid  {payload['off_axis_nm']:.3f} nm from the axis, at z = "
        f"{payload['centroid_z_nm']:g} nm{', by the height of the source' * kept_height}",
    ]
    kept = parse_chains(payload["chains"])
    lines += [
        f"chain     {here} is the source's {there or 'chain with no name'}"
        for here, there in payload["chain_names"].items()
        if here != there and (kept is None or there in kept)
    ]
    lines += [f"warning   {line}" for line in payload["warnings"]]
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK


def _registration(text: str) -> tuple[int, int]:
    first, colon, last = text.partition(":")
    try:
        span = (int(first), int(last))
    except ValueError:
        span = (1, 0)
    if not colon or span[0] > span[1]:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not FIRST:LAST residue numbers with FIRST <= LAST."
        )
    return span


def _axis(text: str) -> tuple[float, float, float]:
    try:
        parts = [float(part) for part in text.split(",")]
    except ValueError:
        parts = []
    if len(parts) != 3 or not all(math.isfinite(part) for part in parts) or not any(parts):
        raise argparse.ArgumentTypeError(
            f"{text!r} is not X,Y,Z, three finite numbers that are not all zero."
        )
    return (parts[0], parts[1], parts[2])


def _register_geometry(subparsers: Subparsers) -> None:
    geometry_command = subparsers.add_parser(
        "geometry",
        help="Write an idealised pore's geometry as a file that a case or a mesh reads.",
    )
    shapes = geometry_command.add_subparsers(dest="shape", required=True)
    cylinder = _common(
        shapes.add_parser("cylinder", help="Write a cylindrical pore through a membrane.")
    )
    cylinder.add_argument(
        "--pore-radius-nm",
        type=_positive_nm,
        default=DEFAULT_PORE_RADIUS_NM,
        help=f"The lumen radius, in nm. The default is {DEFAULT_PORE_RADIUS_NM:g}.",
    )
    cylinder.add_argument(
        "--membrane-thickness-nm",
        type=_positive_nm,
        default=DEFAULT_CYLINDER_MEMBRANE_THICKNESS_NM,
        help=(
            "The membrane thickness, the lumen's length, in nm. The default is "
            f"{DEFAULT_CYLINDER_MEMBRANE_THICKNESS_NM:g}."
        ),
    )
    cylinder.add_argument(
        "--reservoir-radius-nm",
        type=_positive_nm,
        default=DEFAULT_CYLINDER_RESERVOIR_RADIUS_NM,
        help=(
            "The radius of each quarter-disc reservoir, in nm. The default is "
            f"{DEFAULT_CYLINDER_RESERVOIR_RADIUS_NM:g}."
        ),
    )
    cylinder.add_argument("--out", type=Path, required=True, help="The .yaml file to write.")
    cylinder.set_defaults(handler=_geometry, parser=cylinder)


def _register_mesh(subparsers: Subparsers) -> None:
    # Defaults: the coarsest mesh the NUM-34 gate admits with wall corrections on (392 elements).
    mesh = _common(
        subparsers.add_parser(
            "mesh", help="Write a gated MSH 4.1 mesh of a geometry file, or of the reference."
        )
    )
    mesh.add_argument(
        "source",
        metavar="SOURCE",
        help="A geometry file that `nanopnp geometry` wrote, or `reference` for the ClyA preset.",
    )
    mesh.add_argument(
        "--maxh-nm",
        type=_positive_nm,
        default=None,
        help=(
            f"The global maximum element size, in nm. The default is {DEFAULT_MAXH_NM:g}. "
            "It is not for `reference`."
        ),
    )
    mesh.add_argument(
        "--wall-h-nm",
        type=_positive_nm,
        default=None,
        help=(
            "The element size on the pore wall, in nm. The default is "
            f"{DEFAULT_CYLINDER_WALL_H_NM:g}. It is not for `reference`."
        ),
    )
    mesh.add_argument("--out", type=Path, required=True, help="The .msh file to write.")
    mesh.set_defaults(handler=_mesh, parser=mesh)


def _register_prepare(subparsers: Subparsers) -> None:
    prepare = _common(
        subparsers.add_parser(
            "prepare",
            help="Write a structure's chains with the pore axis on z and the named end cis.",
        )
    )
    prepare.add_argument("source", metavar="SOURCE", help="A PDB or mmCIF file. It can be gzipped.")
    prepare.add_argument(
        "--cis-end",
        choices=("wider", "narrower"),
        required=True,
        help="The end of the pore that faces cis (+z), by the mean C-alpha radius of its last "
        "fifth.",
    )
    prepare.add_argument("--out", type=Path, required=True, help="The .pdb file to write.")
    prepare.add_argument(
        "--chains", default="all", help="The chains kept, comma-separated. The default is all."
    )
    prepare.add_argument(
        "--registration",
        type=_registration,
        default=None,
        metavar="FIRST:LAST",
        help="The residues whose C-alpha centroid is placed on the axis. The default is every "
        "C-alpha.",
    )
    prepare.add_argument(
        "--centroid-z-nm",
        type=float,
        default=None,
        help="Where that centroid goes on z, in nm. The default is 0.",
    )
    prepare.add_argument(
        "--keep-height",
        action="store_true",
        help="Keep the source's own height in place of --centroid-z-nm: z = 0 stays where the "
        "pore axis crosses the source's z = 0, which in a file from OPM is the membrane's centre.",
    )
    prepare.add_argument(
        "--axis",
        type=_axis,
        default=None,
        metavar="X,Y,Z",
        help=(
            "The pore axis in the file's frame, instead of an estimate. Write --axis=-X,Y,Z "
            "where X is negative, since a value that starts with '-' reads as an option."
        ),
    )
    prepare.set_defaults(handler=_prepare, parser=prepare)


def register(subparsers: Subparsers) -> None:
    """Add the geometry, mesh and prepare subcommands."""
    _register_geometry(subparsers)
    _register_mesh(subparsers)
    _register_prepare(subparsers)
