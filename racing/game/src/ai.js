// Computer drivers: follow the racing line, brake before bends, pass slower cars.
import { ROAD_HALF } from './trackdata.js';

export class Driver {
  constructor(car, skill, seed) {
    this.car = car; this.skill = skill;
    this.offset = ((seed * 7919) % 100) / 100 * 2 - 1;   // personal line offset
    this.wobble = seed * 1.7;
    this.side = 0;
  }
  think(track, cars, t, player, rubber) {
    const car = this.car, inp = car.input, N = track.N;
    const i = car.hint < 0 ? 0 : car.hint;
    const v = Math.max(car.vl, 0);
    // avoid the car in front
    let want = track.line[i] + this.offset * 1.2;
    for (const o of cars) {
      if (o === car) continue;
      const dp = o.prog - car.prog;
      if (dp > 0 && dp < 14 + v * 0.3) {
        const dx = o.x - car.x, dz = o.z - car.z;
        const rx = -track.tz[i], rz = track.tx[i];
        const lat = dx * rx + dz * rz;
        const myLat = (car.x - track.x[i]) * rx + (car.z - track.z[i]) * rz;
        if (Math.abs(lat - myLat) < 2.6) this.side = myLat > lat ? 1 : -1;
      }
    }
    if (this.side) { want += this.side * 3.2; this.side *= 0.995; if (Math.abs(this.side) < 0.2) this.side = 0; }
    want = Math.max(-ROAD_HALF + 1.6, Math.min(ROAD_HALF - 1.6, want));
    // aim point
    const ahead = Math.round((7 + v * 0.42) / track.ds);
    const j = (i + ahead) % N;
    const tx = track.x[j] - track.tz[j] * want, tz = track.z[j] + track.tx[j] * want;
    const desired = Math.atan2(tx - car.x, tz - car.z);
    let err = desired - car.heading; err = Math.atan2(Math.sin(err), Math.cos(err));
    inp.steer = Math.max(-1, Math.min(1, -err * 3.2));
    // speed plan: look ahead for bends
    const aLat = 12.2 * this.skill * car.gripFactor;
    const B = 13;
    let vT = 90;
    const look = Math.round((40 + v * v / (2 * B)) / track.ds);
    for (let k = 0; k < look; k += 2) {
      const kk = track.kmax[(i + k) % N];
      if (kk < 1e-4) continue;
      const vc = Math.sqrt(aLat / kk);
      const vAllowed = Math.sqrt(vc * vc + 2 * B * k * track.ds);
      if (vAllowed < vT) vT = vAllowed;
    }
    car.topFactor = this.skill * (0.97 + 0.03 * Math.sin(t * 0.3 + this.wobble)) * rubber;
    if (v > vT + 1.5) { inp.throttle = 0; inp.brake = Math.min(1, (v - vT) / 6); }
    else { inp.throttle = v < vT - 1 ? 1 : 0.4; inp.brake = 0; }
    inp.handbrake = false;
    inp.nitro = car.nitroAmt > 0.6 && Math.abs(track.curv[i]) < 1 / 400 && v > 30 && this.skill > 0.97 && Math.sin(t * 0.2 + this.wobble) > 0.6;
    // recover when stuck facing the wrong way
    if (Math.abs(err) > 1.4 && v < 6) { inp.throttle = 0; inp.brake = 1; inp.steer = -inp.steer; }
  }
}
