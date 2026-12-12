// Model loader (module worker): fetch with byte progress, inflate, meshopt-decode, dequantise, normals.
// Nothing heavy runs on the page's main thread. One job at a time; "abort" cancels the fetch and drops buffers.
import { MeshoptDecoder } from './lib/meshopt_decoder.mjs';

let job = null; // { id, ac }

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
    if (job && job.id === m.id) { job.ac.abort(); job = null; }
  } else if (m.type === 'load') {
    if (job) job.ac.abort();
    load(m);
  }
};

async function load({ id, url, size }) {
  const ac = new AbortController();
  job = { id, ac };
  try {
    const r = await fetch(url, { signal: ac.signal });
    if (!r.ok) throw new Error(`${r.status} ${url}`);
    const total = +r.headers.get('content-length') || size || 0;
    let comp;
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
        if (now - last > 30) { last = now; self.postMessage({ type: 'progress', id, loaded: got, total }); }
      }
      comp = new Uint8Array(got);
      let o = 0;
      for (const p of parts) { comp.set(p, o); o += p.length; }
      parts.length = 0;
    } else {
      comp = new Uint8Array(await r.arrayBuffer());
    }
    self.postMessage({ type: 'progress', id, loaded: comp.length, total: comp.length });
    if (ac.signal.aborted) return;
    const raw = await inflate(comp);
    comp = null;
    if (ac.signal.aborted) return;
    await MeshoptDecoder.ready;
    const out = parse(raw);
    if (ac.signal.aborted) return;
    out.type = 'mesh';
    out.id = id;
    self.postMessage(out, [out.pos.buffer, out.nrm.buffer, out.pidx.buffer, out.index.buffer, out.pal.buffer]);
  } catch (err) {
    if (err && err.name === 'AbortError') return;
    self.postMessage({ type: 'error', id, msg: String(err && err.message || err) });
  } finally {
    if (job && job.id === id) job = null;
  }
}

function parse(raw) {
  const dv = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
  if (raw[0] !== 77 || raw[1] !== 87 || raw[2] !== 49) throw new Error('not a mesh file');
  const hl = dv.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(raw.subarray(8, 8 + hl)));
  let o = 8 + hl;
  const { nv, nt, K, S, lo, hi, step } = head;
  const pal = raw.slice(o, o + K * S * 4);
  o += K * S * 4;
  const vb = new Uint8Array(nv * 8);
  MeshoptDecoder.decodeVertexBuffer(vb, nv, 8, raw.subarray(o, o + head.vb));
  o += head.vb;
  const ib32 = new Uint8Array(nt * 3 * 4);
  MeshoptDecoder.decodeIndexBuffer(ib32, nt * 3, 4, raw.subarray(o, o + head.ib));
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
  return { nv, nt, K, S, mats: head.mats, size, pos, nrm, pidx, index, pal };
}
