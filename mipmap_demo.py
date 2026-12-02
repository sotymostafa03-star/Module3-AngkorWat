
import os
import numpy as np
from ppm_io import write_ppm
from srgb import srgb_to_linear, linear_to_srgb


SIZE = 256
OUTPUT = "out"


def make_checkerboard(size):
    y, x = np.mgrid[0:size, 0:size]
    pattern = ((x // 4 + y // 4) % 2).astype(np.uint8)
    return np.repeat((pattern * 255)[..., None], 3, axis=2)


def sample_bilinear(texture, u, v):
    h, w = texture.shape[:2]
    x = np.mod(u, 1.0) * (w - 1)
    y = np.mod(v, 1.0) * (h - 1)

    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    x1 = np.clip(x0 + 1, 0, w - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)

    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]

    top = texture[y0, x0] * (1 - fx) + texture[y0, x1] * fx
    bottom = texture[y1, x0] * (1 - fx) + texture[y1, x1] * fx
    return top * (1 - fy) + bottom * fy


def make_mipmaps(texture):
    levels = [texture]

    while min(texture.shape[:2]) > 1:
        h, w = texture.shape[:2]
        h2 = max(1, h // 2)
        w2 = max(1, w // 2)

        # Average each 2x2 block in linear light.
        cropped = texture[:h2 * 2, :w2 * 2]
        texture = cropped.reshape(h2, 2, w2, 2, 3).mean(axis=(1, 3))
        levels.append(texture)

    return levels


def save_image(filename, image):
    image_u8 = np.clip(
        linear_to_srgb(np.clip(image, 0, 1)) * 255,
        0, 255
    ).astype(np.uint8)
    write_ppm(filename, image_u8)


def main():
    os.makedirs(OUTPUT, exist_ok=True)

    checker = make_checkerboard(SIZE)
    checker_linear = srgb_to_linear(checker.astype(np.float64) / 255.0)

    # Simulate strong minification: one output pixel covers
    # approximately 8x8 source texels.
    output_size = 32
    u = (np.arange(output_size) + 0.5) / output_size
    v = (np.arange(output_size) + 0.5) / output_size
    uu, vv = np.meshgrid(u, v)

    # Bilinear-only sampling at the original resolution.
    before = sample_bilinear(checker_linear, uu, vv)

    # Build mip levels and sample the level matching 8x minification.
    mipmaps = make_mipmaps(checker_linear)
    selected_level = 3
    after = sample_bilinear(mipmaps[selected_level], uu, vv)

    save_image(f"{OUTPUT}/texture_before_mipmap.ppm", before)
    save_image(f"{OUTPUT}/texture_after_mipmap.ppm", after)

    print("=== Mipmap Sampling Experiment ===")
    print(f"Source texture: {SIZE} x {SIZE}")
    print(f"Output image:   {output_size} x {output_size}")
    print(f"Mipmap levels:  {len(mipmaps)}")

    for i, level in enumerate(mipmaps):
        print(f"  Level {i}: {level.shape[1]} x {level.shape[0]}")

    print(f"Selected mip level: {selected_level}")
    print("Saved:")
    print(f"  {OUTPUT}/texture_before_mipmap.ppm")
    print(f"  {OUTPUT}/texture_after_mipmap.ppm")


if __name__ == "__main__":
    main()
