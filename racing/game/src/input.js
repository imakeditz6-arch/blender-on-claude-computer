// Keyboard, on-screen buttons and tilt steering.
export class Input {
  constructor() {
    this.keys = new Set();
    this.touch = { left: false, right: false, gas: false, brake: false, nitro: false, drift: false };
    this.tilt = false; this.tiltValue = 0;
    addEventListener('keydown', e => { this.keys.add(e.code); if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault(); });
    addEventListener('keyup', e => this.keys.delete(e.code));
    addEventListener('blur', () => { this.keys.clear(); for (const k in this.touch) this.touch[k] = false; });
    addEventListener('deviceorientation', e => {
      if (e.beta == null) return;
      const ang = (screen.orientation && screen.orientation.angle) ?? window.orientation ?? 0;
      let v = ang === 90 ? e.beta : ang === -90 || ang === 270 ? -e.beta : e.gamma;
      this.tiltValue = v;
    });
  }
  bindButtons(root) {
    for (const el of root.querySelectorAll('[data-btn]')) {
      const k = el.dataset.btn;
      const down = e => { e.preventDefault(); this.touch[k] = true; el.classList.add('down'); };
      const up = e => { e.preventDefault(); this.touch[k] = false; el.classList.remove('down'); };
      el.addEventListener('touchstart', down, { passive: false });
      el.addEventListener('touchend', up, { passive: false });
      el.addEventListener('touchcancel', up, { passive: false });
      el.addEventListener('mousedown', down);
      el.addEventListener('mouseup', up);
      el.addEventListener('mouseleave', up);
    }
  }
  async enableTilt(on) {
    this.tilt = on;
    if (on && typeof DeviceOrientationEvent !== 'undefined' && DeviceOrientationEvent.requestPermission) {
      try { await DeviceOrientationEvent.requestPermission(); } catch (e) { }
    }
  }
  read(out) {
    const k = this.keys, t = this.touch;
    const left = k.has('ArrowLeft') || k.has('KeyA') || t.left;
    const right = k.has('ArrowRight') || k.has('KeyD') || t.right;
    out.throttle = (k.has('ArrowUp') || k.has('KeyW') || t.gas) ? 1 : 0;
    out.brake = (k.has('ArrowDown') || k.has('KeyS') || t.brake) ? 1 : 0;
    out.handbrake = k.has('Space') || t.drift;
    out.nitro = k.has('ShiftLeft') || k.has('ShiftRight') || k.has('KeyN') || t.nitro;
    if (this.tilt && !left && !right) {
      const v = this.tiltValue;
      out.steer = Math.abs(v) < 3 ? 0 : Math.max(-1, Math.min(1, (v - Math.sign(v) * 3) / 22));
    } else out.steer = (right ? 1 : 0) - (left ? 1 : 0);
    return out;
  }
}
