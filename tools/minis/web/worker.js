// Loader (module worker): nothing heavy runs on the page's main thread.
//   mesh: fetch with byte progress, inflate, meshopt-decode, dequantise, normals, paint for a colour scheme
//   encode: a baked impostor atlas (premultiplied pixels, GL row order) to a WebP blob for the page's cache
//   paint: repaint the current mesh in another scheme (the worker keeps its palette data, the page keeps nothing)
// Jobs of one kind replace each other; "abort" cancels a fetch and drops its buffers.
let meshoptReady = null;
let held = null; // the shown mesh's palette data: {id, pidx, pal, index, S, mats, nv, nt}
const jobs = { mesh: null };

const rawOK = (() => {
  try { new DecompressionStream('deflate-raw'); return true; } catch (e) { return false; }
})();

async function inflate(u8) {
  if (rawOK) {
    const s = new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(s).arrayBuffer());
  }
  const { inflateSync } = await import('./lib/inflate.mjs'); // older browsers: fflate's inflate
  return inflateSync(u8);
}

self.onmessage = (e) => {
  const m = e.data;
  if (m.type === 'abort') {
    for (const k of ['mesh']) if (jobs[k] && (m.id == null || jobs[k].id === m.id)) { jobs[k].ac.abort(); jobs[k] = null; }
    if (m.drop || (held && held.id === m.id)) held = null;
  } else if (m.type === 'mesh') {
    if (jobs.mesh) jobs.mesh.ac.abort();
    held = null;
    loadMesh(m);
  } else if (m.type === 'encode') { // a baked atlas -> WebP blob for the cache, off the page's thread
    if (typeof OffscreenCanvas === 'undefined') return;
    const px = new Uint8ClampedArray(m.buf);
    for (let i = 3; i < px.length; i += 4) { // stored straight (WebP), loaded back premultiplied
      const a = px[i];
      if (a && a < 255) { const s = 255 / a; px[i - 3] *= s; px[i - 2] *= s; px[i - 1] *= s; }
    }
    const oc = new OffscreenCanvas(m.w, m.h);
    oc.getContext('2d').putImageData(new ImageData(px, m.w, m.h), 0, 0); // (rows stay bottom-up: GL's order)
    oc.convertToBlob({ type: 'image/webp', quality: 0.9 })
      .then((blob) => self.postMessage({ type: 'encoded', key: m.key, blob, meta: m.meta }), () => {})
      .finally(() => { oc.width = oc.height = 0; });
  } else if (m.type === 'paint') {
    if (!held || held.id !== m.id) return;
    const p = paint(held, m.k);
    self.postMessage({ type: 'paint', id: m.id, k: m.k, ...p }, [p.col.buffer, p.props.buffer, p.idx.buffer]);
  }
};

async function fetchBytes(kind, id, url, size) {
  const ac = new AbortController();
  jobs[kind] = { id, ac };
  const r = await fetch(url, { signal: ac.signal });
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  const total = +r.headers.get('content-length') || size || 0;
  let out;
  if (r.body && r.body.getReader) {
    const reader = r.body.getReader();
    const parts = [];
    let got = 0, last = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      parts.push(value);
      got += value.length;
      const now = performance.now();
      if (now - last > 40) { last = now; self.postMessage({ type: 'progress', kind, id, loaded: got, total }); }
    }
    out = new Uint8Array(got);
    let o = 0;
    for (const p of parts) { out.set(p, o); o += p.length; }
    parts.length = 0;
  } else {
    out = new Uint8Array(await r.arrayBuffer());
  }
  self.postMessage({ type: 'progress', kind, id, loaded: out.length, total: out.length });
  return [out, ac];
}

async function loadMesh({ id, url, size, k, mats: matTable }) {
  try {
    let [comp, ac] = await fetchBytes('mesh', id, url, size);
    if (ac.signal.aborted) return;
    let raw = await inflate(comp);
    comp = null;
    if (ac.signal.aborted) return;
    if (!meshoptReady) meshoptReady = import('./lib/meshopt_decoder.mjs').then((m) => m.MeshoptDecoder.ready.then(() => m.MeshoptDecoder));
    const dec = await meshoptReady;
    const d = parse(raw, dec);
    raw = null;
    if (ac.signal.aborted) return;
    d.id = id;
    d.table = matTable;
    held = d;
    const p = paint(d, k < d.S ? k : 0);
    const msg = { type: 'mesh', id, nv: d.nv, nt: d.nt, nb: d.nb, S: d.S, size: d.size, pos: d.pos, nrm: d.nrm,
      k: p.k, col: p.col, props: p.props, idx: p.idx, groups: p.groups, idx32: p.idx instanceof Uint32Array,
      meta: impMeta(d) };
    d.pos = d.nrm = null; // handed over: only the palette data stays here, for repaints
    self.postMessage(msg, [msg.pos.buffer, msg.nrm.buffer, p.col.buffer, p.props.buffer, p.idx.buffer]);
  } catch (err) {
    if (err && err.name === 'AbortError') return;
    self.postMessage({ type: 'error', kind: 'mesh', id, msg: String(err && err.message || err) });
  } finally {
    if (jobs.mesh && jobs.mesh.id === id) jobs.mesh = null;
  }
}

function parse(raw, dec) {
  const dv = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
  if (raw[0] !== 77 || raw[1] !== 87 || raw[2] !== 49) throw new Error('not a mesh file');
  const hl = dv.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(raw.subarray(8, 8 + hl)));
  let o = 8 + hl;
  const { nv, nt, K, S, lo, hi, step } = head;
  const nb = head.nb || 0; // base triangles, first
  const pal = raw.slice(o, o + K * S * 4);
  o += K * S * 4;
  const vb = new Uint8Array(nv * 8);
  dec.decodeVertexBuffer(vb, nv, 8, raw.subarray(o, o + head.vb));
  o += head.vb;
  const ib32 = new Uint8Array(nt * 3 * 4);
  dec.decodeIndexBuffer(ib32, nt * 3, 4, raw.subarray(o, o + head.ib));
  const q = new Uint16Array(vb.buffer);
  // model frame: Z up, centred on its footprint, standing on z = 0
  const cx = (lo[0] + hi[0]) / 2, cy = (lo[1] + hi[1]) / 2;
  const ox = lo[0] - cx, oy = lo[1] - cy;
  const pos = new Float32Array(nv * 3);
  const pidx = K <= 256 ? new Uint8Array(nv) : new Uint16Array(nv);
  for (let i = 0; i < nv; i++) {
    pos[3 * i] = ox + q[4 * i] * step;
    pos[3 * i + 1] = oy + q[4 * i + 1] * step;
    pos[3 * i + 2] = q[4 * i + 2] * step;
    pidx[i] = q[4 * i + 3];
  }
  const i32 = new Uint32Array(ib32.buffer);
  const index = nv < 65536 ? new Uint16Array(i32) : i32;
  // smooth vertex normals, area weighted (as the Python viewer's compute_normals)
  const nrm = new Float32Array(nv * 3);
  for (let t = 0; t < nt * 3; t += 3) {
    const a = 3 * index[t], b = 3 * index[t + 1], c = 3 * index[t + 2];
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
    const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    nrm[a] += nx; nrm[a + 1] += ny; nrm[a + 2] += nz;
    nrm[b] += nx; nrm[b + 1] += ny; nrm[b + 2] += nz;
    nrm[c] += nx; nrm[c + 1] += ny; nrm[c + 2] += nz;
  }
  for (let i = 0; i < nv * 3; i += 3) {
    const l = Math.hypot(nrm[i], nrm[i + 1], nrm[i + 2]) || 1;
    nrm[i] /= l; nrm[i + 1] /= l; nrm[i + 2] /= l;
  }
  const size = [hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]];
  // where the model's own frame (impostors.py's: base centre at x = y = 0, base top at z = 3) sits in this one
  const off = [-cx, -cy, -lo[2]];
  return { nv, nt, nb, K, S, mats: head.mats, size, pos, nrm, pidx, index, pal, off };
}

// colours + material terms (ambient, diffuse, specular, power/128 as bytes) for scheme k. Base triangles stay before
// the figure's; within each, triangles whose corners are mostly clear go last (drawn translucent), the rest keep the
// file's bottom-to-top order. groups: [start, count, material (0 opaque, 1 clear)] in index units.
function paint(d, k) {
  const { nv, nt, nb, pidx, pal, S, mats, index: ix, table } = d;
  const col = new Uint8Array(nv * 3), props = new Uint8Array(nv * 4);
  const lut = mats.map((n) => table[n] || table.matte);
  const clearId = mats.indexOf('clear');
  const isClear = new Uint8Array(nv);
  for (let i = 0; i < nv; i++) {
    const e = (pidx[i] * S + k) * 4;
    col[3 * i] = pal[e]; col[3 * i + 1] = pal[e + 1]; col[3 * i + 2] = pal[e + 2];
    const mt = pal[e + 3], p = lut[mt] || lut[0];
    props[4 * i] = p[0] * 255; props[4 * i + 1] = p[1] * 255; props[4 * i + 2] = p[2] * 255;
    props[4 * i + 3] = Math.min(255, p[3] / 128 * 255);
    isClear[i] = mt === clearId ? 1 : 0;
  }
  const idx = new ix.constructor(nt * 3);
  const groups = [];
  let a = 0;
  for (const [t0, t1] of [[0, nb * 3], [nb * 3, nt * 3]]) {
    for (const clear of [0, 1]) {
      const s = a;
      for (let t = t0; t < t1; t += 3) {
        if ((isClear[ix[t]] + isClear[ix[t + 1]] + isClear[ix[t + 2]] >= 2 ? 1 : 0) !== clear) continue;
        idx[a++] = ix[t]; idx[a++] = ix[t + 1]; idx[a++] = ix[t + 2];
      }
      if (a > s) groups.push([s, a - s, clear]);
    }
  }
  return { k, col, props, idx, groups };
}

// ---------------------------------------------------------------- impostor layout (tools/minis/impostors.py)
const COLS = 16, ELEV_34 = 45, BASE_TOP = 3;
const unit = (v) => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
function viewDir(az, el) { // model -> camera; azimuth 0 looks at the front, from -Y
  const a = az * Math.PI / 180, e = el * Math.PI / 180;
  return [Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)];
}
function screenAxes(v, up) { // VTK's screen right / up for a camera at +v looking back along -v
  const r = unit(cross([-v[0], -v[1], -v[2]], up));
  return [r, unit(cross(v, r))];
}

// impostors.make()'s meta, in this mesh's frame: views (row, col, kind, dir, right, up, anchor_px, below), the
// shared centre C and half-extent S of the figure views, the anchor (centre of the base top), and the base planes
function impMeta(d) {
  const { pos, index: ix, nv, nt, nb, off } = d;
  const fig = new Uint8Array(nv), bas = new Uint8Array(nv);
  for (let t = 0; t < nb * 3; t++) bas[ix[t]] = 1;
  for (let t = nb * 3; t < nt * 3; t++) fig[ix[t]] = 1;
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < nv; i++) {
    if (!fig[i]) continue;
    for (let c = 0; c < 3; c++) { const x = pos[3 * i + c]; if (x < lo[c]) lo[c] = x; if (x > hi[c]) hi[c] = x; }
  }
  const C = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2];
  let r2 = 0;
  for (let i = 0; i < nv; i++) {
    if (!fig[i]) continue;
    const x = pos[3 * i] - C[0], y = pos[3 * i + 1] - C[1], z = pos[3 * i + 2] - C[2];
    r2 = Math.max(r2, x * x + y * y + z * z);
  }
  const S = Math.sqrt(r2) * 1.03;
  const hasBase = nb > 0;
  const A = [off[0], off[1], hasBase ? BASE_TOP + off[2] : lo[2]];
  const views = [];
  const add = (row, col, kind, v, [r, u]) => {
    let m = Infinity;
    for (let i = 0; i < nv; i++) {
      if (!fig[i]) continue;
      const p = (pos[3 * i] - A[0]) * u[0] + (pos[3 * i + 1] - A[1]) * u[1] + (pos[3 * i + 2] - A[2]) * u[2];
      if (p < m) m = p;
    }
    const AC = sub(A, C);
    views.push({ row, col, kind, dir: v, right: r, up: u, anchor_px: [dot(AC, r), dot(AC, u)], below: Math.max(0, -m) });
  };
  [['side', 0], ['34', ELEV_34]].forEach(([kind, el], row) => {
    for (let col = 0; col < COLS; col++) {
      const v = viewDir(col * 360 / COLS, el);
      add(row, col, kind, v, screenAxes(v, [0, 0, 1]));
    }
  });
  add(2, 0, 'top', [0, 0, 1], screenAxes([0, 0, 1], [0, 1, 0])); // model front (-Y) at the bottom of the picture
  let base = null;
  if (hasBase) {
    let sb = 0, bot = Infinity;
    for (let i = 0; i < nv; i++) {
      if (!bas[i]) continue;
      sb = Math.max(sb, Math.hypot(pos[3 * i] - off[0], pos[3 * i + 1] - off[1]));
      bot = Math.min(bot, pos[3 * i + 2]);
    }
    const top = BASE_TOP + off[2];
    const plane = (col, v, z) => {
      const [r, u] = screenAxes(v, [0, 1, 0]);
      return { row: 2, col, center: [off[0], off[1], z], right: r, up: u, facing: v };
    };
    base = { half: sb * 1.02, shot: [off[0], off[1], (top + bot) / 2], top: plane(1, [0, 0, 1], top),
      bottom: plane(2, [0, 0, -1], bot) };
  }
  return { center: C, anchor: A, half: S, views, base };
}
