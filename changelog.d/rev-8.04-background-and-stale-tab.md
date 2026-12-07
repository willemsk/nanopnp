The background server is found when it is busy, and a stale tab no longer writes into another project.

- **Fixed**: `nanopnp gui` refuses, with exit 2, to start a second server beside a background server
  whose process runs but does not answer, naming its address and `nanopnp gui --stop`; the server's
  record names its process's start time, so a record whose process id another process now holds is
  dropped, and `nanopnp gui --stop` never ends such a process by force. The JSON of `--stop` adds
  `outcome` (`stopped`, `ended` or `left`) beside `of_itself` (REV-8.04-6).
- **Fixed**: in the rebuilt workbench, a tab whose project another tab replaced no longer resets,
  imports, exports, opens an item or sets a project's setting in the new project; it says "This tab
  shows another project; reload it." in a notice with *Reload* (§5.3.5's NOTE; REV-8.04-7).
