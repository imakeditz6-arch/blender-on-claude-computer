import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Track, buildWorld } from './track.js';
import { makeSky, makeEnvironment, SUN_DIR } from './sky.js';
import { loadCarAsset, Car, Smoke, Skids, HALF_L, HALF_W } from './car.js';
import { MotionBlurPass } from './post.js';
import { Driver } from './ai.js';
import { Input } from './input.js';
import { Sound } from './audio.js';
import { ROAD_HALF, WALL } from './trackdata.js';

const $ = id => document.getElementById(id);
const isTouch = 'ontouchstart' in window || navigator.maxTouchPoints > 0;

// ---------------------------------------------------------------- settings
const SAVE_KEY = 'apex-velocity-v1';
const settings = Object.assign({
  quality: 'auto', blur: 'auto', steering: 'buttons', difficulty: 'normal', laps: 3, sound: true, color: 0, rim: 0, camera: 0,
  best: null, wins: 0,
}, (() => { try { return JSON.parse(localStorage.getItem(SAVE_KEY) || '{}'); } catch (e) { return {}; } })());
const save = () => { try { localStorage.setItem(SAVE_KEY, JSON.stringify(settings)); } catch (e) { } };

const PAINTS = [
  ['Estoril Blue', 0x1d4fb8], ['Alpine White', 0xe9ecef], ['Sapphire Black', 0x0b0d12], ['Melbourne Red', 0xa0141a],
  ['Racing Green', 0x0f4a32], ['Sao Yellow', 0xe8b40c], ['Brooklyn Grey', 0x7d848c], ['Fire Orange', 0xe2580f],
];
const RIMS = [['Jet Black', 0x1e1f23], ['Silver', 0xc9ccd1], ['Bronze', 0x8a6a3e]];
const AI_CARS = [
  ['K. Weber', 0xe9ecef], ['L. Rossi', 0xa0141a], ['M. Tanaka', 0x0b0d12], ['S. Novak', 0xe8b40c], ['A. Silva', 0x0f4a32],
];
const DIFF = { easy: 0.88, normal: 0.955, hard: 1.0 };

const PRESETS = {
  low: { prCap: 1.0, shadows: false, shadowSize: 512, shadowRadius: 1, physical: false, pbr: false, bloom: false, blur: false, blurSamples: 6, envSize: 0, ai: 3, trees: 220, treeShadows: false, texSize: 256, terrainRes: 100, aniso: 2, antialias: true, skyOct: 2, smoke: 70, skids: 250, lodDist: 24 },
  medium: { prCap: 1.25, shadows: true, shadowSize: 1024, shadowRadius: 2.5, physical: true, pbr: true, bloom: false, blur: true, blurSamples: 8, envSize: 128, ai: 5, trees: 420, treeShadows: false, texSize: 512, terrainRes: 120, aniso: 4, antialias: true, skyOct: 3, smoke: 120, skids: 450, lodDist: 32 },
  high: { prCap: 1.75, shadows: true, shadowSize: 2048, shadowRadius: 3, physical: true, pbr: true, bloom: true, blur: true, blurSamples: 12, envSize: 256, ai: 5, trees: 700, treeShadows: true, texSize: 512, terrainRes: 150, aniso: 8, antialias: true, skyOct: 4, smoke: 180, skids: 700, lodDist: 48 },
};
function autoQuality() {
  const mem = navigator.deviceMemory || 4;
  const cores = navigator.hardwareConcurrency || 4;
  if (mem <= 2 || cores <= 4) return 'low';
  if (isTouch || mem <= 4) return 'medium';
  return 'high';
}
const qName = settings.quality === 'auto' ? autoQuality() : settings.quality;
const Q = PRESETS[qName];
const BLUR = settings.blur === 'auto' ? Q.blur : settings.blur === 'on';
const POST = BLUR || Q.bloom;

// ---------------------------------------------------------------- renderer
const renderer = new THREE.WebGLRenderer({ antialias: Q.antialias && !POST, powerPreference: 'high-performance', stencil: false });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = Q.shadows;
renderer.shadowMap.type = THREE.PCFShadowMap;
$('game').appendChild(renderer.domElement);
let dynScale = 1;
const basePR = () => Math.min(window.devicePixelRatio || 1, Q.prCap);

const scene = new THREE.Scene();
const FOG = new THREE.Color(0xb9cbdc);
scene.fog = new THREE.Fog(FOG, 420, 4200);
const camera = new THREE.PerspectiveCamera(62, 1, 0.3, 6500);

const sky = makeSky(Q.skyOct);
scene.add(sky);
let env = makeEnvironment(renderer);

const hemi = new THREE.HemisphereLight(0xbcd6ff, 0x4d5e33, 0.75);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffe9cc, 3.2);
sun.position.copy(SUN_DIR).multiplyScalar(120);
scene.add(sun, sun.target);
if (Q.shadows) {
  sun.castShadow = true;
  sun.shadow.mapSize.set(Q.shadowSize, Q.shadowSize);
  const s = qName === 'high' ? 34 : 26;
  Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: 300 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  sun.shadow.radius = Q.shadowRadius;
}

let composer = null, bloom = null, blurPass = null;
function makeComposer() {
  const rt = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, samples: Q.antialias ? 4 : 0 });
  rt.depthTexture = new THREE.DepthTexture(2, 2);
  rt.depthTexture.type = THREE.UnsignedIntType;
  composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  if (BLUR) { blurPass = new MotionBlurPass(scene, camera, Q.blurSamples); composer.addPass(blurPass); }
  if (Q.bloom) { bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.3, 0.45, 0.92); composer.addPass(bloom); }
  composer.addPass(new OutputPass());
}
if (POST) makeComposer();
const cut = () => { if (blurPass) blurPass.reset = true; };

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setPixelRatio(basePR() * dynScale);
  renderer.setSize(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  if (composer) {
    composer.setPixelRatio(basePR() * dynScale);
    composer.setSize(w, h);
    if (bloom) bloom.resolution.set(w * 0.5, h * 0.5);
  }
  $('rotate').style.display = isTouch && h > w ? 'flex' : 'none';
}
addEventListener('resize', resize);

// ---------------------------------------------------------------- world
const track = new Track();
const world = buildWorld(track, scene, Q);
// reflections: photograph the real circuit once from above the main straight
if (Q.envSize) {
  const crt = new THREE.WebGLCubeRenderTarget(Q.envSize, { type: THREE.HalfFloatType });
  const cc = new THREE.CubeCamera(1, 6000, crt);
  const ci = Math.round(150 / track.ds);
  cc.position.set(track.x[ci], track.y[ci] + 3, track.z[ci]);
  sky.position.copy(cc.position);
  cc.update(renderer, scene);
  const pm = new THREE.PMREMGenerator(renderer);
  env = pm.fromCubemap(crt.texture).texture;
  pm.dispose(); crt.dispose();
  scene.environment = env;
  scene.environmentIntensity = 0.9;
  hemi.intensity = 0.3;
}
const startLights = world.userData.startLights;
const smoke = new Smoke(scene, Q.smoke);
const skids = new Skids(scene, Q.skids);
const input = new Input();
const sound = new Sound();
sound.on = settings.sound;

let asset = null;
let cars = [], drivers = [], player = null;
let mode = 'race';     // race | trial
let state = 'loading'; // menu | countdown | race | paused | results
let raceT = 0, countT = 0, finishT = 0;
let camMode = settings.camera;

function makeCars() {
  for (const c of cars) scene.remove(c.group);
  cars = []; drivers = [];
  player = new Car(asset, Q, env, { name: 'You', player: true, color: PAINTS[settings.color][1], rim: RIMS[settings.rim][1] });
  const nAI = mode === 'race' ? Q.ai : 0;
  const skill = DIFF[settings.difficulty];
  for (let k = 0; k < nAI; k++) {
    const [name, color] = AI_CARS[k];
    const car = new Car(asset, Q, env, { name, color, rim: k % 2 ? 0x1e1f23 : 0xc9ccd1, lod: true, lodDist: Q.lodDist });
    cars.push(car);
    drivers.push(new Driver(car, skill * (1 - k * 0.012) + (k === 0 ? 0.02 : 0), k + 1));
  }
  cars.push(player);
  for (const c of cars) scene.add(c.group);
  // starting grid behind the line: computer cars in front, you at the back
  cars.forEach((c, k) => {
    const back = 6 + k * 4.5;
    c.place(track, track.N - Math.round(back / track.ds), k % 2 ? 2.8 : -2.8);
    c.updateVisual(0);
  });
}

// ---------------------------------------------------------------- camera
const camPos = new THREE.Vector3(), camVel = new THREE.Vector3(), camLook = new THREE.Vector3(), tmpV = new THREE.Vector3();
let camYaw = 0, shake = 0, menuA = 0, camLift = 0, lastCamMode = -1;
const camQ = { i: 0 };
// critically damped spring: smooth, never overshoots, same feel at any frame rate
function smoothDamp(cur, target, vel, time, dt) {
  const w = 2 / time, x = w * dt, e = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
  const cx = cur.x - target.x, cy = cur.y - target.y, cz = cur.z - target.z;
  const tx = (vel.x + w * cx) * dt, ty = (vel.y + w * cy) * dt, tz = (vel.z + w * cz) * dt;
  vel.set((vel.x - w * tx) * e, (vel.y - w * ty) * e, (vel.z - w * tz) * e);
  cur.set(target.x + (cx + tx) * e, target.y + (cy + ty) * e, target.z + (cz + tz) * e);
}
// keep the camera out of other cars, barriers and the ground
function keepClear(p, self) {
  let lift = 0;
  for (const o of cars) {
    if (o === self || !o.group.visible) continue;
    const dx = p.x - o.x, dz = p.z - o.z;
    if (dx * dx + dz * dz > 36) continue;
    const fx = Math.sin(o.heading), fz = Math.cos(o.heading);
    const lf = Math.abs(dx * fx + dz * fz) - (HALF_L + 0.8), lr = Math.abs(dx * -fz + dz * fx) - (HALF_W + 0.8);
    if (lf < 0 && lr < 0) lift = Math.max(lift, Math.min(1, Math.min(-lf, -lr) / 0.8) * (o.y + 2.3 - p.y));
  }
  camLift += (Math.max(0, lift) - camLift) * 0.25;
  p.y += camLift;
  track.query(p.x, p.z, self.hint, camQ);
  const lim = WALL - 0.3;
  if (Math.abs(camQ.lat) > lim) {
    const d = Math.abs(camQ.lat) - lim, sg = Math.sign(camQ.lat);
    p.x -= -camQ.tz * sg * d; p.z -= camQ.tx * sg * d;
  }
  p.y = Math.max(p.y, camQ.y + 0.7);
}
function updateCamera(dt) {
  const c = player;
  if (state === 'menu' || state === 'loading') {
    menuA += dt * (state === 'menu' && $('garage').classList.contains('show') ? 0.25 : 0.12);
    const r = $('garage').classList.contains('show') ? 7.2 : 9.5;
    camPos.set(c.x + Math.sin(menuA) * r, c.y + 1.9, c.z + Math.cos(menuA) * r);
    camera.position.copy(camPos);
    camera.lookAt(c.x, c.y + 0.6, c.z);
    camera.fov = 45; camera.updateProjectionMatrix();
    camVel.set(0, 0, 0);
    return;
  }
  if (camMode !== lastCamMode) { lastCamMode = camMode; cut(); camVel.set(0, 0, 0); }
  // follow the direction the car is moving when it drifts a little
  const vh = Math.hypot(c.vx, c.vz) > 3 && c.vl > 0 ? Math.atan2(c.vx, c.vz) : c.heading;
  let d = vh - c.heading; d = Math.atan2(Math.sin(d), Math.cos(d));
  const target = c.heading + d * 0.35;
  let e = target - camYaw; e = Math.atan2(Math.sin(e), Math.cos(e));
  camYaw += e * (1 - Math.exp(-dt * 5));
  const fx = Math.sin(camYaw), fz = Math.cos(camYaw);
  const sp = Math.abs(c.vl);
  if (camMode === 2) {
    // bonnet camera: just above the bonnet, in front of the windscreen
    const hx = Math.sin(c.heading), hz = Math.cos(c.heading);
    camera.position.set(c.x + hx * 0.95, c.y + 1.13 - c.pitch * 0.95, c.z + hz * 0.95);
    camera.lookAt(c.x + hx * 30, c.y + 0.95 - c.pitch * 30, c.z + hz * 30);
  } else {
    const dist = camMode === 1 ? 8.8 : 6.0, h = camMode === 1 ? 2.9 : 1.95;
    tmpV.set(c.x - fx * dist, c.y + h, c.z - fz * dist);
    smoothDamp(camPos, tmpV, camVel, 0.09, dt);
    camera.position.copy(camPos);
    keepClear(camera.position, c);
    camLook.set(c.x + fx * 3, c.y + 1.0, c.z + fz * 3);
    camera.lookAt(camLook);
  }
  if (shake > 0) {
    camera.position.x += (Math.random() - 0.5) * shake; camera.position.y += (Math.random() - 0.5) * shake * 0.5;
    shake = Math.max(0, shake - dt * 1.5);
  }
  if (c.offroad && sp > 8) camera.position.y += (Math.random() - 0.5) * 0.03;
  const fov = 60 + Math.min(1, sp / 80) * 12 + (c.nitroOn ? 6 : 0);
  camera.fov += (fov - camera.fov) * (1 - Math.exp(-dt * 3));
  camera.updateProjectionMatrix();
}

// ---------------------------------------------------------------- race logic
// cars are boxes: separating-axis test, push apart, bounce and a little spin
const INERTIA = (4 * HALF_L * HALF_L + 4 * HALF_W * HALF_W) / 12;
function collide() {
  for (let a = 0; a < cars.length; a++) for (let b = a + 1; b < cars.length; b++) {
    const A = cars[a], B = cars[b];
    const dx = B.x - A.x, dz = B.z - A.z;
    if (dx * dx + dz * dz > 30) continue;
    const ax = [[Math.sin(A.heading), Math.cos(A.heading)], [-Math.cos(A.heading), Math.sin(A.heading)]];
    const bx = [[Math.sin(B.heading), Math.cos(B.heading)], [-Math.cos(B.heading), Math.sin(B.heading)]];
    let best = 1e9, nx = 0, nz = 0, fromB = true;
    for (const [n, own] of [[ax[0], 0], [ax[1], 0], [bx[0], 1], [bx[1], 1]]) {
      const ra = HALF_L * Math.abs(ax[0][0] * n[0] + ax[0][1] * n[1]) + HALF_W * Math.abs(ax[1][0] * n[0] + ax[1][1] * n[1]);
      const rb = HALF_L * Math.abs(bx[0][0] * n[0] + bx[0][1] * n[1]) + HALF_W * Math.abs(bx[1][0] * n[0] + bx[1][1] * n[1]);
      const dist = dx * n[0] + dz * n[1];
      const ov = ra + rb - Math.abs(dist);
      if (ov <= 0) { best = -1; break; }
      if (ov < best) { best = ov; const sg = Math.sign(dist) || 1; nx = n[0] * sg; nz = n[1] * sg; fromB = own === 0; }
    }
    if (best <= 0) continue;
    // contact point: the corner that is deepest inside the other car
    const sup = (C, axes, sx, sz) => [C.x + axes[0][0] * HALF_L * Math.sign(axes[0][0] * sx + axes[0][1] * sz) + axes[1][0] * HALF_W * Math.sign(axes[1][0] * sx + axes[1][1] * sz),
      C.z + axes[0][1] * HALF_L * Math.sign(axes[0][0] * sx + axes[0][1] * sz) + axes[1][1] * HALF_W * Math.sign(axes[1][0] * sx + axes[1][1] * sz)];
    const P = fromB ? sup(B, bx, -nx, -nz) : sup(A, ax, nx, nz);
    const push = best / 2 + 0.002;
    A.x -= nx * push; A.z -= nz * push; B.x += nx * push; B.z += nz * push;
    const rAx = P[0] - A.x, rAz = P[1] - A.z, rBx = P[0] - B.x, rBz = P[1] - B.z;
    const cA = rAz * nx - rAx * nz, cB = rBz * nx - rBx * nz;
    const vA = (A.vx + A.yaw * rAz) * nx + (A.vz - A.yaw * rAx) * nz;
    const vB = (B.vx + B.yaw * rBz) * nx + (B.vz - B.yaw * rBx) * nz;
    const rv = vB - vA;
    if (rv < 0) {
      const j = -(1.25) * rv / (2 + (cA * cA + cB * cB) / INERTIA);
      A.vx -= nx * j; A.vz -= nz * j; B.vx += nx * j; B.vz += nz * j;
      A.yaw -= j * cA / INERTIA * 0.5; B.yaw += j * cB / INERTIA * 0.5;
      // a little rubbing friction along the contact
      const tx = -nz, tz = nx;
      const vt = (B.vx - A.vx) * tx + (B.vz - A.vz) * tz;
      const f = Math.max(-j * 0.3, Math.min(j * 0.3, vt * 0.5));
      A.vx += tx * f; A.vz += tz * f; B.vx -= tx * f; B.vz -= tz * f;
      if (A.isPlayer || B.isPlayer) { sound.crash(-rv * 3); shake = Math.max(shake, Math.min(0.25, -rv * 0.03)); }
    }
  }
}

function standings() {
  return [...cars].sort((a, b) => {
    if (a.finished && b.finished) return a.finishTime - b.finishTime;
    if (a.finished) return -1;
    if (b.finished) return 1;
    return b.prog - a.prog;
  });
}

const fmt = t => {
  if (t == null || !isFinite(t)) return '--:--.---';
  const m = Math.floor(t / 60), s = t - m * 60;
  return `${m}:${s < 10 ? '0' : ''}${s.toFixed(3)}`;
};

function lapLogic(c) {
  const L = track.length;
  const lapNow = Math.floor(c.prog / L) + 1;           // lap being driven
  if (c.prog >= 0 && lapNow > c.lap) {
    if (c.lap >= 1) {
      const lt = raceT - c.lapStart;
      c.lapTimes.push(lt);
      if (c.isPlayer) {
        const best = settings.best;
        if (!best || lt < best) { settings.best = lt; save(); flash('NEW BEST LAP ' + fmt(lt)); }
        else flash('LAP ' + fmt(lt));
        c.nitroAmt = Math.min(1, c.nitroAmt + 0.35);
      }
    }
    c.lap = lapNow; c.lapStart = raceT;
    if (c.lap > settings.laps && !c.finished) {
      c.finished = true; c.finishTime = raceT;
      if (c.isPlayer) onPlayerFinish();
    }
  }
}

let flashT = 0;
function flash(text) { const el = $('flash'); el.textContent = text; el.classList.add('show'); flashT = 2.2; }

function onPlayerFinish() {
  finishT = 0;
  // let the computer drive your car home
  drivers.push(new Driver(player, 0.9, 99));
  const pos = standings().indexOf(player) + 1;
  flash(mode === 'race' ? (pos === 1 ? 'YOU WIN!' : `FINISHED P${pos}`) : 'FINISHED');
  if (mode === 'race' && pos === 1) { settings.wins++; save(); }
}

function showResults() {
  state = 'results';
  sound.silence();
  const rows = standings().map((c, k) => {
    const total = c.finished ? fmt(c.finishTime) : '+' + Math.max(1, Math.round((standings()[0].prog - c.prog) / Math.max(20, Math.abs(c.vl)))) + 's';
    const best = c.lapTimes.length ? fmt(Math.min(...c.lapTimes)) : '--';
    return `<tr class="${c.isPlayer ? 'me' : ''}"><td>${k + 1}</td><td>${c.name}</td><td>${total}</td><td>${best}</td></tr>`;
  }).join('');
  $('resTable').innerHTML = `<tr><th>#</th><th>Driver</th><th>Time</th><th>Best lap</th></tr>${rows}`;
  const pos = standings().indexOf(player) + 1;
  $('resTitle').textContent = mode === 'trial' ? 'TIME TRIAL' : pos === 1 ? 'VICTORY' : `P${pos}`;
  show('results');
}

// ---------------------------------------------------------------- HUD
const mini = $('minimap'), mctx = mini.getContext('2d');
const mapImg = document.createElement('canvas');
let mapScale = 1, mapOX = 0, mapOZ = 0;
function buildMinimap() {
  const S = mini.width = mini.height = mapImg.width = mapImg.height = 160;
  let minX = 1e9, maxX = -1e9, minZ = 1e9, maxZ = -1e9;
  for (let i = 0; i < track.N; i++) { minX = Math.min(minX, track.x[i]); maxX = Math.max(maxX, track.x[i]); minZ = Math.min(minZ, track.z[i]); maxZ = Math.max(maxZ, track.z[i]); }
  mapScale = (S - 20) / Math.max(maxX - minX, maxZ - minZ);
  mapOX = (S - (maxX - minX) * mapScale) / 2 - minX * mapScale; mapOZ = (S - (maxZ - minZ) * mapScale) / 2 - minZ * mapScale;
  const g = mapImg.getContext('2d');
  g.lineJoin = 'round';
  for (const [w, col] of [[9, 'rgba(0,0,0,0.55)'], [5, '#e9eef2']]) {
    g.strokeStyle = col; g.lineWidth = w; g.beginPath();
    for (let i = 0; i <= track.N; i += 3) { const k = i % track.N; const x = track.x[k] * mapScale + mapOX, y = track.z[k] * mapScale + mapOZ; i ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.closePath(); g.stroke();
  }
  g.fillStyle = '#e0262b'; g.fillRect(track.x[0] * mapScale + mapOX - 3, track.z[0] * mapScale + mapOZ - 3, 6, 6);
}
function drawMinimap() {
  mctx.clearRect(0, 0, 160, 160);
  mctx.drawImage(mapImg, 0, 0);
  for (const c of cars) {
    mctx.fillStyle = c.isPlayer ? '#22d3ff' : '#' + c.paint.color.getHexString();
    mctx.strokeStyle = '#000'; mctx.lineWidth = 1.5;
    mctx.beginPath(); mctx.arc(c.x * mapScale + mapOX, c.z * mapScale + mapOZ, c.isPlayer ? 5 : 3.6, 0, 7); mctx.fill(); mctx.stroke();
  }
}

let hudT = 0;
function updateHud(dt) {
  hudT += dt;
  if (flashT > 0) { flashT -= dt; if (flashT <= 0) $('flash').classList.remove('show'); }
  if (hudT < 0.066) return;
  hudT = 0;
  const c = player;
  const st = standings();
  $('pos').innerHTML = mode === 'race' ? `${st.indexOf(c) + 1}<small>/${cars.length}</small>` : '<small>TRIAL</small>';
  $('lap').textContent = `LAP ${Math.min(Math.max(c.lap, 1), settings.laps)}/${settings.laps}`;
  $('time').textContent = fmt(state === 'countdown' ? 0 : raceT - (c.lap >= 1 ? c.lapStart : 0));
  $('best').textContent = 'BEST ' + fmt(settings.best);
  $('speed').textContent = Math.round(c.speedKmh);
  const g = gearOf(c);
  $('gear').textContent = c.vl < -0.5 ? 'R' : g;
  $('rpm').style.width = (rpmOf(c) / 8000 * 100).toFixed(1) + '%';
  $('nitro').style.width = (c.nitroAmt * 100).toFixed(1) + '%';
  $('nitroBtn').classList.toggle('empty', c.nitroAmt < 0.05);
  const fwd = Math.sin(c.heading) * track.tx[c.hint] + Math.cos(c.heading) * track.tz[c.hint];
  $('wrong').style.display = state === 'race' && fwd < -0.3 && Math.abs(c.vl) > 2 ? 'block' : 'none';
  drawMinimap();
}

const GEARS = [0, 13, 22, 31, 41, 51, 63, 95];
function gearOf(c) { const v = Math.abs(c.vl); for (let g = 1; g < GEARS.length; g++) if (v < GEARS[g]) return g; return 7; }
let rpmS = 900;
function rpmOf(c) {
  const v = Math.abs(c.vl), g = gearOf(c);
  const lo = GEARS[g - 1], hi = GEARS[g];
  let r = g === 1 ? 900 + v / hi * 6600 : 3600 + (v - lo) / (hi - lo) * 3900;
  if (state === 'countdown') r = 900 + c.input.throttle * 5600;
  if (c.slip > 6 && c.input.throttle) r += 600;
  rpmS += (r - rpmS) * 0.25;
  return Math.min(7800, rpmS);
}

// ---------------------------------------------------------------- flow
function show(id) {
  for (const p of document.querySelectorAll('.panel')) p.classList.toggle('show', p.id === id);
  $('hud').classList.toggle('show', id === 'hud');
}

function startRace(m) {
  mode = m;
  sound.start();
  if (isTouch) {
    try { document.documentElement.requestFullscreen?.().then(() => screen.orientation?.lock?.('landscape').catch(() => { })).catch(() => { }); } catch (e) { }
  }
  makeCars();
  for (const c of cars) c.updateVisual(0);
  raceT = 0; countT = 0; finishT = 0; lastBeep = -1;
  for (const l of startLights) l.material.color.setHex(0x220000);
  camYaw = player.heading; cut(); camVel.set(0, 0, 0);
  camPos.set(player.x - Math.sin(camYaw) * 6, player.y + 2, player.z - Math.cos(camYaw) * 6);
  state = 'countdown';
  if (AUTO) drivers.push(new Driver(player, DIFF[settings.difficulty], 42));
  $('tiltNote').style.display = 'none';
  $('controls').classList.toggle('tilt', settings.steering === 'tilt');
  input.enableTilt(settings.steering === 'tilt');
  show('hud');
}

let lastBeep = -1;
function countdown(dt) {
  countT += dt;
  const n = Math.floor(countT / 0.8);
  if (n !== lastBeep && n <= 4) {
    lastBeep = n;
    if (n < 4) { sound.beep(false); $('count').textContent = String(3 - Math.min(n, 2)); }
    if (n >= 1 && n <= 3) for (let k = 0; k < Math.min(5, Math.round(n * 5 / 3)); k++) startLights[k].material.color.setHex(0xff1a10);
    if (n === 4) {
      sound.beep(true);
      $('count').textContent = 'GO!';
      for (const l of startLights) l.material.color.setHex(0x22ff44);
      state = 'race';
    }
    $('count').classList.remove('pop'); void $('count').offsetWidth; $('count').classList.add('pop');
  }
}

// ---------------------------------------------------------------- main loop
const SR = new THREE.Vector3(0, 1, 0).cross(SUN_DIR).normalize(), SU = new THREE.Vector3().crossVectors(SUN_DIR, SR).normalize();
let last = performance.now(), fpsT = 0, fpsN = 0, simT = 0, thinkAcc = 1;
const STEP = 1 / 120;
const PARAMS = new URLSearchParams(location.search);
const AUTO = PARAMS.has('auto'), FAST = Number(PARAMS.get('fast') || 1), FIXED = Number(PARAMS.get('fixed') || 0);
window.__apex = { get cars() { return cars; }, get player() { return player; }, get state() { return state; }, get raceT() { return raceT; }, track };
function frame(now) {
  requestAnimationFrame(frame);
  let dt = (now - last) / 1000; last = now;
  if (dt > 0.1) dt = 0.1;
  if (FIXED) dt = 1 / FIXED;
  dt *= FAST;
  simT += dt;
  sky.material.uniforms.time.value = simT;

  if (state === 'countdown') {
    countdown(dt);
    input.read(player.input);
  }
  if (state === 'race') {
    raceT += dt;
    if (!player.finished && !AUTO) input.read(player.input);
    const rubber = c => {
      if (mode !== 'race') return 1;
      const gap = c.prog - player.prog;
      return 1 + THREE.MathUtils.clamp(-gap / 1200, -0.04, 0.05);
    };
    let left = dt;
    while (left > 1e-6) {
      const h = Math.min(STEP, left); left -= h;
      thinkAcc += h;
      if (thinkAcc >= 1 / 30) { thinkAcc = 0; for (const d of drivers) d.think(track, cars, raceT, player, d.car === player ? 1 : rubber(d.car)); }
      for (const c of cars) c.step(h, track);
      collide();
    }
    for (const c of cars) lapLogic(c);
    if (player.impact > 3) { sound.crash(player.impact); shake = Math.min(0.35, player.impact * 0.02); }
    for (const c of cars) c.impact = 0;
    if (player.finished) { finishT += dt; if (finishT > 3.5) showResults(); }
    if ($('count').textContent && raceT > 1) $('count').textContent = '';
  }
  for (const c of cars) c.updateVisual(dt);
  effects(dt);
  if (player) updateCamera(dt);
  sky.position.copy(camera.position);
  // shadows follow the player
  if (Q.shadows && player) {
    // move the shadow area in whole shadow-map pixels so shadow edges do not crawl
    const texel = (sun.shadow.camera.right - sun.shadow.camera.left) / Q.shadowSize;
    const fx = player.x + Math.sin(camYaw) * 8, fz = player.z + Math.cos(camYaw) * 8;
    tmpV.set(fx, player.y, fz);
    const u = SR, v = SU;
    const a = Math.round(tmpV.dot(u) / texel) * texel, b2 = Math.round(tmpV.dot(v) / texel) * texel, c3 = tmpV.dot(SUN_DIR);
    sun.target.position.copy(u).multiplyScalar(a).addScaledVector(v, b2).addScaledVector(SUN_DIR, c3);
    sun.position.copy(SUN_DIR).multiplyScalar(120).add(sun.target.position);
  }
  if (blurPass) { blurPass.scale = THREE.MathUtils.clamp(0.0125 / Math.max(dt / FAST, 0.001), 0.25, 1.0); blurPass.strength = state === 'race' || state === 'countdown' ? 0.75 : 0.3; }
  if (state === 'race' || state === 'countdown') {
    updateHud(dt);
    const c = player;
    sound.engine(rpmOf(c), c.input.throttle, c.nitroOn);
    sound.tyres(c.offroad ? 0 : c.slip, Math.abs(c.vl), c.offroad && Math.abs(c.vl) > 3);
    let nd = 1e9; for (const o of cars) if (o !== c) nd = Math.min(nd, Math.hypot(o.x - c.x, o.z - c.z));
    sound.others(nd);
  }
  // dynamic resolution keeps the game smooth on slow phones
  fpsT += dt; fpsN++;
  if (fpsT > 1.5) {
    const fps = fpsN / fpsT; fpsT = 0; fpsN = 0;
    let ns = dynScale;
    if (fps < 27 && dynScale > 0.6) ns = Math.max(0.6, dynScale - 0.1);
    else if (fps > 50 && dynScale < 1) ns = Math.min(1, dynScale + 0.05);
    if (ns !== dynScale) { dynScale = ns; resize(); }
    $('fps').textContent = `${Math.round(fps)} fps · ${qName}`;
  }
  if (composer) composer.render(); else renderer.render(scene, camera);
}

let smokeT = 0;
function effects(dt) {
  smokeT += dt;
  const emit = smokeT > 0.035; if (emit) smokeT = 0;
  for (const c of cars) {
    if (Math.hypot(c.x - camera.position.x, c.z - camera.position.z) > 90) { skids.add(c, 0, 0, 0, 0, 0, false); skids.add(c.name, 0, 0, 0, 0, 0, false); continue; }
    const fx = Math.sin(c.heading), fz = Math.cos(c.heading), rx = -fz, rz = fx;
    const sliding = c.slip > 4.2 && !c.offroad && Math.abs(c.vl) > 1;
    for (const s of [-1, 1]) {
      const wx = c.x - fx * 1.41 + rx * 0.81 * s, wz = c.z - fz * 1.41 + rz * 0.81 * s;
      skids.add(s < 0 ? c : c.name, wx, c.y + 0.045, wz, rx, rz, sliding);
      if (emit && sliding && Math.random() < 0.8) smoke.emit(wx, c.y + 0.3, wz, -c.vx * 0.1 + (Math.random() - 0.5), 0.6, -c.vz * 0.1 + (Math.random() - 0.5), 1.2, 0.82, 0.82, 0.84);
      if (emit && c.offroad && Math.abs(c.vl) > 6 && Math.random() < 0.6) smoke.emit(wx, c.y + 0.3, wz, (Math.random() - 0.5), 0.8, (Math.random() - 0.5), 1.4, 0.55, 0.47, 0.33);
    }
  }
  smoke.update(dt);
}

// ---------------------------------------------------------------- menus
function buildMenus() {
  const sw = $('paints');
  PAINTS.forEach(([n, hex], k) => {
    const b = document.createElement('button');
    b.className = 'sw'; b.style.background = '#' + hex.toString(16).padStart(6, '0'); b.title = n;
    b.onclick = () => { settings.color = k; save(); player.paint.color.setHex(hex); refreshGarage(); };
    sw.appendChild(b);
  });
  const rw = $('rims');
  RIMS.forEach(([n, hex], k) => {
    const b = document.createElement('button');
    b.className = 'sw rim'; b.style.background = '#' + hex.toString(16).padStart(6, '0'); b.title = n;
    b.onclick = () => { settings.rim = k; save(); player.rimMat.color.setHex(hex); refreshGarage(); };
    rw.appendChild(b);
  });
  const opt = (id, key, values, after) => {
    const el = $(id);
    values.forEach(([v, label]) => {
      const b = document.createElement('button');
      b.textContent = label; b.dataset.v = v;
      b.onclick = () => { settings[key] = typeof settings[key] === 'number' ? Number(v) : (v === 'true' ? true : v === 'false' ? false : v); save(); refreshSettings(); after && after(); };
      el.appendChild(b);
    });
  };
  opt('optQuality', 'quality', [['auto', 'Auto'], ['low', 'Low'], ['medium', 'Medium'], ['high', 'High']], () => { $('reloadNote').style.display = 'block'; });
  opt('optBlur', 'blur', [['auto', 'Auto'], ['on', 'On'], ['off', 'Off']], () => { $('reloadNote').style.display = 'block'; });
  opt('optSteer', 'steering', [['buttons', 'Buttons'], ['tilt', 'Tilt phone']]);
  opt('optDiff', 'difficulty', [['easy', 'Easy'], ['normal', 'Normal'], ['hard', 'Hard']]);
  opt('optLaps', 'laps', [['1', '1'], ['3', '3'], ['5', '5']]);
  opt('optSound', 'sound', [['true', 'On'], ['false', 'Off']], () => sound.setOn(settings.sound));
  opt('optCam', 'camera', [['0', 'Close'], ['1', 'Far'], ['2', 'Bonnet']], () => { camMode = settings.camera; });
  refreshSettings();

  $('bRace').onclick = () => startRace('race');
  $('bTrial').onclick = () => startRace('trial');
  $('bGarage').onclick = () => { show('garage'); refreshGarage(); };
  $('bSettings').onclick = () => show('settings');
  for (const b of document.querySelectorAll('.back')) b.onclick = () => { if ($('reloadNote').style.display === 'block' && b.closest('#settings')) location.reload(); else toMenu(); };
  $('pauseBtn').onclick = () => { if (state === 'race' || state === 'countdown') { prevState = state; state = 'paused'; sound.silence(); show('pause'); } };
  $('bResume').onclick = () => { state = prevState; show('hud'); };
  $('bRestart').onclick = () => startRace(mode);
  $('bQuit').onclick = toMenu;
  $('bAgain').onclick = () => startRace(mode);
  $('bMenu').onclick = toMenu;
  $('camBtn').onclick = () => { camMode = (camMode + 1) % 3; settings.camera = camMode; save(); };
  $('resetBtn').onclick = () => {
    if (state !== 'race' || player.finished) return;
    const c = player;
    const keep = { prog: c.prog, lap: c.lap, lapStart: c.lapStart, lapTimes: c.lapTimes, nitroAmt: c.nitroAmt };
    c.place(track, c.hint, THREE.MathUtils.clamp(track.line[c.hint], -3, 3));
    Object.assign(c, keep);
    camYaw = c.heading; cut(); camVel.set(0, 0, 0);
    camPos.set(c.x - Math.sin(camYaw) * 6, c.y + 2, c.z - Math.cos(camYaw) * 6);
  };
  input.bindButtons($('controls'));
  addEventListener('keydown', e => {
    if (e.code === 'KeyC') $('camBtn').onclick();
    if (e.code === 'Escape' || e.code === 'KeyP') { if (state === 'paused') $('bResume').onclick(); else $('pauseBtn').onclick(); }
    if (e.code === 'KeyR' && state === 'race') $('resetBtn').onclick();
  });
}
let prevState = 'race';

function refreshSettings() {
  for (const [id, key] of [['optBlur', 'blur'], ['optQuality', 'quality'], ['optSteer', 'steering'], ['optDiff', 'difficulty'], ['optLaps', 'laps'], ['optSound', 'sound'], ['optCam', 'camera']]) {
    for (const b of $(id).children) b.classList.toggle('on', String(settings[key]) === b.dataset.v);
  }
  $('qNow').textContent = `Running now: ${qName}${settings.quality === 'auto' ? ' (picked for this device)' : ''}, motion blur ${BLUR ? 'on' : 'off'}`;
}
function refreshGarage() {
  [...$('paints').children].forEach((b, k) => b.classList.toggle('on', k === settings.color));
  [...$('rims').children].forEach((b, k) => b.classList.toggle('on', k === settings.rim));
  $('paintName').textContent = PAINTS[settings.color][0] + ' · ' + RIMS[settings.rim][0] + ' wheels';
}

function toMenu() {
  sound.silence();
  mode = 'race';
  makeCars();
  // in the menu only your car stands on the grid
  for (const c of cars) if (!c.isPlayer) c.group.visible = false;
  player.place(track, 8, 0); player.updateVisual(0);
  state = 'menu'; cut();
  $('bestMenu').textContent = settings.best ? `Best lap ${fmt(settings.best)} · Wins ${settings.wins}` : 'Set your first lap time';
  show('title');
}

// ---------------------------------------------------------------- start
async function boot() {
  resize();
  asset = await loadCarAsset();
  buildMinimap();
  buildMenus();
  toMenu();
  $('loading').style.display = 'none';
  requestAnimationFrame(t => { last = t; frame(t); });
}
boot().catch(e => { $('loading').textContent = 'Could not start: ' + e.message; console.error(e); });
