// All textures are drawn at start-up on small canvases, so the game needs no image files.
import * as THREE from 'three';

function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return [c, c.getContext('2d')];
}

// small seeded random so the world looks the same every time
export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function tex(c, repeat = true, srgb = true) {
  const t = new THREE.CanvasTexture(c);
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

export function asphalt(size = 512) {
  const [c, g] = canvas(size, size);
  const r = rng(7);
  g.fillStyle = '#3b3d40'; g.fillRect(0, 0, size, size);
  const img = g.getImageData(0, 0, size, size);
  const d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    const n = (r() - 0.5) * 34 + (r() < 0.04 ? 30 : 0) - (r() < 0.04 ? 22 : 0);
    d[i] += n; d[i + 1] += n; d[i + 2] += n + 1;
  }
  g.putImageData(img, 0, 0);
  // darker, polished racing line in the middle and tyre wear
  for (let k = 0; k < 2; k++) {
    const x = size * (k ? 0.62 : 0.38);
    const grd = g.createLinearGradient(x - size * 0.12, 0, x + size * 0.12, 0);
    grd.addColorStop(0, 'rgba(0,0,0,0)'); grd.addColorStop(0.5, 'rgba(10,10,12,0.22)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd; g.fillRect(x - size * 0.12, 0, size * 0.24, size);
  }
  // patches
  for (let i = 0; i < 18; i++) {
    g.fillStyle = `rgba(${r() < 0.5 ? '20,20,22' : '80,80,84'},${0.05 + r() * 0.08})`;
    g.fillRect(r() * size, r() * size, 20 + r() * 90, 10 + r() * 60);
  }
  // white edge lines
  g.fillStyle = '#e8e8e4';
  g.fillRect(size * 0.018, 0, size * 0.028, size);
  g.fillRect(size * (1 - 0.046), 0, size * 0.028, size);
  return tex(c);
}

export function grass(size = 256) {
  const [c, g] = canvas(size, size);
  const r = rng(11);
  g.fillStyle = '#4f7a2e'; g.fillRect(0, 0, size, size);
  for (let i = 0; i < 2600; i++) {
    const x = r() * size, y = r() * size;
    const l = 30 + r() * 30, h = 85 + r() * 25;
    g.strokeStyle = `hsla(${h},${45 + r() * 20}%,${l}%,0.55)`;
    g.lineWidth = 1 + r();
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y - 3 - r() * 6); g.stroke();
  }
  for (let i = 0; i < 30; i++) {
    g.fillStyle = `rgba(${r() < 0.5 ? '90,120,40' : '40,70,25'},0.12)`;
    g.beginPath(); g.arc(r() * size, r() * size, 10 + r() * 30, 0, 7); g.fill();
  }
  return tex(c);
}

export function curb() {
  const [c, g] = canvas(64, 128);
  g.fillStyle = '#d42a20'; g.fillRect(0, 0, 64, 64);
  g.fillStyle = '#f2f2ee'; g.fillRect(0, 64, 64, 64);
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, 0, 4, 128); g.fillRect(60, 0, 4, 128);
  return tex(c);
}

export function barrier() {
  const [c, g] = canvas(128, 64);
  g.fillStyle = '#e8e8e8'; g.fillRect(0, 0, 64, 64);
  g.fillStyle = '#c8261e'; g.fillRect(64, 0, 64, 64);
  g.fillStyle = 'rgba(0,0,0,0.25)';
  g.fillRect(0, 0, 128, 3); g.fillRect(0, 58, 128, 6); g.fillRect(62, 0, 4, 64); g.fillRect(126, 0, 2, 64);
  g.fillStyle = 'rgba(255,255,255,0.15)'; g.fillRect(0, 8, 128, 4);
  return tex(c);
}

export function crowd() {
  const [c, g] = canvas(512, 128);
  const r = rng(3);
  g.fillStyle = '#2a2d33'; g.fillRect(0, 0, 512, 128);
  for (let row = 0; row < 8; row++) {
    g.fillStyle = row % 2 ? '#353840' : '#30333a';
    g.fillRect(0, row * 16, 512, 16);
    for (let i = 0; i < 90; i++) {
      if (r() < 0.15) continue;
      const x = i * 5.7 + r() * 2, y = row * 16 + 4;
      g.fillStyle = `hsl(${r() * 360},${50 + r() * 40}%,${35 + r() * 35}%)`;
      g.fillRect(x, y + 4, 4, 8);
      g.fillStyle = `hsl(25,${30 + r() * 30}%,${40 + r() * 35}%)`;
      g.fillRect(x + 0.5, y, 3, 4);
    }
  }
  return tex(c);
}

export function checker() {
  const [c, g] = canvas(128, 32);
  for (let y = 0; y < 4; y++) for (let x = 0; x < 16; x++) {
    g.fillStyle = (x + y) % 2 ? '#111' : '#eee';
    g.fillRect(x * 8, y * 8, 8, 8);
  }
  const t = tex(c); t.magFilter = THREE.NearestFilter;
  return t;
}

export function banner(text, bg = '#101418', fg = '#ffffff', accent = '#e0262b', w = 1024, h = 128) {
  const [c, g] = canvas(w, h);
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.fillStyle = accent; g.fillRect(0, h - 14, w, 14); g.fillRect(0, 0, w, 6);
  g.font = `italic 900 ${Math.floor(h * 0.58)}px Arial Black, Arial, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = fg; g.fillText(text, w / 2, h * 0.47);
  return tex(c, false);
}

export function building() {
  const [c, g] = canvas(256, 128);
  g.fillStyle = '#d9dde2'; g.fillRect(0, 0, 256, 128);
  for (let i = 0; i < 8; i++) {
    const grd = g.createLinearGradient(0, 30, 0, 90);
    grd.addColorStop(0, '#5d7a99'); grd.addColorStop(1, '#22303f');
    g.fillStyle = grd; g.fillRect(6 + i * 31, 28, 25, 60);
  }
  g.fillStyle = '#2a2f36'; g.fillRect(0, 100, 256, 28);
  g.fillStyle = '#c8261e'; g.fillRect(0, 0, 256, 10);
  return tex(c);
}

export function softDot(size = 64, inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)') {
  const [c, g] = canvas(size, size);
  const grd = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grd.addColorStop(0, inner); grd.addColorStop(1, outer);
  g.fillStyle = grd; g.fillRect(0, 0, size, size);
  return tex(c, false, false);
}

export function blobShadow() {
  const [c, g] = canvas(64, 128);
  const grd = g.createRadialGradient(32, 64, 4, 32, 64, 62);
  grd.addColorStop(0, 'rgba(0,0,0,0.85)'); grd.addColorStop(0.55, 'rgba(0,0,0,0.55)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.save(); g.scale(1, 1);
  g.fillStyle = grd; g.fillRect(0, 0, 64, 128);
  g.restore();
  return tex(c, false, false);
}
