---
type: Library Behaviour
title: An installed extension found by its entry point (WP6.17)
description: How importlib.metadata finds an extension's distribution, from an install or a folder on PYTHONPATH, what the registrar's digest keys and does not, and where an extension is refused before its version is read.
tags:
- software
- library-behaviour
- extensions
sources:
- id: wp6.17-plan
  resource: records/plans/phase-6/wp6.17-the-installed-packages.md
  title: WP6.17 plan, D2, D5, D7 and D8
generated:
  by: claude-code/0.7.0-alpha.16
  at: '2026-11-30T00:00:00Z'
---

## An installed extension found by its entry point (WP6.17)

nanopnp reads the entry points of the group `nanopnp.extensions` once a process, at the first read of any
registry, and hands each function one `Registrar` (`SPECIFICATION.md` §5.5, NOTE on an installed package).

### A distribution is a folder on the path

`importlib.metadata.entry_points(group=...)` finds a distribution in any folder of `sys.path` that holds
`<module>-<version>.dist-info/` with a `METADATA` (`Name:`, `Version:`) and an `entry_points.txt`; nothing needs to
be installed. A fresh process with that folder on `PYTHONPATH` reads `entry.dist.name` and `entry.dist.version`
from `METADATA`, and `entry.load()` imports the module beside it. VER-85 builds its fixture distribution so, in a
temporary folder, with no file of the package edited. [tested: tests/tier2/mesh/test_installed_package.py::test_ver85_env_lists_the_installed_registrations]

The fixture's term, half the migration drift added again to `pnp`, gives on VER-17's pore at `R` = 50 nm a
conductance 0.155 % from 1.5 times the Maxwell–Hall form, as planning's prototype did. Five fresh processes, two
runs, two `nanopnp env` and one refused run, take about 6 s together. [tested: tests/tier2/mesh/test_installed_package.py::test_ver85_an_installed_term_is_assembled_into_the_solve]

### What the digest keys

A registration's digest is a sha256 over the code of each object handed over: a function's bytecode, constants,
names, nested code and defaults, keyword-only ones included; a class's methods, its properties' accessors and its
plain data attributes in name order, through its bases of the same package. An edited body, method, property,
default or class constant is another digest, and an object with no code, a `functools.partial` among them, is
refused. A set among a function's constants, which CPython compiles `x in {"a", "b"}` to, is written sorted: its
order follows the string hash, which each process seeds anew, and unsorted it gave one function another digest in
each process. [tested: tests/tier1/pipeline/test_extensions.py::test_qr08_a_digest_is_the_same_in_every_process] and [tested: tests/tier1/pipeline/test_extensions.py::test_qr08_an_edited_function_or_method_changes_the_digest_and_a_partial_is_refused]

It keys code, not data: a global or a closure the function reads, the body of a function it calls, and a record's
text, such as a term's `verified_by`, are outside it. The registration's version is in the solve's key, a
generated mesh's recipe and the run's directory beside it, so raising the package's version after such an edit
misses the store.

### Where an extension is refused before its version

The refusal of another interface version needs the extension's function to run. A module that fails to import,
because a name it imports has moved, is refused with the import's error, naming its package and version, before
its function can declare. Every refusal is kept: each later read of a registry raises it again. [tested: tests/tier1/pipeline/test_extensions.py::test_qr14_a_failed_extension_is_refused_by_name_on_every_load]
