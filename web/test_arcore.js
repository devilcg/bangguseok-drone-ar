// node web/test_arcore.js  - pose, editor and gate checks without a browser
const A = require('./arcore.js');
const assert = require('assert');
const W = 1280, H = 720, cam = A.camera(W, H, 70);
function lookAt(c, target) {
  const f = target.map((v, i) => v - c[i]); const n = Math.hypot(...f); f.forEach((v, i) => f[i] = v / n);
  let x = [f[1] * 1 - 0, 0 - f[0] * 1, 0]; const xn = Math.hypot(...x); x = x.map(v => v / xn);   // f x up(0,0,1)
  const y = [f[1] * x[2] - f[2] * x[1], f[2] * x[0] - f[0] * x[2], f[0] * x[1] - f[1] * x[0]];
  const R = [x, y, f]; const t = R.map(r => -(r[0] * c[0] + r[1] * c[1] + r[2] * c[2]));
  return { R, t };
}
function detections(course, pose, noise = 0) {
  const out = [];
  for (const m of course.data.markers) {
    const pts = course.markers[m.id].map(X => A.projectPx(cam, pose.R, pose.t, X));
    if (pts.some(p => !p || p[0] < 0 || p[1] < 0 || p[0] > W || p[1] > H)) continue;
    out.push({ id: m.id, corners: pts.map(([u, v]) => [u + (Math.random() - 0.5) * noise, v + (Math.random() - 0.5) * noise]) });
  }
  return out;
}
const dist = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
let n = 0;
function check(name, fn) { fn(); n++; console.log('PASS', name); }

check('floor marker pose', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam), cp = [0.02, -0.3, 0.3];
  assert.strictEqual(tr.update(detections(c, lookAt(cp, [0, 0.12, 0]), 0.3), 0), 'tracking');
  assert(dist(tr.position(), cp) < 0.01, tr.position());
});
check('wall marker pose', () => {
  const c = new A.Course(A.BUILTIN.desk_wall), tr = new A.Tracker(c, cam), cp = [0.05, -0.6, 0.2];
  assert.strictEqual(tr.update(detections(c, lookAt(cp, [0, 0, 0.12])), 0), 'tracking');
  assert(dist(tr.position(), cp) < 0.02, tr.position());
});
check('room: several markers, then one', () => {
  const c = new A.Course(A.BUILTIN.room), tr = new A.Tracker(c, cam), cp = [0.75, -1.2, 1.3];
  assert.strictEqual(tr.update(detections(c, lookAt(cp, [0.75, 0.75, 0]), 0.5), 0), 'tracking');
  assert(tr.seen.length >= 3); assert(dist(tr.position(), cp) < 0.03, tr.position());
  const tr2 = new A.Tracker(c, cam), cp2 = [1.5, 0.6, 1.0];
  const d = detections(c, lookAt(cp2, [1.5, 1.5, 0])).filter(x => x.id === 3);
  assert.strictEqual(tr2.update(d, 0), 'tracking'); assert(dist(tr2.position(), cp2) < 0.03, tr2.position());
});
check('bad detection rejected, hold then lost', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam);
  tr.update(detections(c, lookAt([0, -0.3, 0.3], [0, 0.12, 0])), 0);
  const junk = [{ id: 0, corners: [[100, 100], [400, 120], [130, 300], [500, 500]] }];
  assert.notStrictEqual(tr.update(junk, 0.1), 'tracking');
  assert.strictEqual(tr.update([], 1.0), 'lost');
});
check('smoothing damps jitter, follows moves', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam), cp = [0, -0.3, 0.3];
  tr.update(detections(c, lookAt(cp, [0, 0.12, 0])), 0);
  tr.update(detections(c, lookAt([0.004, -0.3, 0.3], [0, 0.12, 0])), 0.03);
  assert(Math.abs(tr.position()[0] - 0.004) > 0.001);
  const far = [0.08, -0.25, 0.3];
  for (let k = 0; k < 4; k++) tr.update(detections(c, lookAt(far, [0, 0.12, 0])), 0.06 + k * 0.03);
  assert(dist(tr.position(), far) < 0.01, tr.position());
});
check('gate pass only through the opening', () => {
  const g = new A.Gate({ pos: [0, 0.5], yaw: 0, w: 0.2, h: 0.2 }, 1);
  assert.deepStrictEqual([0.4, 0.45, 0.55].map(y => g.checkPass([0, y, 0.1])), [false, false, true]);
  const g2 = new A.Gate({ pos: [0, 0.5], yaw: 0, w: 0.2, h: 0.2, z0: 0.3 }, 1);
  assert(![0.4, 0.6].some(y => g2.checkPass([0, y, 0.1])));
});
check('editor add / turn / move / raise / size / delete', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam), s = new A.Session(c, tr);
  s.step(detections(c, lookAt([0, -0.45, 0.25], [0, 0.25, 0])), 1);
  s.key('e', 1); const n0 = c.gates.length; s.key('g', 1);
  assert.strictEqual(c.gates.length, n0 + 1);
  const g = c.gates[n0].spec; assert(Math.abs(g.pos[0]) < 0.02 && g.pos[1] > 0.2 && g.pos[1] < 0.3, g.pos);
  ['}', ']', 'i', 'o', '='].forEach(k => s.key(k, 1));
  assert.strictEqual(g.yaw, 15); assert.strictEqual(g.z0, 0.05); assert(g.w > 0.16);
  s.key('x', 1); assert.strictEqual(c.gates.length, n0);
  const json = JSON.parse(JSON.stringify(c.toJSON())); assert.strictEqual(json.gates.length, n0);
});
check('rodrigues round trip', () => {
  for (const r of [[0.1, -0.2, 0.3], [3.0, 0.1, 0], [0, 0, 0]]) {
    const back = A.rvecOf(A.rodrigues(r)); assert(dist(A.rodrigues(back).flat(), A.rodrigues(r).flat()) < 1e-6);
  }
});
check('near-plane clipping keeps a gate that is half behind the camera', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam);
  tr.pose = lookAt([0, 0.08, 0.08], [0, 1, 0.08]);              // camera standing inside gate 1
  const q = c.gates[0].bars()[0];
  assert.strictEqual(q.map(X => tr.project(X)).some(v => !v), true);
  assert(tr.projectPoly(q) === null || tr.projectPoly(q).length >= 3);
  const ahead = c.gates[1].bars()[0]; assert(tr.projectPoly(ahead).length === 4);
});
check('prediction carries the pose through a short blur gap', () => {
  const c = new A.Course(A.BUILTIN.desk), tr = new A.Tracker(c, cam);
  for (let k = 0; k < 5; k++) tr.update(detections(c, lookAt([0.02 * k, -0.3, 0.3], [0.02 * k, 0.12, 0])), k * 0.03);
  assert.strictEqual(tr.update([], 0.18), 'holding');                     // 2 frames later, no marker
  assert(Math.abs(tr.position()[0] - 0.12) < 0.02, tr.position());        // kept moving to x = 0.12
});
check('gate kit openings (same rules as the app)', () => {
  const G = t => new A.Gate({ type: t, pos: [0, 0], yaw: 0 }, 1);
  const through = (g, s, z) => { g.lastSide = null; g.checkPass([s, -0.2, z]); return g.checkPass([s, 0.2, z]); };
  assert(through(G('ring'), 0, 0.62)); assert(!through(G('ring'), 0, 0.3));
  assert(through(G('small'), 0.05, 0.23)); assert(!through(G('small'), 0, 0.45));
  assert(through(G('cube'), 0.1, 0.42));
  const d = G('double'); assert(through(d, 0, d.zcTop)); assert(!through(d, 0, d.zc)); assert(d.zcTop > 0.7 && d.zcTop < 0.8);
  assert(through(G('flag'), 0.4, 0.5)); assert(!through(G('flag'), -0.4, 0.5));
  assert(through(G('hex'), 0, 0.33)); assert(through(G('square'), 0.1, 0.36)); assert(!through(G('square'), 0.4, 0.36));
  for (const t of Object.keys(A.GATE_DEF).concat(['frame'])) for (const st of [0, 1, 2]) {
    const p = A.gatePieces(new A.Gate({ type: t, pos: [0, 0], yaw: 30, w: 0.3, h: 0.3 }, 1), st);
    assert(p.length >= 3, t); assert(p.every(q => q.pts.every(x => x.every(Number.isFinite))), t);
  }
});
const room01 = JSON.parse(require('fs').readFileSync(__dirname + '/../courses/aerorush_room01.json', 'utf8'));
const flyLine = (c, game, laps, t0) => {                    // camera along the racing line
  const tr = new A.Track(c); let t = t0;
  for (let k = 0; k < laps; k++) for (const p of tr.pts) { t += 0.05; game.update('tracking', p, t); }
  return t;
};
check('Room Circuit 01: flying the racing line counts every gate and the laps', () => {
  const c = new A.Course(room01), tr = new A.Track(c);
  assert(tr.length > 14 && tr.length < 17, tr.length); assert.strictEqual(tr.gateAt.length, 7);
  const game = new A.Game(c, 0); flyLine(c, game, 3, 0);
  assert.strictEqual(game.laps.length, 1); const s = game.snapshot(100);
  assert.strictEqual(s.gatesDone, 7);                     // all seven passed again in the next lap
});
check('race: countdown, false start, laps, finish, result, next countdown', () => {
  const c = new A.Course(room01), game = new A.Game(c, 2), g0 = c.gates[0];
  const before = A.Track ? add3(g0.centre(), g0.n, -0.4) : null;
  function add3(a, n, k) { return [a[0] + n[0] * k, a[1] + n[1] * k, a[2]]; }
  let t = 0; const hover = secs => { for (let e = 0; e < secs; e += 0.1) { t += 0.1; game.update('tracking', before, t); } };
  hover(1.2); assert.strictEqual(game.snapshot(t).phase, 'countdown'); assert.strictEqual(game.snapshot(t).countdown, 3);
  t += 0.1; game.update('tracking', add3(g0.centre(), g0.n, 0.3), t);       // through the start before GO
  assert.strictEqual(game.snapshot(t).toast, 'FALSE START');
  hover(3.2); assert.strictEqual(game.snapshot(t).phase, 'racing');
  t = flyLine(c, game, 3, t);
  const s = game.snapshot(t); assert.strictEqual(s.phase, 'finished'); assert.strictEqual(s.lapTimes.length, 2);
  let saw = false; for (let k = 0; k < 120 && !saw; k++) { hover(0.1); saw = game.snapshot(t).phase === 'countdown'; }
  assert(saw);                                             // result card, then the next countdown
});
check('every course file: flying its racing line passes every gate and counts laps', () => {
  const fs = require('fs'), dir = __dirname + '/../courses/';
  for (const n of JSON.parse(fs.readFileSync(dir + 'index.json', 'utf8'))) {
    const c = new A.Course(JSON.parse(fs.readFileSync(dir + n + '.json', 'utf8'))), tr = new A.Track(c), game = new A.Game(c, 0);
    let t = 0; for (let L = 0; L < 3; L++) for (const q of tr.pts) { t += 0.05; game.update('tracking', q, t); }
    assert(game.laps.length >= 1, n + ': no lap');
    assert(c.gates.every(g => A.GATE_DEF[g.type]), n + ': a gate without a kit type');
  }
});
console.log(n + ' passed');
