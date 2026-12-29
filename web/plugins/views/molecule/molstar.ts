// The parts of the vendored Mol* that the molecule's view uses, as types, and the options its viewer is made with.

export type Vec3 = [number, number, number];

export interface CameraSnapshot {
  position: ArrayLike<number>;
  target: ArrayLike<number>;
  up: ArrayLike<number>;
  [key: string]: unknown;
}

export interface Stream<T> {
  subscribe(listener: (value: T) => void): { unsubscribe(): void };
}

/** A point of the canvas, in px from its top left corner. */
export type Point = [number, number];

export interface Canvas3D {
  /**
   * Commit the scene's changes, at once where `isSynchronous`. Mol* fits a camera reset asked for only here, so a
   * reset asked for stands until the next commit.
   */
  commit(isSynchronous?: boolean): void;
  camera: { getSnapshot(): CameraSnapshot; setState(snapshot: Partial<CameraSnapshot>, durationMs?: number): void };
  props: { camera: { mode: "perspective" | "orthographic"; manualReset?: boolean }; sceneRadiusFactor?: number };
  boundingSphere: { radius: number };
  /** What stands at a point of the canvas, in px: nothing while a read that `asyncIdentify` began is under way. */
  identify(target: Point): { id: unknown } | undefined;
  asyncIdentify(target: Point): { tryGet(): { id: unknown } | "pending" | undefined } | undefined;
  getLoci(id: unknown): { loci: unknown };
  didDraw: Stream<unknown>;
  setProps(props: Record<string, unknown>): void;
  requestDraw(force?: boolean): void;
  requestCameraReset(options?: { durationMs?: number }): void;
  handleResize(): void;
}

/** A place in a structure, which Mol*'s properties read. */
export type Location = unknown;

interface Structures {
  StructureProperties: {
    atom: {
      auth_comp_id(location: Location): string;
      x(location: Location): number;
      y(location: Location): number;
      z(location: Location): number;
    };
    chain: { auth_asym_id(location: Location): string };
    residue: { auth_seq_id(location: Location): number; pdbx_PDB_ins_code(location: Location): string };
  };
  Queries: {
    generators: {
      atoms(test: { residueTest: (context: { element: Location }) => boolean }): (query: unknown) => unknown;
    };
  };
  QueryContext: new (structure: unknown) => unknown;
  StructureSelection: { toLociWithSourceUnits(selection: unknown): unknown };
  StructureElement: {
    Loci: { is(loci: unknown): boolean; isEmpty(loci: unknown): boolean; getFirstLocation(loci: unknown): Location };
  };
}

export interface Viewer {
  plugin: {
    canvas3d?: Canvas3D;
    layout: { events: { updated: { next(): void } } };
    behaviors: {
      state: { isBusy: Stream<boolean> };
      interaction: {
        click: Stream<{ current: { loci: unknown }; page?: Point }>;
        hover: Stream<{ current: { loci: unknown } }>;
      };
    };
    helpers: { viewportScreenshot?: { getImageDataUri(): Promise<string> } };
    managers: {
      camera: { focusLoci(loci: unknown, options?: { durationMs?: number }): void };
      structure: {
        selection: { fromLoci(mode: "set", loci: unknown): void; clear(): void };
        hierarchy: {
          current: {
            structures: {
              cell: { obj?: { data: unknown } };
              components: { cell: { obj?: { data: unknown } }; representations: unknown[] }[];
            }[];
          };
        };
      };
    };
  };
  loadMvsData(data: string, format: "mvsj", options?: Record<string, unknown>): Promise<void>;
  dispose(): void;
}

export interface Molstar {
  Viewer: { create(element: HTMLElement, options: Record<string, unknown>): Promise<Viewer> };
  lib: { structure: Structures };
}

/**
 * The viewer's panels and its viewport's buttons, all off: the view is the canvas alone, its tools the
 * strip's. Mol*'s buttons showed no focus and no pressed state, and its controls panel is Mol*'s whole
 * interface (WCAG 2.2 2.4.7, 4.1.2).
 */
export const OPTIONS = {
  layoutIsExpanded: false,
  layoutShowControls: false,
  layoutShowRemoteState: false,
  layoutShowSequence: false,
  layoutShowLog: false,
  layoutShowLeftPanel: false,
  viewportShowExpand: false,
  viewportShowSelectionMode: false,
  viewportShowAnimation: false,
  viewportShowControls: false,
  viewportShowSettings: false,
  viewportShowScreenshotControls: false,
  viewportShowToggleFullscreen: false,
  viewportShowReset: false,
  viewportShowTrajectoryControls: false,
};

/** Software GL draws a cartoon slowly enough that the ambient occlusion, outline and shadow stay off. */
const OFF = { name: "off", params: {} };
export const POSTPROCESSING = { postprocessing: { occlusion: OFF, outline: OFF, shadow: OFF } };
