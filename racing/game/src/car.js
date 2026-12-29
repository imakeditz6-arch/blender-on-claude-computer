// The Falke GT: the Blender model, its materials and the driving physics.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import glbData from '../../out/falke_gt.glb';
import { ROAD_HALF, WALL } from './trackdata.js';
import { blobShadow, softDot } from './textures.js';
import { carbonPBR, tyrePBR, wheelBlurTex, addFlakes } from './pbr.js';
import { CAR_LAYER } from './post.js';

export const HALF_L = 2.38, HALF_W = 0.95;

export const WHEEL_R = 0.345;
const WB = 2.86;

export async function loadCarAsset() {
  const loader = new GLTFLoader();
  const buf = glbData.buffer.slice(glbData.byteOffset, glbData.byteOffset + glbData.byteLength);
  const gltf = await loader.parseAsync(buf, '');
  const grab = name => {
    const o = gltf.scene.getObjectByName(name);
    const list = [];
    o.traverse(m => { if (m.isMesh) list.push(m); });
    return list;
  };
  return { body: grab('Body'), lod: grab('BodyLOD'), wheel: grab('Wheel'), caliper: grab('Caliper') };
}

let shared = null;
export function sharedMaterials(q, env) {
  if (shared) return shared;
  const std = o => new THREE.MeshStandardMaterial({ envMap: env, ...o });
  const phys = o => {
    if (q.physical) return new THREE.MeshPhysicalMaterial({ envMap: env, ...o });
    const { clearcoat, clearcoatRoughness, ...rest } = o;
    return new THREE.MeshStandardMaterial({ envMap: env, ...rest });
  };
  const carbon = q.pbr ? carbonPBR(q.aniso) : null;
  if (carbon) { carbon.map.repeat.set(7, 7); carbon.normalMap.repeat.set(7, 7); }
  const tyre = q.pbr ? tyrePBR(q.aniso) : null;
  shared = {
    black_gloss: phys({ color: 0x060607, roughness: 0.22, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05 }),
    carbon: carbon ? phys({ map: carbon.map, normalMap: carbon.normalMap, normalScale: new THREE.Vector2(0.6, 0.6), roughness: 0.35, metalness: 0.25, clearcoat: 1, clearcoatRoughness: 0.03 })
      : std({ color: 0x15161a, roughness: 0.3, metalness: 0.3 }),
    black_matte: std({ color: 0x111113, roughness: 0.85 }),
    glass: q.physical ? new THREE.MeshPhysicalMaterial({ envMap: env, color: 0x06080b, roughness: 0.0, metalness: 0.0, ior: 1.52, specularIntensity: 1, clearcoat: 1, clearcoatRoughness: 0, envMapIntensity: 1.4 })
      : std({ color: 0x0b0e12, roughness: 0.03, metalness: 0.85, envMapIntensity: 1.4 }),
    chrome: std({ color: 0xf0f0f0, metalness: 1, roughness: 0.06 }),
    lamp_inner: std({ color: 0x9a9da4, metalness: 1, roughness: 0.15 }),
    light_white: new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.5, 2.7), toneMapped: false }),
    plate: std({ color: 0xe6e6e2, roughness: 0.5 }),
    tire: tyre ? std({ map: tyre.map, normalMap: tyre.normalMap, roughnessMap: tyre.roughnessMap, roughness: 1, color: 0xffffff })
      : std({ color: 0x141414, roughness: 0.92 }),
    disc: std({ color: 0x8a8a8c, metalness: 1, roughness: 0.38 }),
    caliper: phys({ color: 0xc8180f, roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.1 }),
    flame: new THREE.MeshBasicMaterial({ color: new THREE.Color(0.6, 1.2, 3.0), transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }),
    shadow: new THREE.MeshBasicMaterial({ map: blobShadow(), transparent: true, depthWrite: false, opacity: q.shadows ? 0.55 : 0.9, polygonOffset: true, polygonOffsetFactor: -4 }),
    blurTex: wheelBlurTex(),
  };
  return shared;
}

export function paintMaterial(q, env, hex) {
  if (q.physical) {
    const m = new THREE.MeshPhysicalMaterial({ envMap: env, color: hex, metalness: 0.6, roughness: 0.38, clearcoat: 1, clearcoatRoughness: 0.03 });
    return q.pbr ? addFlakes(m, 0.09) : m;
  }
  return new THREE.MeshStandardMaterial({ envMap: env, color: hex, metalness: 0.5, roughness: 0.22 });
}

function cloneMeshes(list, pick) {
  const g = new THREE.Group();
  for (const m of list) {
    const mm = new THREE.Mesh(m.geometry, pick(m.material.name));
    mm.castShadow = true;
    mm.layers.enable(CAR_LAYER);
    g.add(mm);
  }
  return g;
}

const _q = { i: 0, along: 0, lat: 0, y: 0, tx: 0, tz: 1, slope: 0 };

export class Car {
  constructor(asset, q, env, opts) {
    this.name = opts.name;
    this.isPlayer = !!opts.player;
    const S = sharedMaterials(q, env);
    this.paint = paintMaterial(q, env, opts.color);
    this.rimMat = new THREE.MeshStandardMaterial({ envMap: env, color: opts.rim ?? 0x26272b, metalness: 1, roughness: 0.24 });
    this.tail = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.55, 0.02, 0.01), toneMapped: false });
    this.blurMat = new THREE.MeshStandardMaterial({ envMap: env, map: S.blurTex, color: opts.rim ?? 0x26272b, metalness: 0.85, roughness: 0.45, transparent: true, opacity: 0, depthWrite: false });
    const pick = n => n === 'paint' ? this.paint : n === 'light_red' ? this.tail : n === 'rim' ? this.rimMat : (S[n] || S.black_matte);

    this.group = new THREE.Group();
    this.group.rotation.order = 'YXZ';
    this.body = new THREE.Group();           // leans in bends
    this.group.add(this.body);
    this.model = new THREE.Group();          // glTF space: front is -Z
    this.model.rotation.y = Math.PI;
    this.body.add(this.model);
    if (opts.lod) {
      const lod = new THREE.LOD();
      lod.addLevel(cloneMeshes(asset.body, pick), 0, 0.15);
      lod.addLevel(cloneMeshes(asset.lod, pick), opts.lodDist || 30, 0.15);
      this.model.add(lod);
    } else {
      this.model.add(cloneMeshes(asset.body, pick));
    }
    this.wheels = [];
    const blurGeo = new THREE.CircleGeometry(0.238, 32);
    for (const [x, z, front] of [[0.80, -1.45, true], [-0.80, -1.45, true], [0.81, 1.41, false], [-0.81, 1.41, false]]) {
      const pivot = new THREE.Group();
      pivot.position.set(x, WHEEL_R, z);
      const spin = cloneMeshes(asset.wheel, pick);
      const cal = cloneMeshes(asset.caliper, pick);
      if (x < 0) { spin.scale.x = -1; cal.scale.x = -1; }
      // see-through disc shown when the wheel spins fast
      const disc = new THREE.Mesh(blurGeo, this.blurMat);
      disc.position.x = x > 0 ? 0.118 : -0.118; disc.rotation.y = x > 0 ? Math.PI / 2 : -Math.PI / 2;
      disc.layers.enable(CAR_LAYER); disc.renderOrder = 2;
      pivot.add(spin, cal, disc);
      this.model.add(pivot);
      this.wheels.push({ pivot, spin, front });
    }
    // nitro flames at the four exhaust tips
    const fg = new THREE.ConeGeometry(0.05, 0.5, 8, 1, true); fg.rotateX(-Math.PI / 2); fg.translate(0, 0, 0.25);
    this.flames = new THREE.Group();
    for (const x of [0.40, 0.535, -0.40, -0.535]) {
      const f = new THREE.Mesh(fg, S.flame); f.position.set(x, 0.26, 2.43); f.layers.enable(CAR_LAYER); this.flames.add(f);
    }
    this.flames.visible = false;
    this.model.add(this.flames);
    // soft shadow blob (always on, cheap)
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 5.4), S.shadow);
    sh.rotation.x = -Math.PI / 2; sh.position.y = 0.04;
    sh.renderOrder = 1;
    this.group.add(sh);

    // state
    this.x = 0; this.z = 0; this.y = 0; this.heading = 0;
    this.vx = 0; this.vz = 0; this.vl = 0; this.vt = 0; this.yaw = 0;
    this.steer = 0; this.input = { throttle: 0, brake: 0, steer: 0, handbrake: false, nitro: false };
    this.nitroAmt = 1; this.nitroOn = false;
    this.hint = -1; this.prog = 0; this.lastAlong = 0;
    this.lap = 0; this.lapStart = 0; this.lapTimes = []; this.finished = false; this.finishTime = 0;
    this.slip = 0; this.offroad = false; this.impact = 0; this.lean = 0; this.pitch = 0; this.accel = 0;
    this.topFactor = opts.topFactor || 1; this.gripFactor = opts.gripFactor || 1; this.power = opts.power || 1;
    this.spinA = 0;
  }

  place(track, i, lat) {
    const p = track.pointAt(i, lat, new THREE.Vector3());
    this.x = p.x; this.z = p.z; this.y = p.y;
    this.heading = Math.atan2(track.tx[(i + track.N) % track.N], track.tz[(i + track.N) % track.N]);
    this.vx = this.vz = this.vl = this.vt = this.yaw = 0;
    this.hint = -1;
    const q = track.query(this.x, this.z, -1, _q);
    this.hint = q.i; this.lastAlong = q.along;
    this.prog = q.along > track.length / 2 ? q.along - track.length : q.along;
    this.lap = 0; this.lapTimes = []; this.finished = false; this.nitroAmt = 1;
  }

  step(dt, track) {
    const inp = this.input;
    const fx = Math.sin(this.heading), fz = Math.cos(this.heading);
    const rx = -fz, rz = fx;
    let vl = this.vx * fx + this.vz * fz;
    let vt = this.vx * rx + this.vz * rz;
    const q = track.query(this.x, this.z, this.hint, _q);
    this.hint = q.i;
    const off = Math.abs(q.lat) > ROAD_HALF + 1.3;
    this.offroad = off;

    // smooth steering (buttons and keys are on/off)
    const sRate = inp.steer === 0 ? 7 : 4.5;
    this.steer += THREE.MathUtils.clamp(inp.steer - this.steer, -sRate * dt, sRate * dt);

    // nitro
    this.nitroOn = inp.nitro && this.nitroAmt > 0.01 && inp.throttle > 0 && !this.finished;
    if (this.nitroOn) this.nitroAmt = Math.max(0, this.nitroAmt - 0.2 * dt);
    else this.nitroAmt = Math.min(1, this.nitroAmt + dt * (0.015 + (Math.abs(vt) > 3 && !off ? 0.12 : 0)));

    const vmax = (this.nitroOn ? 88 : 76) * this.topFactor * (off ? 0.5 : 1);
    let acc = 0;
    if (inp.throttle > 0 && vl < vmax) acc += inp.throttle * 9.2 * this.power * (this.nitroOn ? 1.55 : 1) * Math.max(0.12, 1 - (vl / vmax) ** 2);
    if (inp.brake > 0) {
      if (vl > 0.8) acc -= inp.brake * 16;
      else if (vl > -13) acc -= inp.brake * 6;
    }
    const drag = 0.22 + 0.00062 * vl * vl + (off ? 1.6 + 0.0035 * vl * vl : 0) + (inp.handbrake ? 2.5 : 0);
    acc -= Math.sign(vl) * drag;
    const before = vl;
    vl += acc * dt;
    if (inp.throttle === 0 && inp.brake === 0 && Math.sign(before) !== Math.sign(vl)) vl = 0;
    this.accel = (vl - before) / dt;

    // turning, limited by tyre grip
    const maxSteer = 0.58 / (1 + Math.abs(vl) / 21);
    const delta = this.steer * maxSteer;
    let yr = -vl * Math.tan(delta) / WB;
    const grip = (off ? 7.5 : 13.5) * this.gripFactor * (inp.handbrake ? 1.45 : 1);
    const lim = grip / Math.max(Math.abs(vl), 4);
    yr = THREE.MathUtils.clamp(yr, -lim, lim);
    this.yaw += (yr - this.yaw) * Math.min(1, dt * (inp.handbrake ? 3.5 : 9));
    const latGrip = inp.handbrake ? 1.1 : (off ? 3.5 : 8.5);
    vt *= Math.exp(-latGrip * dt);

    this.vx = fx * vl + rx * vt; this.vz = fz * vl + rz * vt;
    this.heading += this.yaw * dt;
    this.x += this.vx * dt; this.z += this.vz * dt;
    this.vl = vl; this.vt = vt;

    // barriers
    const q2 = track.query(this.x, this.z, this.hint, _q);
    this.hint = q2.i;
    // how far the car's corners reach sideways, so the nose never goes into the barrier
    const fdot = Math.abs(fx * q2.tx + fz * q2.tz), rdot = Math.sqrt(Math.max(0, 1 - fdot * fdot));
    const extent = HALF_L * rdot + HALF_W * fdot;
    const lim2 = WALL + 0.4 - 0.06 - extent;
    if (Math.abs(q2.lat) > lim2) {
      const s = Math.sign(q2.lat);
      const nx = -q2.tz * s, nz = q2.tx * s;      // points out of the track
      const pen = Math.abs(q2.lat) - lim2;
      this.x -= nx * pen; this.z -= nz * pen;
      const vn = this.vx * nx + this.vz * nz;
      if (vn > 0) {
        this.vx -= nx * vn * 1.35; this.vz -= nz * vn * 1.35;
        const k = 1 - Math.min(0.45, vn / 40);
        this.vx *= k; this.vz *= k;
        this.impact = Math.max(this.impact, vn);
        // turn the car a little along the wall
        const along = Math.atan2(q2.tx, q2.tz);
        let d = along - this.heading; d = Math.atan2(Math.sin(d), Math.cos(d));
        if (Math.abs(d) < Math.PI / 2) this.heading += d * Math.min(1, vn / 30) * 0.5;
        this.yaw *= 0.5;
      }
      this.vx *= 0.995; this.vz *= 0.995;
    }
    // height and slope
    const drop = Math.min(1, Math.max(0, Math.abs(q2.lat) - ROAD_HALF) / (WALL + 1 - ROAD_HALF)) * 0.3;
    this.y = q2.y - drop;
    const dirDot = fx * q2.tx + fz * q2.tz;
    this.pitch += (-Math.atan(q2.slope * dirDot) - this.pitch) * Math.min(1, dt * 8);

    this.slip = Math.abs(vt) + (inp.throttle > 0.5 && vl < 9 && vl > -1 ? (9 - vl) * 0.4 : 0) + (inp.brake > 0.5 && vl > 15 ? 1.5 : 0);

    // race progress
    let d = q2.along - this.lastAlong;
    if (d > track.length / 2) d -= track.length;
    if (d < -track.length / 2) d += track.length;
    this.prog += d; this.lastAlong = q2.along;
  }

  updateVisual(dt) {
    this.group.position.set(this.x, this.y, this.z);
    this.group.rotation.set(this.pitch, this.heading, 0);
    const latAcc = this.vl * this.yaw;
    this.lean += (THREE.MathUtils.clamp(latAcc * 0.0045, -0.05, 0.05) - this.lean) * Math.min(1, dt * 6);
    this.body.rotation.z = -this.lean;
    this.body.rotation.x += (THREE.MathUtils.clamp(-this.accel * 0.0028, -0.03, 0.03) - this.body.rotation.x) * Math.min(1, dt * 5);
    this.spinA -= this.vl * dt / WHEEL_R;
    const steerVis = this.steer * 0.5 / (1 + Math.abs(this.vl) / 30);
    for (const w of this.wheels) {
      w.spin.rotation.x = this.spinA;
      if (w.front) w.pivot.rotation.y = -steerVis;
    }
    const braking = this.input.brake > 0 && this.vl > 0.5;
    if (braking) this.tail.color.setRGB(3.2, 0.12, 0.06); else this.tail.color.setRGB(0.55, 0.02, 0.01);
    const sp = Math.abs(this.vl);
    this.blurMat.opacity = THREE.MathUtils.smoothstep(sp, 7, 22) * 0.9;
    this.blurMat.visible = this.blurMat.opacity > 0.01;
    this.flames.visible = this.nitroOn;
    if (this.nitroOn) for (const f of this.flames.children) { const s = 0.7 + Math.random() * 0.6; f.scale.set(1, 1, s); }
  }

  get speedKmh() { return Math.abs(this.vl) * 3.6; }
}

// ---------------------------------------------------------------- effects
export class Smoke {
  constructor(scene, max = 160) {
    this.max = max;
    const g = new THREE.BufferGeometry();
    this.pos = new Float32Array(max * 3); this.life = new Float32Array(max); this.size = new Float32Array(max); this.vel = new Float32Array(max * 3);
    this.col = new Float32Array(max * 3);
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    g.setAttribute('life', new THREE.BufferAttribute(this.life, 1));
    g.setAttribute('psize', new THREE.BufferAttribute(this.size, 1));
    g.setAttribute('pcol', new THREE.BufferAttribute(this.col, 3));
    const m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { map: { value: softDot(64, 'rgba(255,255,255,0.9)', 'rgba(255,255,255,0)') }, scale: { value: 600 } },
      vertexShader: `attribute float life; attribute float psize; attribute vec3 pcol; varying float vL; varying vec3 vC; uniform float scale;
        void main(){ vL = life; vC = pcol; vec4 mv = modelViewMatrix * vec4(position,1.0); gl_Position = projectionMatrix * mv;
        gl_PointSize = life > 0.0 ? psize * scale / -mv.z : 0.0; }`,
      fragmentShader: `uniform sampler2D map; varying float vL; varying vec3 vC;
        void main(){ vec4 t = texture2D(map, gl_PointCoord); gl_FragColor = vec4(vC, t.a * clamp(vL, 0.0, 1.0) * 0.55); }`,
    });
    this.points = new THREE.Points(g, m);
    this.points.frustumCulled = false;
    scene.add(this.points);
    this.next = 0;
  }
  emit(x, y, z, vx, vy, vz, size, r, g, b) {
    const i = this.next; this.next = (this.next + 1) % this.max;
    this.pos[i * 3] = x; this.pos[i * 3 + 1] = y; this.pos[i * 3 + 2] = z;
    this.vel[i * 3] = vx; this.vel[i * 3 + 1] = vy; this.vel[i * 3 + 2] = vz;
    this.life[i] = 1; this.size[i] = size;
    this.col[i * 3] = r; this.col[i * 3 + 1] = g; this.col[i * 3 + 2] = b;
  }
  update(dt) {
    for (let i = 0; i < this.max; i++) {
      if (this.life[i] <= 0) continue;
      this.life[i] -= dt * 0.9;
      this.size[i] += dt * 2.2;
      this.pos[i * 3] += this.vel[i * 3] * dt; this.pos[i * 3 + 1] += this.vel[i * 3 + 1] * dt; this.pos[i * 3 + 2] += this.vel[i * 3 + 2] * dt;
      this.vel[i * 3] *= 0.96; this.vel[i * 3 + 2] *= 0.96;
    }
    const a = this.points.geometry.attributes;
    a.position.needsUpdate = a.life.needsUpdate = a.psize.needsUpdate = a.pcol.needsUpdate = true;
  }
}

export class Skids {
  constructor(scene, max = 600) {
    this.max = max;
    this.pos = new Float32Array(max * 6 * 3);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    this.mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3 }));
    this.mesh.frustumCulled = false;
    scene.add(this.mesh);
    this.next = 0;
    this.last = new Map();
  }
  add(key, x, y, z, rx, rz, on) {
    const prev = this.last.get(key);
    if (!on) { this.last.delete(key); return; }
    if (prev && (x - prev[0]) ** 2 + (z - prev[2]) ** 2 > 0.25) {
      const w = 0.13;
      const i = this.next; this.next = (this.next + 1) % this.max;
      const p = this.pos, o = i * 18;
      const a = [prev[0] - rx * w, prev[1], prev[2] - rz * w], b = [prev[0] + rx * w, prev[1], prev[2] + rz * w];
      const c = [x - rx * w, y, z - rz * w], d = [x + rx * w, y, z + rz * w];
      p.set([...a, ...c, ...b, ...b, ...c, ...d], o);
      this.mesh.geometry.attributes.position.needsUpdate = true;
      this.last.set(key, [x, y, z]);
    } else if (!prev) this.last.set(key, [x, y, z]);
  }
}
