A case that names a species its correction file does not hold is refused with a message.

- **Fixed**: `nanopnp run`, `nanopnp validate case` and the Python API refuse such a case before any mesh or solve,
  naming the species, the file, the species it has and each case key that names it, with exit code 3. The command ended
  with an unexpected `KeyError` and exit code 1.
- **Fixed**: `Electrolyte.from_parameter_file` raises `UnknownNameError` for such a species, where it raised `KeyError`.
