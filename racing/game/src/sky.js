// Late-afternoon sky with sun glow and moving clouds, also used for the reflections.
import * as THREE from 'three';

export const SUN_DIR = new THREE.Vector3(-0.55, 0.36, -0.75).normalize();

export function makeSky(octaves = 4) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      sunDir: { value: SUN_DIR.clone() },
      time: { value: 0 },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      precision mediump float;
      uniform vec3 sunDir; uniform float time;
      varying vec3 vDir;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0, a = 0.5;
        for (int i = 0; i < ${octaves}; i++) { v += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; }
        return v;
      }
      void main() {
        vec3 d = normalize(vDir);
        float h = d.y;
        vec3 zenith = vec3(0.10, 0.30, 0.70);
        vec3 horizon = vec3(0.70, 0.79, 0.88);
        vec3 col = mix(horizon, zenith, pow(clamp(h, 0.0, 1.0), 0.55));
        float sd = max(dot(d, sunDir), 0.0);
        col += vec3(1.0, 0.72, 0.42) * (pow(sd, 6.0) * 0.35 + pow(sd, 60.0) * 0.6);
        col += vec3(1.0, 0.95, 0.85) * smoothstep(0.9993, 0.9997, sd) * 6.0;
        if (h > 0.0) {
          vec2 uv = d.xz / (h + 0.12) * 1.6 + vec2(time * 0.006, time * 0.002);
          float c = fbm(uv);
          c = smoothstep(0.40, 0.72, c) * smoothstep(0.0, 0.14, h);
          vec3 cc = mix(vec3(0.62, 0.64, 0.70), vec3(1.0, 0.96, 0.9), pow(sd, 3.0) * 0.6 + 0.4 * clamp(h * 2.0, 0.0, 1.0));
          col = mix(col, cc, c * 0.9);
        } else {
          col = mix(horizon * 0.9, vec3(0.22, 0.27, 0.17), smoothstep(0.0, -0.08, h));
        }
        gl_FragColor = vec4(pow(col, vec3(2.2)) * 1.15, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(4500, 32, 16), mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -1;
  return mesh;
}

// render the sky once into a small environment map for car paint and glass reflections
export function makeEnvironment(renderer) {
  const scene = new THREE.Scene();
  const sky = makeSky(3);
  scene.add(sky);
  const pm = new THREE.PMREMGenerator(renderer);
  const rt = pm.fromScene(scene, 0, 1, 10000, { size: 128 });
  pm.dispose();
  sky.geometry.dispose(); sky.material.dispose();
  return rt.texture;
}
