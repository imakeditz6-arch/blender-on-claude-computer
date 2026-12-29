// PBR surface maps drawn in code: colour, bumps (normal map) and shininess (roughness map).
import * as THREE from 'three';
import { rng } from './textures.js';

function data(w, h, fill) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); const img = g.createImageData(w, h);
  fill(img.data);
  g.putImageData(img, 0, 0);
  return c;
}

function tex(c, srgb, aniso = 4) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = aniso;
  return t;
}

// height field -> tangent-space normal map
function normalMap(H, w, h, strength) {
  return data(w, h, d => {
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const xl = (x - 1 + w) % w, xr = (x + 1) % w, yu = (y - 1 + h) % h, yd = (y + 1) % h;
      const dx = (H[y * w + xr] - H[y * w + xl]) * strength;
      const dy = (H[yd * w + x] - H[yu * w + x]) * strength;
      const l = Math.hypot(dx, dy, 1);
      const i = (y * w + x) * 4;
      d[i] = (-dx / l * 0.5 + 0.5) * 255; d[i + 1] = (dy / l * 0.5 + 0.5) * 255; d[i + 2] = (1 / l * 0.5 + 0.5) * 255; d[i + 3] = 255;
    }
  });
}
function gray(V, w, h) {
  return data(w, h, d => { for (let i = 0; i < w * h; i++) { const v = Math.max(0, Math.min(255, V[i] * 255)); d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = v; d[i * 4 + 3] = 255; } });
}
function blur(H, w, h, passes = 1) {
  let a = H, b = new Float32Array(w * h);
  for (let p = 0; p < passes; p++) {
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let s = 0;
      for (let k = -1; k <= 1; k++) for (let j = -1; j <= 1; j++) s += a[((y + k + h) % h) * w + ((x + j + w) % w)];
      b[y * w + x] = s / 9;
    }
    [a, b] = [b, a];
  }
  return a;
}
function bump(H, w, h, cx, cy, r, amt) {
  for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
    const d = Math.hypot(x - cx, y - cy) / r; if (d > 1) continue;
    H[((y + h) % h) * w + ((x + w) % w)] += amt * (1 - d * d);
  }
}

// asphalt roughness and bumps (colour stays in textures.js)
export function asphaltPBR(size, aniso) {
  const w = size, h = size, r = rng(17);
  let H = new Float32Array(w * h);
  for (let i = 0; i < H.length; i++) H[i] = r();
  H = blur(H, w, h, 1);
  for (let i = 0; i < w * h * 0.012; i++) bump(H, w, h, r() * w, r() * h, 1 + r() * 2.2, 0.35 + r() * 0.4);
  const R = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / w;
    let ro = 0.97 - 0.1 * Math.exp(-(((u - 0.38) / 0.09) ** 2)) - 0.1 * Math.exp(-(((u - 0.62) / 0.09) ** 2));
    const line = (u > 0.018 && u < 0.046) || (u > 0.954 && u < 0.982);
    if (line) { ro = 0.72; H[y * w + x] = H[y * w + x] * 0.3 + 0.9; }
    R[y * w + x] = ro + (r() - 0.5) * 0.06;
  }
  return { normalMap: tex(normalMap(H, w, h, 0.9), false, aniso), roughnessMap: tex(gray(R, w, h), false, aniso) };
}

export function grassNormal(size, aniso) {
  const w = size, h = size, r = rng(23);
  const H = new Float32Array(w * h);
  for (let i = 0; i < 2600 * (size / 256) ** 2; i++) {
    let x = r() * w, y = r() * h; const len = 3 + r() * 6, dx = (r() - 0.5) * 0.6;
    for (let k = 0; k < len; k++) { H[((Math.floor(y) % h + h) % h) * w + ((Math.floor(x) % w + w) % w)] += 0.6; y -= 1; x += dx; }
  }
  return tex(normalMap(blur(H, w, h, 1), w, h, 1.6), false, aniso);
}

export function curbPBR() {
  const w = 64, h = 128;
  const H = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) H[y * w + x] = Math.max(0, Math.sin(y / h * Math.PI * 12)) * 0.8 + (x < 4 || x > 59 ? -0.5 : 0);
  const R = new Float32Array(w * h).fill(0.5);
  return { normalMap: tex(normalMap(H, w, h, 1.5), false), roughnessMap: tex(gray(R, w, h), false) };
}

export function barrierNormal() {
  const w = 128, h = 64, r = rng(5);
  const H = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let v = r() * 0.08;
    if (x % 64 < 3 || y < 3 || y > 58) v -= 1;
    if (y > 8 && y < 12) v += 0.6;
    H[y * w + x] = v;
  }
  return tex(normalMap(blur(H, w, h, 1), w, h, 2), false);
}

// 2x2 twill carbon fibre weave
export function carbonPBR(aniso) {
  const w = 256, h = 256, c = 16;
  const H = new Float32Array(w * h), C = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const cx = Math.floor(x / c), cy = Math.floor(y / c);
    const horiz = ((cx + cy) % 4 + 4) % 4 < 2;
    const t = horiz ? (y % c) / c : (x % c) / c;
    const b = Math.sin(Math.PI * t);
    H[y * w + x] = b;
    C[y * w + x] = (horiz ? 0.13 : 0.07) + b * 0.06;
  }
  const map = tex(data(w, h, d => { for (let i = 0; i < w * h; i++) { const v = C[i] * 255; d[i * 4] = v; d[i * 4 + 1] = v; d[i * 4 + 2] = v * 1.08; d[i * 4 + 3] = 255; } }), true, aniso);
  return { map, normalMap: tex(normalMap(H, w, h, 1.2), false, aniso) };
}

// tyre: tread blocks in the middle of the profile, ribs and letters on the sidewalls
export function tyrePBR(aniso) {
  const w = 128, h = 256, r = rng(9);
  const H = new Float32Array(w * h), C = new Float32Array(w * h), R = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const v = y / h, u = x / w;
    let hh = 0.5, col = 0.11, ro = 0.78;
    if (v > 0.3 && v < 0.7) {
      col = 0.085; ro = 0.92;
      for (const g of [0.39, 0.5, 0.61]) if (Math.abs(v - g) < 0.014) hh = 0;
      const k = Math.floor((v - 0.3) / 0.1);
      const shift = (k % 2) * 0.25;
      if ((v < 0.39 || v > 0.61) && Math.abs(((u + shift + v * 0.6) % 0.5) - 0.25) < 0.025) hh = 0.1;
    } else {
      if (Math.abs(v - 0.06) < 0.01 || Math.abs(v - 0.94) < 0.01) hh = 0.9;
      if ((v > 0.13 && v < 0.19) || (v > 0.81 && v < 0.87)) { if ((x >> 3) % 3 !== 2 && r() < 0.6) { hh = 0.75; col = 0.16; } }
    }
    H[y * w + x] = hh; C[y * w + x] = col; R[y * w + x] = ro;
  }
  const map = tex(data(w, h, d => { for (let i = 0; i < w * h; i++) { const v = C[i] * 255; d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = v; d[i * 4 + 3] = 255; } }), true, aniso);
  return { map, normalMap: tex(normalMap(blur(H, w, h, 1), w, h, 3), false, aniso), roughnessMap: tex(gray(R, w, h), false, aniso) };
}

// see-through disc that makes fast-spinning wheels look blurred
export function wheelBlurTex() {
  const s = 128;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grd.addColorStop(0, 'rgba(255,255,255,0.95)'); grd.addColorStop(0.3, 'rgba(255,255,255,0.95)');
  grd.addColorStop(0.34, 'rgba(255,255,255,0.55)'); grd.addColorStop(0.9, 'rgba(255,255,255,0.6)');
  grd.addColorStop(0.96, 'rgba(255,255,255,0.95)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd; g.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// metallic flakes in car paint, fixed to the car body, fading out with distance so they never flicker
export function addFlakes(mat, amount = 0.08) {
  mat.onBeforeCompile = sh => {
    sh.vertexShader = 'varying vec3 vObjPos;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvObjPos = position;');
    sh.fragmentShader = 'varying vec3 vObjPos;\n' + sh.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      {
        vec3 fp = floor(vObjPos * 320.0);
        vec3 fh = fract(sin(vec3(dot(fp, vec3(127.1, 311.7, 74.7)), dot(fp, vec3(269.5, 183.3, 246.1)), dot(fp, vec3(113.5, 271.9, 124.6)))) * 43758.5453) - 0.5;
        float fade = 1.0 - smoothstep(2.0, 14.0, length(vViewPosition));
        normal = normalize(normal + fh * ${amount.toFixed(3)} * fade);
      }`);
  };
  mat.customProgramCacheKey = () => 'flakes' + amount;
  return mat;
}
