
import os
import time
import statistics

import raster3d
import raytrace

from objio import load_obj
from ppm_io import read_ppm
from transforms import translate, rot_y, scale


MODEL_PATH = "data/angkor_wat.obj"
TEXTURE_PATH = "data/angkor_sandstone.ppm"

WIDTH = 128
HEIGHT = 128
REPEATS = 3

EYE = (2.6, 2.0, 3.4)
CENTER = (0, 0.7, 0)
MODEL = (
    translate((0, 0, 0))
    @ rot_y(35)
    @ scale((0.95, 0.95, 0.95))
)


def measure(function, repeats):
    # Warm-up run
    function()

    times = []

    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        elapsed = time.perf_counter() - start
        times.append(elapsed * 1000)

    return statistics.median(times), result


def main():
    os.makedirs("out", exist_ok=True)

    mesh = load_obj(MODEL_PATH)
    texture = read_ppm(TEXTURE_PATH)

    def run_raster():
        return raster3d.render(
            mesh,
            w=WIDTH,
            h=HEIGHT,
            tex_u8=texture,
            model=MODEL,
            eye=EYE,
            center=CENTER,
            fovy=55.0
        )

    def run_raytrace():
        return raytrace.render(
            mesh,
            w=WIDTH,
            h=HEIGHT,
            tex_u8=texture,
            model=MODEL,
            eye=EYE,
            center=CENTER,
            fovy=55.0
        )

    raster_ms, raster_result = measure(run_raster, REPEATS)
    raytrace_ms, raytrace_result = measure(run_raytrace, REPEATS)

    raster_image, raster_depth, filled = raster_result
    ray_image, ray_distance = raytrace_result

    raster_hits = int(filled)
    ray_hits = int(ray_distance[np.isfinite(ray_distance)].size)

    speed_ratio = raytrace_ms / raster_ms

    print("\n=== Angkor Wat Renderer Benchmark ===")
    print(f"Model triangles : {mesh.n_tris}")
    print(f"Resolution      : {WIDTH} x {HEIGHT}")
    print(f"Texture         : {TEXTURE_PATH}")
    print(f"Repeated runs   : {REPEATS} (median)")
    print("\n--- Results ---")
    print(f"Rasterization   : {raster_ms:.3f} ms")
    print(f"Ray tracing     : {raytrace_ms:.3f} ms")
    print(f"Raster fragments: {raster_hits}")
    print(f"Ray hit pixels  : {ray_hits}")
    print(f"Speed ratio     : {speed_ratio:.2f}x")

    if speed_ratio > 1:
        print("Result: Rasterization is faster in this benchmark.")
    elif speed_ratio < 1:
        print("Result: Ray tracing is faster in this benchmark.")
    else:
        print("Result: Both have approximately equal render time.")

    print("\nNote: This measures the current CPU software implementations.")


if __name__ == "__main__":
    import numpy as np
    main()
