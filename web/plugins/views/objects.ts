// What a vtk.js drawing makes and gives back. An object of vtk.js holds no graphics memory itself: the OpenGL
// window's node for the actor that draws it does, until the next render finds the actor gone. A view that is hidden
// renders nothing, so what is dropped here gives its buffers and textures back at once, before its objects are
// deleted.

import type vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import type vtkRenderer from "@kitware/vtk.js/Rendering/Core/Renderer";
import type vtkOpenGLRenderWindow from "@kitware/vtk.js/Rendering/OpenGL/RenderWindow";

/** An object of vtk.js, as far as a drawing deletes it. */
export interface Deletable {
  delete(): void;
}

/** Take actors out of a renderer, give their graphics memory back, and delete every object they were made of. */
export function drop(
  gl: vtkOpenGLRenderWindow,
  renderer: vtkRenderer,
  actors: Iterable<vtkActor>,
  made: Iterable<Deletable>,
): void {
  const nodes = gl.getViewNodeFor(renderer);
  for (const actor of actors) {
    renderer.removeActor(actor);
    const node = nodes?.getViewNodeFor(actor);
    if (node) nodes?.removeNode(node);
  }
  for (const each of made) each.delete();
}

/** Whether two lists hold the same objects and values, in the same order. */
export function same(one: readonly unknown[], other: readonly unknown[]): boolean {
  return one.length === other.length && one.every((each, k) => Object.is(each, other[k]));
}
