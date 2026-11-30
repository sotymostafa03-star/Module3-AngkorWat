
/* Module 3 -- Angkor Wat in Three.js.
 * Uses the same OBJ, texture, scale, rotation and camera
 * settings as raster3d.py and raytrace.py.
 */
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";

const W = 512, H = 512;
const canvas = document.getElementById("c");

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  preserveDrawingBuffer: true
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

// Camera: match raster3d.py and raytrace.py
const camera = new THREE.PerspectiveCamera(55, W / H, 1.0, 14.0);
camera.position.set(2.6, 2.0, 3.4);

const controls = new OrbitControls(camera, canvas);
controls.target.set(0, 0.7, 0);
controls.update();

// Lighting
scene.add(new THREE.AmbientLight(0xffffff, 0.15));

const sun = new THREE.DirectionalLight(0xffffff, 0.85);
sun.position.set(0.4, 0.9, 0.6);
scene.add(sun);

// Read binary P6 PPM texture
async function loadPPMTexture(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Texture request failed: ${response.status}`);
  }

  const buf = new Uint8Array(await response.arrayBuffer());
  let p = 0;

  const tok = () => {
    while (p < buf.length &&
      /\s/.test(String.fromCharCode(buf[p]))) {
      p++;
    }

    let s = "";
    while (p < buf.length &&
      !/\s/.test(String.fromCharCode(buf[p]))) {
      s += String.fromCharCode(buf[p++]);
    }
    return s;
  };

  if (tok() !== "P6") {
    throw new Error("Not a binary P6 PPM texture");
  }

  const w = Number(tok());
  const h = Number(tok());
  const maxval = Number(tok());

  if (!w || !h || maxval !== 255) {
    throw new Error("Unsupported PPM dimensions or max value");
  }

  // Skip the whitespace after the PPM header.
  p++;

  const rgba = new Uint8Array(w * h * 4);

  for (let i = 0; i < w * h; i++) {
    rgba[i * 4] = buf[p + i * 3];
    rgba[i * 4 + 1] = buf[p + i * 3 + 1];
    rgba[i * 4 + 2] = buf[p + i * 3 + 2];
    rgba[i * 4 + 3] = 255;
  }

  const tex = new THREE.DataTexture(
    rgba, w, h, THREE.RGBAFormat
  );
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.flipY = true;
  tex.needsUpdate = true;

  return tex;
}

let mesh = null;

Promise.all([
  new OBJLoader().loadAsync("../data/angkor_wat.obj"),
  loadPPMTexture("../data/angkor_sandstone.ppm")
]).then(([obj, tex]) => {
  const mat = new THREE.MeshLambertMaterial({
    map: tex,
    side: THREE.DoubleSide
  });

  obj.traverse((child) => {
    if (child.isMesh) {
      child.material = mat;
    }
  });

  // Match the Python model transform.
  obj.scale.set(0.95, 0.95, 0.95);
  obj.rotation.y = THREE.MathUtils.degToRad(35);

  mesh = obj;
  scene.add(mesh);

  document.getElementById("status").textContent =
    "Angkor Wat loaded successfully. Drag to orbit; scroll to zoom.";
}).catch((error) => {
  console.error(error);
  document.getElementById("status").textContent =
    `Could not load model or texture: ${error.message}. ` +
    "Run npx serve . from the project root.";
});

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();

// Toggle wireframe
document.getElementById("wire").addEventListener("click", () => {
  if (!mesh) return;

  mesh.traverse((child) => {
    if (child.isMesh) {
      child.material.wireframe = !child.material.wireframe;
    }
  });
});

// Export current Three.js view as a PPM image.
document.getElementById("export").addEventListener("click", () => {
  if (!mesh) {
    document.getElementById("status").textContent =
      "Please wait until Angkor Wat has loaded.";
    return;
  }

  renderer.render(scene, camera);

  const gl = renderer.getContext();
  const px = new Uint8Array(W * H * 4);

  gl.readPixels(
    0, 0, W, H,
    gl.RGBA, gl.UNSIGNED_BYTE, px
  );

  const body = new Uint8Array(W * H * 3);

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const src = ((H - 1 - y) * W + x) * 4;
      const dst = (y * W + x) * 3;

      body[dst] = px[src];
      body[dst + 1] = px[src + 1];
      body[dst + 2] = px[src + 2];
    }
  }

  const header = new TextEncoder().encode(
    `P6\n${W} ${H}\n255\n`
  );

  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([header, body])
  );
  link.download = "angkor_three.ppm";
  link.click();

  URL.revokeObjectURL(link.href);
});
