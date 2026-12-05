/* Bangguseok Drone AR Simulator - web core (no DOM): course, camera pose from ArUco markers, gates, editor.
   Same model as mr_gates.py. World: metres, x right, y forward, z up, floor z = 0.
   Works in the browser (window.ARCore) and in Node (module.exports) for tests. */
(function (root) {
  'use strict';

  // ---------- small linear algebra ----------
  const sub = (a, b) => a.map((v, i) => v - b[i]);
  const add = (a, b) => a.map((v, i) => v + b[i]);
  const mul = (a, s) => a.map(v => v * s);
  const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
  const norm = a => Math.sqrt(dot(a, a));
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const mv = (M, v) => M.map(r => dot(r, v));
  const mm = (A, B) => A.map(r => [0, 1, 2].map(j => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j]));
  const tr = M => [0, 1, 2].map(i => [M[0][i], M[1][i], M[2][i]]);
  const rotZ = deg => { const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]; };

  function rodrigues(r) {
    const th = norm(r);
    if (th < 1e-12) return [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
    const [x, y, z] = mul(r, 1 / th), c = Math.cos(th), s = Math.sin(th), C = 1 - c;
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
      [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
      [z * x * C - y * s, z * y * C + x * s, c + z * z * C]];
  }
  function rvecOf(R) {
    const c = Math.max(-1, Math.min(1, (R[0][0] + R[1][1] + R[2][2] - 1) / 2)), th = Math.acos(c);
    if (th < 1e-9) return [0, 0, 0];
    if (Math.PI - th < 1e-6) {                       // 180 degrees
      const i = [0, 1, 2].reduce((a, b) => R[b][b] > R[a][a] ? b : a, 0);
      const v = [0, 1, 2].map(j => (R[j][i] + (i === j ? 1 : 0)) / 2);
      return mul(v, th / norm(v));
    }
    const v = [R[2][1] - R[1][2], R[0][2] - R[2][0], R[1][0] - R[0][1]];
    return mul(v, th / (2 * Math.sin(th)));
  }
  function orthonormal(R) {                           // nearest rotation (polar iteration)
    let X = R.map(r => r.slice());
    for (let k = 0; k < 20; k++) {
      const inv = inv3(X); if (!inv) break;
      X = X.map((r, i) => r.map((v, j) => (v + inv[j][i]) / 2));
    }
    return X;
  }
  function inv3(M) {
    const [a, b, c] = M[0], [d, e, f] = M[1], [g, h, i] = M[2];
    const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    if (Math.abs(det) < 1e-15) return null;
    return [[A, -(b * i - c * h), b * f - c * e], [B, a * i - c * g, -(a * f - c * d)], [C, -(a * h - b * g), a * e - b * d]]
      .map(r => r.map(v => v / det));
  }
  function solve(A, b) {                              // Gaussian elimination, A n x n
    const n = b.length, M = A.map((r, i) => r.concat([b[i]]));
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      if (Math.abs(M[p][c]) < 1e-14) return null;
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < n; r++) if (r !== c) {
        const f = M[r][c] / M[c][c]; for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k];
      }
    }
    return M.map((r, i) => r[n] / r[i]);
  }

  // ---------- camera ----------
  function camera(w, h, hfovDeg, calib) {
    if (calib) {
      const [sw, sh] = calib.size && calib.size[0] ? calib.size : [w, h];
      const K = calib.K, sx = w / sw, sy = h / sh;
      return { fx: K[0][0] * sx, fy: K[1][1] * sy, cx: K[0][2] * sx, cy: K[1][2] * sy, dist: (calib.dist || []).concat([0, 0, 0, 0, 0]).slice(0, 5) };
    }
    const f = (w / 2) / Math.tan(hfovDeg * Math.PI / 360);
    return { fx: f, fy: f, cx: w / 2, cy: h / 2, dist: [0, 0, 0, 0, 0] };
  }
  function distort(cam, x, y) {
    const [k1, k2, p1, p2, k3] = cam.dist, r2 = x * x + y * y, rad = 1 + k1 * r2 + k2 * r2 * r2 + k3 * r2 * r2 * r2;
    return [x * rad + 2 * p1 * x * y + p2 * (r2 + 2 * x * x), y * rad + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y];
  }
  function undistortPx(cam, u, v) {                    // pixel -> normalized, iterative
    const x0 = (u - cam.cx) / cam.fx, y0 = (v - cam.cy) / cam.fy;
    if (!cam.dist.some(Boolean)) return [x0, y0];
    let x = x0, y = y0;
    for (let k = 0; k < 8; k++) { const [dx, dy] = distort(cam, x, y); x += x0 - dx; y += y0 - dy; }
    return [x, y];
  }
  function projectPx(cam, R, t, X) {
    const p = add(mv(R, X), t);
    if (p[2] <= 0.01) return null;
    const [x, y] = distort(cam, p[0] / p[2], p[1] / p[2]);
    return [cam.fx * x + cam.cx, cam.fy * y + cam.cy];
  }

  // ---------- course ----------
  const BUILTIN = {
    desk: { name: 'desk', note: 'Desk demo: lay marker 0 (10 cm) flat on the desk',
      markers: [{ id: 0, size: 0.10, pos: [0, 0, 0], plane: 'floor', yaw: 0 }],
      gates: [{ pos: [0, 0.08], yaw: 0, w: 0.16, h: 0.16 }, { pos: [0.18, 0.5], yaw: 30, w: 0.16, h: 0.16 },
        { pos: [-0.1, 0.8], yaw: -20, w: 0.16, h: 0.16 }, { pos: [0.1, 1.1], yaw: 0, w: 0.2, h: 0.2 }] },
    desk_wall: { name: 'desk_wall', note: 'Stand marker 0 (10 cm) upright (phone screen, wall, monitor). Gates stand toward the camera',
      markers: [{ id: 0, size: 0.10, pos: [0, 0, 0.12], plane: 'wall', yaw: 0 }],
      gates: [{ pos: [0, -0.15], yaw: 0, w: 0.16, h: 0.16 }, { pos: [0.15, -0.45], yaw: 20, w: 0.16, h: 0.16 },
        { pos: [-0.12, -0.75], yaw: -20, w: 0.18, h: 0.18 }] },
    room: { name: 'room', note: 'Room course: four 20 cm markers on the floor in a 1.5 m square (0 start, 1 right, 2 ahead, 3 right-ahead)',
      markers: [0, 1, 2, 3].map(i => ({ id: i, size: 0.2, pos: [(i % 2) * 1.5, Math.floor(i / 2) * 1.5, 0], plane: 'floor', yaw: 0 })),
      gates: [{ pos: [0.75, 0.6], yaw: 0, w: 0.5, h: 0.5, z0: 0.2 }, { pos: [1.6, 2.2], yaw: 60, w: 0.5, h: 0.5, z0: 0.3 },
        { pos: [0.6, 2.6], yaw: 180, w: 0.5, h: 0.5, z0: 0.4 }, { pos: [-0.3, 1.2], yaw: 220, w: 0.6, h: 0.6, z0: 0.2 }] },
  };

  function markerFrame(m, scale) {
    const c = mul(m.pos, scale), R = rotZ(m.yaw || 0);
    const ux = mv(R, [1, 0, 0]);
    const uy = (m.plane || 'floor') === 'wall' ? [0, 0, 1] : mv(R, [0, 1, 0]);
    return { c, ux, uy, uz: cross(ux, uy), s: m.size / 2 };
  }
  function markerCorners(m, scale) {                  // TL, TR, BR, BL like ArUco
    const f = markerFrame(m, scale), s = f.s, P = (a, b) => add(f.c, add(mul(f.ux, a), mul(f.uy, b)));
    return [P(-s, s), P(s, s), P(s, -s), P(-s, -s)];
  }

  // Gate types (the AERORUSH gate kit, same as the goggles bridge app): ring (pole ring), small (checker ring), cube,
  // double (hexagon with a square on top: take the top), flag (fly around it on its +u side), hex / square (LED),
  // and frame (the square frame: no type, z0, w, h).
  const GATE_DEF = { ring: [0.54, 0.62], small: [0.38, 0.23], cube: [0.52, 0.42], double: [0.46, 0.27], flag: [1.0, 0.95],
    hex: [0.60, 0.33], square: [0.50, 0.36] };
  class Gate {
    constructor(spec, scale) { this.spec = JSON.parse(JSON.stringify(spec)); this.scale = scale; this.passed = false; this.lastSide = null; }
    get type() { return GATE_DEF[this.spec.type] ? this.spec.type : 'frame'; }
    get typed() { return this.type !== 'frame'; }
    get base() { return mul([this.spec.pos[0], this.spec.pos[1], 0], this.scale); }
    get size() { return this.typed ? (this.spec.size || GATE_DEF[this.type][0]) * this.scale : this.w; }
    get zc() { return this.typed ? (this.spec.zc !== undefined ? this.spec.zc : GATE_DEF[this.type][1]) * this.scale : (this.spec.z0 || 0) * this.scale + this.h / 2; }
    get hexR() { return 0.26 * this.size / 0.46; }
    get k() {                                            // size against the kit default: bands, poles and tubes scale with it
      if (this.type === 'flag') return this.zc / 0.95;
      if (!this.typed) return Math.max(this.w, this.h) / 0.5;
      return this.size / (GATE_DEF[this.type][0]);
    }
    get zcTop() { return this.zc + this.hexR * 0.87 + this.size / 2 + 0.03 * this.k; }
    get c() {                                            // frame: bottom centre (as before); typed: middle of the opening
      if (!this.typed) { const s = this.spec; return mul([s.pos[0], s.pos[1], s.z0 || 0], this.scale); }
      return this.centre();
    }
    centre() {
      const b = this.base;
      if (this.type === 'double') return [b[0], b[1], this.zcTop];
      if (this.type === 'flag') return add(add(b, mul(this.u, this.size / 2)), [0, 0, 0.5]);
      return [b[0], b[1], this.zc];
    }
    topZ() {
      const z = this.zc, s = this.size, k = this.k;
      return { ring: z + s / 2 + 0.12 * k, double: this.zcTop + s / 2 + 0.05 * k, flag: z + 0.08 * k, hex: z + s / 2 * 0.87 + 0.05 * k, cube: z + s / 2 + 0.2 * k }[this.type]
        || z + (this.typed ? s : this.h) / 2 + 0.05 * k;
    }
    get u() { return mv(rotZ(this.spec.yaw || 0), [1, 0, 0]); }
    get n() { return mv(rotZ(this.spec.yaw || 0), [0, 1, 0]); }
    get w() { return (this.spec.w || 0.16) * this.scale; }
    get h() { return (this.spec.h || this.spec.w || 0.16) * this.scale; }
    get t() { return (this.spec.t || (this.spec.w || 0.16) * 0.15) * this.scale; }
    corner(s, z) { return add(add(this.c, mul(this.u, s)), [0, 0, z]); }
    bars() {
      const w2 = this.w / 2, h = this.h, t = this.t, C = (s, z) => this.corner(s, z), q = [];
      for (const [s0, s1] of [[-w2 - t, -w2], [w2, w2 + t]]) q.push([C(s0, 0), C(s1, 0), C(s1, h + t), C(s0, h + t)]);
      q.push([C(-w2, h), C(w2, h), C(w2, h + t), C(-w2, h + t)]);
      q.push([C(-w2, 0), C(w2, 0), C(w2, t), C(-w2, t)]);
      return q;
    }
    top() { return this.typed ? [...this.base.slice(0, 2), this.topZ()] : this.corner(0, this.h + this.t * 2.5); }
    inOpening(s, z) {
      const r = this.size / 2, zc = this.zc, k = this.k, circ = (dz, rr) => s * s + dz * dz < rr * rr;
      switch (this.type) {
        case 'ring': return circ(z - zc, r - 0.06 * k);
        case 'small': return circ(z - zc, r - 0.03 * k);
        case 'hex': return circ(z - zc, r * 0.86);
        case 'cube': return Math.abs(s) < r - 0.055 * k && Math.abs(z - zc) < r - 0.055 * k;
        case 'double': return (Math.abs(s) < r - 0.03 * k && Math.abs(z - this.zcTop) < r - 0.03 * k) || (this.spec.take === 'any' && circ(z - zc, this.hexR * 0.86));
        case 'flag': return s > 0.05 * k && s < this.size && z > 0 && z < 1.7 * zc;
        case 'square': return Math.abs(s) < r && Math.abs(z - zc) < r;
        default: return Math.abs(s) < this.w / 2 && z > 0 && z < this.h;
      }
    }
    crossed(cam) {                                       // crossed the plane inside the opening since the last call
      const d = sub(cam, this.typed ? this.base : this.c), side = dot(d, this.n);
      const crossed = this.lastSide !== null && (this.lastSide < 0) !== (side < 0);
      this.lastSide = side;
      return crossed && this.inOpening(dot(d, this.u), this.typed ? cam[2] : d[2]);
    }
    checkPass(cam) { if (!this.crossed(cam)) return false; this.passed = true; return true; }
  }

  // ---------- the look of each gate type: pieces in world coordinates (same as the app's GateModel) ----------
  // {kind: 'poly' | 'line' | 'shadow', pts, color: [r, g, b, a], width (m), glow, closed}
  const C = { red: [229, 57, 53], white: [244, 244, 242], dark: [42, 42, 46], black: [24, 24, 27], cyan: [0, 229, 255],
    green: [46, 229, 157], amber: [255, 179, 71], ice: [175, 196, 240], magenta: [255, 61, 168], violet: [138, 92, 255], gold: [255, 209, 102] };
  const UPCOMING = 0, NEXT = 1, PASSED = 2;
  function superellipse(r, p, t) { const co = Math.cos(t), si = Math.sin(t); return [r * Math.sign(co) * Math.abs(co) ** (2 / p), r * Math.sign(si) * Math.abs(si) ** (2 / p)]; }
  function rounded(P, r, n) {
    const out = [], k = P.length;
    for (let i = 0; i < k; i++) {
      const a = P[(i + k - 1) % k], b = P[i], c = P[(i + 1) % k];
      const la = Math.hypot(a[0] - b[0], a[1] - b[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]);
      const p1 = [b[0] + (a[0] - b[0]) / la * r, b[1] + (a[1] - b[1]) / la * r], p2 = [b[0] + (c[0] - b[0]) / lc * r, b[1] + (c[1] - b[1]) / lc * r];
      for (let j = 0; j < n; j++) { const s = j / (n - 1); out.push([(1 - s) ** 2 * p1[0] + 2 * (1 - s) * s * b[0] + s * s * p2[0], (1 - s) ** 2 * p1[1] + 2 * (1 - s) * s * b[1] + s * s * p2[1]]); }
    }
    return out;
  }
  const hexagon = r => rounded([0, 60, 120, 180, 240, 300].map(d => [r * Math.cos(d * Math.PI / 180), r * Math.sin(d * Math.PI / 180)]), r * 0.18, 6);
  const roundRect = (w, h) => rounded([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], Math.min(w, h) * 0.2, 8);

  function gatePieces(g, state) {
    const out = [], a = state === PASSED ? 0.5 : 1, b = g.base, u = g.u, n = g.n, K = g.k;
    const at = (s, z, o = 0) => [b[0] + u[0] * s + n[0] * o, b[1] + u[1] * s + n[1] * o, z];
    const col = (c, al = a) => [c[0], c[1], c[2], al];
    const poly = (c, ...pts) => out.push({ kind: 'poly', pts, color: col(c) });
    const line = (c, w, p0, p1) => out.push({ kind: 'line', pts: [p0, p1], color: col(c), width: w, glow: 0, closed: false });
    const neon = (c, w, loop, closed = true) => out.push({ kind: 'line', pts: loop, color: col(state === NEXT ? C.cyan : state === PASSED ? C.green : c), width: w,
      glow: state === NEXT ? 1.4 : state === PASSED ? 0.4 : 1, closed });
    const shadow = (rx, ry) => out.push({ kind: 'shadow', pts: [...Array(28)].map((_, i) => at(rx * Math.cos(i / 28 * 2 * Math.PI), 0.002, ry * Math.sin(i / 28 * 2 * Math.PI))), color: [0, 0, 0, 0.28 * a] });
    const band = (zc, outer, inner, p, off, segs, colour, alongU = true) => {
      const P = (r, t) => { const q = superellipse(r, p, t); return alongU ? at(q[0], zc + q[1], off) : at(off, zc + q[1], q[0]); };
      const o = [], i = [];
      for (let k = 0; k <= segs; k++) { const t = 2 * Math.PI * k / segs; o.push(P(outer, t)); i.push(P(inner, t)); }
      for (let k = 0; k < segs; k++) poly(colour(k, segs), o[k], o[k + 1], i[k + 1], i[k]);
      for (let k = 0; k < segs; k++) { line(C.black, 0.005 * K, o[k], o[k + 1]); line(C.black, 0.005 * K, i[k], i[k + 1]); }
      if (state === NEXT) out.push({ kind: 'line', pts: [...Array(segs)].map((_, k) => P(outer + 0.012 * K, 2 * Math.PI * k / segs)), color: [...C.cyan, 1], width: 0.012 * K, glow: 1.4, closed: true });
    };
    const near = (d, list, w) => list.some(c => Math.abs(d - c) < w);
    const racing = (k, nn) => near((k + 0.5) / nn * 360, [0, 90, 180, 270, 360], 18) ? C.red : C.white;
    const stripes = (k, nn) => near((k + 0.5) / nn * 360, [45, 135, 225, 315], 20) ? C.red : C.white;
    const led = (outline, zc, c, stand) => {
      let bottom = Infinity, half = 0;
      const loop = outline.map(([s, z]) => { bottom = Math.min(bottom, zc + z); half = Math.max(half, Math.abs(s)); return at(s, zc + z); });
      if (stand) {
        shadow(half * 1.05, 0.08 * K);
        poly(C.black, at(-0.08 * K, 0.003 * K, -0.05 * K), at(0.08 * K, 0.003 * K, -0.05 * K), at(0.08 * K, 0.04 * K, 0.05 * K), at(-0.08 * K, 0.04 * K, 0.05 * K));
        if (bottom > 0.05 * K) line(C.dark, 0.014 * K, at(0, 0.04 * K), at(0, bottom));
      }
      neon(c, 0.03 * K, loop);
    };
    const R = g.size / 2, zc = g.zc;
    switch (g.type) {
      case 'ring':
        shadow(R + 0.07 * K, 0.06 * K);
        for (const s of [-1, 1]) {
          line(C.dark, 0.012 * K, at(s * (R + 0.015 * K), 0), at(s * (R + 0.015 * K), zc + 0.12 * K));
          line(C.dark, 0.01 * K, at(s * (R + 0.015 * K), 0.005 * K, -0.08 * K), at(s * (R + 0.015 * K), 0.005 * K, 0.08 * K));
          poly(C.black, at(s * R, zc - 0.12 * K), at(s * (R + 0.03 * K), zc - 0.12 * K), at(s * (R + 0.03 * K), zc + 0.12 * K), at(s * R, zc + 0.12 * K));
        }
        band(zc, R, R - 0.06 * K, 2, 0, 48, racing); break;
      case 'small':
        shadow(R + 0.03 * K, 0.05 * K);
        poly(C.black, at(-0.07 * K, 0.003 * K, -0.04 * K), at(0.07 * K, 0.003 * K, -0.04 * K), at(0.07 * K, 0.04 * K, 0.04 * K), at(-0.07 * K, 0.04 * K, 0.04 * K));
        if (zc - R > 0.04 * K) line(C.dark, 0.012 * K, at(0, 0), at(0, zc - R));
        band(zc, R, R - 0.03 * K, 2, 0, 36, k => k % 2 ? C.white : C.red); break;
      case 'cube':
        shadow(R + 0.1 * K, R + 0.1 * K);
        for (const sx of [-1, 1]) for (const sy of [-1, 1]) line(C.dark, 0.01 * K, at(sx * R, 0, sy * R), at(sx * R, zc + 0.2 * K, sy * R));
        for (const off of [-R, R]) { band(zc, R, R - 0.055 * K, 4, off, 40, stripes); band(zc, R, R - 0.055 * K, 4, off, 40, stripes, false); }
        break;
      case 'double': {
        led(hexagon(g.hexR), zc, C.magenta, true);
        const top = zc + g.hexR * 0.87;
        line(C.black, 0.012 * K, at(-0.06 * K, top - 0.02 * K), at(-0.06 * K, top + 0.05 * K)); line(C.black, 0.012 * K, at(0.06 * K, top - 0.02 * K), at(0.06 * K, top + 0.05 * K));
        led(roundRect(g.size, g.size), g.zcTop, C.violet, false); break;
      }
      case 'flag': {
        line(C.dark, 0.01 * K, at(-0.12 * K, 0.005 * K), at(0.12 * K, 0.005 * K)); line(C.dark, 0.01 * K, at(0, 0.005 * K, -0.12 * K), at(0, 0.005 * K, 0.12 * K));
        line(C.dark, 0.011 * K, at(0, 0), at(0, zc));
        poly(C.red, at(0, zc), ...[...Array(11)].map((_, k) => at(-(0.16 * K * Math.sin(Math.PI * k / 10) + 0.02 * K * k / 10), zc - 0.5 * K * k / 10)));
        poly(C.white, at(0, zc - 0.06 * K), at(-0.11 * K, zc - 0.16 * K), at(-0.11 * K, zc - 0.3 * K), at(0, zc - 0.36 * K));
        const r = Math.min(0.5 * K, g.size * 0.4), c = state === NEXT ? C.cyan : C.gold;
        for (let k = 0; k < 14; k++) {
          const t0 = (-100 + k * 20) * Math.PI / 180, t1 = t0 + 11 * Math.PI / 180;
          out.push({ kind: 'line', pts: [at(r * Math.cos(t0), 0.004, r * Math.sin(t0)), at(r * Math.cos(t1), 0.004, r * Math.sin(t1))], color: col(c), width: 0.012, glow: state === NEXT ? 1.4 : 0.8, closed: false });
        }
        break;
      }
      case 'hex': led(hexagon(R), zc, C.amber, true); break;
      case 'square': led(roundRect(g.size, g.size), zc, C.ice, true); break;
      default: led(roundRect(g.w, g.h), zc, C.ice, true);
    }
    return out;
  }

  // ---------- racing line: closed Catmull-Rom through the course's line (or the gates), a dot every 12 cm ----------
  class Track {
    constructor(course) {
      let way = (course.data.line || []).map(p => mul(p, course.scale));
      if (way.length < 3) way = course.gates.map(g => g.centre ? g.centre() : g.c);
      const dense = [], n = way.length;
      for (let i = 0; i < n && n >= 2; i++) {
        const [p0, p1, p2, p3] = [way[(i + n - 1) % n], way[i], way[(i + 1) % n], way[(i + 2) % n]];
        for (let k = 0; k < 24; k++) {
          const s = k / 24;
          dense.push([0, 1, 2].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * s + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * s * s + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * s ** 3)));
        }
      }
      this.pts = []; this.length = 0; let carry = 0;
      for (let i = 0; i < dense.length; i++) {
        const a = dense[i], b = dense[(i + 1) % dense.length], d = norm(sub(b, a));
        let s = carry; while (s < d) { this.pts.push(add(a, mul(sub(b, a), s / d))); s += 0.12; }
        carry = s - d; this.length += d;
      }
      this.gateAt = course.gates.map(g => {
        const c = g.typed ? g.centre() : g.c; let best = Infinity, bi = 0;
        this.pts.forEach((p, i) => { const d = (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2; if (d < best) { best = d; bi = i; } });
        return bi;
      });
    }
    onLeg(i, from, to) {
      if (!this.pts.length || from < 0 || to < 0) return false;
      const a = this.gateAt[from], b = this.gateAt[to];
      if (a === b) return false;
      return a < b ? i >= a && i <= b : i >= a || i <= b;
    }
  }

  // ---------- the lap game (same rules as the app): practice, or a race of N laps with a 3-2-1 countdown ----------
  const READY_S = 1, COUNTDOWN_S = 3, RESULT_S = 10, TOAST_S = 2.5;
  class Game {
    constructor(course, raceLaps = 0) {
      this.course = course; this.raceLaps = raceLaps; this.phase = raceLaps > 0 ? 'waiting' : 'practice';
      this.started = false; this.lap = 0; this.laps = []; this.raceTimes = []; this.best = NaN; this.last = NaN; this.delta = NaN;
      this.trackedSince = -1; this.status = 'lost'; this.toast = null; this.toastT = -9;
    }
    say(m, good, now) { this.toast = m; this.toastGood = good; this.toastT = now; }
    nextGate() {
      const g = this.course.gates; if (!this.started) return 0;
      for (let i = 1; i < g.length; i++) if (!g[i].passed) return i;
      return 0;
    }
    // status: tracker status; pos: camera position or null
    update(status, pos, now) {
      if (status === 'tracking' && this.status !== 'tracking' && this.trackedSince < 0) this.trackedSince = now;
      if (status === 'lost') this.trackedSince = -1;
      this.status = status;
      this.tick(now);
      if (status === 'tracking' && pos) this.fly(pos, now);
    }
    tick(now) {
      if (this.phase === 'waiting' && this.status === 'tracking' && this.trackedSince >= 0 && now - this.trackedSince >= READY_S) { this.phase = 'countdown'; this.countStart = now; }
      else if (this.phase === 'countdown' && now - this.countStart >= COUNTDOWN_S) { this.phase = 'racing'; this.goTime = now; this.raceTimes = []; this.say('GO!', true, now); }
      else if (this.phase === 'finished' && now - this.finishTime >= RESULT_S) {
        this.course.restart(); this.started = false; this.lap = 0; this.phase = 'waiting';
        this.trackedSince = this.status === 'tracking' ? now - READY_S : -1;
      }
    }
    fly(cam, now) {
      let g = this.course.gates;
      if (!g.length) return;
      const hit = g.map(x => x.crossed(cam));              // every gate follows the camera: close gates still see it
      if (this.phase === 'waiting' || this.phase === 'finished') return;
      if (this.phase === 'countdown') {
        if (hit[0]) { this.countStart = now; this.say('FALSE START', false, now); }
        return;
      }
      const target = this.nextGate();
      if (!hit[target]) return;
      g[target].passed = true;
      if (!this.started) {
        this.started = true; this.lap = 1; this.lapStart = now;
        if (this.phase === 'practice') this.say('GO!', true, now); else if (this.raceLaps === 1) this.say('FINAL LAP', true, now);
      } else if (target === 0) {
        this.last = now - this.lapStart; this.delta = isNaN(this.best) ? NaN : this.last - this.best;
        const pb = isNaN(this.best) || this.last < this.best; if (pb) this.best = this.last;
        this.laps.push(this.last);
        this.course.restart(); g = this.course.gates; g[0].passed = true;
        if (this.phase === 'racing') {
          this.raceTimes.push(this.last);
          if (this.raceTimes.length >= this.raceLaps) {
            this.phase = 'finished'; this.finishTime = now; this.total = now - this.goTime; this.started = false; this.say('FINISH', true, now); return;
          }
          this.lap++; this.lapStart = now;
          this.say(this.lap === this.raceLaps ? 'FINAL LAP' : pb ? 'BEST LAP' : 'LAP', pb || this.lap === this.raceLaps, now); return;
        }
        this.lap++; this.lapStart = now; this.say(pb ? 'BEST LAP' : 'LAP', pb, now);
      }
    }
    restart(now) {
      this.course.restart(); this.laps = []; this.raceTimes = []; this.started = false; this.lap = 0; this.best = this.last = this.delta = NaN;
      if (this.raceLaps > 0) { this.phase = 'waiting'; this.trackedSince = this.status === 'tracking' ? now : -1; }
      this.say('RESTART', true, now);
    }
    snapshot(now) {
      this.tick(now);
      const g = this.course.gates;
      return { status: this.status, phase: this.phase, raceLaps: this.raceLaps, passed: g.map(x => x.passed), gatesDone: g.filter(x => x.passed).length,
        next: this.nextGate(), started: this.started, lap: this.lap, lapTime: this.started ? now - this.lapStart : 0, best: this.best, last: this.last,
        delta: this.delta, raceTime: this.phase === 'racing' ? now - this.goTime : this.phase === 'finished' ? this.total : 0,
        countdown: this.phase === 'countdown' ? Math.ceil(COUNTDOWN_S - (now - this.countStart)) : 0, lapTimes: this.raceTimes.slice(),
        resultLeft: this.phase === 'finished' ? Math.max(0, RESULT_S - (now - this.finishTime)) : 0,
        toast: this.toast && now - this.toastT < TOAST_S ? this.toast : null, toastGood: this.toastGood };
    }
  }

  class Course {
    constructor(data, scale = 1) {
      this.data = JSON.parse(JSON.stringify(data)); this.scale = scale;
      this.markers = {}; for (const m of this.data.markers) this.markers[m.id] = markerCorners(m, scale);
      this.gates = this.data.gates.map(g => new Gate(g, scale));
    }
    toJSON() { return Object.assign({}, this.data, { gates: this.gates.map(g => g.spec) }); }
    restart() { this.gates = this.gates.map(g => new Gate(g.spec, this.scale)); }
  }

  // ---------- pose ----------
  function homography(src, dst) {                     // 2D points, >= 4, DLT with h33 = 1
    const A = [], b = [];
    for (let i = 0; i < src.length; i++) {
      const [x, y] = src[i], [u, v] = dst[i];
      A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
      A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
    }
    const At = A[0].map((_, j) => A.map(r => r[j]));
    const h = solve(At.map(r => At.map(c => dot(r, c))), At.map(r => dot(r, b)));
    return h && [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]];
  }
  function poseFromMarker(m, normPts) {               // marker local square -> normalized image
    const s = m.s, H = homography([[-s, s], [s, s], [s, -s], [-s, -s]], normPts);
    if (!H) return null;
    const h1 = [H[0][0], H[1][0], H[2][0]], h2 = [H[0][1], H[1][1], H[2][1]], h3 = [H[0][2], H[1][2], H[2][2]];
    let l = 2 / (norm(h1) + norm(h2));
    if (h3[2] * l < 0) l = -l;                          // marker in front of the camera
    const r1 = mul(h1, l), r2 = mul(h2, l), Rm = orthonormal(tr([r1, r2, cross(r1, r2)]));
    return { Rm, tm: mul(h3, l) };                      // marker -> camera
  }
  function reprojError(R, t, obj, img) {              // normalized-plane RMS
    let s = 0;
    for (let i = 0; i < obj.length; i++) {
      const p = add(mv(R, obj[i]), t); if (p[2] <= 1e-6) return Infinity;
      s += (p[0] / p[2] - img[i][0]) ** 2 + (p[1] / p[2] - img[i][1]) ** 2;
    }
    return Math.sqrt(s / obj.length);
  }
  function refine(R, t, obj, img, iters = 12) {        // Levenberg-Marquardt on rvec, t
    let x = rvecOf(R).concat(t), lam = 1e-3;
    const res = x => {
      const Rx = rodrigues(x.slice(0, 3)), tx = x.slice(3), r = [];
      for (let i = 0; i < obj.length; i++) {
        const p = add(mv(Rx, obj[i]), tx);
        r.push(p[0] / p[2] - img[i][0], p[1] / p[2] - img[i][1]);
      }
      return r;
    };
    let r = res(x), e = dot(r, r);
    for (let it = 0; it < iters; it++) {
      const J = r.map(() => []);
      for (let k = 0; k < 6; k++) {
        const d = x.slice(); d[k] += 1e-6; const rk = res(d);
        for (let i = 0; i < r.length; i++) J[i][k] = (rk[i] - r[i]) / 1e-6;
      }
      const JtJ = [0, 1, 2, 3, 4, 5].map(a => [0, 1, 2, 3, 4, 5].map(b => J.reduce((s, row) => s + row[a] * row[b], 0)));
      const Jtr = [0, 1, 2, 3, 4, 5].map(a => J.reduce((s, row, i) => s + row[a] * r[i], 0));
      let improved = false;
      for (let tries = 0; tries < 6 && !improved; tries++) {
        const A = JtJ.map((row, i) => row.map((v, j) => v + (i === j ? lam * (v + 1e-9) : 0)));
        const dx = solve(A, Jtr.map(v => -v)); if (!dx) break;
        const xn = add(x, dx), rn = res(xn), en = dot(rn, rn);
        if (en < e) { x = xn; r = rn; e = en; lam = Math.max(lam / 10, 1e-9); improved = true; } else lam *= 10;
      }
      if (!improved) break;
    }
    return { R: rodrigues(x.slice(0, 3)), t: x.slice(3) };
  }
  function quatOf(R) {
    const T = R[0][0] + R[1][1] + R[2][2];
    let q;
    if (T > 0) { const s = Math.sqrt(T + 1) * 2; q = [0.25 * s, (R[2][1] - R[1][2]) / s, (R[0][2] - R[2][0]) / s, (R[1][0] - R[0][1]) / s]; }
    else {
      const i = [0, 1, 2].reduce((a, b) => R[b][b] > R[a][a] ? b : a, 0), j = (i + 1) % 3, k = (i + 2) % 3;
      const s = Math.sqrt(1 + R[i][i] - R[j][j] - R[k][k]) * 2; q = [0, 0, 0, 0];
      q[0] = (R[k][j] - R[j][k]) / s; q[1 + i] = 0.25 * s; q[1 + j] = (R[j][i] + R[i][j]) / s; q[1 + k] = (R[k][i] + R[i][k]) / s;
    }
    return mul(q, 1 / norm(q));
  }
  function rotOfQuat([w, x, y, z]) {
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]];
  }

  const POSE_HOLD = 0.4, MAX_ERR_PX = 8, SMOOTH = 0.45;

  class Tracker {
    constructor(course, cam) { this.course = course; this.cam = cam; this.pose = null; this.poseT = 0; this.seen = []; this.err = 0; this.vel = [0, 0, 0]; this.meas = null; }
    // detections: [{id, corners: [[u,v] x4]}] in camera pixels (TL, TR, BR, BL)
    update(detections, now) {
      const obj = [], img = [], frames = []; this.seen = [];
      for (const d of detections) {
        const m = this.course.data.markers.find(mm => mm.id === d.id); if (!m) continue;
        const n = d.corners.map(([u, v]) => undistortPx(this.cam, u, v));
        this.seen.push(d.id);
        frames.push({ f: markerFrame(m, this.course.scale), n, area: Math.abs(polyArea(d.corners)) });
        obj.push(...this.course.markers[d.id]); img.push(...n);
      }
      if (frames.length) {
        frames.sort((a, b) => b.area - a.area);
        let best = null;
        for (const fr of frames.slice(0, 3)) {          // seed from the biggest markers
          const p = poseFromMarker(fr.f, fr.n); if (!p) continue;
          const M = tr([fr.f.ux, fr.f.uy, fr.f.uz]);    // world -> marker local rows
          const R = mm(p.Rm, M), t = sub(p.tm, mv(R, fr.f.c));
          const r = refine(R, t, obj, img), e = reprojError(r.R, r.t, obj, img);
          if (!best || e < best.e) best = { R: r.R, t: r.t, e };
        }
        if (this.pose) {                                // also try the last pose as a seed
          const r = refine(this.pose.R, this.pose.t, obj, img), e = reprojError(r.R, r.t, obj, img);
          if (best && e < best.e * 0.9) best = { R: r.R, t: r.t, e };
        }
        const errPx = best ? best.e * this.cam.fx : Infinity;
        if (best && errPx < MAX_ERR_PX) {
          this.err = errPx;
          this.pose = this.smooth(best.R, best.t, now);
          const c = this.position();                      // velocity for short gaps (fast drone, blur)
          if (this.meas && now - this.meas.t > 1e-3 && now - this.meas.t < POSE_HOLD) {
            const v = mul(sub(c, this.meas.c), 1 / (now - this.meas.t));
            this.vel = add(mul(this.vel, 0.5), mul(v, 0.5));
          } else this.vel = [0, 0, 0];
          this.meas = { c, t: now }; this.poseT = now;
          return 'tracking';
        }
      }
      if (this.pose && now - this.poseT < POSE_HOLD) {   // predict: keep moving at the last speed
        const R = this.pose.R, c = add(this.meas.c, mul(this.vel, now - this.meas.t));
        this.pose = { R, t: mul(mv(R, c), -1) };
        return 'holding';
      }
      this.pose = null; this.meas = null; this.vel = [0, 0, 0]; return 'lost';
    }
    smooth(R, t, now) {
      if (!this.pose || now - this.poseT > POSE_HOLD) return { R, t };
      const { R: R0, t: t0 } = this.pose;
      const cn = mul(mv(tr(R), t), -1), co = mul(mv(tr(R0), t0), -1);
      const a = Math.min(1, SMOOTH + 2 * norm(sub(cn, co)) / Math.max(norm(co), 1e-6));
      let q0 = quatOf(R0), q1 = quatOf(R); if (dot(q0, q1) < 0) q1 = mul(q1, -1);
      const q = add(mul(q0, 1 - a), mul(q1, a)), Rs = rotOfQuat(mul(q, 1 / norm(q)));
      const c = add(mul(co, 1 - a), mul(cn, a));
      return { R: Rs, t: mul(mv(Rs, c), -1) };
    }
    position() { const { R, t } = this.pose; return mul(mv(tr(R), t), -1); }
    project(X) { return projectPx(this.cam, this.pose.R, this.pose.t, X); }
    projectPoly(Xs, near = 0.02) {                       // clip against the near plane, then project
      const { R, t } = this.pose, P = Xs.map(X => add(mv(R, X), t)), out = [];
      for (let i = 0; i < P.length; i++) {
        const a = P[i], b = P[(i + 1) % P.length], ain = a[2] >= near, bin = b[2] >= near;
        if (ain) out.push(a);
        if (ain !== bin) { const k = (near - a[2]) / (b[2] - a[2]); out.push(add(a, mul(sub(b, a), k))); }
      }
      if (out.length < 3) return null;
      return out.map(p => { const [x, y] = distort(this.cam, p[0] / p[2], p[1] / p[2]); return [this.cam.fx * x + this.cam.cx, this.cam.fy * y + this.cam.cy]; });
    }
    lookPoint(maxDist) {
      const { R } = this.pose, c = this.position(), f = mv(tr(R), [0, 0, 1]);
      const d = f[2] < -0.05 ? Math.min(-c[2] / f[2], maxDist) : 0.6 * this.course.scale;
      const p = add(c, mul(f, d)), flat = [f[0], f[1]], L = Math.hypot(...flat) || 1;
      return { p: [p[0], p[1]], fwd: [flat[0] / L, flat[1] / L] };
    }
  }
  function polyArea(p) { let s = 0; for (let i = 0; i < p.length; i++) { const [a, b] = p[i], [c, d] = p[(i + 1) % p.length]; s += a * d - b * c; } return s / 2; }

  // ---------- session: play + edit ----------
  class Session {
    constructor(course, tracker, raceLaps = 0) {
      this.course = course; this.tracker = tracker; this.edit = false; this.sel = course.gates.length - 1; this.msg = ''; this.msgT = -9;
      this.game = new Game(course, raceLaps);
    }
    get laps() { return this.game.laps; }
    nextGate() { return this.game.nextGate(); }
    say(m, now) { this.msg = m; this.msgT = now; }
    step(detections, now) {
      const status = this.tracker.update(detections, now);
      if (!this.edit) this.game.update(status, this.tracker.pose ? this.tracker.position() : null, now);
      return status;
    }
    restart(now) { this.game.restart(now); }
    key(k, now) {
      const gates = this.course.gates, sc = this.course.scale;
      if (k === 'e') { this.edit = !this.edit; this.restart(now); return; }
      if (k === 'r') { this.restart(now); return; }
      if (!this.edit) return;
      const g = this.sel !== null && gates[this.sel] ? gates[this.sel].spec : null;
      if (k === 'g') {
        if (!this.tracker.pose) { this.say('No marker in view, cannot place a gate', now); return; }
        const { p, fwd } = this.tracker.lookPoint(5 * sc);
        const size = gates.length ? gates[gates.length - 1].spec.w : 0.16;
        gates.push(new Gate({ pos: [+(p[0] / sc).toFixed(3), +(p[1] / sc).toFixed(3)], yaw: Math.round(Math.atan2(-fwd[0], fwd[1]) * 180 / Math.PI), w: size, h: size }, sc));
        this.sel = gates.length - 1; this.say('Gate ' + gates.length + ' added', now); return;
      }
      if (k === 'n' && gates.length) { this.sel = this.sel === null ? 0 : (this.sel + 1) % gates.length; return; }
      if (!g) return;
      if (k === '[' || k === ']') g.yaw = ((g.yaw || 0) + (k === ']' ? 15 : -15) + 360) % 360;
      else if ('ikjl'.includes(k)) {
        const a = (g.yaw || 0) * Math.PI / 180, f = [-Math.sin(a), Math.cos(a)], r = [Math.cos(a), Math.sin(a)];
        const d = { i: f, k: mul(f, -1), l: r, j: mul(r, -1) }[k];
        g.pos = [+(g.pos[0] + d[0] * 0.05).toFixed(3), +(g.pos[1] + d[1] * 0.05).toFixed(3)];
      } else if (k === 'u' || k === 'o') {
        const d = k === 'o' ? 0.05 : -0.05;
        if (GATE_DEF[g.type]) g.zc = +Math.max(0, (g.zc !== undefined ? g.zc : GATE_DEF[g.type][1]) + d).toFixed(3);
        else g.z0 = +Math.max(0, (g.z0 || 0) + d).toFixed(3);
      } else if (k === '-' || k === '=') {
        const f = k === '=' ? 1.15 : 1 / 1.15;
        if (GATE_DEF[g.type]) g.size = +((g.size || GATE_DEF[g.type][0]) * f).toFixed(3);
        g.w = +((g.w || 0.16) * f).toFixed(3); g.h = +((g.h || 0.16) * f).toFixed(3);
      }
      else if (k === 'x') { gates.splice(this.sel, 1); this.sel = gates.length ? Math.min(this.sel, gates.length - 1) : null; }
    }
  }

  const api = { BUILTIN, Course, Gate, Tracker, Session, Game, Track, gatePieces, GATE_DEF, UPCOMING, NEXT, PASSED, camera, markerCorners, projectPx, distort, rodrigues, rvecOf, homography };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ARCore = api;
})(this);
