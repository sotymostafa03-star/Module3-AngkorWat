
import os
import numpy as np
import matplotlib.pyplot as plt

from objio import Mesh
import raster3d


def make_zfight_scene():
    cy, cz = 1.0, -9.0

    quad_a = np.array([
        [-3.0, -1, 0],
        [3, -1, 0],
        [3, 3, 0],
        [-3, 3, 0]
    ]) + [0, 0, cz]

    angle = np.radians(1.2)

    rotation = np.array([
        [1, 0, 0],
        [0, np.cos(angle), -np.sin(angle)],
        [0, np.sin(angle), np.cos(angle)]
    ])

    quad_b = (quad_a - [0, cy, cz]) @ rotation.T + [0, cy, cz]

    positions = np.vstack([quad_a, quad_b])
    faces = [
        [0, 1, 2],
        [0, 2, 3],
        [4, 6, 5],
        [4, 7, 6]
    ]

    return Mesh(positions, np.zeros((0, 2)), faces, [])


def main():
    os.makedirs("out", exist_ok=True)

    mesh = make_zfight_scene()

    camera = dict(
        eye=(0, 1, 6),
        center=(0, 1, -1),
        cull_back=False,
        far=200,
        tri_colors=[
            (230, 130, 40),
            (230, 130, 40),
            (60, 120, 210),
            (60, 120, 210)
        ],
        light_dir=(0, 0.2, 1)
    )

    cases = [
        ("Bad: near=0.001, 16-bit", 1e-3, 16),
        ("Fixed: near=1.0, 16-bit", 1.0, 16),
        ("Reference: near=1.0, float", 1.0, None)
    ]

    results = []

    for label, near, bits in cases:
        _, depth, filled = raster3d.render(
            mesh,
            w=192,
            h=192,
            near=near,
            depth_bits=bits,
            **camera
        )

        valid = depth[np.isfinite(depth)]

        if valid.size == 0:
            raise RuntimeError(f"No valid depth values for {label}")

        unique_count = np.unique(valid).size

        results.append((label, valid))

        print(f"\n{label}")
        print(f"  Valid depth pixels: {valid.size}")
        print(f"  Filled fragments:   {filled}")
        print(f"  Minimum depth:      {valid.min():.7f}")
        print(f"  Maximum depth:      {valid.max():.7f}")
        print(f"  Unique depth values: {unique_count}")

    plt.figure(figsize=(10, 6))

    for label, values in results:
        plt.hist(
            values,
            bins=100,
            range=(-1, 1),
            histtype="step",
            linewidth=1.8,
            label=label
        )

    plt.title("Z-fighting: Depth Buffer Distribution")
    plt.xlabel("NDC Depth")
    plt.ylabel("Number of Pixels")
    plt.legend()
    plt.grid(True, alpha=0.25)
    plt.tight_layout()

    output = "out/zfight_depth_histogram.png"
    plt.savefig(output, dpi=160)
    plt.close()

    print(f"\nSaved histogram: {output}")


if __name__ == "__main__":
    main()
