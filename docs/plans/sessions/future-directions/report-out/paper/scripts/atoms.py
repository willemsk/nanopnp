"""Draw spheres and sticks to scale: a small orthographic renderer on a depth buffer.

A scene is a list of spheres and cylinders in nm. Every pixel keeps the nearest surface with its
normal and colour; the picture is then lit, darkened where the depth has hollows, outlined where
the depth jumps, and faded towards white with depth.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from matplotlib.colors import to_rgb
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter

LIGHT = np.array([-0.45, 0.55, 0.70]) / np.linalg.norm([-0.45, 0.55, 0.70])

HALF_WAY = (LIGHT + np.array([0, 0, 1])) / np.linalg.norm(LIGHT + np.array([0, 0, 1]))


def view(turn_deg: float, tilt_deg: float) -> np.ndarray:
    """Return the rotation to the viewer: x right, y up and z towards the eye.

    The data's z is up. The view turns about it, and then tilts down onto the scene.
    """
    a, b = np.radians([turn_deg, tilt_deg])
    turn = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    up = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    tilt = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return tilt @ up @ turn


@dataclass
class Scene:
    """Spheres and cylinders, already turned to the viewer."""

    window: tuple[float, float, float, float]
    """The picture's left, right, bottom and top, in nm."""

    dots_per_nm: float
    depth: np.ndarray = field(init=False)
    normal: np.ndarray = field(init=False)
    colour: np.ndarray = field(init=False)

    def __post_init__(self) -> None:
        left, right, bottom, top = self.window
        shape = (
            round((top - bottom) * self.dots_per_nm),
            round((right - left) * self.dots_per_nm),
        )
        self.depth = np.full(shape, -np.inf)
        self.normal = np.zeros((*shape, 3))
        self.colour = np.ones((*shape, 3))

    def _patch(self, low: np.ndarray, high: np.ndarray) -> tuple[slice, slice, np.ndarray]:
        """Return the pixels of a rectangle, and their places in nm."""
        left, _, _, top = self.window
        rows, columns = self.depth.shape
        i0 = max(int((top - high[1]) * self.dots_per_nm) - 1, 0)
        i1 = min(int((top - low[1]) * self.dots_per_nm) + 2, rows)
        j0 = max(int((low[0] - left) * self.dots_per_nm) - 1, 0)
        j1 = min(int((high[0] - left) * self.dots_per_nm) + 2, columns)
        y = top - (np.arange(i0, max(i1, i0)) + 0.5) / self.dots_per_nm
        x = left + (np.arange(j0, max(j1, j0)) + 0.5) / self.dots_per_nm
        return slice(i0, max(i1, i0)), slice(j0, max(j1, j0)), np.stack(np.meshgrid(x, y), -1)

    def _keep(
        self, at: tuple[slice, slice], hit: np.ndarray, z: np.ndarray, n: np.ndarray, rgb: tuple
    ) -> None:
        near = hit & (z > self.depth[at])
        self.depth[at][near] = z[near]
        self.normal[at][near] = n[near]
        self.colour[at][near] = rgb

    def sphere(self, centre: np.ndarray, radius: float, colour: str) -> None:
        """Add a sphere."""
        i, j, at = self._patch(centre[:2] - radius, centre[:2] + radius)
        off = (at - centre[:2]) / radius
        inside = 1 - (off**2).sum(-1)
        rise = np.sqrt(np.maximum(inside, 0))
        self._keep(
            (i, j),
            inside > 0,
            centre[2] + radius * rise,
            np.dstack([off, rise]),
            to_rgb(colour),
        )

    def stick(self, a: np.ndarray, b: np.ndarray, radius: float, colour: str) -> None:
        """Add a cylinder without caps between two points."""
        i, j, at = self._patch(np.minimum(a, b)[:2] - radius, np.maximum(a, b)[:2] + radius)
        axis = b - a
        length = float(np.linalg.norm(axis))
        axis = axis / length
        flat = float(np.hypot(axis[0], axis[1]))
        if flat < 1e-3:
            return
        side = np.array([-axis[1], axis[0]]) / flat
        off = (at - a[:2]) @ side / radius
        inside = 1 - off**2
        rise = np.sqrt(np.maximum(inside, 0))
        # The surface point is the axis' point plus the normal times the radius.
        up = np.array([-axis[0] * axis[2], -axis[1] * axis[2], flat**2]) / flat
        n = off[..., None] * np.array([*side, 0.0]) + rise[..., None] * up
        along = ((at - a[:2]) - radius * n[..., :2]) @ (axis[:2] / flat**2)
        z = a[2] + along * axis[2] + radius * n[..., 2]
        self._keep((i, j), (inside > 0) & (along >= 0) & (along <= length), z, n, to_rgb(colour))

    def picture(
        self,
        fade: tuple[float, float, float] | None = None,
        outline: float = 0.55,
        hollows: float = 0.55,
    ) -> np.ndarray:
        """Return the lit picture as RGBA, transparent where nothing is hit.

        ``fade`` gives the depths in nm at which the fading starts and ends, and its strength.
        """
        there = np.isfinite(self.depth)
        lit = np.clip(self.normal @ LIGHT, 0, 1)
        shine = np.clip(self.normal @ HALF_WAY, 0, 1)
        rgb = self.colour * (0.62 + 0.45 * lit)[..., None] + 0.16 * (shine**40)[..., None]
        floor = float(self.depth[there].min()) - 0.3 if there.any() else 0.0
        depth = np.where(there, self.depth, floor)
        for wide, strength in ((0.10, 1.0), (0.30, 0.55)):
            hollow = gaussian_filter(depth, wide * self.dots_per_nm) - depth
            rgb *= (1 - hollows * strength * np.clip(hollow / 0.35, 0, 1))[..., None]
        size = max(round(0.012 * self.dots_per_nm), 1) * 2 + 1
        jump = maximum_filter(depth, size) - minimum_filter(depth, size)
        rgb *= (1 - outline * np.clip((jump - 0.06) / 0.10, 0, 1))[..., None]
        if fade is not None:
            start, end, strength = fade
            share = np.clip((start - depth) / (start - end), 0, 1) * strength
            rgb += (1 - rgb) * share[..., None]
        return np.dstack([np.clip(rgb, 0, 1), there.astype(float)])


def shrink(picture: np.ndarray, by: int) -> np.ndarray:
    """Average blocks of pixels, with the colour weighted by the cover."""
    rows, columns = (n // by * by for n in picture.shape[:2])
    cut = picture[:rows, :columns]
    weighted = np.dstack([cut[..., :3] * cut[..., 3:], cut[..., 3:]])
    small = weighted.reshape(rows // by, by, columns // by, by, 4).mean((1, 3))
    cover = np.maximum(small[..., 3:], 1e-9)
    return np.dstack([small[..., :3] / cover, small[..., 3:]])


def over(front: np.ndarray, back: np.ndarray, veil: np.ndarray | float = 1.0) -> np.ndarray:
    """Put one picture on another, its cover multiplied by ``veil``."""
    a = front[..., 3:] * (veil[..., None] if isinstance(veil, np.ndarray) else veil)
    b = back[..., 3:] * (1 - a)
    cover = np.maximum(a + b, 1e-9)
    return np.dstack([(front[..., :3] * a + back[..., :3] * b) / cover, a + b])
