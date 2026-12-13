// Minis web viewer: categories -> model grid -> 3D view. Hash routes: #/, #/cat/<category>, #/cat/<category>/<model>,
// #/search/<text>. One model in memory at a time; loading (fetch, inflate, decode, normals) runs in a worker.
// three.js (lib/three.min.js, ~550 KB) is imported only when the first model opens, so the browsing pages
// appear without waiting for it on a slow connection.
let T = null;

const $ = (s) => document.querySelector(s);
const page = $('#page'), crumbs = $('#crumbs'), search = $('#search'), bar = $('#bar');
const view = $('#view'), canvas = $('#gl'), vbar = $('#vbar');
const loadingEl = $('#loading'), loadTxt = $('#loadtxt'), msgEl = $('#msg');
const vname = $('#vname'), vsub = $('#vsub'), schemeBtn = $('#scheme');

// ---------------------------------------------------------------- materials (materials.py PHONG / OPACITY)
const PHONG = { // ambient, diffuse, specular, specular power
  matte: [0.2, 0.86, 0.0, 1], skin: [0.21, 0.86, 0.015, 3], leather: [0.12, 0.85, 0.3, 22],
  satin: [0.12, 0.85, 0.4, 30], gloss: [0.1, 0.8, 0.85, 90], metal: [0.14, 0.62, 1.0, 38],
  glow: [0.85, 0.45, 0.0, 1], clear: [0.2, 0.5, 0.9, 80],
};
const CLEAR_OPACITY = 0.35;

// ---------------------------------------------------------------- state
let index = null;           // {sections, imp, cats: [{name, models: [[name, label, mesh bytes, mesh hash, schemes]]}]}
const where = new Map();    // model name -> [category index, model index]
let scheme = +(sessionStorage.getItem('scheme') || 0); // 0 = original paint; carries over to the next models
let route = null;
let gridCleanup = null;
const scrollOf = new Map(); // category index -> scroll position, restored when coming back from a model

// ---------------------------------------------------------------- progress bars
function setBar(el, frac) {
  el.classList.toggle('done', frac >= 1);
  el.firstElementChild.style.width = `${Math.round(Math.min(1, Math.max(0, frac)) * 100)}%`;
}

async function fetchProgress(url, onp) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  const total = +r.headers.get('content-length') || 0;
  if (!r.body || !r.body.getReader || !total) return r.text();
  const reader = r.body.getReader();
  const parts = [];
  let got = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    got += value.length;
    onp(got / total);
  }
  const all = new Uint8Array(got);
  let o = 0;
  for (const p of parts) { all.set(p, o); o += p.length; }
  return new TextDecoder().decode(all);
}

// ---------------------------------------------------------------- helpers
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const catHref = (c) => `#/cat/${encodeURIComponent(c)}`;
const modelHref = (c, m) => `#/cat/${encodeURIComponent(c)}/${encodeURIComponent(m)}`;
const thumbUrl = (m) => `t/${m}.webp`;

function setCrumbs(parts) { // [[label, href|null], ...]
  crumbs.innerHTML = parts.map(([l, h], i) => (i ? '<span class="sep">&rsaquo;</span>' : '')
    + (h ? `<a href="${h}">${esc(l)}</a>` : `<span class="cur">${esc(l)}</span>`)).join('');
}

// ---------------------------------------------------------------- thumbnails: lazy, faded in, freed on leave
let io = null, thumbsWanted = 0, thumbsGot = 0;
function thumbProgress() { setBar(bar, thumbsWanted ? thumbsGot / thumbsWanted : 1); }
function watchThumbs(root) {
  thumbsWanted = thumbsGot = 0;
  thumbProgress();
  io = new IntersectionObserver((ents) => {
    for (const e of ents) {
      if (!e.isIntersecting) continue;
      const img = e.target;
      io.unobserve(img);
      thumbsWanted++;
      thumbProgress();
      const done = () => { thumbsGot++; img.classList.add('in'); thumbProgress(); };
      img.onload = () => (img.decode ? img.decode().catch(() => {}) : Promise.resolve()).then(done);
      img.onerror = done;
      img.src = img.dataset.src;
    }
  }, { rootMargin: '300px 0px' });
  root.querySelectorAll('img[data-src]').forEach((i) => io.observe(i));
  return () => { // leaving: stop loading and drop the decoded images
    if (io) io.disconnect();
    io = null;
    root.querySelectorAll('img').forEach((i) => { i.onload = i.onerror = null; i.removeAttribute('src'); });
    root.textContent = '';
  };
}
const img = (m, w) => `<img data-src="${thumbUrl(m)}" width="${w}" height="${w}" decoding="async" loading="lazy" alt="">`;

function card(c, [m, label]) {
  return `<a class="card" href="${modelHref(c, m)}"><span class="thumb">${img(m, 200)}</span>`
    + `<span class="t"><b>${esc(label)}</b><small>${esc(m)}</small></span></a>`;
}

function clearPage() {
  if (gridCleanup) { gridCleanup(); gridCleanup = null; }
  page.textContent = '';
}

// ---------------------------------------------------------------- pages
function showCategories() {
  clearPage();
  setCrumbs([['Categories', null]]);
  const total = index.cats.reduce((n, c) => n + c.models.length, 0);
  let html = '';
  for (const s of index.sections) {
    html += `<h2>${esc(s.title)}</h2><div class="cats">`;
    for (const name of s.cats) {
      const c = index.cats.find((x) => x.name === name);
      html += `<a class="cat" href="${catHref(name)}">${img(c.models[0][0], 52)}<b>${esc(name)}</b><em>${c.models.length}</em></a>`;
    }
    html += '</div>';
  }
  performance.mark('cats-shown');
  html += `<p class="hint">${total} models. In a model: drag to turn, pinch or scroll to zoom, two fingers or right-drag to pan;
    swipe or Left/Right for the next model; c cycles colour schemes; v switches between the 3D mesh and pre-rendered
    flat views (lighter, for slow phones); Esc goes back.</p>`;
  page.innerHTML = html;
  gridCleanup = watchThumbs(page);
}

function showCategory(ci) {
  clearPage();
  const c = index.cats[ci];
  setCrumbs([['Categories', '#/'], [`${c.name} (${c.models.length})`, null]]);
  page.innerHTML = `<div class="grid">${c.models.map((m) => card(c.name, m)).join('')}</div>`;
  gridCleanup = watchThumbs(page);
}

function showSearch(q) {
  clearPage();
  setCrumbs([['Categories', '#/'], [`search: ${q}`, null]]);
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const hits = [];
  for (const c of index.cats) {
    for (const m of c.models) {
      const hay = `${m[0]} ${m[1]} ${c.name}`.toLowerCase();
      if (words.every((w) => hay.includes(w))) hits.push([c.name, m]);
    }
  }
  const shown = hits.slice(0, 150);
  page.innerHTML = hits.length
    ? `<div class="grid">${shown.map(([c, m]) => card(c, m)).join('')}</div>`
      + (hits.length > shown.length ? `<p class="hint">${hits.length - shown.length} more: refine the search</p>` : '')
    : '<p class="empty">No models match.</p>';
  gridCleanup = watchThumbs(page);
}

// ---------------------------------------------------------------- view modes
// '3d': the mesh, turned freely (OrbitControls). 'imp' (impostor): once the mesh is decoded, the page renders a
// turntable of views of it into one atlas (with the 3D view's own shader and lights), keeps that in IndexedDB, frees
// the mesh and swaps atlas frames while dragging: a weak phone then holds only the atlas, and a revisit downloads
// and decodes nothing. In 3D mode a cached atlas is shown at once while the mesh loads.
const DEFAULT_MODE = '3d';
let mode = localStorage.getItem('minis-mode') || DEFAULT_MODE;
let noGL = false; // no WebGL 2: neither mode can render; the thumbnail is shown
const modeBtn = $('#mode'), impEl = $('#imp'), impCtx = impEl.getContext('2d');
function setModeLabel() {
  modeBtn.innerHTML = mode === '3d' ? '<small>view</small>3D' : '<small>view</small>flat';
  modeBtn.title = mode === '3d' ? 'Turning the 3D mesh: switch to baked views, lighter for slow phones (v)'
    : 'Baked views: switch to the 3D mesh (v)';
  modeBtn.disabled = noGL;
}

// ---------------------------------------------------------------- atlas cache (IndexedDB, LRU)
// Keyed by model, mesh file hash (a rebuilt mesh misses), frame size and colour scheme. The LRU list lives in
// localStorage (sizes + last use); the blobs in IndexedDB (which, unlike the Cache API, also works over plain http).
const LRU_KEY = 'minis-atlas-lru', CACHE_CAP = 40e6;
let dbP = null;
function db() {
  if (!dbP) {
    dbP = new Promise((res) => {
      try {
        const r = indexedDB.open('minis', 1);
        r.onupgradeneeded = () => r.result.createObjectStore('atlas');
        r.onsuccess = () => res(r.result);
        r.onerror = r.onblocked = () => res(null);
      } catch (e) { res(null); }
    });
  }
  return dbP;
}
function lru() { try { return JSON.parse(localStorage.getItem(LRU_KEY)) || {}; } catch (e) { return {}; } }
function saveLru(L) { try { localStorage.setItem(LRU_KEY, JSON.stringify(L)); } catch (e) { /* full: fine */ } }
function store(rw, fn) {
  return db().then((d) => d && new Promise((res) => {
    let req = null;
    try {
      const tx = d.transaction('atlas', rw);
      req = fn(tx.objectStore('atlas'));
      tx.oncomplete = () => res(req ? req.result : true);
      tx.onerror = tx.onabort = () => res(null);
    } catch (e) { res(null); }
  }));
}
async function cacheGet(key) {
  const L = lru();
  if (!L[key]) return null;
  const blob = await store('readonly', (s) => s.get(key));
  if (!blob) { delete L[key]; saveLru(L); return null; }
  L[key][1] = Date.now();
  saveLru(L);
  return blob;
}
async function cachePut(key, blob) {
  const L = lru();
  L[key] = [blob.size, Date.now()];
  let total = Object.values(L).reduce((a, v) => a + v[0], 0);
  const drop = [];
  for (const [k, v] of Object.entries(L).sort((a, b) => a[1][1] - b[1][1])) {
    if (total <= CACHE_CAP || k === key) continue;
    total -= v[0]; drop.push(k); delete L[k];
  }
  const ok = await store('readwrite', (s) => { s.put(blob, key); drop.forEach((k) => s.delete(k)); return null; });
  if (ok) saveLru(L);
}

// ---------------------------------------------------------------- 3D: one renderer, made once
let renderer = null, scene3, camera, controls, matOpaque, matClear;
let cur = null;      // the shown model: {name, ci, mi, id, hash, S, key, mesh, atlas, baked, ...}
let loadId = 0, worker = null;
let needRender = false, anim = null;
const lowEnd = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || (navigator.hardwareConcurrency || 8) <= 4;
// atlas frame size: 48 frames x 384^2 x 4 B = 28 MB decoded (desktop: shown at ~2x); phones 256 px, 12.6 MB
const PX = lowEnd ? 256 : 384;
const ang = { yaw: 0, elev: 0, zoom: 1 }; // the view direction (degrees) while not orbiting

const VERT = `
attribute vec3 col;
attribute vec4 props;
varying vec3 vCol;
varying vec4 vP;
varying vec3 vN;
varying vec3 vV;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vV = -mv.xyz;
  vN = normalMatrix * normal;
  vCol = col;
  vP = props;
  gl_Position = projectionMatrix * mv;
}`;
// VTK-style Phong in sRGB (as the previews): ambient + diffuse * colour + specular (white; tinted for metal),
// lit by a light kit fixed to the camera: key, fill, two back lights and a headlight (pyvista's default)
const FRAG = `
uniform vec3 uL[5];
uniform float uI[5];
uniform float uOpacity;
uniform float uFade;
varying vec3 vCol;
varying vec4 vP;
varying vec3 vN;
varying vec3 vV;
void main() {
  if (uFade < 1.0) {
    float h = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453);
    if (h > uFade) discard;
  }
  vec3 n = normalize(vN);
  if (!gl_FrontFacing) n = -n;
  vec3 v = normalize(vV);
  vec3 c = vCol;
  float amb = vP.x, dif = vP.y, spe = vP.z, pw = max(vP.w * 128.0, 1.0);
  vec3 acc = amb * c;
  float sp = 0.0;
  for (int i = 0; i < 5; i++) {
    float nd = dot(n, uL[i]);
    if (nd > 0.0) {
      acc += dif * c * nd * uI[i];
      vec3 r = reflect(-uL[i], n);
      sp += pow(max(dot(r, v), 0.0), pw) * uI[i];
    }
  }
  vec3 sc = spe > 0.95 ? clamp(c * 1.4, 0.0, 1.0) : vec3(1.0);
  gl_FragColor = vec4(min(acc + spe * sp * sc, vec3(1.0)), uOpacity);
}`;

function lightKit() { // vtkLightKit defaults, directions in camera space (x right, y up, z toward the viewer)
  const d = (el, az) => {
    const e = el * Math.PI / 180, a = az * Math.PI / 180;
    return new T.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
  };
  const key = 0.75;
  return {
    dirs: [d(50, 10), d(-75, -10), d(0, 110), d(0, -110), d(0, 0)],
    ints: [key, key / 3, key / 3.5, key / 3.5, key / 6],
  };
}

function makeMaterial(clear) {
  const lk = lightKit();
  return new T.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, side: T.DoubleSide,
    uniforms: { uL: { value: lk.dirs }, uI: { value: lk.ints }, uOpacity: { value: clear ? CLEAR_OPACITY : 1 },
      uFade: { value: 1 } },
    transparent: clear, depthWrite: !clear,
  });
}

let glPromise = null;
function initGL() { // once: the one WebGL 2 context, renderer, camera, controls and the two shared materials
  if (!glPromise) glPromise = setupGL().catch((e) => { console.error(e); return false; });
  return glPromise;
}

async function setupGL() {
  const attrs = { antialias: !lowEnd, alpha: true, depth: true, stencil: false, powerPreference: 'low-power' };
  const context = canvas.getContext('webgl2', attrs);
  if (!context) return false;
  T = await import('./lib/three.min.js');
  performance.mark('three-loaded');
  renderer = new T.WebGLRenderer({ canvas, context, ...attrs });
  renderer.outputColorSpace = T.LinearSRGBColorSpace; // the shader already works in sRGB, as VTK does
  renderer.setClearColor(0x000000, 0);
  renderer.sortObjects = false; // one mesh; (sorting would need its CPU-side positions, which are freed)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lowEnd ? 1.5 : 2));
  scene3 = new T.Scene();
  camera = new T.PerspectiveCamera(30, 1, 0.5, 2000);
  camera.up.set(0, 0, 1); // the zenith stays up (Z-up print frame)
  controls = new T.OrbitControls(camera, canvas);
  controls.enableDamping = false;
  controls.zoomSpeed = 1.2;
  controls.enabled = false;
  controls.addEventListener('change', requestRender);
  matOpaque = makeMaterial(false);
  matClear = makeMaterial(true);
  // compile both shaders once, up front, on a tiny dummy mesh (shared by every model afterwards)
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3));
  g.setAttribute('normal', new T.BufferAttribute(new Float32Array(9), 3));
  g.setAttribute('col', new T.BufferAttribute(new Uint8Array(9), 3, true));
  g.setAttribute('props', new T.BufferAttribute(new Uint8Array(12), 4, true));
  g.addGroup(0, 3, 0); g.addGroup(0, 3, 1);
  const dummy = new T.Mesh(g, [matOpaque, matClear]);
  dummy.frustumCulled = false;
  scene3.add(dummy);
  const done = () => { scene3.remove(dummy); g.dispose(); };
  if (renderer.compileAsync && renderer.extensions.has('KHR_parallel_shader_compile')) {
    renderer.compileAsync(scene3, camera).then(done, done);
  } else { renderer.compile(scene3, camera); done(); }
  return true;
}

function ensureWorker() {
  if (!worker) {
    worker = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' });
    worker.onmessage = onWorker;
  }
}

// impostor frames are square views at the index's field of view; the 3D camera matches them: the largest centred
// square of the view spans that field of view vertically
function viewBox() {
  const w = view.clientWidth, h = view.clientHeight;
  return { w, h, s: Math.min(w, h) };
}

function resize() {
  const { w, h, s } = viewBox();
  if (!w || !h) return;
  layoutImp();
  if (!renderer || !cur || !cur.mesh) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = 2 * Math.atan(Math.tan(index.imp.fov * Math.PI / 360) * h / s) * 180 / Math.PI;
  camera.updateProjectionMatrix();
  requestRender();
}
new ResizeObserver(resize).observe(view);

function requestRender() {
  if (needRender) return;
  needRender = true;
  requestAnimationFrame(frame);
}

function frame() {
  needRender = false;
  if (anim && anim()) requestRender();
  if (renderer && cur && cur.mesh && !view.hidden && !view.classList.contains('gl-off')) renderer.render(scene3, camera);
}

// ---------------------------------------------------------------- impostor display
const orbiting = () => !!(cur && cur.mesh && mode === '3d' && !anim); // OrbitControls own the input

function impFrame() { // the frame nearest the current view direction: [column, row, index]
  const I = index.imp, step = 360 / I.yaws;
  const c = (((Math.round((ang.yaw - I.yaw0) / step)) % I.yaws) + I.yaws) % I.yaws;
  let r = 0;
  I.elevs.forEach((e, k) => { if (Math.abs(e - ang.elev) < Math.abs(I.elevs[r] - ang.elev)) r = k; });
  return [c, r, r * I.yaws + c];
}

function layoutImp() {
  if (!index) return;
  const { w, h, s } = viewBox();
  const px = Math.round(s * Math.min(window.devicePixelRatio || 1, 2));
  impEl.style.width = impEl.style.height = `${s}px`;
  impEl.style.left = `${(w - s) / 2}px`;
  impEl.style.top = `${(h - s) / 2}px`;
  if (impEl.width !== px) { impEl.width = impEl.height = px; }
  drawView();
}

// show the current direction: the atlas frame if there is one, else the mesh rendered from that frame's camera
function drawView() {
  if (!cur || view.hidden) return;
  const I = index.imp, [c, r, f] = impFrame();
  if (cur.thumb) { // no WebGL 2
    impCtx.clearRect(0, 0, impEl.width, impEl.height);
    impCtx.drawImage(cur.thumb, 0, 0, impEl.width, impEl.height);
    view.classList.add('imp-on', 'gl-off');
    return;
  }
  // a frame of the atlas if it has one (in 3D mode under the mesh while it rises), else the mesh from that camera
  const fromAtlas = !!(cur.atlas && cur.baked[f]);
  if (fromAtlas) {
    const px = cur.atlasPx;
    impCtx.clearRect(0, 0, impEl.width, impEl.height);
    impCtx.imageSmoothingQuality = 'high';
    impCtx.drawImage(cur.atlas, (f % I.cols) * px, Math.floor(f / I.cols) * px, px, px, 0, 0, impEl.width, impEl.height);
    impEl.style.transform = ang.zoom !== 1 ? `scale(${ang.zoom})` : '';
  }
  if (cur.mesh && !orbiting()) { frameCamera(camera, cur.size, c, r, ang.zoom); if (controls) controls.target.copy(cur.target); }
  view.classList.toggle('imp-on', fromAtlas);
  view.classList.toggle('gl-off', fromAtlas && !anim);
  if (cur.mesh) requestRender();
}

function freeAtlas(me) {
  if (!me) return;
  if (me.atlas) {
    if (me.atlas.close) me.atlas.close(); else me.atlas.width = me.atlas.height = 0; // ImageBitmap / canvas
    me.atlas = null;
  }
  if (me.rt) { me.rt.dispose(); me.rt = null; }
  me.baked = null;
  if (me.thumb) me.thumb = null;
  if (cur === me || !cur) {
    view.classList.remove('imp-on', 'gl-off');
    impCtx.clearRect(0, 0, impEl.width, impEl.height);
    impEl.style.transform = '';
  }
}

// dragging / pinching / wheel when not orbiting: the view direction snaps to the atlas frames
const ptrs = new Map();
let pinch0 = 0, zoom0 = 1;
view.addEventListener('pointerdown', (e) => {
  if (!cur || orbiting() || e.target.closest('#controls')) return;
  ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (ptrs.size === 2) {
    const [a, b] = [...ptrs.values()];
    pinch0 = Math.hypot(a.x - b.x, a.y - b.y) || 1;
    zoom0 = ang.zoom;
  }
});
view.addEventListener('pointermove', (e) => {
  const p = ptrs.get(e.pointerId);
  if (!p || !cur || orbiting()) return;
  if (ptrs.size === 1) {
    ang.yaw -= (e.clientX - p.x) * 0.45;
    const I = index.imp;
    ang.elev = Math.min(I.elevs[I.elevs.length - 1], Math.max(I.elevs[0], ang.elev + (e.clientY - p.y) * 0.25));
  }
  p.x = e.clientX; p.y = e.clientY;
  if (ptrs.size === 2) {
    const [a, b] = [...ptrs.values()];
    ang.zoom = Math.min(4, Math.max(0.5, zoom0 * (Math.hypot(a.x - b.x, a.y - b.y) || 1) / pinch0));
  }
  drawView();
});
const ptrUp = (e) => { ptrs.delete(e.pointerId); };
view.addEventListener('pointerup', ptrUp);
view.addEventListener('pointercancel', ptrUp);
view.addEventListener('wheel', (e) => {
  if (!cur || orbiting()) return;
  e.preventDefault();
  ang.zoom = Math.min(4, Math.max(0.5, ang.zoom * Math.exp(-e.deltaY * 0.0015)));
  drawView();
}, { passive: false });

// ---------------------------------------------------------------- baking: the atlas, rendered by the page
// A few frames per animation frame (each task stays well under 50 ms), the shown direction first; frames are used
// as soon as they are drawn. Pixels come back by an async read where three.js has it (WebGL 2 fences), so the page
// does not wait on the GPU.
async function bake(me) {
  const I = index.imp, px = PX, n = I.yaws * I.elevs.length;
  const atlas = document.createElement('canvas');
  atlas.width = I.cols * px;
  atlas.height = Math.ceil(n / I.cols) * px;
  const ctx = atlas.getContext('2d');
  me.atlas = atlas; me.atlasPx = px; me.baked = new Uint8Array(n);
  me.rt = new T.WebGLRenderTarget(px, px, { samples: 4 });
  const cam = new T.PerspectiveCamera(I.fov, 1, 1, 1000);
  cam.up.set(0, 0, 1);
  const buf = new Uint8Array(px * px * 4), img = ctx.createImageData(px, px), out = img.data, row = px * 4;
  const [c0, r0] = impFrame();
  const order = [];
  for (let d = 0; d <= I.yaws / 2; d++) {
    for (const r of [r0, ...I.elevs.keys()]) {
      for (const c of d ? [c0 + d, c0 - d] : [c0]) {
        const f = r * I.yaws + ((c % I.yaws) + I.yaws) % I.yaws;
        if (!order.includes(f)) order.push(f);
      }
    }
  }
  const asyncRead = !!renderer.readRenderTargetPixelsAsync;
  let done = 0, tSlice = performance.now();
  performance.mark('bake-start');
  for (const f of order) {
    if (cur !== me || !me.mesh) return false;
    frameCamera(cam, me.size, f % I.yaws, Math.floor(f / I.yaws), 1);
    me.mesh.geometry.setDrawRange(0, Infinity);
    renderer.setRenderTarget(me.rt);
    renderer.clear();
    renderer.render(scene3, cam);
    renderer.setRenderTarget(null);
    if (asyncRead) await renderer.readRenderTargetPixelsAsync(me.rt, 0, 0, px, px, buf);
    else renderer.readRenderTargetPixels(me.rt, 0, 0, px, px, buf);
    if (cur !== me) return false;
    for (let y = 0; y < px; y++) out.set(buf.subarray((px - 1 - y) * row, (px - y) * row), y * row); // GL is bottom-up
    for (let i = 3; i < out.length; i += 4) { // edges / clear parts come back premultiplied
      const a = out[i];
      if (a && a < 255) { const k = 255 / a; out[i - 3] *= k; out[i - 2] *= k; out[i - 1] *= k; }
    }
    ctx.putImageData(img, (f % I.cols) * px, Math.floor(f / I.cols) * px);
    me.baked[f] = 1;
    done++;
    setBar(vbar, done / n);
    loadTxt.textContent = `Baking views ${done} / ${n}`;
    if (impFrame()[2] === f) drawView();
    if (performance.now() - tSlice > 12) { await new Promise(requestAnimationFrame); tSlice = performance.now(); }
  }
  me.rt.dispose(); me.rt = null;
  performance.mark('bake-done');
  const key = me.key;
  if (typeof OffscreenCanvas !== 'undefined') { // encode in the worker (toBlob here took ~60 ms on a slow phone)
    createImageBitmap(atlas).then((bmp) => worker.postMessage({ type: 'encode', key, bmp }, [bmp]), () => {});
  } else atlas.toBlob((b) => { if (b) cachePut(key, b); }, 'image/webp', 0.9);
  return true;
}

// ---------------------------------------------------------------- model lifecycle
const meshUrl2 = (m) => `m/${m}.bin`;
const atlasKey = (name, hash, k) => `${name}.${hash}.${PX}.${k}`;

function freeMesh(me) {
  if (me && me.mesh) {
    scene3.remove(me.mesh);
    me.mesh.geometry.dispose();
    me.mesh = null;
  }
  if (me) me.pending = null;
  anim = null;
  canvas.classList.remove('live');
  if (controls) controls.enabled = false;
  if (matOpaque) matOpaque.uniforms.uFade.value = 1;
  if (renderer) { renderer.renderLists.dispose(); renderer.clear(); } // (or the last frame stays on the canvas)
}

function freeModel() {
  if (!cur) return;
  freeMesh(cur);
  freeAtlas(cur);
}

function cancelLoad() {
  if (worker && cur) worker.postMessage({ type: 'abort', id: cur.id, drop: true });
}

function setProgress(got, tot) {
  setBar(vbar, tot ? got / tot : 0);
  loadTxt.textContent = `Loading ${(got / 1024).toFixed(0)} / ${(tot / 1024).toFixed(0)} KB`;
}

function openModel(ci, mi, force) {
  const c = index.cats[ci], [name, label, meshBytes, hash, S] = c.models[mi];
  setCrumbs([['Categories', '#/'], [c.name, catHref(c.name)], [name, null]]);
  document.title = `${label} - Minis`;
  vname.textContent = label;
  vsub.textContent = `${name}  ·  ${mi + 1}/${c.models.length}`;
  if (!force && !view.hidden && cur && cur.name === name) return;
  view.hidden = false;
  document.body.classList.add('viewing');
  ensureWorker();
  cancelLoad();
  freeModel();
  const I = index.imp;
  ang.yaw = I.yaw0; ang.elev = I.elevs[0]; ang.zoom = 1;
  const id = ++loadId, k = Math.min(scheme, S - 1);
  const me = cur = { name, ci, mi, id, hash, S, k, bytes: meshBytes, key: atlasKey(name, hash, k), mesh: null,
    pending: null, atlas: null, baked: null, rt: null, meshAsked: false, revealed: false };
  msgEl.hidden = true;
  loadingEl.hidden = false;
  loadingEl.classList.remove('corner');
  setModeLabel();
  schemeLabel(k, S);
  setProgress(0, meshBytes);
  const askMesh = () => {
    if (me.meshAsked || cur !== me) return;
    me.meshAsked = true;
    worker.postMessage({ type: 'mesh', id, url: meshUrl2(name), size: meshBytes, k, mats: PHONG });
  };
  if (mode === '3d') askMesh(); // (in impostor mode only if there is no cached atlas)
  cacheGet(me.key).then(async (blob) => {
    if (cur !== me) return;
    if (!blob) { askMesh(); return; }
    let bm = null;
    try { bm = await createImageBitmap(blob); } catch (e) { askMesh(); return; }
    if (cur !== me || me.revealed || me.atlas) { bm.close(); return; }
    me.atlas = bm; me.atlasPx = bm.width / I.cols; me.baked = new Uint8Array(I.yaws * I.elevs.length).fill(1);
    performance.mark('atlas-cached');
    drawView();
    if (mode === 'imp') { loadingEl.hidden = true; setBar(vbar, 1); preloadNext(); } else loadingEl.classList.add('corner');
  });
  initGL().then((ok) => { // (the download runs meanwhile)
    if (cur !== me) return;
    if (!ok) { // no WebGL 2: nothing can draw the model here; show its thumbnail
      noGL = true;
      worker.postMessage({ type: 'abort', id });
      setModeLabel();
      const im = new Image();
      im.onload = () => { if (cur === me) { me.thumb = im; drawView(); } };
      im.src = `t/${name}.webp`;
      loadingEl.hidden = true;
      msgEl.hidden = false;
      msgEl.textContent = 'This browser has no WebGL 2: only the thumbnail can be shown.';
      return;
    }
    if (me.pending) { const m = me.pending; me.pending = null; build(m); }
  });
}

function schemeLabel(k, S) {
  schemeBtn.innerHTML = `<small>colours</small>${k ? `${k}/${S - 1}` : 'original'}`;
  schemeBtn.disabled = S <= 1;
}

function onWorker(e) {
  const m = e.data;
  if (m.type === 'encoded') { cachePut(m.key, m.blob); return; }
  if (!cur || m.id !== cur.id) return; // a cancelled job
  if (m.type === 'progress') {
    if (!cur.mesh) setProgress(m.loaded, m.total || cur.bytes);
  } else if (m.type === 'error') {
    loadingEl.hidden = true;
    msgEl.hidden = false;
    msgEl.textContent = `Could not load ${cur.name}: ${m.msg}`;
    setBar(vbar, 1);
  } else if (m.type === 'mesh') {
    if (renderer) build(m); else cur.pending = m; // three.js still loading
  } else if (m.type === 'paint') {
    const geo = cur.mesh && cur.mesh.geometry;
    if (!geo) return;
    for (const [attr, arr] of [[geo.attributes.col, m.col], [geo.index, m.idx], [geo.attributes.props, m.props]]) {
      attr.array = arr; // same length: the GPU buffer is refilled, then the array is dropped again
      attr.needsUpdate = true;
    }
    setGroups(geo, m.opaque, geo.index.count);
    cur.k = m.k;
    schemeLabel(m.k, cur.S);
    requestRender();
  }
}

function dropArray() { this.array = null; } // after upload, only the GPU copy remains

function setGroups(geo, opaque, total) {
  geo.clearGroups();
  geo.addGroup(0, opaque, 0);
  if (total > opaque) geo.addGroup(opaque, total - opaque, 1);
}

function build(d) {
  const me = cur;
  const geo = new T.BufferGeometry();
  const attr = (a, n, norm) => new T.BufferAttribute(a, n, norm).onUpload(dropArray);
  geo.setAttribute('position', attr(d.pos, 3));
  geo.setAttribute('normal', attr(d.nrm, 3));
  geo.setAttribute('col', attr(d.col, 3, true));
  geo.setAttribute('props', attr(d.props, 4, true));
  geo.setIndex(attr(d.idx, 1));
  setGroups(geo, d.opaque, d.nt * 3);
  const mesh = new T.Mesh(geo, [matOpaque, matClear]);
  mesh.frustumCulled = false;
  me.mesh = mesh;
  me.size = d.size;
  me.target = new T.Vector3(0, 0, d.size[2] * 0.47);
  scene3.add(mesh);
  resize();
  const [c, r] = impFrame();
  frameCamera(camera, d.size, c, r, ang.zoom);
  controls.target.copy(me.target);
  performance.mark('model-built');
  loadingEl.classList.remove('corner');
  loadingEl.hidden = mode === '3d';
  setBar(vbar, mode === '3d' ? 1 : 0);
  if (mode === 'imp') loadTxt.textContent = 'Baking views…';
  // reveal: triangles appear in the file's order (bottom to top bands), dissolving in, over a cached atlas if one
  // is shown (the camera matches its frame, so nothing jumps); then 3D mode hands over to OrbitControls and impostor
  // mode bakes the atlas and frees the mesh
  const t0 = performance.now(), dur = 900, n = d.nt * 3;
  geo.setDrawRange(0, 0);
  matOpaque.uniforms.uFade.value = 0.15;
  me.revealed = true;
  view.classList.remove('gl-off');
  anim = () => {
    if (cur !== me) return false;
    const f = Math.min(1, (performance.now() - t0) / dur);
    const e = 1 - (1 - f) * (1 - f);
    geo.setDrawRange(0, Math.ceil(e * n / 3) * 3);
    matOpaque.uniforms.uFade.value = 0.15 + 0.85 * Math.min(1, f * 1.25);
    if (f < 1) return true;
    geo.setDrawRange(0, Infinity);
    matOpaque.uniforms.uFade.value = 1;
    anim = null;
    if (mode === '3d') {
      if (me.atlas) { // fade the cached atlas out under the mesh, then free it
        const a = me.atlas;
        me.atlas = null;
        view.classList.remove('imp-on');
        setTimeout(() => { if (a.close) a.close(); if (cur === me && !me.atlas) freeAtlas(me); }, 400);
      }
      canvas.classList.add('live');
      controls.enabled = true;
      preloadNext();
    } else {
      bake(me).then((ok) => {
        if (!ok || cur !== me) return;
        worker.postMessage({ type: 'abort', id: me.id, drop: true }); // (its palette copy too)
        freeMesh(me); // only the atlas is held now
        loadingEl.hidden = true;
        setBar(vbar, 1);
        drawView();
        preloadNext();
      });
    }
    return false;
  };
  requestRender();
}

// the impostor frame's camera (column c, row r of the atlas) for the centred model, dist / zoom
function frameCamera(cam, size, c, r, zoom) {
  const [sx, sy, sz] = size;
  const I = index.imp;
  const target = new T.Vector3(0, 0, sz * 0.47);
  const rxy = 0.5 * Math.hypot(sx, sy);
  const t = Math.tan(I.fov * Math.PI / 360);
  const fit = Math.max(0.5 * sz * 1.08 / t, rxy * 1.05 / t) + 0.6 * rxy;
  const y = (I.yaw0 + c * 360 / I.yaws) * Math.PI / 180, e = I.elevs[r] * Math.PI / 180;
  const dir = new T.Vector3(Math.cos(e) * Math.sin(y), -Math.cos(e) * Math.cos(y), Math.sin(e));
  const dist = fit / zoom;
  cam.position.copy(target).addScaledVector(dir, dist);
  cam.near = dist / 50; cam.far = dist * 20;
  cam.lookAt(target);
  cam.updateProjectionMatrix();
  if (cam === camera && controls) {
    controls.minDistance = fit * 0.12;
    controls.maxDistance = fit * 4;
  }
}

function preloadNext() { // warm the HTTP cache for the next model's mesh (bytes only; nothing kept in memory)
  if (!cur) return;
  const c = index.cats[cur.ci], n = c.models[(cur.mi + 1) % c.models.length];
  if (!n || n[0] === cur.name) return;
  if (mode === 'imp' && lru()[atlasKey(n[0], n[3], Math.min(scheme, n[4] - 1))]) return; // baked already
  fetch(meshUrl2(n[0])).then((r) => r.arrayBuffer()).catch(() => {});
}

function cycleScheme() {
  if (!cur || cur.S <= 1 || noGL) return;
  scheme = (Math.min(scheme, cur.S - 1) + 1) % cur.S;
  sessionStorage.setItem('scheme', scheme);
  if (mode === '3d' && cur.mesh) worker.postMessage({ type: 'paint', id: cur.id, k: scheme });
  else openModel(cur.ci, cur.mi, true); // impostor: that scheme's atlas (cached or baked)
}

function toggleMode() {
  if (noGL) return;
  mode = mode === '3d' ? 'imp' : '3d';
  localStorage.setItem('minis-mode', mode);
  setModeLabel();
  if (cur) openModel(cur.ci, cur.mi, true);
}

function closeView() {
  cancelLoad();
  freeModel();
  cur = null;
  if (renderer) renderer.setSize(1, 1, false); // release the drawing buffer while browsing
  view.hidden = true;
  document.body.classList.remove('viewing');
  document.title = 'Minis';
}

function step(d) {
  if (!cur) return;
  const c = index.cats[cur.ci];
  const mi = (cur.mi + d + c.models.length * 10) % c.models.length;
  location.replace(modelHref(c.name, c.models[mi][0]));
}

// ---------------------------------------------------------------- routing
function parseHash() {
  const h = location.hash.replace(/^#\/?/, '');
  const p = h.split('/').map((x) => { try { return decodeURIComponent(x); } catch (e) { return x; } });
  if (p[0] === 'cat' && p[1] != null) return { cat: p[1], model: p[2] || null };
  if (p[0] === 'search') return { q: p.slice(1).join('/') };
  return {};
}

function onRoute() {
  const r = parseHash();
  const ci = r.cat != null ? index.cats.findIndex((c) => c.name === r.cat) : -1;
  if (r.model) {
    let w = where.get(r.model);
    if (ci >= 0) { const mi = index.cats[ci].models.findIndex((m) => m[0] === r.model); if (mi >= 0) w = [ci, mi]; }
    if (w) {
      if (route && route.kind === 'grid') scrollOf.set(route.ci, scrollY);
      if (!route || route.kind !== 'view') clearPage(); // the grid's images are freed while a model is shown
      route = { kind: 'view', ci: w[0] };
      openModel(w[0], w[1]);
      return;
    }
  }
  closeView();
  if (ci >= 0) {
    if (!route || route.kind !== 'grid' || route.ci !== ci || !page.firstChild) {
      showCategory(ci);
      scrollTo(0, scrollOf.get(ci) || 0);
    }
    route = { kind: 'grid', ci };
  } else if (r.q) {
    if (search.value !== r.q) search.value = r.q;
    showSearch(r.q);
    route = { kind: 'search', q: r.q };
  } else {
    showCategories();
    route = { kind: 'cats' };
  }
}

// ---------------------------------------------------------------- input
let searchTimer = 0;
search.addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    const q = search.value.trim();
    const target = q ? `#/search/${encodeURIComponent(q)}` : '#/';
    if (location.hash !== target) {
      if (route && route.kind === 'search') location.replace(target); else location.hash = target;
    }
  }, 200);
});

document.getElementById('prev').onclick = () => step(-1);
document.getElementById('next').onclick = () => step(1);
schemeBtn.onclick = cycleScheme;
modeBtn.onclick = toggleMode;

addEventListener('keydown', (e) => {
  if (e.target === search) { if (e.key === 'Escape') search.blur(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (!view.hidden) {
    if (e.key === 'ArrowRight') step(1);
    else if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'PageDown') step(10);
    else if (e.key === 'PageUp') step(-10);
    else if (e.key === 'c' || e.key === 'C') cycleScheme();
    else if (e.key === 'v' || e.key === 'V') toggleMode();
    else if (e.key === 'Escape' || e.key === 'Backspace') location.hash = catHref(index.cats[cur ? cur.ci : 0].name);
    else return;
    e.preventDefault();
  } else if (e.key === '/') { e.preventDefault(); search.focus(); }
  else if (e.key === 'Escape' && route && route.kind !== 'cats') location.hash = '#/';
});

// swipe left / right on the model: a quick, mostly horizontal one-finger flick
let sw = null;
view.addEventListener('pointerdown', (e) => {
  sw = e.pointerType === 'touch' && e.isPrimary && !e.target.closest('#controls')
    ? { x: e.clientX, y: e.clientY, t: performance.now() } : null;
});
addEventListener('touchstart', (e) => { if (sw && e.touches.length > 1) sw = null; }, { passive: true });
view.addEventListener('pointerup', (e) => {
  if (!sw || !e.isPrimary) return;
  const dx = e.clientX - sw.x, dy = e.clientY - sw.y, dt = performance.now() - sw.t;
  sw = null;
  if (dt < 300 && Math.abs(dx) > 70 && Math.abs(dy) < 0.5 * Math.abs(dx)) step(dx < 0 ? 1 : -1);
});

// ---------------------------------------------------------------- start
(async function start() {
  setBar(bar, 0.02);
  page.innerHTML = '<p class="empty">Loading the catalogue…</p>';
  try {
    index = JSON.parse(await fetchProgress('index.json', (f) => setBar(bar, f)));
  } catch (e) {
    page.innerHTML = `<p class="empty">Could not load index.json: ${esc(String(e.message || e))}</p>`;
    return;
  }
  setBar(bar, 1);
  performance.mark('index-loaded');
  index.cats.forEach((c, ci) => c.models.forEach((m, mi) => { if (!where.has(m[0])) where.set(m[0], [ci, mi]); }));
  setModeLabel();
  addEventListener('hashchange', onRoute);
  onRoute();
  // warm the HTTP cache for the model view's code while the user browses (fetched only, not run)
  setTimeout(() => {
    const files = ['worker.js', 'lib/three.min.js', 'lib/meshopt_decoder.mjs']; // (both modes draw with three.js)
    for (const href of files) {
      const l = document.createElement('link');
      l.rel = 'prefetch';
      l.href = href;
      document.head.appendChild(l);
    }
  }, 2500);
})();
