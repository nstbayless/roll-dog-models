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
let index = null;           // {sections, cats: [{name, models: [[name, label, mesh bytes, mesh hash, schemes]], sections?: [[section, count]]}]}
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
    the arrow buttons or Left/Right for the next model; c cycles colour schemes; v switches between the 3D mesh and impostor
    views (flat pictures, lighter for slow phones); Esc goes back.</p>`;
  page.innerHTML = html;
  gridCleanup = watchThumbs(page);
}

function showCategory(ci) {
  clearPage();
  const c = index.cats[ci];
  setCrumbs([['Categories', '#/'], [`${c.name} (${c.models.length})`, null]]);
  if (c.sections) { // a faction: its fodder, role and vehicle models (then any unsorted), each under a header
    let i = 0, html = '';
    for (const [s, n] of c.sections) {
      html += `<h2>${esc(s)} <em>${n}</em></h2><div class="grid">${c.models.slice(i, i + n).map((m) => card(c.name, m)).join('')}</div>`;
      i += n;
    }
    page.innerHTML = html;
  } else page.innerHTML = `<div class="grid">${c.models.map((m) => card(c.name, m)).join('')}</div>`;
  gridCleanup = watchThumbs(page);
}

function sectionOf(c, mi) { // a faction model's section (the models run section by section)
  let i = 0;
  for (const [s, n] of c.sections) { i += n; if (mi < i) return s; }
  return '';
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
// '3d': the mesh. 'imp' (flat): the desktop viewer's impostor mode (viewer.py show_impostor / track_impostor, drawn
// as tools/minis/impostors.py lays it out), its atlas rendered here from the mesh once it is decoded, kept in
// IndexedDB, and the mesh then freed: a weak phone holds only the atlas, and a revisit downloads and decodes nothing.
// In 3D mode a cached atlas is shown at once while the mesh loads. Both turn with the same orbit camera.
const DEFAULT_MODE = '3d';
let mode = localStorage.getItem('minis-mode') || DEFAULT_MODE;
let noGL = false; // no WebGL 2: neither mode can render; the thumbnail is shown
const modeBtn = $('#mode'), thumbEl = $('#imp'), thumbCtx = thumbEl.getContext('2d');
function setModeLabel() {
  modeBtn.innerHTML = mode === '3d' ? '<small>view</small>3D' : '<small>view</small>flat';
  modeBtn.title = mode === '3d' ? 'Showing the 3D mesh: switch to impostor views, lighter for slow phones (v)'
    : 'Showing impostor views: switch to the 3D mesh (v)';
  modeBtn.disabled = noGL;
}

// ---------------------------------------------------------------- atlas cache (IndexedDB, LRU)
// Keyed by layout version, model, mesh file hash (a rebuilt mesh misses), cell size and colour scheme; a value is
// {blob (WebP atlas), meta (impostors.py's view table)}. The LRU list lives in localStorage (sizes + last use); the
// values in IndexedDB (which, unlike the Cache API, also works over plain http). Entries of older layouts are dropped.
const LRU_KEY = 'minis-atlas-lru', CACHE_CAP = 40e6, CACHE_VER = 'imp3';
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
  const v = await store('readonly', (s) => s.get(key));
  if (!v || !v.blob) { delete L[key]; saveLru(L); return null; }
  L[key][1] = Date.now();
  saveLru(L);
  return v;
}
async function cachePut(key, value) {
  const L = lru();
  L[key] = [value.blob.size, Date.now()];
  let total = Object.values(L).reduce((a, v) => a + v[0], 0);
  const drop = [];
  for (const [k, v] of Object.entries(L).sort((a, b) => a[1][1] - b[1][1])) {
    if (k === key) continue;
    if (total <= CACHE_CAP && k.startsWith(CACHE_VER + '.')) continue;
    total -= v[0]; drop.push(k); delete L[k];
  }
  const ok = await store('readwrite', (s) => { s.put(value, key); drop.forEach((k) => s.delete(k)); return null; });
  if (ok) saveLru(L);
}

// ---------------------------------------------------------------- 3D: one renderer, made once
let renderer = null, scene3, camera, controls, matOpaque, matClear;
let quads = null;    // the impostor's four textured quads: base top, base bottom, fading-out card, card
let copyScene = null, copyMat = null, copyCam = null;
let cur = null;      // the shown model: {name, ci, mi, id, hash, S, key, mesh, imp, ...}
let loadId = 0, worker = null;
let needRender = false, anim = null;
const lowEnd = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || (navigator.hardwareConcurrency || 8) <= 4;
// impostors.py's layout: 16 x 3 cells of 256 px (its default; 4096 x 768 = 12.6 MB on the GPU, no CPU copy)
const COLS = 16, ROWS = 3, PX = 256, FADE = 0.07;
const YAW0 = Math.atan2(0.5, 1) * 180 / Math.PI, ELEV0 = Math.atan2(0.35, Math.hypot(0.5, 1)) * 180 / Math.PI;

const VERT = `
attribute vec3 col;
attribute vec4 props;
varying vec3 vCol;
varying vec4 vP;
varying vec3 vN;
varying vec3 vV;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vV = projectionMatrix[3][3] > 0.5 ? vec3(0.0, 0.0, 1.0) : -mv.xyz; // (orthographic: as VTK, a fixed view direction)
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

// the impostor's quads: unlit, textured with the premultiplied atlas (as viewer.py's lighting=False actors)
const QUAD_VERT = `
attribute vec2 tc;
varying vec2 vT;
void main() { vT = tc; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const QUAD_FRAG = `
uniform sampler2D uTex;
uniform float uOpacity;
uniform float uCut;
varying vec2 vT;
void main() {
  vec4 c = texture2D(uTex, vT);
  if (c.a < uCut) discard;
  gl_FragColor = c * uOpacity;
}`;
const COPY_VERT = `
varying vec2 vT;
void main() { vT = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const COPY_FRAG = `
uniform sampler2D uSrc;
varying vec2 vT;
void main() { gl_FragColor = texture2D(uSrc, vT); }`;

let glPromise = null;
function initGL() { // once: the one WebGL 2 context, renderer, camera, controls and the shared materials
  if (!glPromise) glPromise = setupGL().catch((e) => { console.error(e); return false; });
  return glPromise;
}

function makeQuad(base) {
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(12), 3));
  g.setAttribute('tc', new T.BufferAttribute(new Float32Array(8), 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const m = new T.ShaderMaterial({
    vertexShader: QUAD_VERT, fragmentShader: QUAD_FRAG, side: T.DoubleSide, transparent: true,
    premultipliedAlpha: true, depthWrite: base, // the base's planes hide the figure from below
    uniforms: { uTex: { value: null }, uOpacity: { value: 1 }, uCut: { value: base ? 0.5 : 0.002 } },
  });
  const q = new T.Mesh(g, m);
  q.frustumCulled = false;
  q.visible = false;
  return q;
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
  renderer.sortObjects = false; // drawn in the order added (sorting would need CPU-side positions, which are freed)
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
  quads = [makeQuad(true), makeQuad(true), makeQuad(false), makeQuad(false)];
  quads.forEach((q) => scene3.add(q)); // (in this order: base, then the old card behind the new one)
  copyMat = new T.ShaderMaterial({ vertexShader: COPY_VERT, fragmentShader: COPY_FRAG, blending: T.NoBlending,
    depthTest: false, depthWrite: false, uniforms: { uSrc: { value: null } } });
  const cg = new T.BufferGeometry();
  cg.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
  cg.setIndex([0, 1, 2, 0, 2, 3]);
  const cq = new T.Mesh(cg, copyMat);
  cq.frustumCulled = false;
  copyScene = new T.Scene();
  copyScene.add(cq);
  copyCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  window.__minis = { camera, controls, requestRender, cur: () => cur }; // (for tests: set exact camera angles)
  // compile the mesh shaders once, up front, on a tiny dummy mesh (shared by every model afterwards)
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

function resize() {
  const w = view.clientWidth, h = view.clientHeight, s = Math.min(w, h);
  if (!w || !h) return;
  thumbEl.style.width = thumbEl.style.height = `${s}px`;
  thumbEl.style.left = `${(w - s) / 2}px`;
  thumbEl.style.top = `${(h - s) / 2}px`;
  if (!renderer || !cur || !(cur.mesh || cur.imp)) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // the largest centred square spans 30 degrees vertically, whatever the window's shape
  camera.fov = 2 * Math.atan(Math.tan(15 * Math.PI / 180) * h / s) * 180 / Math.PI;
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
  if (!renderer || !cur || view.hidden || !(cur.mesh || cur.imp)) return;
  const shown = trackImpostor();
  if (cur.mesh) cur.mesh.visible = !shown;
  renderer.render(scene3, camera);
}

// ---------------------------------------------------------------- impostor (tools/minis/impostors.py, viewer.py)
const V3 = {
  unit: (v) => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; },
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  add: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k],
};

function cellUV(row, col) { // impostors.cell_uv: (u0, v0, u1, v1), v bottom-up
  return [col / COLS, 1 - (row + 1) / ROWS, (col + 1) / COLS, 1 - row / ROWS];
}

function pick(meta, v) { // impostors.pick: side views below 22.5 degrees, 3/4 below 67.5, else the top view
  const el = Math.asin(Math.max(-1, Math.min(1, v[2]))) * 180 / Math.PI;
  const kind = el < 22.5 ? 'side' : el < 67.5 ? '34' : 'top';
  let best = null, bd = -Infinity;
  for (const w of meta.views) {
    if (w.kind !== kind) continue;
    const d = V3.dot(w.dir, v);
    if (d > bd) { bd = d; best = w; }
  }
  return best;
}

function impostorQuad(meta, v, eye, w) { // impostors.impostor_quad: corners (ccw from bottom-left) of the card
  const { unit, cross, dot, add } = V3;
  const A = meta.anchor, S = meta.half;
  let right, up, lift;
  if (w.kind === 'side') { // upright: up is the zenith, turned about Z to face the camera
    let h = [v[0], v[1], 0];
    h = Math.hypot(h[0], h[1]) > 1e-6 ? unit(h) : w.dir;
    right = unit(cross([-h[0], -h[1], -h[2]], [0, 0, 1])); up = [0, 0, 1];
    lift = 0;
  } else if (w.kind === '34') { // turned about Z to face the camera, tilted back by the elevation it was shot from
    let h = [v[0], v[1], 0];
    h = Math.hypot(h[0], h[1]) > 1e-6 ? unit(h) : unit([w.dir[0], w.dir[1], 0]);
    const el = Math.asin(Math.max(-1, Math.min(1, w.dir[2])));
    right = unit(cross([-h[0], -h[1], -h[2]], [0, 0, 1]));
    up = unit([-h[0] * Math.sin(el), -h[1] * Math.sin(el), Math.cos(el)]);
    lift = w.below * up[2] / Math.max(v[2], 0.2) + 0.3;
  } else { // billboard facing the camera, keeping the rendered view's 'right' as close as possible
    const r = w.right;
    right = add(r, v, -dot(r, v));
    right = Math.hypot(...right) > 1e-6 ? unit(right) : unit(cross(v, [0, 1, 0]));
    up = unit(cross(v, right));
    lift = w.below * up[2] / Math.max(v[2], 0.2) + 0.3;
  }
  const dist = Math.hypot(eye[0] - A[0], eye[1] - A[1], eye[2] - A[2]);
  const P = add(A, [eye[0] - A[0], eye[1] - A[1], eye[2] - A[2]], lift / dist);
  const k = Math.max(dist - lift, 1e-3) / dist; // nearer the camera: shrink to look the same size
  const [ar, au] = w.anchor_px;
  const c = add(add(P, right, -ar * k), up, -au * k);
  const s = S * k;
  return [add(add(c, right, -s), up, -s), add(add(c, right, s), up, -s), add(add(c, right, s), up, s),
    add(add(c, right, -s), up, s)];
}

function setQuad(q, corners, cell, offset) {
  const p = q.geometry.attributes.position, t = q.geometry.attributes.tc;
  corners.forEach((c, i) => p.setXYZ(i, c[0] + offset[0], c[1] + offset[1], c[2] + offset[2]));
  const [u0, v0, u1, v1] = cellUV(cell.row, cell.col);
  t.setXY(0, u0, v0); t.setXY(1, u1, v0); t.setXY(2, u1, v1); t.setXY(3, u0, v1);
  p.needsUpdate = t.needsUpdate = true;
}

function baseQuads(meta) { // impostors.base_quads
  const b = meta.base;
  return b ? [b.top, b.bottom].map((p) => {
    const { add } = V3, c = p.center, r = p.right, u = p.up, S = b.half;
    return [p, [add(add(c, r, -S), u, -S), add(add(c, r, S), u, -S), add(add(c, r, S), u, S), add(add(c, r, -S), u, S)]];
  }) : [];
}

const cellOf = (w) => w.row * COLS + w.col;

// viewer.py track_impostor, before every render: turn the card to the camera, pick its atlas view; a yaw step
// switches at once, a new elevation row cross-fades over FADE with the old card just behind the new one; the figure
// is drawn over the base when the camera is above the base top (layer_figure). Returns whether the impostor is shown.
function trackImpostor() {
  const im = cur.imp;
  const hide = () => { quads.forEach((q) => { q.visible = false; }); return false; };
  if (!im || (mode === '3d' && cur.mesh)) return hide();
  const meta = im.meta;
  const e = camera.position, t = controls.target;
  const v = V3.unit([e.x - t.x, e.y - t.y, e.z - t.z]);
  const eye = [e.x, e.y, e.z];
  const w = pick(meta, v);
  const bq = baseQuads(meta);
  if (!im.done[cellOf(w)] || bq.some(([p]) => !im.done[cellOf(p)])) return hide(); // (still baking that view)
  const now = performance.now() / 1000;
  if (!im.view) { im.view = w; im.t0 = now - FADE; }
  if (w.row !== im.view.row) { im.old = im.view; im.view = w; im.t0 = now; }
  else if (w.col !== im.view.col) { im.old = null; im.view = w; im.t0 = now - FADE; }
  const a = Math.min(1, (now - im.t0) / FADE);
  [0, 1].forEach((i) => {
    quads[i].visible = !!bq[i];
    if (bq[i]) { setQuad(quads[i], bq[i][1], bq[i][0], [0, 0, 0]); quads[i].material.uniforms.uTex.value = im.tex; }
  });
  const onTop = eye[2] > meta.anchor[2] && !!meta.base;
  const [qOld, qNew] = [quads[2], quads[3]];
  setQuad(qNew, impostorQuad(meta, v, eye, w), w, [0, 0, 0]);
  qNew.material.uniforms.uTex.value = im.tex;
  qNew.material.uniforms.uOpacity.value = a;
  qNew.visible = true;
  const fading = im.old && a < 1 && im.done[cellOf(im.old)];
  qOld.visible = !!fading;
  if (fading) {
    setQuad(qOld, impostorQuad(meta, v, eye, im.old), im.old, [-v[0] * 0.02, -v[1] * 0.02, -v[2] * 0.02]);
    qOld.material.uniforms.uTex.value = im.tex;
    qOld.material.uniforms.uOpacity.value = 1 - a;
    requestRender();
  } else im.old = null;
  for (const q of [qOld, qNew]) q.material.depthTest = !onTop;
  return true;
}

function freeImp(me) {
  if (!me || !me.imp) return;
  if (me.imp.rt) me.imp.rt.dispose(); else if (me.imp.tex) me.imp.tex.dispose();
  me.imp = null;
  if (quads) quads.forEach((q) => { q.visible = false; q.material.uniforms.uTex.value = null; });
}

// ---------------------------------------------------------------- baking: the atlas, rendered by the page
// impostors.make() in the browser: each view orthographic, centred on C with half-extent S (the base's on its own
// centre and half-extent), the figure without its base and the base without its figure, drawn with the 3D view's
// shader and lights at 4x MSAA, copied into its atlas cell on the GPU. A few views per animation frame (each task
// well under 50 ms), the base and the view nearest the camera first; each is used as soon as it is drawn. At the end
// the atlas is read back once (async) and encoded to WebP in the worker for the cache.
async function bake(me) {
  const meta = me.meta, W = COLS * PX, H = ROWS * PX, nb3 = me.nb * 3;
  const rt = new T.WebGLRenderTarget(W, H, { depthBuffer: false });
  const shot = new T.WebGLRenderTarget(PX, PX, { samples: 4 });
  me.imp = { meta, tex: rt.texture, rt, done: new Uint8Array(COLS * ROWS), view: null, old: null, t0: 0 };
  renderer.setRenderTarget(rt);
  renderer.clear();
  renderer.setRenderTarget(null);
  const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 100);
  const e = camera.position, t = controls.target;
  const v0 = V3.unit([e.x - t.x, e.y - t.y, e.z - t.z]);
  const jobs = baseQuads(meta).map(([p]) => ({ cell: p, c: meta.base.shot, v: p.facing, up: p.up, S: meta.base.half,
    range: [0, nb3] }));
  meta.views.slice().sort((a, b) => V3.dot(b.dir, v0) - V3.dot(a.dir, v0)).forEach((w) => jobs.push({
    cell: w, c: meta.center, v: w.dir, up: w.up, S: meta.half, range: [nb3, Infinity] }));
  const asyncRead = !!renderer.readRenderTargetPixelsAsync;
  let n = 0, tSlice = performance.now();
  performance.mark('bake-start');
  for (const j of jobs) {
    if (cur !== me || !me.mesh) { shot.dispose(); return false; }
    const D = j.S * 6 + 50;
    cam.left = cam.bottom = -j.S; cam.right = cam.top = j.S;
    cam.near = D - 1.5 * j.S; cam.far = D + 1.5 * j.S;
    cam.position.set(j.c[0] + j.v[0] * D, j.c[1] + j.v[1] * D, j.c[2] + j.v[2] * D);
    cam.up.set(j.up[0], j.up[1], j.up[2]);
    cam.lookAt(j.c[0], j.c[1], j.c[2]);
    cam.updateProjectionMatrix();
    const geo = me.mesh.geometry, vis = quads.map((q) => q.visible), mv = me.mesh.visible;
    quads.forEach((q) => { q.visible = false; });
    me.mesh.visible = true;
    geo.setDrawRange(j.range[0], j.range[1] - j.range[0]);
    renderer.setRenderTarget(shot);
    renderer.clear();
    renderer.render(scene3, cam);
    rt.viewport.set(j.cell.col * PX, (ROWS - 1 - j.cell.row) * PX, PX, PX);
    copyMat.uniforms.uSrc.value = shot.texture;
    renderer.setRenderTarget(rt);
    renderer.autoClear = false;
    renderer.render(copyScene, copyCam);
    renderer.autoClear = true;
    renderer.setRenderTarget(null);
    geo.setDrawRange(0, Infinity);
    quads.forEach((q, i) => { q.visible = vis[i]; });
    me.mesh.visible = mv;
    me.imp.done[cellOf(j.cell)] = 1;
    n++;
    setBar(vbar, n / jobs.length);
    loadTxt.textContent = `Baking views ${n} / ${jobs.length}`;
    requestRender();
    if (performance.now() - tSlice > 12) { await new Promise(requestAnimationFrame); tSlice = performance.now(); }
  }
  shot.dispose();
  rt.viewport.set(0, 0, W, H);
  copyMat.uniforms.uSrc.value = null;
  performance.mark('bake-done');
  if (typeof OffscreenCanvas !== 'undefined') { // cache it: read back once, encoded in the worker
    const buf = new Uint8Array(W * H * 4), key = me.key;
    const read = asyncRead ? renderer.readRenderTargetPixelsAsync(rt, 0, 0, W, H, buf)
      : Promise.resolve(renderer.readRenderTargetPixels(rt, 0, 0, W, H, buf));
    read.then(() => worker.postMessage({ type: 'encode', key, w: W, h: H, buf: buf.buffer, meta }, [buf.buffer]),
      () => {});
  }
  return true;
}

async function showCached(me, v) { // a cached atlas: straight onto the GPU
  let bm = null;
  try { bm = await createImageBitmap(v.blob, { premultiplyAlpha: 'premultiply' }); } catch (e) { return false; }
  const ok = await initGL();
  if (!ok || cur !== me || me.imp || (mode === '3d' && me.mesh)) { bm.close(); return false; }
  const tex = new T.Texture(bm);
  tex.flipY = false; // stored in GL's row order
  tex.generateMipmaps = false;
  tex.minFilter = T.LinearFilter;
  tex.needsUpdate = true;
  tex.onUpdate = () => bm.close(); // uploaded: only the GPU copy remains
  me.imp = { meta: v.meta, tex, rt: null, done: new Uint8Array(COLS * ROWS).fill(1), view: null, old: null, t0: 0 };
  if (!me.mesh) { resize(); frameCamera(v.meta.size); controls.enabled = true; canvas.classList.add('live'); }
  performance.mark('atlas-cached');
  requestRender();
  return true;
}

// ---------------------------------------------------------------- model lifecycle
const meshUrl2 = (m) => `m/${m}.bin`;
const atlasKey = (name, hash, k) => `${CACHE_VER}.${name}.${hash}.${PX}.${k}`;

function freeMesh(me) {
  if (me && me.mesh) {
    scene3.remove(me.mesh);
    me.mesh.geometry.dispose();
    me.mesh = null;
  }
  if (me) me.pending = null;
  anim = null;
  if (matOpaque) matOpaque.uniforms.uFade.value = 1;
  if (renderer) renderer.renderLists.dispose();
}

function freeModel() {
  if (!cur) return;
  freeMesh(cur);
  freeImp(cur);
  cur.thumb = null;
  canvas.classList.remove('live');
  if (controls) controls.enabled = false;
  if (renderer) renderer.clear(); // (or the last frame stays on the canvas)
  view.classList.remove('thumb-on');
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
  setCrumbs([['Categories', '#/'], [c.name, catHref(c.name)], ...(c.sections ? [[sectionOf(c, mi), null]] : []),
    [name, null]]);
  document.title = `${label} - Minis`;
  vname.textContent = label;
  vsub.textContent = `${name}  ·  ${mi + 1}/${c.models.length}`;
  if (!force && !view.hidden && cur && cur.name === name) return;
  view.hidden = false;
  document.body.classList.add('viewing');
  ensureWorker();
  cancelLoad();
  freeModel();
  const id = ++loadId, k = Math.min(scheme, S - 1);
  const me = cur = { name, ci, mi, id, hash, S, k, bytes: meshBytes, key: atlasKey(name, hash, k), mesh: null,
    pending: null, imp: null, meta: null, nb: 0, meshAsked: false, thumb: null };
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
  cacheGet(me.key).then(async (v) => {
    if (cur !== me) return;
    if (!v || !(await showCached(me, v))) { askMesh(); return; }
    if (mode === 'imp') { loadingEl.hidden = true; setBar(vbar, 1); preloadNext(); } else loadingEl.classList.add('corner');
  });
  initGL().then((ok) => { // (the download runs meanwhile)
    if (cur !== me) return;
    if (!ok) { // no WebGL 2: nothing can draw the model here; show its thumbnail
      noGL = true;
      worker.postMessage({ type: 'abort', id });
      setModeLabel();
      const im = new Image();
      im.onload = () => {
        if (cur !== me) return;
        me.thumb = im;
        thumbEl.width = thumbEl.height = Math.round(thumbEl.clientWidth * (window.devicePixelRatio || 1)) || 512;
        thumbCtx.drawImage(im, 0, 0, thumbEl.width, thumbEl.height);
        view.classList.add('thumb-on');
      };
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
  if (m.type === 'encoded') { cachePut(m.key, { blob: m.blob, meta: m.meta }); return; }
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
    setGroups(geo, m.groups);
    cur.k = m.k;
    schemeLabel(m.k, cur.S);
    requestRender();
  }
}

function dropArray() { this.array = null; } // after upload, only the GPU copy remains

function setGroups(geo, groups) { // [start, count, material]: base opaque / clear, then figure opaque / clear
  geo.clearGroups();
  for (const [s, n, m] of groups) geo.addGroup(s, n, m);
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
  setGroups(geo, d.groups);
  const mesh = new T.Mesh(geo, [matOpaque, matClear]);
  mesh.frustumCulled = false;
  me.mesh = mesh;
  me.nb = d.nb;
  me.meta = d.meta;
  me.meta.size = d.size;
  scene3.add(mesh);
  resize();
  if (!me.imp) frameCamera(d.size); // (a cached impostor shown first already set the camera; it stays)
  performance.mark('model-built');
  loadingEl.classList.remove('corner');
  loadingEl.hidden = mode === '3d';
  setBar(vbar, mode === '3d' ? 1 : 0);
  if (mode === 'imp') loadTxt.textContent = 'Baking views…';
  if (mode === '3d') freeImp(me); // the mesh replaces a cached impostor
  controls.enabled = true;
  canvas.classList.add('live');
  // reveal: triangles appear in the file's order (the base, then the figure bottom to top), dissolving in; then 3D
  // mode is done and impostor mode bakes the atlas and frees the mesh
  const t0 = performance.now(), dur = 900, n = d.nt * 3;
  geo.setDrawRange(0, 0);
  matOpaque.uniforms.uFade.value = 0.15;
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
    if (mode === '3d') { preloadNext(); return false; }
    bake(me).then((ok) => {
      if (!ok || cur !== me) return;
      worker.postMessage({ type: 'abort', id: me.id, drop: true }); // (its palette copy too)
      freeMesh(me); // only the atlas is held now
      loadingEl.hidden = true;
      setBar(vbar, 1);
      requestRender();
      preloadNext();
    });
    return false;
  };
  requestRender();
}

function frameCamera(size) { // the start view: front, a little right, above; the model fills the centred square
  const [sx, sy, sz] = size;
  const target = new T.Vector3(0, 0, sz * 0.47);
  const rxy = 0.5 * Math.hypot(sx, sy);
  const t = Math.tan(15 * Math.PI / 180);
  const fit = Math.max(0.5 * sz * 1.08 / t, rxy * 1.05 / t) + 0.6 * rxy;
  const y = YAW0 * Math.PI / 180, e = ELEV0 * Math.PI / 180;
  camera.position.set(Math.cos(e) * Math.sin(y), -Math.cos(e) * Math.cos(y), Math.sin(e)).multiplyScalar(fit).add(target);
  camera.near = fit / 50; camera.far = fit * 20;
  camera.updateProjectionMatrix();
  controls.target.copy(target);
  controls.minDistance = fit * 0.12;
  controls.maxDistance = fit * 4;
  controls.update();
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
  else openModel(cur.ci, cur.mi, true); // impostor: that scheme's atlas (cached or baked), as viewer.py's c key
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
