// The circuit: centre line, road, curbs, barriers, ground, trees and buildings.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { TRACK_POINTS, ROAD_HALF, WALL } from './trackdata.js';
import * as T from './textures.js';
import * as P from './pbr.js';

const DS = 2; // metres between samples

export class Track {
  constructor() {
    const curve = new THREE.CatmullRomCurve3(TRACK_POINTS.map(p => new THREE.Vector3(p[0], p[2], p[1])), true, 'centripetal');
    this.length = curve.getLength();
    const N = this.N = Math.round(this.length / DS);
    this.ds = this.length / N;
    const pts = curve.getSpacedPoints(N);
    this.x = new Float32Array(N); this.y = new Float32Array(N); this.z = new Float32Array(N);
    this.tx = new Float32Array(N); this.tz = new Float32Array(N);
    this.curv = new Float32Array(N); this.line = new Float32Array(N); this.slope = new Float32Array(N);
    for (let i = 0; i < N; i++) { this.x[i] = pts[i].x; this.y[i] = pts[i].y; this.z[i] = pts[i].z; }
    for (let i = 0; i < N; i++) {
      const a = (i - 1 + N) % N, b = (i + 1) % N;
      let dx = this.x[b] - this.x[a], dz = this.z[b] - this.z[a];
      const l = Math.hypot(dx, dz); this.tx[i] = dx / l; this.tz[i] = dz / l;
      this.slope[i] = (this.y[b] - this.y[a]) / (2 * this.ds);
    }
    // signed curvature: positive = bending toward the right side
    const raw = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const a = (i - 2 + N) % N, b = (i + 2) % N;
      const dtx = (this.tx[b] - this.tx[a]) / (4 * this.ds), dtz = (this.tz[b] - this.tz[a]) / (4 * this.ds);
      raw[i] = dtx * (-this.tz[i]) + dtz * this.tx[i];
    }
    const smoothArr = (src, w) => {
      const out = new Float32Array(N);
      for (let i = 0; i < N; i++) { let s = 0; for (let k = -w; k <= w; k++) s += src[(i + k + N) % N]; out[i] = s / (2 * w + 1); }
      return out;
    };
    this.curv = smoothArr(raw, 3);
    const wide = smoothArr(raw, 14);
    // racing line: toward the inside of bends
    for (let i = 0; i < N; i++) this.line[i] = THREE.MathUtils.clamp(wide[i] * 700, -ROAD_HALF + 2.2, ROAD_HALF - 2.2);
    this.line = smoothArr(this.line, 8);
    // safe cornering speed per sample, for the AI
    this.kmax = new Float32Array(N);
    for (let i = 0; i < N; i++) { let m = 0; for (let k = -3; k <= 3; k++) m = Math.max(m, Math.abs(this.curv[(i + k + N) % N])); this.kmax[i] = m; }
  }

  // nearest sample near a hint index (or everywhere when hint < 0)
  nearest(x, z, hint = -1) {
    const N = this.N;
    let best = -1, bd = 1e18;
    if (hint < 0) {
      for (let i = 0; i < N; i++) { const d = (this.x[i] - x) ** 2 + (this.z[i] - z) ** 2; if (d < bd) { bd = d; best = i; } }
      return best;
    }
    for (let k = -30; k <= 30; k++) {
      const i = (hint + k + N) % N;
      const d = (this.x[i] - x) ** 2 + (this.z[i] - z) ** 2;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }

  // where a point is on the track: along distance, side offset, height
  query(x, z, hint, out) {
    const N = this.N;
    const i = this.nearest(x, z, hint);
    const dx = x - this.x[i], dz = z - this.z[i];
    let t = dx * this.tx[i] + dz * this.tz[i];
    let j = i, f;
    if (t < 0) { j = (i - 1 + N) % N; f = 1 + t / this.ds; } else { f = t / this.ds; }
    f = THREE.MathUtils.clamp(f, 0, 1);
    const k = (j + 1) % N;
    out.i = i;
    out.along = ((j + f) * this.ds) % this.length;
    out.lat = dx * (-this.tz[i]) + dz * this.tx[i];
    out.y = this.y[j] + (this.y[k] - this.y[j]) * f;
    out.tx = this.tx[i]; out.tz = this.tz[i];
    out.slope = this.slope[i];
    return out;
  }

  pointAt(i, lat, out) {
    i = ((i % this.N) + this.N) % this.N;
    out.set(this.x[i] - this.tz[i] * lat, this.y[i], this.z[i] + this.tx[i] * lat);
    return out;
  }
}

// ---------------------------------------------------------------- meshes
function ribbon(track, from, to, fnA, fnB, vScale, uvWorld = false, closed = true) {
  // fnA/fnB(i) -> [x,y,z]
  const pos = [], uv = [], idx = [];
  const N = track.N;
  const count = closed ? N + 1 : to - from + 1;
  for (let k = 0; k < count; k++) {
    const i = closed ? k % N : (from + k) % N;
    const a = fnA(i), b = fnB(i);
    pos.push(...a, ...b);
    const v = (closed ? k : (from + k)) * track.ds / vScale;
    if (uvWorld) uv.push(a[0] / 8, a[2] / 8, b[0] / 8, b[2] / 8);
    else uv.push(0, v, 1, v);
  }
  for (let k = 0; k < count - 1; k++) {
    const a = k * 2, b = a + 1, c = a + 2, d = a + 3;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  // make it face up (or toward the track for walls)
  return g;
}

function flipIfDown(g) {
  const n = g.attributes.normal;
  let s = 0; for (let i = 0; i < n.count; i++) s += n.getY(i);
  if (s < 0) {
    const ix = g.index.array;
    for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; }
    g.computeVertexNormals();
  }
  return g;
}

function noise2(seed) {
  const r = T.rng(seed);
  const G = 64, tab = new Float32Array(G * G);
  for (let i = 0; i < tab.length; i++) tab[i] = r();
  const at = (x, y) => tab[(((y % G) + G) % G) * G + (((x % G) + G) % G)];
  return (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
    const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
    return (at(xi, yi) * (1 - u) + at(xi + 1, yi) * u) * (1 - v) + (at(xi, yi + 1) * (1 - u) + at(xi + 1, yi + 1) * u) * v;
  };
}

export function buildWorld(track, scene, q) {
  const N = track.N;
  const world = new THREE.Group();
  scene.add(world);
  const pt = (i, lat, dy = 0) => [track.x[i] - track.tz[i] * lat, track.y[i] + dy, track.z[i] + track.tx[i] * lat];
  const maxAniso = q.aniso;

  // --- road
  const asphaltTex = T.asphalt(q.texSize); asphaltTex.repeat.set(1, 1); asphaltTex.anisotropy = maxAniso;
  const roadGeo = flipIfDown(ribbon(track, 0, N, i => pt(i, -ROAD_HALF, 0.02), i => pt(i, ROAD_HALF, 0.02), ROAD_HALF * 2));
  const roadMat = new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: 0.82, metalness: 0.0, envMapIntensity: 0.8 });
  if (q.pbr) {
    const a = P.asphaltPBR(q.texSize, maxAniso);
    Object.assign(roadMat, { normalMap: a.normalMap, roughnessMap: a.roughnessMap, roughness: 1, normalScale: new THREE.Vector2(0.4, 0.4), envMapIntensity: 0.5 });
  }
  const road = new THREE.Mesh(roadGeo, roadMat);
  road.receiveShadow = true;
  world.add(road);

  // --- start line (checkers)
  const chk = new THREE.Mesh(new THREE.PlaneGeometry(ROAD_HALF * 2, 2.0),
    new THREE.MeshStandardMaterial({ map: T.checker(), roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 }));
  chk.rotation.order = 'YXZ';
  chk.rotation.set(-Math.PI / 2, Math.atan2(track.tx[0], track.tz[0]), 0);
  chk.position.set(track.x[0], track.y[0] + 0.035, track.z[0]);
  chk.receiveShadow = true;
  world.add(chk);
  // grid boxes
  const gridMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75, polygonOffset: true, polygonOffsetFactor: -2 });
  const grids = [];
  for (let k = 0; k < 6; k++) {
    const i = (N - 6 - k * 4) % N, lat = k % 2 ? 3 : -3;
    const g = new THREE.PlaneGeometry(2.4, 0.25);
    const m = new THREE.Matrix4().makeRotationX(-Math.PI / 2);
    m.premultiply(new THREE.Matrix4().makeRotationY(Math.atan2(track.tx[i], track.tz[i])));
    const p = pt(i, lat, 0.035);
    m.setPosition(p[0], p[1], p[2]);
    g.applyMatrix4(m); grids.push(g);
  }
  world.add(new THREE.Mesh(mergeGeometries(grids), gridMat));

  // --- curbs where bends are tight
  const curbTex = T.curb();
  const curbMat = new THREE.MeshStandardMaterial({ map: curbTex, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -1 });
  if (q.pbr) { const c = P.curbPBR(); Object.assign(curbMat, { normalMap: c.normalMap, roughnessMap: c.roughnessMap, roughness: 1 }); }
  const curbGeos = [];
  let start = -1;
  const tight = i => Math.abs(track.curv[i]) > 1 / 260;
  for (let i = 0; i <= N; i++) {
    const on = i < N && tight(i);
    if (on && start < 0) start = i;
    if (!on && start >= 0) {
      const a = Math.max(0, start - 6), b = Math.min(N - 1, i + 6);
      for (const s of [-1, 1]) {
        curbGeos.push(flipIfDown(ribbon(track, a, b,
          j => pt(j, s * (ROAD_HALF - 0.15), 0.06), j => pt(j, s * (ROAD_HALF + 1.3), 0.03), 3, false, false)));
      }
      start = -1;
    }
  }
  if (curbGeos.length) {
    const curbs = new THREE.Mesh(mergeGeometries(curbGeos), curbMat);
    curbs.receiveShadow = true;
    world.add(curbs);
  }

  // --- grass shoulders between road and the barriers
  const grassTex = T.grass(q.texSize > 256 ? 256 : 128); grassTex.anisotropy = maxAniso;
  const grassMat = new THREE.MeshStandardMaterial({ map: grassTex, roughness: 0.95, vertexColors: false, envMapIntensity: 0.4 });
  const grassN = q.pbr ? P.grassNormal(q.texSize > 256 ? 256 : 128, maxAniso) : null;
  if (grassN) { grassMat.normalMap = grassN; grassMat.normalScale.set(0.8, 0.8); }
  const shoulderGeos = [];
  for (const s of [-1, 1]) {
    shoulderGeos.push(flipIfDown(ribbon(track, 0, N, i => pt(i, s * (ROAD_HALF - 0.05), 0.0), i => pt(i, s * (WALL + 1), -0.3), 1, true)));
    shoulderGeos.push(flipIfDown(ribbon(track, 0, N, i => pt(i, s * (WALL + 1), -0.3), i => pt(i, s * (WALL + 17), -1.05), 1, true)));
  }
  { const m = new THREE.Mesh(mergeGeometries(shoulderGeos), grassMat); m.receiveShadow = true; world.add(m); }

  // --- barriers
  const barTex = T.barrier();
  const barMat = new THREE.MeshStandardMaterial({ map: barTex, roughness: 0.55, side: THREE.DoubleSide });
  if (q.pbr) barMat.normalMap = P.barrierNormal();
  const barGeos = [];
  for (const s of [-1, 1]) {
    const lat = s * (WALL + 0.4);
    barGeos.push(ribbon(track, 0, N, i => pt(i, lat, -0.3), i => pt(i, lat, 1.05), 4));
  }
  const bars = new THREE.Mesh(mergeGeometries(barGeos), barMat);
  bars.receiveShadow = true;
  world.add(bars);

  // --- terrain with hills away from the track
  const n1 = noise2(5), n2 = noise2(9);
  let minX = 1e9, maxX = -1e9, minZ = 1e9, maxZ = -1e9;
  for (let i = 0; i < N; i++) { minX = Math.min(minX, track.x[i]); maxX = Math.max(maxX, track.x[i]); minZ = Math.min(minZ, track.z[i]); maxZ = Math.max(maxZ, track.z[i]); }
  const cx = (minX + maxX) / 2, cz = (minZ + maxZ) / 2;
  const SIZE = 1500, RES = q.terrainRes, HALF = SIZE / 2;
  const tg = new THREE.PlaneGeometry(SIZE, SIZE, RES, RES);
  tg.rotateX(-Math.PI / 2);
  const tp = tg.attributes.position;
  const colors = new Float32Array(tp.count * 3);
  const sub = []; for (let i = 0; i < N; i += 2) sub.push(i);
  const cA = new THREE.Color(0x4f8a2a), cB = new THREE.Color(0x7d9a35), cC = new THREE.Color(0x356b24), tmp = new THREE.Color();
  for (let v = 0; v < tp.count; v++) {
    const x = tp.getX(v) + cx, z = tp.getZ(v) + cz;
    let bd = 1e18, bi = 0;
    for (const i of sub) { const d = (track.x[i] - x) ** 2 + (track.z[i] - z) ** 2; if (d < bd) { bd = d; bi = i; } }
    const d = Math.sqrt(bd);
    // flat (under the road level) within 46 m of the track, so no ground triangle can reach the road
    const base = track.y[bi] - 0.95;
    const hills = (n1(x / 180, z / 180) * 0.7 + n2(x / 60, z / 60) * 0.3) * 55 - 8;
    const w = THREE.MathUtils.smoothstep(d, 46, 320);
    let hgt = base + Math.max(hills, -2) * w + n2(x / 25, z / 25) * 1.2 * THREE.MathUtils.smoothstep(d, 46, 90);
    // slope down to the plain at the edges
    const edge = THREE.MathUtils.smoothstep(Math.max(Math.abs(x - cx), Math.abs(z - cz)), HALF - 10, HALF - 170);
    hgt = THREE.MathUtils.lerp(-2.5, hgt, edge);
    tp.setXYZ(v, x, hgt, z);
    const k = n1(x / 40 + 3, z / 40);
    tmp.copy(cA).lerp(k > 0.5 ? cB : cC, Math.abs(k - 0.5) * 1.6);
    colors[v * 3] = tmp.r; colors[v * 3 + 1] = tmp.g; colors[v * 3 + 2] = tmp.b;
  }
  tg.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const tuv = tg.attributes.uv;
  for (let v = 0; v < tp.count; v++) tuv.setXY(v, tp.getX(v) / 8, tp.getZ(v) / 8);
  tg.computeVertexNormals();
  const terrainMat = new THREE.MeshStandardMaterial({ map: grassTex, vertexColors: true, roughness: 1.0, envMapIntensity: 0.35 });
  if (grassN) { terrainMat.normalMap = grassN; terrainMat.normalScale.set(0.8, 0.8); }
  terrainMat.color.setScalar(1.6);
  const terrain = new THREE.Mesh(tg, terrainMat);
  const heightAt = (x, z) => {
    const fx = THREE.MathUtils.clamp((x - cx + SIZE / 2) / SIZE * RES, 0, RES - 0.001);
    const fz = THREE.MathUtils.clamp((z - cz + SIZE / 2) / SIZE * RES, 0, RES - 0.001);
    const c0 = Math.floor(fx), r0 = Math.floor(fz), u = fx - c0, w = fz - r0;
    const h = (r, c) => tp.getY(r * (RES + 1) + c);
    return (h(r0, c0) * (1 - u) + h(r0, c0 + 1) * u) * (1 - w) + (h(r0 + 1, c0) * (1 - u) + h(r0 + 1, c0 + 1) * u) * w;
  };
  terrain.receiveShadow = true;
  world.add(terrain);
  // flat plain around the hills, out to the mountains
  {
    const plain = new THREE.Mesh(new THREE.PlaneGeometry(9000, 9000, 1, 1).rotateX(-Math.PI / 2),
      new THREE.MeshStandardMaterial({ color: 0x5f8a3a, roughness: 1, envMapIntensity: 0.3 }));
    plain.position.set(cx, -2.6, cz);
    world.add(plain);
  }
  // make the grass shoulders match the terrain tint
  grassMat.color.setHex(0x86b04e);

  // --- distant mountains: two ridges with soft peaks, faded by the fog
  {
    const pos = [], col = [], idx = [];
    const nm = noise2(31);
    const ridge = (R, hMax, seed, base, top, segs = 240) => {
      const start = pos.length / 3;
      for (let i = 0; i <= segs; i++) {
        const a = i / segs * Math.PI * 2;
        const u = (i % segs) / segs * 40;
        let h = 0, amp = 1, f = 1;
        for (let o = 0; o < 4; o++) { h += amp * nm(u * f + seed, seed * 3 + o * 5.3); amp *= 0.5; f *= 2.1; }
        h = Math.pow(Math.max(0, h / 1.875), 1.6) * hMax + hMax * 0.12;
        const cxr = cx + Math.cos(a) * R, czr = cz + Math.sin(a) * R;
        pos.push(cxr, -60, czr, cxr + Math.cos(a) * 120, h, czr + Math.sin(a) * 120);
        const cb = new THREE.Color(base), ct = new THREE.Color(top).lerp(new THREE.Color(0xf2f4f7), h > hMax * 0.75 ? 0.6 : 0);
        col.push(cb.r, cb.g, cb.b, ct.r, ct.g, ct.b);
      }
      for (let i = 0; i < segs; i++) { const a = start + i * 2; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
    };
    ridge(3300, 620, 11, 0x3c4a3a, 0x7d8ea3);
    ridge(2300, 260, 3, 0x2f4a2a, 0x58704a);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, fog: true }));
    m.frustumCulled = false;
    world.add(m);
  }

  // --- trees (one instanced mesh)
  {
    const trunk = new THREE.CylinderGeometry(0.18, 0.28, 2.2, 8); trunk.translate(0, 1.1, 0);
    const c1 = new THREE.ConeGeometry(2.3, 4.0, 12, 2); c1.translate(0, 3.6, 0);
    const c2 = new THREE.ConeGeometry(1.8, 3.4, 12, 2); c2.translate(0, 5.4, 0);
    const c3 = new THREE.ConeGeometry(1.15, 2.8, 12, 2); c3.translate(0, 7.1, 0);
    const paint = (g, hex) => { g.deleteAttribute('uv'); g.deleteAttribute('normal'); const c = new THREE.Color(hex); const a = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < a.length; i += 3) { a[i] = c.r; a[i + 1] = c.g; a[i + 2] = c.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
    const jitter = (g, amt, seed) => { const r2 = T.rng(seed), p = g.attributes.position; for (let i = 0; i < p.count; i++) { if (p.getY(i) > 2.3) { p.setX(i, p.getX(i) * (1 + (r2() - 0.5) * amt)); p.setZ(i, p.getZ(i) * (1 + (r2() - 0.5) * amt)); } } return g; };
    const pine = mergeGeometries([paint(trunk, 0x5a3d26), paint(jitter(c1, 0.25, 1), 0x2f5a26), paint(jitter(c2, 0.25, 2), 0x356628), paint(jitter(c3, 0.25, 3), 0x3d722e)]);
    pine.computeVertexNormals();
    // round leafy tree
    const t2 = new THREE.CylinderGeometry(0.2, 0.32, 3.0, 8); t2.translate(0, 1.5, 0);
    const lumpy = (r, seed) => {
      const g = new THREE.IcosahedronGeometry(r, 2); g.deleteAttribute('uv'); g.deleteAttribute('normal');
      const m = mergeVertices(g), p = m.attributes.position, r2 = T.rng(seed);
      for (let i = 0; i < p.count; i++) { const k = 1 + (r2() - 0.5) * 0.22; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * 0.9, p.getZ(i) * k); }
      return m;
    };
    const blobs = [[0, 4.6, 0, 2.4], [1.3, 4.0, 0.4, 1.7], [-1.1, 4.2, -0.6, 1.8], [0.2, 5.8, 0.3, 1.7]].map(([x, y, z, r], k) => lumpy(r, 10 + k).translate(x, y, z));
    const leafy = mergeGeometries([paint(t2, 0x5e4430), ...blobs.map(b => paint(b, 0x4b7a2e))]);
    leafy.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 });
    const count = q.trees;
    const insts = [new THREE.InstancedMesh(pine, mat, Math.ceil(count * 0.65)), new THREE.InstancedMesh(leafy, mat, Math.ceil(count * 0.35))];
    const placedN = [0, 0];
    const r = T.rng(77);
    const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    let placed = 0, tries = 0;
    while (placed < count && tries < count * 40) {
      tries++;
      const i = Math.floor(r() * N);
      const side = r() < 0.5 ? -1 : 1;
      const dist = WALL + 9 + Math.pow(r(), 1.7) * 260;
      const x = track.x[i] - track.tz[i] * side * dist, z = track.z[i] + track.tx[i] * side * dist;
      // keep clear of every part of the track and the buildings near the start
      let ok = true;
      for (let k = 0; k < N; k += 4) { if ((track.x[k] - x) ** 2 + (track.z[k] - z) ** 2 < (WALL + 19) ** 2) { ok = false; break; } }
      if (!ok) continue;
      if (Math.abs(z - track.z[0]) < 70 && x > track.x[0] - 160 && x < track.x[0] + 260) continue;
      const y = heightAt(x, z);
      const s = 0.8 + r() * 0.8;
      qq.setFromAxisAngle(up, r() * 6.28);
      m4.compose(p.set(x, y - 0.2, z), qq, sc.set(s, s * (0.85 + r() * 0.4), s));
      const kind = placedN[0] >= insts[0].count ? 1 : placedN[1] >= insts[1].count ? 0 : (r() < 0.65 ? 0 : 1);
      const inst = insts[kind];
      inst.setMatrixAt(placedN[kind], m4);
      inst.setColorAt(placedN[kind], new THREE.Color().setHSL(0.25 + r() * 0.08, 0.45, 0.55 + r() * 0.3));
      placedN[kind]++; placed++;
    }
    insts.forEach((inst, k) => { inst.count = placedN[k]; inst.castShadow = q.treeShadows; inst.receiveShadow = false; world.add(inst); });
  }

  // --- start gantry, grandstands, pit building, boards
  const i0 = 0;
  const yaw0 = Math.atan2(track.tx[i0], track.tz[i0]);
  const placeAt = (obj, i, lat, dy = 0, extraYaw = 0) => {
    const p = pt(i, lat, dy); obj.position.set(p[0], p[1], p[2]); obj.rotation.y = Math.atan2(track.tx[i], track.tz[i]) + extraYaw; world.add(obj);
    return obj;
  };
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa3ad, metalness: 0.7, roughness: 0.35 });
  {
    const g = new THREE.Group();
    for (const s of [-1, 1]) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.6, 7.5, 0.6), steel);
      post.position.set(s * (ROAD_HALF + 1.6), 3.75, 0); post.castShadow = true; g.add(post);
    }
    const beam = new THREE.Mesh(new THREE.BoxGeometry(ROAD_HALF * 2 + 4, 1.6, 0.5), new THREE.MeshStandardMaterial({ color: 0x15181c, roughness: 0.5 }));
    beam.position.set(0, 7.2, 0); beam.castShadow = true; g.add(beam);
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(ROAD_HALF * 2 + 3, 1.4), new THREE.MeshBasicMaterial({ map: T.banner('APEX VELOCITY', '#0d1014', '#ffffff', '#e0262b', 1024, 96) }));
    sign.position.set(0, 7.2, 0.26); g.add(sign);
    const sign2 = sign.clone(); sign2.position.z = -0.26; sign2.rotation.y = Math.PI; g.add(sign2);
    // start lights
    const lights = [];
    for (let k = 0; k < 5; k++) {
      const l = new THREE.Mesh(new THREE.CircleGeometry(0.32, 16), new THREE.MeshBasicMaterial({ color: 0x220000 }));
      l.position.set((k - 2) * 0.9, 5.9, -0.3); l.rotation.y = Math.PI; g.add(l); lights.push(l);
    }
    const box = new THREE.Mesh(new THREE.BoxGeometry(5.0, 1.0, 0.3), new THREE.MeshStandardMaterial({ color: 0x0b0d10 }));
    box.position.set(0, 5.9, -0.1); g.add(box);
    g.userData.lights = lights;
    placeAt(g, i0, 0);
    world.userData.startLights = lights;
  }
  {
    // grandstands on the outside of the main straight
    const crowdTex = T.crowd();
    const standMat = new THREE.MeshStandardMaterial({ map: crowdTex, roughness: 0.9 });
    const frameMat = new THREE.MeshStandardMaterial({ color: 0xd4d8dd, roughness: 0.6 });
    const roofMat = new THREE.MeshStandardMaterial({ color: 0xb8212a, roughness: 0.5, side: THREE.DoubleSide });
    for (let k = 0; k < 3; k++) {
      const g = new THREE.Group();
      const L = 60;
      const steps = new THREE.Mesh(new THREE.PlaneGeometry(L, 14), standMat);
      steps.rotation.x = -0.62; steps.position.set(0, 5.2, -4.5); g.add(steps);
      crowdTex.repeat.set(1, 1);
      const back = new THREE.Mesh(new THREE.BoxGeometry(L, 10, 0.4), frameMat); back.position.set(0, 5, -10); back.castShadow = true; g.add(back);
      for (const s of [-1, 1]) { const side = new THREE.Mesh(new THREE.BoxGeometry(0.4, 10, 12), frameMat); side.position.set(s * L / 2, 5, -4.5); g.add(side); }
      const roof = new THREE.Mesh(new THREE.PlaneGeometry(L + 2, 14), roofMat); roof.rotation.x = -Math.PI / 2 + 0.12; roof.position.set(0, 12.6, -4); roof.castShadow = true; g.add(roof);
      const front = new THREE.Mesh(new THREE.PlaneGeometry(L, 1.6), new THREE.MeshBasicMaterial({ map: T.banner(['VELOCITY TV', 'NORDWERK OIL', 'APEX TYRES'][k], '#ffffff', '#101418', '#e0262b', 1024, 64) }));
      front.position.set(0, 1.1, 1.3); g.add(front);
      const idx = (Math.round((80 + k * 66) / track.ds)) % N;
      const o = placeAt(g, idx, -(WALL + 13), -1.0, Math.PI / 2 + Math.PI);
      o.rotation.y = Math.atan2(track.tx[idx], track.tz[idx]) - Math.PI / 2;
    }
    // pit building on the inside
    const pitMat = new THREE.MeshStandardMaterial({ map: T.building(), roughness: 0.6 });
    pitMat.map.repeat.set(6, 1);
    const pit = new THREE.Mesh(new THREE.BoxGeometry(150, 10, 16), [pitMat, pitMat, new THREE.MeshStandardMaterial({ color: 0xcfd3d8 }), frameMat, pitMat, pitMat]);
    const pidx = (Math.round(120 / track.ds)) % N;
    const p = pt(pidx, WALL + 14, 4.0);
    pit.position.set(p[0], p[1], p[2]);
    pit.rotation.y = Math.atan2(track.tx[pidx], track.tz[pidx]) + Math.PI / 2;
    pit.castShadow = true; pit.receiveShadow = true;
    world.add(pit);
    const tower = new THREE.Mesh(new THREE.CylinderGeometry(3, 3.5, 22, 12), frameMat);
    const tp2 = pt((pidx + 45) % N, WALL + 30, 10); tower.position.set(tp2[0], tp2[1], tp2[2]); tower.castShadow = true; world.add(tower);
    const tcap = new THREE.Mesh(new THREE.CylinderGeometry(5, 4, 4, 12), new THREE.MeshStandardMaterial({ color: 0x1b2a3a, metalness: 0.6, roughness: 0.2 }));
    tcap.position.set(tp2[0], tp2[1] + 12, tp2[2]); world.add(tcap);
  }
  {
    // trackside boards on the outside of bends
    const names = ['NORDWERK', 'APEX TYRES', 'VELOCITY TV', 'KRAFT ENERGY', 'FALKE', 'TURBO COLA', 'STRADA', 'NITRO X'];
    let n = 0;
    for (let i = 30; i < N - 30 && n < 14; i += 7) {
      if (Math.abs(track.curv[i]) > 1 / 120) {
        const out = -Math.sign(track.curv[i]);
        const b = new THREE.Mesh(new THREE.PlaneGeometry(12, 1.5), new THREE.MeshBasicMaterial({ map: T.banner(names[n % names.length], n % 2 ? '#ffd400' : '#0f3d8c', n % 2 ? '#111' : '#fff', n % 2 ? '#111' : '#ffd400', 512, 64) }));
        const p = pt(i, out * (WALL + 0.2), 1.78);
        b.position.set(p[0], p[1], p[2]);
        b.rotation.y = Math.atan2(out * track.tz[i], -out * track.tx[i]);   // face the track
        world.add(b);
        n++; i += 40;
      }
    }
  }
  return world;
}
