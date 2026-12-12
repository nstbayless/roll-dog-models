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
let index = null;           // {sections, cats: [{name, models: [[name, label, bytes]]}]}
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
const meshUrl = (m) => `m/${m}.bin`;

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
    swipe or Left/Right for the next model; c cycles colour schemes; Esc goes back.</p>`;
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

// ---------------------------------------------------------------- 3D: one renderer, made once
let renderer = null, scene3, camera, controls, matOpaque, matClear, gl2 = true;
let cur = null;      // {name, ci, mi, mesh, geo, data}
let loadId = 0, worker = null;
let needRender = false, anim = null;
const lowEnd = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || (navigator.hardwareConcurrency || 8) <= 4;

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
  if (!context) { gl2 = false; return false; }
  T = await import('./lib/three.min.js');
  performance.mark('three-loaded');
  renderer = new T.WebGLRenderer({ canvas, context, ...attrs });
  renderer.outputColorSpace = T.LinearSRGBColorSpace; // the shader already works in sRGB, as VTK does
  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lowEnd ? 1.5 : 2));
  scene3 = new T.Scene();
  camera = new T.PerspectiveCamera(30, 1, 0.5, 2000);
  camera.up.set(0, 0, 1); // the zenith stays up (Z-up print frame)
  controls = new T.OrbitControls(camera, canvas);
  controls.enableDamping = false;
  controls.zoomSpeed = 1.2;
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
  scene3.add(dummy);
  const done = () => { scene3.remove(dummy); g.dispose(); };
  if (renderer.compileAsync && renderer.extensions.has('KHR_parallel_shader_compile')) {
    renderer.compileAsync(scene3, camera).then(done, done);
  } else { renderer.compile(scene3, camera); done(); }
  new ResizeObserver(resize).observe(view);
  return true;
}

function ensureWorker() {
  if (!worker) {
    worker = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' });
    worker.onmessage = onWorker;
  }
}

function resize() {
  if (!renderer) return;
  const w = view.clientWidth, h = view.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  requestRender();
}

function requestRender() {
  if (needRender) return;
  needRender = true;
  requestAnimationFrame(frame);
}

function frame(t) {
  needRender = false;
  if (anim && anim(t)) requestRender();
  if (renderer && !view.hidden) renderer.render(scene3, camera);
}

// ---------------------------------------------------------------- model lifecycle
function freeModel() {
  if (cur && cur.mesh) {
    scene3.remove(cur.mesh);
    cur.mesh.geometry.dispose();
    cur.mesh = null;
  }
  if (cur) { cur.data = null; cur.geo = null; cur.pending = null; }
  anim = null;
  if (matOpaque) matOpaque.uniforms.uFade.value = 1;
  if (renderer) renderer.renderLists.dispose();
}

function cancelLoad() {
  if (worker && cur && cur.loading) worker.postMessage({ type: 'abort', id: cur.loading });
  if (cur) cur.loading = 0;
}

function openModel(ci, mi) {
  const c = index.cats[ci], [name, label, bytes] = c.models[mi];
  setCrumbs([['Categories', '#/'], [c.name, catHref(c.name)], [name, null]]);
  document.title = `${label} - Minis`;
  vname.textContent = label;
  vsub.textContent = `${name}  ·  ${mi + 1}/${c.models.length}`;
  if (!view.hidden && cur && cur.name === name) return;
  view.hidden = false;
  document.body.classList.add('viewing');
  ensureWorker();
  cancelLoad();
  freeModel();
  cur = { name, ci, mi, mesh: null, loading: ++loadId, bytes, pending: null };
  const me = cur;
  initGL().then((ok) => { // (the fetch below runs meanwhile)
    if (!ok) {
      cancelLoad();
      loadingEl.hidden = true;
      msgEl.hidden = false;
      msgEl.textContent = 'This browser has no WebGL 2, which the 3D view needs. The thumbnails still work.';
      return;
    }
    resize();
    if (cur === me && me.pending) { const m = me.pending; me.pending = null; build(m); }
  });
  msgEl.hidden = true;
  loadingEl.hidden = false;
  loadTxt.textContent = `Loading ${label}`;
  setBar(vbar, 0);
  schemeBtn.innerHTML = '<small>colours</small>…';
  worker.postMessage({ type: 'load', id: cur.loading, url: meshUrl(name), size: bytes });
  requestRender();
}

function onWorker(e) {
  const m = e.data;
  if (!cur || m.id !== cur.loading) return; // a cancelled job
  if (m.type === 'progress') {
    setBar(vbar, m.total ? 0.9 * m.loaded / m.total : 0.5);
    loadTxt.textContent = `Loading ${(m.loaded / 1024).toFixed(0)} / ${(m.total / 1024).toFixed(0)} KB`;
  } else if (m.type === 'error') {
    cur.loading = 0;
    loadingEl.hidden = true;
    msgEl.hidden = false;
    msgEl.textContent = `Could not load ${cur.name}: ${m.msg}`;
    setBar(vbar, 1);
  } else if (m.type === 'mesh') {
    cur.loading = 0;
    if (renderer) build(m); else cur.pending = m; // three.js still loading
  }
}

function paint(d, k) { // colours + material terms for scheme k, and triangles split opaque / clear
  const { nv, nt, pidx, pal, S, mats, index: ix } = d;
  const col = new Uint8Array(nv * 3), props = new Uint8Array(nv * 4);
  const lut = mats.map((n) => (PHONG[n] || PHONG.matte));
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
  // triangles whose majority of corners is clear go last, drawn translucent (order otherwise kept)
  const out = new ix.constructor(nt * 3);
  let a = 0, b = nt * 3;
  const clearTris = [];
  for (let t = 0; t < nt * 3; t += 3) {
    const n = isClear[ix[t]] + isClear[ix[t + 1]] + isClear[ix[t + 2]];
    if (n >= 2) clearTris.push(t); else { out[a++] = ix[t]; out[a++] = ix[t + 1]; out[a++] = ix[t + 2]; }
  }
  const opaque = a;
  for (const t of clearTris) { out[a++] = ix[t]; out[a++] = ix[t + 1]; out[a++] = ix[t + 2]; }
  return { col, props, idx: out, opaque, total: b };
}

function applyScheme(d, geo) {
  const k = scheme < d.S ? scheme : 0;
  const p = paint(d, k);
  if (geo.index) { // a scheme change: refill the same buffers (no new GPU buffers)
    for (const [attr, arr] of [[geo.attributes.col, p.col], [geo.attributes.props, p.props], [geo.index, p.idx]]) {
      attr.array.set(arr);
      attr.needsUpdate = true;
    }
  } else {
    geo.setAttribute('col', new T.BufferAttribute(p.col, 3, true));
    geo.setAttribute('props', new T.BufferAttribute(p.props, 4, true));
    geo.setIndex(new T.BufferAttribute(p.idx, 1));
  }
  geo.clearGroups();
  geo.addGroup(0, p.opaque, 0);
  if (p.total > p.opaque) geo.addGroup(p.opaque, p.total - p.opaque, 1);
  schemeBtn.innerHTML = `<small>colours</small>${k ? `${k}/${d.S - 1}` : 'original'}`;
  schemeBtn.disabled = d.S <= 1;
}

function build(d) {
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.BufferAttribute(d.pos, 3));
  geo.setAttribute('normal', new T.BufferAttribute(d.nrm, 3));
  d.pos = d.nrm = null; // owned by the geometry now
  applyScheme(d, geo);
  const mesh = new T.Mesh(geo, [matOpaque, matClear]);
  mesh.frustumCulled = false;
  cur.mesh = mesh;
  cur.data = { nv: d.nv, nt: d.nt, pidx: d.pidx, pal: d.pal, S: d.S, mats: d.mats, index: d.index };
  scene3.add(mesh);
  frameCamera(d.size);
  performance.mark('model-built');
  loadingEl.hidden = true;
  setBar(vbar, 1);
  // reveal: triangles appear in the file's order (bottom to top bands), dissolving in
  const t0 = performance.now(), dur = 800, n = d.nt * 3;
  geo.setDrawRange(0, 0);
  matOpaque.uniforms.uFade.value = 0.15;
  anim = (t) => {
    const f = Math.min(1, (performance.now() - t0) / dur);
    const e = 1 - (1 - f) * (1 - f);
    geo.setDrawRange(0, Math.ceil(e * n / 3) * 3);
    matOpaque.uniforms.uFade.value = 0.15 + 0.85 * Math.min(1, f * 1.25);
    if (f >= 1) { geo.setDrawRange(0, Infinity); matOpaque.uniforms.uFade.value = 1; anim = null; preloadNext(); return false; }
    return true;
  };
  requestRender();
}

function frameCamera(size) {
  const [sx, sy, sz] = size;
  const target = new T.Vector3(0, 0, sz * 0.47);
  const r = 0.5 * Math.hypot(sx, sy, sz), rxy = 0.5 * Math.hypot(sx, sy);
  const dir = new T.Vector3(0.5, -1.0, 0.35).normalize(); // the Python viewer's start view: front, a little right, above
  const tv = Math.tan(camera.fov * Math.PI / 360), th = tv * camera.aspect;
  // fit the height in the vertical field and the footprint in the horizontal one (portrait phones: the width)
  const fit = Math.max(0.5 * sz * 1.08 / tv, rxy * 1.05 / th) + 0.6 * rxy;
  camera.position.copy(target).addScaledVector(dir, fit);
  camera.near = fit / 50; camera.far = fit * 20;
  camera.updateProjectionMatrix();
  controls.target.copy(target);
  controls.minDistance = r * 0.3;
  controls.maxDistance = fit * 4;
  controls.update();
}

function preloadNext() { // warm the HTTP cache for the next model (bytes only; nothing kept in memory)
  if (!cur) return;
  const c = index.cats[cur.ci], n = c.models[(cur.mi + 1) % c.models.length];
  if (n && n[0] !== cur.name) fetch(meshUrl(n[0])).then((r) => r.arrayBuffer()).catch(() => {});
}

function cycleScheme() {
  if (!cur || !cur.data || cur.data.S <= 1) return;
  scheme = (Math.min(scheme, cur.data.S - 1) + 1) % cur.data.S;
  sessionStorage.setItem('scheme', scheme);
  applyScheme(cur.data, cur.mesh.geometry);
  requestRender();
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

addEventListener('keydown', (e) => {
  if (e.target === search) { if (e.key === 'Escape') search.blur(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (!view.hidden) {
    if (e.key === 'ArrowRight') step(1);
    else if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'PageDown') step(10);
    else if (e.key === 'PageUp') step(-10);
    else if (e.key === 'c' || e.key === 'C') cycleScheme();
    else if (e.key === 'Escape' || e.key === 'Backspace') location.hash = catHref(index.cats[cur ? cur.ci : 0].name);
    else return;
    e.preventDefault();
  } else if (e.key === '/') { e.preventDefault(); search.focus(); }
  else if (e.key === 'Escape' && route && route.kind !== 'cats') location.hash = '#/';
});

// swipe left / right on the 3D view: a quick, mostly horizontal one-finger flick
let sw = null;
canvas.addEventListener('pointerdown', (e) => {
  sw = e.pointerType === 'touch' && e.isPrimary ? { x: e.clientX, y: e.clientY, t: performance.now(), n: 1 } : null;
});
canvas.addEventListener('pointermove', (e) => { if (sw && !e.isPrimary) sw = null; });
addEventListener('touchstart', (e) => { if (sw && e.touches.length > 1) sw = null; }, { passive: true });
canvas.addEventListener('pointerup', (e) => {
  if (!sw) return;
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
  addEventListener('hashchange', onRoute);
  onRoute();
  // warm the HTTP cache for the 3D view's code while the user browses (fetched only, not run)
  setTimeout(() => {
    for (const href of ['lib/three.min.js', 'worker.js', 'lib/meshopt_decoder.mjs']) {
      const l = document.createElement('link');
      l.rel = 'prefetch';
      l.href = href;
      document.head.appendChild(l);
    }
  }, 2500);
})();
