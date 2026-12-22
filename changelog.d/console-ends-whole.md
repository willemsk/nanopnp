The failures left in the nightly run on Windows are fixed.

- **Fixed**: a console of the workbench ends with every process its code started. Such a process could keep running once
  the workbench had stopped on Windows, and on any system once the workbench was killed.
- **Fixed**: `nanopnp gui --dev` reloads on Windows without sending Ctrl+C to the other programs of its terminal, and no
  longer waits for ever for a worker that does not stop.
