# Module 3 — Computer Graphics: Angkor Wat 3D

**Course:** Grafika Komputer / Computer Graphics  
**Module:** 3 — 3D Transformations, Projection, Rasterization and Ray Tracing  
**Project:** Procedural Angkor Wat 3D Model

## 1. Project Overview

This project demonstrates a 3D graphics pipeline using Python, NumPy and Three.js.

The procedural Angkor Wat model contains:
- 5,856 vertices
- 5,856 texture coordinates
- 1,952 triangles
- 256 × 256 sandstone texture

## 2. Requirements

- Python 3
- NumPy
- Node.js and npm
- Modern web browser

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 3. Main Project Files

| File | Description |
|---|---|
| `make_angkor_wat.py` | Generates Angkor Wat model |
| `data/` | 3D models and textures |
| `transforms.py` | Transformation and projection matrices |
| `raster3d.py` | Software rasterizer and z-buffer |
| `raytrace.py` | Ray tracing renderer |
| `compare.py` | Image comparison |
| `worked_example.py` | Coordinate-space example |
| `broken_scene.py` | Graphics bug demonstrations |
| `web/` | Three.js real-time viewer |
| `ref/` | Original reference image |

## 4. Run the Project

Generate model:

```bash
python make_angkor_wat.py
```

Coordinate transformation:

```bash
python worked_example.py
```

Rasterization:

```bash
python raster3d.py --model data/angkor_wat.obj --w 512 --h 512 --out out/angkor_raster.ppm
```

Ray tracing:

```bash
python raytrace.py --model data/angkor_wat.obj --w 128 --h 128 --out out/angkor_raytrace.ppm
```

Compare both renderers:

```bash
python raster3d.py --model data/angkor_wat.obj --w 128 --h 128 --out out/angkor_raster_128.ppm
python compare.py out/angkor_raster_128.ppm out/angkor_raytrace.ppm --diff out/angkor_diff.ppm
```

Recorded comparison:
- PSNR: 92.0 dB
- SSIM: 1.000
- Mean absolute difference: 0.0
- Maximum difference: 1

## 5. Rasterizer Demonstrations

```bash
python raster3d.py --demo-triangle
python raster3d.py --demo-overlap
```

## 6. Broken Scene Demonstrations

```bash
python broken_scene.py --all
```

The three demonstrated problems are:
1. Inside-out geometry caused by reversed triangle winding.
2. Z-fighting caused by insufficient depth precision.
3. Stretched geometry caused by an incorrect model transformation.

Bad and fixed images are generated in `out/`.

## 7. Three.js Web Viewer

Start the server:

```bash
npx serve .
```

Open:

http://localhost:3000/web/

Features:
- Three.js WebGL rendering
- Textured Angkor Wat OBJ model
- Mouse orbit controls and zoom
- Wireframe toggle
- PPM image export at 512 × 512

## 8. Test Suite

Run:

```bash
python tests.py
```

The supplied reference-frame test compares the original temple scene with its reference image. The active renderer has been configured for the separate Angkor Wat model, so this test is not a direct Angkor Wat comparison.