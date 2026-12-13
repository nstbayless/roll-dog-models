#!/usr/bin/env python3
"""Named colour schemes: the same mesh in other paint (a drow elf, a quartered herald, a camouflaged trooper).

    uv run tools/minis/schemes.py [names... | prefixes ending in _] [--render] [--list] [--tags] [--json]

For every model a faction palette covers (or just the ones named) this re-runs the model's code WITHOUT meshing,
once per scheme with sc.scheme set to the scheme's name, applies the scheme's rules to every paint point and
blends the result onto the existing PLY's vertices exactly as the build does (same nearest point, same soft
edges). It writes models/original/<name>[_base|_figure].schemes.npz (generated, gitignored: RGB and material per
vertex per scheme). A part with a .master (slim.py) is painted at full resolution and re-slimmed with every scheme
protected, rewriting its .ply and .pal.npz too. With --render it writes the strip previews/<name>_variants.webp (front view of the original and each
scheme, labelled). --list prints each model's paints (hex, material, share, base/figure); --tags prints the part
tags its paint carries. --json also writes the legacy hex-map JSON (models/original/schemes/<name>.json), which
cannot express tags, patterns or layout branches. The authoring guide is palettes/README.md.

Three powers on top of the per-paint rules:
  1. Part tags. Every paint sample carries the model-code functions that made it ("barbarian/figure/arm/axe")
     plus explicit tags (with sc.tag("shield"): ...). tag("shield") matches them, so a shield painted in the
     body's colour can still take its own colour.
  2. Patterns. stripes, halves, quarters, camo, hem, chevron and checks pick a colour from each paint point's
     position (model space, or relative to the matched part's bounds). The build's blend softens their edges.
  3. Layout branches. Model code may test sc.scheme and lay paint out differently (warpaint, a quartered tabard).
     The geometry must not change: the part table is checked against the build's.

Holy magic is gold in every scheme: holy paints (the holy glows, and any paint tagged "holy") are skipped by every
scheme rule. Only a model's OVERRIDES can change them, and doing so prints a warning.

Authoring: one module per faction or category in tools/minis/palettes/ (e.g. palettes/elves.py), so agents don't
edit the same file:

    from schemes import Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag, stripes
    MEMBERS = dict(prefixes=("elf_",), names=("elf_longbow",), categories=(), modules=())
    SCHEMES = [
        Scheme("blue", keep(base), hsv(hue(70, 160, smin=0.12), h=218), ...),
        Scheme("drow", ...),
        Scheme("autumn", ...),
    ]
    OVERRIDES = {"elf_medic": {"drow": [exact({"#e6e0cf": "#3a3440"})]}}   # run last; beat exact() and keep()

A rule is a matcher plus a change. Matchers (combine with &, |, ~): hexes(...) (the model's original hex),
mats(...), hue(lo, hi, smin, smax, vmin, vmax) in degrees (wraps: hue(330, 20)), sat(lo, hi), val(lo, hi),
lum(lo, hi) (perceived lightness 0..1), base / figure (where the paint is used), tag(...) (part tags), holy, ANY.
Changes:
    hsv(m, h=, s=, v=, dh=, ds=, dv=, mat=)   set hue/sat/value or shift (dh degrees) / scale (ds, dv) them
    to(m, "#hex" or fn(paint) -> hex, mat=)   replace the colour (and/or the material)
    ramp(m, dark, light, mat=, lo=0, hi=1)    a colour between dark and light by the paint's lightness, so a set
                                              of skin or hair tones keeps its spread (lo/hi: lightness range)
    exact({hex: "#new" or ("#new", mat)})     exact per-hex replacements; final (later rules skip them),
                                              so put exact() first and broad hue rules after it
    keep(m)                                   leave these paints alone from here on (protect skin, a base)
    stripes/halves/quarters/camo/hem/chevron/checks(m, ...)   patterns: see their docstrings
Rules run in order, each on the paint as left by the rules before it; matchers test the current colour, except
hexes(), which tests the original. A pattern does not change the paint's colour for later rules: it is laid
over the final colour at the end (pattern colour None keeps the paint's own colour there; a callable gets the
final paint, e.g. darker(0.6)). Material names: matte skin leather satin gloss metal glow clear.
Members can come from several palette modules (e.g. a category-wide module and a faction module): schemes with
the same name are merged, category modules' rules first, then faction modules'. A model's OVERRIDES run after
all of them on every paint, unfreezing first, so their exact() wins over the schemes' exact() and keep().
"""
import colorsys
import fnmatch
import importlib
import json
import os
import pkgutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import palette as pal_  # noqa: E402

ROOT = pal_.ROOT
OUT = pal_.SCHEMES

HOLY_HEXES = ("#ffd36b", "#fff1b8")  # specialists.HOLY, HOLY_LT: the holy-magic glows (with material glow)


# ---------------------------------------------------------------- paints
class Paint:
    """One paint of a model: (hex, material) as built, where it is used and the part tag it carries. orig/orig_mat
    are the original, hex/mat the current paint (after the rules so far). idx: its paint points (repaint only)."""

    def __init__(self, hex_, mat, share=0.0, where="figure", tag="", idx=None):
        self.orig, self.orig_mat = pal_.norm_hex(hex_), mat
        self.hex, self.mat = self.orig, mat
        self.share, self.where = share, where
        self.tag = tag
        self.parts = set(c for c in tag.replace("|", "/").split("/") if c)
        self.idx = idx
        self.frozen = False
        self.overlays = []
        self.holy = is_holy(self.orig, mat, tag)

    @property
    def rgb(self):
        return pal_.hex01(self.hex)

    @property
    def hsv(self):
        h, s, v = colorsys.rgb_to_hsv(*self.rgb)
        return h * 360, s, v

    @property
    def light(self):
        y = float(pal_.lin(self.rgb) @ np.array([0.2126, 0.7152, 0.0722]))
        return y ** (1 / 2.2)

    def reset(self):
        self.hex, self.mat, self.frozen, self.overlays = self.orig, self.orig_mat, False, []

    def __repr__(self):
        return f"{self.orig}/{self.orig_mat}[{self.tag}]->{self.hex}/{self.mat}"


def is_holy(hex_, mat, tag=""):
    """Holy magic keeps its gold in every scheme: the holy glows, and paint tagged "holy" (sc.tag("holy")) or made
    inside a model-code function named holy... (not the model's own function)."""
    auto, _, explicit = tag.partition("|")
    if mat == "glow" and pal_.norm_hex(hex_) in HOLY_HEXES and not any(w in tag for w in ("muzzle", "flash")):
        return True  # (muzzle flashes borrow the holy white-gold)
    if "holy" in explicit.split("/"):
        return True
    return any(c.startswith("holy") for c in auto.split("/")[1:])


def rgbhex(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return "#" + "".join(f"{int(round(x * 255)):02x}" for x in c)


def hsvhex(h, s, v):
    return rgbhex(colorsys.hsv_to_rgb((h % 360) / 360, min(max(s, 0), 1), min(max(v, 0), 1)))


def darker(f=0.7):
    """A pattern colour: the paint's own final colour, darkened (f < 1) or lightened (f > 1)."""
    from scene import shade
    return lambda p: shade(p.hex, f)


lighter = darker


# ---------------------------------------------------------------- matchers
class Match:
    def __init__(self, f):
        self.f = f

    def __call__(self, p):
        return bool(self.f(p))

    def __and__(self, o):
        return Match(lambda p: self(p) and o(p))

    def __or__(self, o):
        return Match(lambda p: self(p) or o(p))

    def __invert__(self):
        return Match(lambda p: not self(p))


ANY = Match(lambda p: True)
base = Match(lambda p: p.where == "base")
figure = Match(lambda p: p.where != "base")
holy = Match(lambda p: p.holy)


def hexes(*hs):
    s = {pal_.norm_hex(h) for h in hs}
    return Match(lambda p: p.orig in s)


def mats(*ms):
    return Match(lambda p: p.mat in ms)


def tag(*pats):
    """Paint from a tagged part. A plain word matches any tag component containing it (tag("shield") matches
    "shield", "kite_shield"); a glob (* ? [) matches whole components (tag("arm*")); a pattern with "/" matches
    the whole tag path as a glob, e.g. tag("*/hand/*"). Tags are the model-code functions on the call stack
    ("knight/figure/arm/shield") and, after a "|", the explicit sc.tag() names."""
    plain = [q for q in pats if "/" not in q and not any(c in q for c in "*?[")]
    globs = [q for q in pats if "/" not in q and any(c in q for c in "*?[")]
    paths = [q for q in pats if "/" in q]

    def f(p):
        if any(q in c for q in plain for c in p.parts):
            return True
        if any(fnmatch.fnmatchcase(c, q) for q in globs for c in p.parts):
            return True
        t = p.tag.replace("|", "/")
        return any(fnmatch.fnmatchcase(t, "*" + q.strip("*") + "*") for q in paths)
    return Match(f)


def hue(lo, hi, smin=0.08, smax=1.0, vmin=0.0, vmax=1.0):
    def f(p):
        h, s, v = p.hsv
        inside = lo <= h <= hi if lo <= hi else (h >= lo or h <= hi)
        return inside and smin <= s <= smax and vmin <= v <= vmax
    return Match(f)


def sat(lo, hi):
    return Match(lambda p: lo <= p.hsv[1] <= hi)


def val(lo, hi):
    return Match(lambda p: lo <= p.hsv[2] <= hi)


def lum(lo, hi):
    return Match(lambda p: lo <= p.light <= hi)


# ---------------------------------------------------------------- rules
class Rule:
    def __init__(self, match, change):
        self.match, self.change = match, change

    def apply(self, p):
        if not p.frozen and self.match(p):
            self.change(p)


def _set_mat(p, mat):
    if mat:
        p.mat = mat


def hsv(m, h=None, s=None, v=None, dh=0.0, ds=1.0, dv=1.0, mat=None):
    def ch(p):
        h0, s0, v0 = p.hsv
        p.hex = hsvhex((h0 if h is None else h) + dh, (s0 if s is None else s) * ds, (v0 if v is None else v) * dv)
        _set_mat(p, mat)
    return Rule(m, ch)


def to(m, colour=None, mat=None):
    def ch(p):
        if colour is not None:
            p.hex = pal_.norm_hex(colour(p) if callable(colour) else colour)
        _set_mat(p, mat)
    return Rule(m, ch)


def ramp(m, dark, light, mat=None, lo=0.0, hi=1.0):
    a, b = pal_.lin(pal_.hex01(dark)), pal_.lin(pal_.hex01(light))

    def ch(p):
        t = min(max((p.light - lo) / max(hi - lo, 1e-6), 0.0), 1.0)
        p.hex = rgbhex(pal_.srgb(a + (b - a) * t))
        _set_mat(p, mat)
    return Rule(m, ch)


def exact(mapping):
    mp = {pal_.norm_hex(k): (v if isinstance(v, tuple) else (v, None)) for k, v in mapping.items()}

    def ch(p):
        new, mat = mp[p.orig]
        if new:
            p.hex = pal_.norm_hex(new)
        _set_mat(p, mat)
        p.frozen = True  # exact is final: later rules leave it alone
    return Rule(hexes(*mp), ch)


def keep(m):
    def ch(p):
        p.frozen = True
    return Rule(m, ch)


class Scheme:
    def __init__(self, name, *rules):
        self.name, self.rules = name, list(rules)


# ---------------------------------------------------------------- patterns
def _axis(a):
    if isinstance(a, str):
        sgn = -1.0 if a.startswith("-") else 1.0
        return sgn * np.eye(3)[{"x": 0, "y": 1, "z": 2}[a.lstrip("+-")]]
    a = np.asarray(a, float)
    return a / np.linalg.norm(a)


class Pattern(Rule):
    """A rule that lays a pattern over the matched paint: per paint point, an index into colours (-1: untouched).
    Each colour is "#hex", None (the paint's own final colour) or fn(paint) -> hex. frame "part": positions
    relative to the bounds of all points the rule matched ("per": "rule"), of each distinct tag ("tag"), or of
    each side of the model (x < 0 and x >= 0: "side", for paired pauldrons and greaves);
    "model": model space in mm (the figure faces -Y, its right hand at -X, z up, the base top near z=3).
    sharp: paint-point sharpness for the pattern's points (0.97 for crisp edges); mat: their material."""

    def __init__(self, match, colours, frame="part", per="rule", sharp=None, mat=None):
        super().__init__(match, None)
        self.colours, self.frame, self.per, self.sharp, self.mat = list(colours), frame, per, sharp, mat

    def apply(self, p):
        if not p.frozen and self.match(p):
            p.overlays.append(self)

    def coord(self, X, axis):
        """Position along axis: mm in model space, or mm from the part's low end in part frame (and its length)."""
        s = X @ _axis(axis)
        if self.frame == "model":
            return s, None
        lo, hi = s.min(), s.max()
        return s - lo, max(hi - lo, 1e-6)

    def pick(self, X):  # -> int index per point (-1: leave)
        raise NotImplementedError


class stripes(Pattern):
    """Bands across `axis` (a vector or "x"/"y"/"z"), cycling through colours: width mm each, or `count` bands
    over the part. offset shifts them (mm)."""

    def __init__(self, match, colours, width=1.0, axis="z", count=None, offset=0.0, **kw):
        super().__init__(match, colours, **kw)
        self.width, self.axis, self.count, self.offset = width, axis, count, offset

    def pick(self, X):
        s, L = self.coord(X, self.axis)
        w = L / self.count if (self.count and L) else self.width
        return np.floor((s + self.offset) / w).astype(np.int64) % len(self.colours)


class halves(Pattern):
    """Two colours split across axis at `at` (a fraction of the part; mm in model frame): "x" is per pale
    (left/right), "z" per fess (top/bottom)."""

    def __init__(self, match, colours, axis="x", at=0.5, **kw):
        super().__init__(match, colours, **kw)
        self.axis, self.at = axis, at

    def pick(self, X):
        s, L = self.coord(X, self.axis)
        return (s > (self.at * L if L else self.at)).astype(np.int64)


class quarters(Pattern):
    """Quartered (heraldic): two colours alternate (a b / b a), or four go a b / c d (top-left, top-right as seen
    from the front, then the bottom row). axes: the two splitting axes; at: split points (fractions of the part)."""

    def __init__(self, match, colours, axes=("x", "z"), at=(0.5, 0.5), **kw):
        super().__init__(match, colours, **kw)
        self.axes, self.at = axes, at

    def pick(self, X):
        (s1, L1), (s2, L2) = self.coord(X, self.axes[0]), self.coord(X, self.axes[1])
        a = (s1 >= (self.at[0] * L1 if L1 else self.at[0])).astype(np.int64)  # +x: the figure's left, viewer's right
        b = (s2 < (self.at[1] * L2 if L2 else self.at[1])).astype(np.int64)  # top row first
        return a ^ b if len(self.colours) == 2 else a + 2 * b


class checks(Pattern):
    """A chequer of `size` mm squares on the two axes (three for a 3D check), cycling through colours."""

    def __init__(self, match, colours, size=1.0, axes=("x", "z"), **kw):
        super().__init__(match, colours, **kw)
        self.size, self.axes = size, axes

    def pick(self, X):
        k = sum(np.floor(self.coord(X, a)[0] / self.size).astype(np.int64) for a in self.axes)
        return k % len(self.colours)


class camo(Pattern):
    """Camouflage blotches: smooth seeded noise of blotch size `scale` mm, cut into the colours by share
    (weights, default equal; colour None keeps the paint there). Always in model space, so blotches run across
    parts."""

    def __init__(self, match, colours, scale=2.5, seed=0, weights=None, **kw):
        kw.setdefault("frame", "model")
        super().__init__(match, colours, **kw)
        self.scale, self.seed = scale, seed
        w = np.asarray(weights if weights is not None else [1.0] * len(colours), float)
        self.cuts = np.cumsum(w / w.sum())[:-1]

    def noise(self, X):
        rng = np.random.default_rng(self.seed)
        n = np.zeros(len(X))
        for oct_, amp in ((1.0, 1.0), (2.1, 0.45)):
            K = rng.normal(size=(7, 3))
            K /= np.linalg.norm(K, axis=1, keepdims=True)
            K *= rng.uniform(0.7, 1.3, (7, 1)) * oct_ * 2 * np.pi / (2.2 * self.scale)
            ph = rng.uniform(0, 2 * np.pi, 7)
            n += amp * np.sin(X @ K.T + ph).sum(1)
        return n

    def pick(self, X):
        n = self.noise(X)
        if len(n) == 0:
            return np.zeros(0, np.int64)
        q = np.quantile(n, self.cuts) if len(self.cuts) else []
        return np.searchsorted(q, n).astype(np.int64)


class hem(Pattern):
    """A band `width` mm deep at the low (or high) edge of the part along axis: a hem, cuff, rim or trim. The
    edge is that of each matched part (per="tag" gives each tagged piece its own)."""

    def __init__(self, match, colour, width=0.8, edge="low", axis="z", **kw):
        super().__init__(match, [colour], **kw)
        self.width, self.edge, self.axis = width, edge, axis

    def pick(self, X):
        s = X @ _axis(self.axis)
        d = s - s.min() if self.edge == "low" else s.max() - s
        return np.where(d < self.width, 0, -1).astype(np.int64)


class chevron(Pattern):
    """Chevron bands: a V (point="down") or ^ (point="up") of `width` mm with arms of slope `slope` (mm up per mm
    across), centred across the part on `across`. at: where the first band's point sits along axis (a fraction of
    the part, or mm in model frame); count bands, gap mm apart. colours: one colour (the rest untouched) or
    (background, band)."""

    def __init__(self, match, colours, width=0.8, at=0.5, slope=0.8, point="down", count=1, gap=0.6,
                 axis="z", across="x", centre=None, **kw):
        colours = [colours] if isinstance(colours, str) or callable(colours) else list(colours)
        super().__init__(match, colours, **kw)
        self.width, self.at, self.slope, self.point = width, at, slope, point
        self.count, self.gap, self.axis, self.across, self.centre = count, gap, axis, across, centre

    def pick(self, X):
        s, L = self.coord(X, self.axis)
        c = X @ _axis(self.across)
        cc = self.centre if self.centre is not None else (0.5 * (c.min() + c.max()) if self.frame != "model" else 0.0)
        sgn = 1.0 if self.point == "down" else -1.0
        v = s - sgn * self.slope * np.abs(c - cc) - (self.at * L if L else self.at)
        per = self.width + self.gap
        k = np.floor(v / per)
        inband = (v - k * per < self.width) & (k >= 0) & (k < self.count)
        band = 1 if len(self.colours) > 1 else 0
        return np.where(inband, band, 0 if len(self.colours) > 1 else -1).astype(np.int64)


# ---------------------------------------------------------------- palettes and membership
def palette_modules():
    """Every palettes/ module that imports; a broken one is skipped with a warning, not fatal to the rest."""
    import palettes
    import traceback
    mods = []
    for info in sorted(pkgutil.iter_modules(palettes.__path__), key=lambda i: i.name):
        try:
            mods.append(importlib.import_module(f"palettes.{info.name}"))
        except Exception as e:  # noqa: BLE001 (any error in another author's half-written module)
            tb = traceback.extract_tb(e.__traceback__)[-1]
            print(f"WARNING: skipped palettes/{info.name}.py: {type(e).__name__}: {e} "
                  f"({os.path.basename(tb.filename)}:{tb.lineno})", file=sys.stderr, flush=True)
    return mods


def _categories():
    try:
        with open(os.path.join(ROOT, "categories.json")) as fh:
            return {n: c for c, ns in json.load(fh).items() for n in ns}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def members(mod, name, cats, module):
    m = getattr(mod, "MEMBERS", {})
    if name in m.get("exclude", ()):
        return False
    return (name in m.get("names", ()) or name.startswith(tuple(m.get("prefixes", ()))) or
            cats.get(name) in m.get("categories", ()) or module in m.get("modules", ()))


def schemes_for(name, mods, cats, module):
    """[(scheme name, rules, override rules)] for a model: category modules' rules first, then faction modules';
    the model's OVERRIDES are kept apart, since they run after everything else and may change frozen paints."""
    hits = [md for md in mods if members(md, name, cats, module)]
    hits.sort(key=lambda md: 0 if getattr(md, "MEMBERS", {}).get("categories") and not
              getattr(md, "MEMBERS", {}).get("prefixes") else 1)
    order, rules, over = [], {}, {}
    # MODEL_SCHEMES = {"model": [Scheme(...), ...]}: a model's own named schemes, replacing every module's shared
    # SCHEMES for it (non-faction categories: a hermit crab wants "tide pool", not the category's "cinder")
    own = [s for md in hits for s in getattr(md, "MODEL_SCHEMES", {}).get(name, [])]
    for md in ([] if own else hits):
        for s in getattr(md, "SCHEMES", []):
            if s.name not in rules:
                order.append(s.name)
                rules[s.name], over[s.name] = [], []
            rules[s.name] += s.rules
    for s in own:
        if s.name not in rules:
            order.append(s.name)
            rules[s.name], over[s.name] = [], []
        rules[s.name] += s.rules
    for md in hits:
        for sname, extra in getattr(md, "OVERRIDES", {}).get(name, {}).items():
            if own and sname not in rules:
                continue  # an override of a shared scheme this model no longer has
            if sname not in rules:
                order.append(sname)
                rules[sname], over[sname] = [], []
            over[sname] += extra
    return [(n, rules[n], over[n]) for n in order]


def run_rules(p, rules, overrides, warn=None):
    """Apply a scheme's rules, then the model's OVERRIDES (unfrozen first), to one paint. Holy paints skip the
    scheme's rules; an override that changes one is reported through warn(paint)."""
    p.reset()
    if not p.holy:
        for r in rules:
            r.apply(p)
    p.frozen = False
    for r in overrides:
        r.apply(p)
    if p.holy and warn and (p.hex != p.orig or p.mat != p.orig_mat or p.overlays):
        warn(p)


# ---------------------------------------------------------------- legacy: per-paint JSON maps
def paints_of(name):
    """The model's paints, from its palette sidecars (or, lacking those, by running its code)."""
    found = {}
    tot = 0
    for suf in pal_.PARTS:
        z = pal_.read_pal(os.path.join(ROOT, name + suf + ".ply"))
        if z is None:
            continue
        cnt = np.bincount(z["idx"], minlength=len(z["hex"]))
        for h, m, c in zip(z["hex"], z["mat"], cnt):
            if suf == "":
                tot += c
                found.setdefault((h, m), [0, set()])[0] += c
            elif suf == "_base":
                found.setdefault((h, m), [0, set()])[1].add("base")
            else:
                found.setdefault((h, m), [0, set()])[1].add("figure")
    if not found:  # no sidecars: run the model (no meshing) and use its paint samples
        from characters import CHARACTERS
        from scene import Scene
        sc = Scene()
        CHARACTERS[name](sc)
        for g in ("base", "figure"):
            s_ = sc.select({g})
            for p in [(*s[2:3], s[5]) for s in s_.samples] + [(e[3], e[6]) for e in s_.extra]:
                k = (pal_.norm_hex(p[0]), p[1] or sc.mats.get(p[0], "matte"))
                found.setdefault(k, [0, set()])
                found[k][0] += 1
                found[k][1].add(g)
                tot += 1
    out = []
    for (h, m), (c, w) in found.items():
        out.append(Paint(h, m, c / max(tot, 1), "base" if w == {"base"} else "figure" if w == {"figure"} or not w else "both"))
    return sorted(out, key=lambda p: -p.share)


def resolve(paints, rules, overrides=()):
    """Map {"hex" or "hex/mat": [new hex or None, new mat or None]} of the paints the rules changed.
    overrides (a model's OVERRIDES) run last on every paint, frozen or not: they win over exact() and keep().
    Patterns can't be expressed in a map: they are ignored here."""
    for p in paints:
        run_rules(p, rules, overrides)
    by_hex = {}
    for p in paints:
        by_hex.setdefault(p.orig, []).append(p)
    out = {}
    for h, ps in sorted(by_hex.items()):
        vals = [[p.hex if p.hex != p.orig else None, p.mat if p.mat != p.orig_mat else None] for p in ps]
        if all(v == vals[0] for v in vals):
            if vals[0] != [None, None]:
                out[h] = vals[0]
        else:
            for p, v in zip(ps, vals):
                if v != [None, None]:
                    out[f"{h}/{p.orig_mat}"] = v
    return out


def write(name, mods, cats, module):
    sch = schemes_for(name, mods, cats, module)
    if not sch:
        return None
    paints = paints_of(name)
    data = {"model": name, "schemes": [{"name": n, "map": resolve(paints, rules, ov)} for n, rules, ov in sch]}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".json"), "w") as fh:  # one paint per line: small, readable diffs
        fh.write('{"model": %s, "schemes": [\n' % json.dumps(name))
        for i, sc_ in enumerate(data["schemes"]):
            rows = [f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in sc_["map"].items()]
            fh.write(' {"name": %s, "map": {\n%s\n }}%s\n' % (json.dumps(sc_["name"]), ",\n".join(rows),
                                                              "," if i < len(data["schemes"]) - 1 else ""))
        fh.write("]}\n")
    return data


# ---------------------------------------------------------------- re-paint: per paint point, onto the PLY
class PointSet:
    """A scene's paint points (Scene.paint_points) grouped into Paints by (hex, material, base/figure, tag)."""

    def __init__(self, pts, mats_):
        n = len(pts)
        self.P = np.array([p[:3] for p in pts], np.float32).reshape(n, 3)
        self.S = np.array([p[4] for p in pts], np.float32)
        self.reach = np.array([max(p[7], 0.05) for p in pts], np.float32)
        keys, gidx = {}, np.empty(n, np.int64)
        for i, p in enumerate(pts):
            k = (pal_.norm_hex(p[3]), p[6] or mats_.get(p[3], "matte"), "base" if p[9] == "base" else "figure", p[8])
            gidx[i] = keys.setdefault(k, len(keys))
        order = np.argsort(gidx, kind="stable")
        bounds = np.searchsorted(gidx[order], np.arange(len(keys) + 1))
        self.paints = [Paint(h, m, 0.0, w, t, order[bounds[j]:bounds[j + 1]]) for j, (h, m, w, t) in enumerate(keys)]
        self.gidx = gidx

    def set_share(self, nearest):
        """Share of the surface per (hex, material), from the vertices' nearest points (as the old sidecars)."""
        cnt = np.bincount(self.gidx[nearest], minlength=len(self.paints)).astype(float)
        by = {}
        for p, c in zip(self.paints, cnt):
            by[(p.orig, p.orig_mat)] = by.get((p.orig, p.orig_mat), 0) + c
        tot = max(cnt.sum(), 1)
        for p in self.paints:
            p.share = by[(p.orig, p.orig_mat)] / tot

    def evaluate(self, rules, overrides=(), warn=None):
        """(linear RGB, material id, sharpness) per point under a scheme."""
        from materials import ID
        for p in self.paints:
            run_rules(p, rules, overrides, warn)
        n = len(self.P)
        C = np.empty((n, 3), np.float32)
        M = np.empty(n, np.uint8)
        S = self.S.copy()
        for p in self.paints:
            C[p.idx] = pal_.lin(pal_.hex01(p.hex))
            M[p.idx] = ID[p.mat]
        pats = []
        for p in self.paints:
            for r in p.overlays:
                if r not in pats:
                    pats.append(r)
        for r in pats:  # in rule order, so later patterns lie over earlier ones
            members_ = [p for p in self.paints if r in p.overlays]
            if r.per == "tag":
                sets = {}
                for p in members_:
                    sets.setdefault(p.tag, []).append(p)
                sets = list(sets.values())
            else:
                sets = [members_]
            for ps in sets:
                idx = np.concatenate([p.idx for p in ps])
                X = self.P[idx].astype(np.float64)
                if r.per == "side":  # left and right pieces (pauldrons, greaves) each get their own pattern
                    k = np.empty(len(idx), np.int64)
                    for side in (X[:, 0] < 0, X[:, 0] >= 0):
                        if side.any():
                            k[side] = r.pick(X[side])
                else:
                    k = r.pick(X)
                o = 0
                for p in ps:
                    kk = k[o:o + len(p.idx)]
                    o += len(p.idx)
                    for ci, col in enumerate(r.colours):
                        if col is None:
                            continue
                        sel = p.idx[kk == ci]
                        if not len(sel):
                            continue
                        C[sel] = pal_.lin(pal_.hex01(col(p) if callable(col) else col))
                        if r.mat:
                            M[sel] = ID[r.mat]
                        if r.sharp is not None:
                            S[sel] = r.sharp
        return C, M, S


class GeometryChanged(Exception):
    pass


def model_scene(name, scheme=None):
    from characters import CHARACTERS
    from scene import Scene
    sc = Scene()
    sc.scheme = scheme
    CHARACTERS[name](sc)
    return sc


def repaint(name, mods, cats, module, verbose=True, parts=None):
    """Write <name>[_base|_figure].schemes.npz for a model's schemes; returns stats, or None if no palette covers it.
    A part with a current .master is painted at full resolution and then re-slimmed (slim.py) with every scheme
    protected, writing its .ply, .pal.npz and .schemes.npz; an old full PLY is painted as it is.
    parts: only these suffixes ("", "_base", "_figure"; default all present)."""
    from materials import read_ply, read_master, MASTER
    import slim
    sch = schemes_for(name, mods, cats, module)
    if not sch:
        return None
    t0 = time.perf_counter()
    plys = [(suf, os.path.join(ROOT, name + suf + ".ply")) for suf in pal_.PARTS
            if (parts is None or suf in parts) and (os.path.exists(os.path.join(ROOT, name + suf + ".ply"))
                                                    or os.path.exists(os.path.join(ROOT, name + suf + MASTER)))]
    if not plys:
        print(f"  {name}: no PLY (build it first)")
        return None
    base_sc = model_scene(name)
    branches = base_sc.scheme_read
    table0 = base_sc.table
    t_model = time.perf_counter() - t0
    warned = set()

    def warn(p):
        if (p.orig, p.tag) not in warned:
            warned.add((p.orig, p.tag))
            print(f"  WARNING {name}: an OVERRIDE recolours holy paint {p.orig}/{p.orig_mat} [{p.tag}] -> "
                  f"{p.hex}/{p.mat}: holy magic stays gold in every scheme", flush=True)

    def part_scene(sc, suf):
        return sc if not suf else sc.select({suf[1:]})

    stats = dict(model=name, parts=[], schemes=[n for n, _, _ in sch], branches=branches)
    work = {}
    for suf, ply in plys:
        src = slim.source(ply) if slim.available() else ply
        mesh, pal = read_master(src) if src.endswith(MASTER) else (read_ply(ply), None)
        s_ = part_scene(base_sc, suf)
        ps = PointSet(s_.paint_points(), s_.mats)
        work[suf] = dict(ply=ply, mesh=mesh, V=np.asarray(mesh.points, np.float32), ps=ps, jobs=[],
                         master=src.endswith(MASTER), pal=pal)
    for k, (sname, rules, ov) in enumerate(sch):
        sc = None
        if branches:
            sc = model_scene(name, sname)
            if not np.array_equal(sc.table, table0):
                raise GeometryChanged(f"{name}: the '{sname}' layout branch changed the geometry (the part table "
                                      "differs from the build's); only paint may depend on sc.scheme")
        for suf, w in work.items():
            ps = w["ps"] if sc is None else PointSet(part_scene(sc, suf).paint_points(), part_scene(sc, suf).mats)
            w["jobs"].append((k, ps, rules, ov))
    for suf, w in work.items():
        bl = pal_.Blender(w["V"])
        ps0 = w["ps"]
        ps0.set_share(bl.nearest(ps0.P, ps0.S, ps0.reach))
        share = {(p.orig, p.orig_mat): p.share for p in ps0.paints}
        evals = [(-1, ps0, *ps0.evaluate([]))]  # the original, blended with the rest: checks the PLY
        for k, ps, rules, ov in w["jobs"]:
            if ps is not ps0:
                for p in ps.paints:
                    p.share = share.get((p.orig, p.orig_mat), 0.0)
            evals.append((k, ps, *ps.evaluate(rules, ov, warn)))
        rgb, mat = [None] * len(sch), [None] * len(sch)
        batches = {}  # schemes with the same points and sharpness share one blend
        for k, ps, C, M, S in evals:
            batches.setdefault((id(ps), S.tobytes()), []).append((k, ps, C, M, S))
        for jobs in batches.values():
            ps, S = jobs[0][1], jobs[0][4]
            out, near = bl(ps.P, np.concatenate([j[2] for j in jobs], 1), S, ps.reach)
            for i, (k, _, _, M, _) in enumerate(jobs):
                if k < 0:
                    diff = np.abs(pal_.to_u8(out[:, 3 * i:3 * i + 3]).astype(int) - w["mesh"].point_data["RGB"]).max(1)
                    stats["parts"].append(dict(part=name + suf, verts=len(w["V"]), points=len(ps0.P),
                                               paints=len(ps0.paints), off=float((diff > 8).mean())))
                else:
                    rgb[k], mat[k] = pal_.to_u8(out[:, 3 * i:3 * i + 3]), M[near]
        if w["master"]:
            slim.finish_part(w["ply"], w["mesh"], w["pal"], [n for n, _, _ in sch], np.stack(rgb), np.stack(mat),
                             verbose=verbose)
        else:
            pal_.save_schemes(w["ply"], [n for n, _, _ in sch], np.stack(rgb), np.stack(mat), w["V"])
    stats["secs"] = time.perf_counter() - t0
    if verbose:
        print(f"{name}: " + ", ".join(stats["schemes"]) + (" (layout branches)" if branches else "")
              + f" | {stats['secs']:.1f}s (model {t_model:.1f}s) | "
              + "; ".join(f"{p['part']} {p['verts']:,} verts, {p['points']:,} pts, {p['paints']} paints"
                          + (f", {p['off'] * 100:.1f}% of verts differ from the PLY: rebuild it" if p["off"] > 0.02 else "")
                          for p in stats["parts"]), flush=True)
    return stats


# ---------------------------------------------------------------- previews
def render_strip(name, out=None):
    """previews/<name>_variants.webp: front views of the original and each scheme. Scheme names are internal (for
    authoring only) and never shown: the panels are labelled by number."""
    import pyvista as pv
    from materials import read_ply, add_painted, save_image
    ply = os.path.join(ROOT, name + ".ply")
    mesh = read_ply(ply)
    views = [("original", mesh)] + pal_.variants(mesh, ply)
    pv.OFF_SCREEN = True
    pl = pv.Plotter(shape=(1, len(views)), window_size=(460 * len(views), 760), border=False)
    for i, (label, m) in enumerate(views):
        pl.subplot(0, i)
        pl.set_background("#2b2d35", top="#4a4e5c")
        add_painted(pl, m.rotate_x(-90))
        pl.add_text("original" if i == 0 else f"{i}", position="upper_edge", font_size=14, color="white")
        pl.view_vector((0.25, 0.12, 1), viewup=(0, 1, 0)); pl.reset_camera(); pl.camera.zoom(1.5)
    out = out or os.path.join(ROOT, "previews", name + "_variants.webp")
    save_image(pl.screenshot(return_img=True), out)
    pl.close()
    old = os.path.join(ROOT, "previews", name + "_variants.png")
    if out.endswith(".webp") and os.path.exists(old):
        os.remove(old)  # the old PNG strip
    return out


def list_tags(name):
    """Print the part tags of a model's paint (share of paint points, paints used) to author tag rules from."""
    sc = model_scene(name)
    pts = sc.paint_points()
    by = {}
    for p in pts:
        d = by.setdefault(p[8], [0, set()])
        d[0] += 1
        d[1].add(pal_.norm_hex(p[3]))
    print(name + (" (has layout branches)" if sc.scheme_read else ""))
    for t, (c, hs) in sorted(by.items(), key=lambda kv: -kv[1][0]):
        print(f"   {c / len(pts) * 100:5.1f}%  {t}   " + " ".join(sorted(hs)[:8]) + (" ..." if len(hs) > 8 else ""))


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="*", help="models, or prefixes ending in _ (default: every covered model)")
    ap.add_argument("--render", action="store_true", help="also write previews/<name>_variants.webp")
    ap.add_argument("--list", action="store_true", help="print the models' paints instead of writing")
    ap.add_argument("--tags", action="store_true", help="print the part tags of the models' paint instead of writing")
    ap.add_argument("--json", action="store_true", help="also write the legacy JSON maps (no tags or patterns)")
    ap.add_argument("--log", help="append one JSON line of stats per model to this file")
    a = ap.parse_args()
    from characters import CHARACTERS
    mods, cats = palette_modules(), _categories()
    names = list(CHARACTERS)
    if a.names:
        names = [n for n in names if n in a.names or any(q.endswith("_") and n.startswith(q) for q in a.names)]
    for name in names:
        module = getattr(CHARACTERS[name], "__module__", "")
        if a.list:
            print(name, module, cats.get(name, ""))
            for p in paints_of(name):
                h, s, v = p.hsv
                print(f"   {p.orig} {p.orig_mat:<7} {p.share * 100:5.1f}%  {p.where:<6} h{h:4.0f} s{s:.2f} v{v:.2f} L{p.light:.2f}")
            continue
        if a.tags:
            list_tags(name)
            continue
        if a.json and write(name, mods, cats, module) is None:
            continue
        try:
            st = repaint(name, mods, cats, module)
        except Exception as e:  # noqa: BLE001 (keep going: one broken model shouldn't stop the batch)
            print(f"{name}: FAILED {type(e).__name__}: {e}", flush=True)
            st = dict(model=name, error=f"{type(e).__name__}: {e}")
        if st is None:
            if a.names:
                print(f"{name}: no palette module covers it")
            continue
        if a.log:
            with open(a.log, "a") as fh:
                fh.write(json.dumps(st) + "\n")
        if a.render and "error" not in st:
            print("  ", render_strip(name), flush=True)


if __name__ == "__main__":
    main()
