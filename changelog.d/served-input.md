The stall of the nightly run on Windows is fixed at its likely cause.

- **Fixed**: a workbench started with a pipe as its input, as a desktop wrapper starts it, keeps that input to itself.
  Each solve, build and console it started held the same pipe, and on Windows such a process most likely never began.
