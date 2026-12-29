// Engine, tyre, wind and crash sounds made with the Web Audio API (no sound files).
export class Sound {
  constructor() { this.ctx = null; this.on = true; }
  start() {
    if (this.ctx) { this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const c = this.ctx = new AC();
    this.master = c.createGain(); this.master.gain.value = this.on ? 0.8 : 0; this.master.connect(c.destination);
    // engine: two detuned oscillators through a filter and soft distortion
    this.eGain = c.createGain(); this.eGain.gain.value = 0;
    this.eFilter = c.createBiquadFilter(); this.eFilter.type = 'lowpass'; this.eFilter.frequency.value = 900; this.eFilter.Q.value = 3;
    const shaper = c.createWaveShaper();
    const curve = new Float32Array(256); for (let i = 0; i < 256; i++) { const x = i / 128 - 1; curve[i] = Math.tanh(x * 2.2); }
    shaper.curve = curve;
    this.o1 = c.createOscillator(); this.o1.type = 'sawtooth';
    this.o2 = c.createOscillator(); this.o2.type = 'square';
    this.o3 = c.createOscillator(); this.o3.type = 'sawtooth';
    const g2 = c.createGain(); g2.gain.value = 0.45; const g3 = c.createGain(); g3.gain.value = 0.3;
    this.o1.connect(shaper); this.o2.connect(g2).connect(shaper); this.o3.connect(g3).connect(shaper);
    shaper.connect(this.eFilter).connect(this.eGain).connect(this.master);
    this.o1.start(); this.o2.start(); this.o3.start();
    // other cars: one quiet low engine
    this.aGain = c.createGain(); this.aGain.gain.value = 0;
    this.ao = c.createOscillator(); this.ao.type = 'sawtooth'; this.ao.frequency.value = 90;
    const af = c.createBiquadFilter(); af.type = 'lowpass'; af.frequency.value = 500;
    this.ao.connect(af).connect(this.aGain).connect(this.master); this.ao.start();
    // noise for tyres and wind
    const nb = c.createBuffer(1, c.sampleRate * 2, c.sampleRate);
    const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.noiseBuf = nb;
    const mk = (type, f, q) => {
      const s = c.createBufferSource(); s.buffer = nb; s.loop = true;
      const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q;
      const g = c.createGain(); g.gain.value = 0;
      s.connect(fl).connect(g).connect(this.master); s.start();
      return g;
    };
    this.tGain = mk('bandpass', 1300, 3.5);
    this.wGain = mk('lowpass', 420, 0.7);
    this.gGain = mk('lowpass', 160, 1);   // grass rumble
  }
  setOn(v) { this.on = v; if (this.master) this.master.gain.value = v ? 0.8 : 0; }
  engine(rpm, load, nitro) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    const f = rpm / 60 * 3;    // six cylinders
    this.o1.frequency.setTargetAtTime(f, t, 0.03);
    this.o2.frequency.setTargetAtTime(f * 0.5, t, 0.03);
    this.o3.frequency.setTargetAtTime(f * 1.005 + 1.5, t, 0.03);
    this.eFilter.frequency.setTargetAtTime(500 + load * 2200 + rpm * 0.15 + (nitro ? 900 : 0), t, 0.05);
    this.eGain.gain.setTargetAtTime(0.06 + load * 0.08, t, 0.05);
  }
  tyres(slip, speed, grass) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.tGain.gain.setTargetAtTime(grass ? 0 : Math.min(0.22, Math.max(0, slip - 2.5) * 0.04), t, 0.05);
    this.wGain.gain.setTargetAtTime(Math.min(0.25, speed * speed * 0.00004), t, 0.1);
    this.gGain.gain.setTargetAtTime(grass ? Math.min(0.5, speed * 0.02) : 0, t, 0.05);
  }
  others(dist) {
    if (!this.ctx) return;
    this.aGain.gain.setTargetAtTime(Math.max(0, 0.06 - dist * 0.0015), this.ctx.currentTime, 0.1);
    this.ao.frequency.setTargetAtTime(80 + Math.random() * 30, this.ctx.currentTime, 0.2);
  }
  crash(power) {
    if (!this.ctx || power < 2) return;
    const c = this.ctx, t = c.currentTime;
    const s = c.createBufferSource(); s.buffer = this.noiseBuf;
    const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 700;
    const g = c.createGain(); g.gain.setValueAtTime(Math.min(0.9, power * 0.05), t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.35);
    s.connect(f).connect(g).connect(this.master); s.start(t, Math.random()); s.stop(t + 0.4);
  }
  beep(high) {
    if (!this.ctx) return;
    const c = this.ctx, t = c.currentTime;
    const o = c.createOscillator(); o.type = 'square'; o.frequency.value = high ? 880 : 440;
    const g = c.createGain(); g.gain.setValueAtTime(0.15, t); g.gain.exponentialRampToValueAtTime(0.001, t + (high ? 0.6 : 0.25));
    o.connect(g).connect(this.master); o.start(t); o.stop(t + 0.7);
  }
  silence() {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    for (const g of [this.eGain, this.tGain, this.wGain, this.gGain, this.aGain]) g.gain.setTargetAtTime(0, t, 0.05);
  }
}
