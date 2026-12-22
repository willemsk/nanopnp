Mesh and geometry files that gave a wrong result or ended the program without a message are refused
([the review](../docs/code_reviews/pr973.md), CR-34, CR-35, CR-37, CR-38 and CR-58; RUL-p974-1).

- **Changed**: a mesh given through `inputs.mesh` is refused if a cell is in more than one physical group. The fluid was
  counted once for each group, which doubled the current. A Netgen mesh that repeats a cell is refused too.
- **Changed**: such a mesh is refused if an edge around the fluid is in no physical group. That piece of the boundary had
  no condition. The message says where the first one is; put the curve in a group to go on.
- **Changed**: `nanopnp mesh` refuses a geometry file whose lengths are not finite and positive, or whose pore is as wide
  as its reservoir. It wrote a mesh without a membrane, or crashed.
- **Fixed**: a file that is no Gmsh mesh, or a mesh that was cut short, is refused with a message, where it ended the
  program or the Python session.
