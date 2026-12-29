// Camera motion blur: each pixel is smeared along the way it moved on screen since the last frame.
// Cars are drawn into a mask first and stay sharp, like in racing games.
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

export const CAR_LAYER = 1;

export class MotionBlurPass extends Pass {
  constructor(scene, camera, samples = 8) {
    super();
    this.scene = scene; this.camera = camera;
    this.maskRT = new THREE.WebGLRenderTarget(2, 2);
    this.maskMat = new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false });
    this.maskCam = new THREE.PerspectiveCamera();
    this.cur = new THREE.Matrix4(); this.prev = new THREE.Matrix4();
    this.reset = true; this.scale = 1; this.strength = 0.8;
    this.mat = new THREE.ShaderMaterial({
      defines: { SAMPLES: samples },
      uniforms: {
        tColor: { value: null }, tDepth: { value: null }, tMask: { value: null },
        invVP: { value: new THREE.Matrix4() }, prevVP: { value: new THREE.Matrix4() }, scale: { value: 1 },
      },
      vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
      fragmentShader: `
        uniform sampler2D tColor, tDepth, tMask; uniform mat4 invVP, prevVP; uniform float scale;
        varying vec2 vUv;
        void main() {
          vec4 base = texture2D(tColor, vUv);
          if (texture2D(tMask, vUv).r > 0.5) { gl_FragColor = base; return; }
          float d = texture2D(tDepth, vUv).x;
          vec4 wp = invVP * vec4(vUv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0); wp /= wp.w;
          vec4 pp = prevVP * wp;
          vec2 vel = (vUv - (pp.xy / pp.w * 0.5 + 0.5)) * scale;
          float L = length(vel);
          if (L > 0.03) vel *= 0.03 / L;
          if (L < 0.0006) { gl_FragColor = base; return; }
          vec4 sum = base; float w = 1.0;
          for (int i = 0; i < SAMPLES; i++) {
            float t = (float(i) + 0.5) / float(SAMPLES) - 0.5;
            vec2 uv = vUv + vel * t;
            float k = 1.0 - texture2D(tMask, uv).r;
            sum += texture2D(tColor, uv) * k; w += k;
          }
          gl_FragColor = sum / w;
        }`,
      depthTest: false, depthWrite: false,
    });
    this.quad = new FullScreenQuad(this.mat);
  }
  setSize(w, h) { this.maskRT.setSize(Math.max(1, w >> 1), Math.max(1, h >> 1)); }
  render(renderer, writeBuffer, readBuffer, deltaTime) {
    const cam = this.camera;
    cam.updateMatrixWorld();
    this.cur.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    if (this.reset) { this.prev.copy(this.cur); this.reset = false; }
    // mask of the cars
    const auto = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    const ov = this.scene.overrideMaterial;
    this.maskCam.copy(cam); this.maskCam.layers.set(CAR_LAYER);
    this.scene.overrideMaterial = this.maskMat;
    renderer.setRenderTarget(this.maskRT);
    renderer.clear();
    renderer.render(this.scene, this.maskCam);
    this.scene.overrideMaterial = ov;
    renderer.shadowMap.autoUpdate = auto;

    const u = this.mat.uniforms;
    u.tColor.value = readBuffer.texture; u.tDepth.value = readBuffer.depthTexture; u.tMask.value = this.maskRT.texture;
    u.invVP.value.copy(this.cur).invert(); u.prevVP.value.copy(this.prev);
    u.scale.value = this.scale * this.strength;
    renderer.setRenderTarget(this.renderToScreen ? null : writeBuffer);
    this.quad.render(renderer);
    this.prev.copy(this.cur);
  }
}
