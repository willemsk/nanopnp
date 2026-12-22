- **Fixed**: a mesh made with Gmsh leaves the program's `PATH` and `PYTHONPATH` as they were. Gmsh added Python's folder to
  both, and on Windows cut each to 259 characters first, so that a program started later might not be found.
