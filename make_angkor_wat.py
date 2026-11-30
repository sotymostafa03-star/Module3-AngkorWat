"""Procedural low-poly Angkor Wat model for Module 3.

Creates:
  data/angkor_wat.obj
  data/angkor_sandstone.ppm

The mesh uses independent per-triangle UV coordinates so every face
has a clean texture mapping. No external modelling library is required.
"""
from __future__ import annotations

import os
import numpy as np

from objio import save_obj
from ppm_io import write_ppm
from srgb import linear_to_srgb, to_u8


class Builder:
    def __init__(self):
        self.positions = []
        self.uvs = []
        self.faces = []
        self.face_uvs = []

    def triangle(self, a, b, c, uv=((0, 0), (1, 0), (1, 1))):
        start = len(self.positions)
        self.positions.extend([list(a), list(b), list(c)])
        self.uvs.extend([list(t) for t in uv])
        self.faces.append((start, start + 1, start + 2))
        self.face_uvs.append((start, start + 1, start + 2))

    def quad(self, a, b, c, d):
        # Two triangles, with a full UV square on this face.
        self.triangle(a, b, c, ((0, 0), (1, 0), (1, 1)))
        self.triangle(a, c, d, ((0, 0), (1, 1), (0, 1)))

    def box(self, cx, cz, hx, y0, y1, hz):
        x0, x1 = cx - hx, cx + hx
        z0, z1 = cz - hz, cz + hz

        # Top and bottom
        self.quad((x0, y1, z0), (x1, y1, z0),
                  (x1, y1, z1), (x0, y1, z1))
        self.quad((x0, y0, z1), (x1, y0, z1),
                  (x1, y0, z0), (x0, y0, z0))

        # Four sides
        self.quad((x0, y0, z0), (x1, y0, z0),
                  (x1, y1, z0), (x0, y1, z0))
        self.quad((x1, y0, z1), (x0, y0, z1),
                  (x0, y1, z1), (x1, y1, z1))
        self.quad((x0, y0, z1), (x0, y0, z0),
                  (x0, y1, z0), (x0, y1, z1))
        self.quad((x1, y0, z0), (x1, y0, z1),
                  (x1, y1, z1), (x1, y1, z0))

    def square_frustum(self, cx, cz, y0, y1, half0, half1):
        """A tapered square platform or tower tier."""
        x0, x1 = cx - half0, cx + half0
        z0, z1 = cz - half0, cz + half0
        X0, X1 = cx - half1, cx + half1
        Z0, Z1 = cz - half1, cz + half1

        b = [(x0, y0, z0), (x1, y0, z0),
             (x1, y0, z1), (x0, y0, z1)]
        t = [(X0, y1, Z0), (X1, y1, Z0),
             (X1, y1, Z1), (X0, y1, Z1)]

        self.quad(b[0], b[1], t[1], t[0])
        self.quad(b[1], b[2], t[2], t[1])
        self.quad(b[2], b[3], t[3], t[2])
        self.quad(b[3], b[0], t[0], t[3])
        self.quad(t[0], t[1], t[2], t[3])

    def radial_frustum(self, cx, cz, y0, y1, r0, r1, sides=8):
        """Octagonal/circular tapered ring section."""
        angles = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        lower = [(cx + r0 * np.cos(a), y0, cz + r0 * np.sin(a))
                 for a in angles]
        upper = [(cx + r1 * np.cos(a), y1, cz + r1 * np.sin(a))
                 for a in angles]

        for i in range(sides):
            j = (i + 1) % sides
            self.quad(lower[i], lower[j], upper[j], upper[i])

        # Flat top cap
        center = (cx, y1, cz)
        for i in range(sides):
            j = (i + 1) % sides
            self.triangle(center, upper[i], upper[j],
                          ((0.5, 0.5), (0, 0), (1, 0)))

    def tower(self, cx, cz, base_y, size, height):
        """Angkor-style stepped tower with a lotus-bud silhouette."""
        # Square stone base
        self.box(cx, cz, size, base_y, base_y + 0.10 * height, size)

        y = base_y + 0.10 * height
        self.square_frustum(
            cx, cz, y, y + 0.13 * height,
            size * 0.92, size * 0.70
        )

        y += 0.13 * height
        # Octagonal rising body
        self.radial_frustum(cx, cz, y, y + 0.18 * height,
                            size * 0.68, size * 0.52)
        y += 0.18 * height

        # Repeated diminishing lotus-like tiers
        stages = [
            (0.11, 0.53, 0.43),
            (0.10, 0.46, 0.35),
            (0.09, 0.39, 0.28),
            (0.09, 0.32, 0.21),
            (0.08, 0.25, 0.14),
            (0.06, 0.17, 0.075),
        ]
        for frac, r0, r1 in stages:
            self.radial_frustum(
                cx, cz, y, y + frac * height,
                size * r0, size * r1
            )
            y += frac * height

        # Pointed upper finial
        self.radial_frustum(
            cx, cz, y, base_y + height,
            size * 0.075, size * 0.012
        )


def build_angkor_wat():
    b = Builder()

    # Main raised stone terrace
    b.box(0, 0, 1.02, -0.12, 0.02, 1.22)
    b.box(0, 0, 0.91, 0.02, 0.15, 1.10)

    # Three receding central temple levels
    b.square_frustum(0, 0, 0.15, 0.34, 0.84, 0.72)
    b.square_frustum(0, 0, 0.34, 0.49, 0.72, 0.60)
    b.square_frustum(0, 0, 0.49, 0.60, 0.60, 0.49)

    # Five towers in the characteristic quincunx arrangement
    b.tower(0.0, 0.0, 0.60, 0.43, 1.75)

    small_towers = [
        (-0.43, -0.49),
        ( 0.43, -0.49),
        (-0.43,  0.49),
        ( 0.43,  0.49),
    ]
    for x, z in small_towers:
        b.tower(x, z, 0.60, 0.25, 1.30)

    # Long galleries around the temple courtyard
    # Rear and front galleries
    b.box(0, -0.88, 0.91, 0.16, 0.43, 0.075)
    b.box(0,  0.88, 0.91, 0.16, 0.43, 0.075)

    # Side galleries
    b.box(-0.84, 0, 0.075, 0.16, 0.43, 0.82)
    b.box( 0.84, 0, 0.075, 0.16, 0.43, 0.82)

    # Raised roof bands on galleries
    b.box(0, -0.88, 0.94, 0.43, 0.49, 0.10)
    b.box(0,  0.88, 0.94, 0.43, 0.49, 0.10)
    b.box(-0.84, 0, 0.10, 0.43, 0.49, 0.85)
    b.box( 0.84, 0, 0.10, 0.43, 0.49, 0.85)

    # Small repeated gallery columns along the front and rear
    for x in np.linspace(-0.70, 0.70, 9):
        b.box(float(x), -0.79, 0.025, 0.16, 0.42, 0.035)
        b.box(float(x),  0.79, 0.025, 0.16, 0.42, 0.035)

    # Side gallery columns
    for z in np.linspace(-0.65, 0.65, 8):
        b.box(-0.75, float(z), 0.035, 0.16, 0.42, 0.025)
        b.box( 0.75, float(z), 0.035, 0.16, 0.42, 0.025)

    # Front entrance pavilion
    b.box(0, 1.02, 0.35, 0.02, 0.19, 0.20)
    b.box(0, 1.02, 0.29, 0.19, 0.48, 0.16)
    b.box(0, 1.02, 0.38, 0.48, 0.55, 0.22)

    # Entrance side pillars
    for x in (-0.25, 0.25):
        b.box(x, 1.02, 0.045, 0.19, 0.49, 0.05)

    # Long stone causeway toward the front (+Z)
    b.box(0, 1.48, 0.23, -0.02, 0.06, 0.52)
    b.box(0, 1.48, 0.19, 0.06, 0.12, 0.48)

    # Low enclosure walls on either side of the causeway
    b.box(-0.29, 1.47, 0.035, 0.02, 0.20, 0.48)
    b.box( 0.29, 1.47, 0.035, 0.02, 0.20, 0.48)

    # Small entrance towers along the causeway
    for x in (-0.30, 0.30):
        b.box(x, 1.20, 0.09, 0.02, 0.16, 0.09)
        b.radial_frustum(x, 1.20, 0.16, 0.43, 0.085, 0.025)

    # Decorative corner structures on the main terrace
    for x in (-0.91, 0.91):
        for z in (-1.08, 1.08):
            b.box(x, z, 0.07, 0.02, 0.20, 0.07)
            b.radial_frustum(x, z, 0.20, 0.38, 0.065, 0.018)

    return (
        np.asarray(b.positions, dtype=float),
        np.asarray(b.uvs, dtype=float),
        b.faces,
        b.face_uvs,
    )


def sandstone_texture(n=256):
    """Create a subtle, deterministic sandstone texture (no random noise)."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)

    broad = (
        0.035 * np.sin(2 * np.pi * x / 83.0)
        + 0.025 * np.cos(2 * np.pi * y / 71.0)
    )
    grain = (
        0.012 * np.sin(2 * np.pi * (x + 2.3 * y) / 13.0)
        + 0.008 * np.cos(2 * np.pi * (2.0 * x - y) / 19.0)
    )
    fine = 0.004 * np.sin(2 * np.pi * (x + y) / 5.0)

    lum = np.clip(0.66 + broad + grain + fine, 0.48, 0.82)

    # Subtle horizontal stone-course variation
    courses = 0.018 * np.cos(2 * np.pi * y / 32.0)
    lum = np.clip(lum + courses, 0.42, 0.88)

    tint = np.array([1.00, 0.82, 0.64])
    linear_rgb = lum[..., None] * tint[None, None, :]
    return to_u8(linear_to_srgb(np.clip(linear_rgb, 0, 1)))


def main():
    os.makedirs("data", exist_ok=True)

    positions, uvs, faces, face_uvs = build_angkor_wat()

    obj_path = "data/angkor_wat.obj"
    tex_path = "data/angkor_sandstone.ppm"

    save_obj(obj_path, positions, uvs, faces, face_uvs)
    texture = sandstone_texture()
    nbytes = write_ppm(tex_path, texture)

    print("ANGKOR WAT MODEL CREATED")
    print(f"Vertices:  {len(positions)}")
    print(f"UVs:       {len(uvs)}")
    print(f"Triangles: {len(faces)}")
    print(f"OBJ:       {obj_path}")
    print(f"Texture:   {tex_path} ({texture.shape[1]}x{texture.shape[0]}, {nbytes} bytes)")

    if len(faces) >= 200:
        print("CHECK: PASS -- at least 200 triangles")
    else:
        print("CHECK: FAIL -- fewer than 200 triangles")


if __name__ == "__main__":
    main()
