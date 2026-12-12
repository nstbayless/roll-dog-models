#!/usr/bin/env python3
"""pfp cam: a square portrait thumbnail per model (the face, or whatever says what the model is), for a game HUD.

Each model's camera and lights live in models/original/pfp/<name>.json (format: see GUIDE.md, "pfp cam"):
camera position / focal point / view-up in the PLY's own frame (Z-up mm), a perspective view angle or a parallel
scale, one point light and an ambient light. No resolution is stored: the frame is square.

    uv run tools/minis/pfp.py NAME...            render models/original/previews/pfp/<name>.png (--size 32)
    uv run tools/minis/pfp.py --init NAME...     write a starting JSON (skips existing ones unless --force)
    uv run tools/minis/pfp.py --sheet NAME... --out sheet.png   contact sheet: 32 px (shown 4x, nearest) + 128 px

NAME may be a glob over the models (pa_*, 'sq_*'). Thumbnails are rendered supersampled and box-filtered down to
the size, as a game would bake them. viewer.py shows the same view with p.
"""
import argparse
import fnmatch
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyvista as pv  # noqa: E402

from materials import read_ply, add_painted, NAMES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent / "models" / "original"
DIR = ROOT / "pfp"  # tracked: one small JSON per model
OUT = ROOT / "previews" / "pfp"  # generated
BACKGROUND = "#454b58"  # mid grey-blue, lighter toward the top (BACKGROUND_TOP): dark subjects stay apart
BACKGROUND_TOP = "#68707f"
KEY = "#fff2de"  # default key light: warm white
AMBIENT = "#c6d0e4"  # default ambient: cool, soft
PART_SUFFIXES = ("_base", "_figure")
# key-light shadows (set_shadows): the strength is the share of the key a shadow takes away (the rest, plus the
# ambient, fills it); the map's resolution, and the exponential-shadow-map constant: higher is a sharper, darker
# contact edge (it scales the light's depth range, near to far over the model, to 0..1)
SHADOW_STRENGTH = 0.65
SHADOW_RES = 2048
SHADOW_EXP = 50.0
SHADOW_CONE_MIN, SHADOW_CONE_MAX = 8.0, 85.0


# ---------------------------------------------------------------- data
def path(name):
    return DIR / f"{name}.json"


def load(name):
    try:
        return json.loads(path(name).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def save(name, spec):
    DIR.mkdir(parents=True, exist_ok=True)
    path(name).write_text(dumps(spec) + "\n")


def dumps(spec):
    """JSON with short numeric lists on one line."""
    def r(v):
        if isinstance(v, (float, np.floating)):
            return round(float(v), 3)
        if isinstance(v, np.integer):
            return int(v)
        if isinstance(v, (list, tuple, np.ndarray)):
            return [r(x) for x in v]
        if isinstance(v, dict):
            return {k: r(x) for k, x in v.items()}
        return v
    s = json.dumps(r(spec), indent=2)
    import re
    return re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda m: "[" + " ".join(m.group(1).split()) + "]", s)


def models():
    """Whole-model names (PLYs in models/original, split parts excluded)."""
    return sorted(p.stem for p in ROOT.glob("*.ply") if not p.stem.endswith(PART_SUFFIXES))


def expand(patterns):
    allm = models()
    out = []
    for p in patterns:
        hits = [m for m in allm if fnmatch.fnmatchcase(m, p)] if any(c in p for c in "*?[") else [p]
        out += [h for h in hits if h not in out]
    return out


def load_mesh(name, scheme=None):
    """The whole model as the viewer shows it (base included), in a named colour scheme if given."""
    ply = ROOT / f"{name}.ply"
    mesh = read_ply(str(ply))
    if scheme:
        import palette
        for label, m in palette.variants(mesh, str(ply)):
            if label == scheme or label.split(" (")[0] == scheme:
                return m
    return mesh


# ---------------------------------------------------------------- rendering
def _rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def set_ambient(actors, ambient):
    """Ambient light as colour x intensity, multiplying each material's own ambient coefficient (materials.PHONG)
    and the paint colour. VTK has no tinted ambient light, so a fragment-shader line scales the ambient term.
    Glow parts keep their own untinted ambient: they read as lit from within."""
    r, g, b = (x * float(ambient.get("intensity", 1.0)) for x in _rgb(ambient.get("color", "#ffffff")))
    code = f"//VTK::Color::Impl\n  ambientColor *= vec3({r:.4f}, {g:.4f}, {b:.4f});\n"
    for a in actors:
        sp = a.GetShaderProperty()
        sp.ClearAllFragmentShaderReplacements()
        if getattr(a, "_pfp_glow", False):
            continue
        sp.AddFragmentShaderReplacement("//VTK::Color::Impl", True, code, False)


def add_model(pl, mesh):
    actors = add_painted(pl, mesh)
    if "material" in mesh.point_data:  # mark glow actors (add_painted: one actor per face material, in id order)
        mat = np.asarray(mesh.point_data["material"])
        faces = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:]
        ids = np.unique(np.where(mat[faces[:, 0]] == mat[faces[:, 1]], mat[faces[:, 0]], mat[faces[:, 2]]))
        if len(ids) == len(actors):
            for a, m in zip(actors, ids):
                a._pfp_glow = NAMES[m] == "glow"
    return actors


def shadow_strength(spec):
    """How much of the key light a shadow removes: spec "shadows" is false (none), true (the default) or a number."""
    s = spec.get("shadows", True)
    if s is False or s is None:
        return 0.0
    return SHADOW_STRENGTH if s is True else float(np.clip(float(s), 0.0, 1.0))


def cone_for(ren, cam_spec, light_pos):
    """Half-angle (degrees) of a spot cone from the light that holds everything the camera can see of the model:
    the view frustum's corners at the near and far depths of the model's bounds. A spot this wide is the point
    light everywhere in the picture; the shadow map spans the cone, so the tighter it is the finer the map."""
    b = np.asarray(ren.ComputeVisiblePropBounds(), float)
    if not np.all(np.isfinite(b)) or b[1] < b[0]:
        return SHADOW_CONE_MAX
    pos, foc = np.asarray(cam_spec["position"], float), np.asarray(cam_spec["focal_point"], float)
    fwd = _unit(foc - pos)
    up = np.asarray(cam_spec.get("view_up", (0, 0, 1)), float)
    up = _unit(up - fwd * fwd.dot(up))
    right = np.cross(fwd, up)
    box = np.array([[x, y, z] for x in b[0:2] for y in b[2:4] for z in b[4:6]])
    depth = (box - pos) @ fwd
    dist = float(np.linalg.norm(foc - pos))
    near, far = max(float(depth.min()), 0.05 * dist), max(float(depth.max()), 0.06 * dist)
    if cam_spec.get("projection", "perspective") == "parallel":
        half = lambda t: float(cam_spec["parallel_scale"])  # noqa: E731
    else:
        tn = math.tan(math.radians(float(cam_spec.get("view_angle", 30)) / 2))
        half = lambda t: t * tn  # noqa: E731
    L = np.asarray(light_pos, float)
    axis = _unit(foc - L)
    worst = 0.0
    for t in (near, dist, far):
        h = half(t)
        for sx in (-1, 1):
            for sy in (-1, 1):
                p = pos + fwd * t + (right * sx + up * sy) * h
                worst = max(worst, math.degrees(math.acos(float(np.clip(_unit(p - L).dot(axis), -1, 1)))))
    return float(np.clip(worst * 1.08 + 2.0, SHADOW_CONE_MIN, SHADOW_CONE_MAX))


def set_shadows(ren, light, spec, cam_spec):
    """Shadow-map the key light (VTK's vtkShadowMapPass: exponential shadow maps, positional lights only as spots
    under 90 degrees), or switch the pass off. The light becomes a spot aimed at the focal point with a cone just
    wide enough for the picture (cone_for) and no cone falloff, so it still lights exactly as the point light."""
    strength = shadow_strength(spec)
    if strength <= 0 or not hasattr(ren, "enable_shadows"):
        if hasattr(ren, "disable_shadows"):
            ren.disable_shadows()
        return
    light.cone_angle = cone_for(ren, cam_spec, light.position)
    light.exponent = 0  # no falloff toward the cone's edge
    light.shadow_attenuation = strength  # 1 - strength of the key stays in the shadow
    ren.enable_shadows()
    smp = getattr(getattr(ren, "_render_passes", None), "_shadow_map_pass", None)
    if smp is not None:
        baker = smp.GetShadowMapBakerPass()
        baker.SetResolution(SHADOW_RES)
        baker.SetExponentialConstant(SHADOW_EXP)


def apply(pl, actors, spec, renderer=None):
    """Point the plotter's camera and lights at the spec: one point light plus the ambient, nothing else. The light
    casts shadows (see set_shadows) unless the spec says "shadows": false."""
    ren = renderer or pl.renderer
    c = spec["camera"]
    ren.RemoveAllLights()
    li = spec["light"]
    light = pv.Light(position=tuple(li["position"]), focal_point=tuple(c["focal_point"]),
                     color=li.get("color", KEY), intensity=float(li.get("intensity", 1.0)), light_type="scene light")
    light.positional = True
    light.cone_angle = 90  # >= 90: a point light, not a spot (set_shadows narrows it to a wide spot)
    ren.AddLight(light)
    set_shadows(ren, light, spec, c)
    set_ambient(actors, spec.get("ambient", {}))
    cam = ren.GetActiveCamera()
    cam.SetPosition(*c["position"])
    cam.SetFocalPoint(*c["focal_point"])
    cam.SetViewUp(*c.get("view_up", (0, 0, 1)))
    if c.get("projection", "perspective") == "parallel":
        cam.ParallelProjectionOn()
        cam.SetParallelScale(float(c["parallel_scale"]))
    else:
        cam.ParallelProjectionOff()
        cam.SetViewAngle(float(c.get("view_angle", 30)))
    ren.ResetCameraClippingRange()
    lo, hi = cam.GetClippingRange()
    cam.SetClippingRange(max(lo * 0.5, 0.05), hi * 1.5)


def render_array(name, spec=None, sizes=(32,), ss=None, mesh=None):
    """{size: uint8 (size, size, 3)} for each size: one supersampled render, box-filtered down."""
    spec = spec or load(name)
    if spec is None:
        raise SystemExit(f"no pfp cam for {name}: run pfp.py --init {name}")
    top = max(sizes)
    big = top * (ss or max(2, math.ceil(512 / top)))
    big = math.lcm(*sizes) * math.ceil(big / math.lcm(*sizes))
    if mesh is None:
        mesh = load_mesh(name, spec.get("scheme"))
    pl = pv.Plotter(off_screen=True, window_size=(big, big), lighting="none")
    pl.set_background(spec.get("background", BACKGROUND), top=spec.get("background_top"))
    actors = add_model(pl, mesh)
    apply(pl, actors, spec)
    pl.camera_set = True  # or pyvista resets the camera to the whole model on the first render
    img = pl.screenshot(return_img=True)[:, :, :3].astype(np.float32)
    pl.close()
    out = {}
    for s in sizes:
        f = img.shape[0] // s
        out[s] = img[:s * f, :s * f].reshape(s, f, s, f, 3).mean((1, 3)).round().clip(0, 255).astype(np.uint8)
    return out


def write_png(arr, out):
    from PIL import Image
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(out)


def render(name, size=32, out=None, spec=None):
    """Render one pfp cam to a PNG (default models/original/previews/pfp/<name>.png); returns the path.
    spec: a spec dict instead of the model's JSON."""
    out = out or OUT / f"{name}.png"
    write_png(render_array(name, spec, sizes=(size,))[size], out)
    return out


def sheet(names, out, cols=5):
    """Contact sheet: per model the 32 px thumbnail shown 4x with nearest-neighbour, then the 128 px one, labelled."""
    from PIL import Image, ImageDraw
    tw, th, lab = 128 * 2 + 8, 128, 14
    rows = math.ceil(len(names) / cols)
    W, H = cols * (tw + 16) + 16, rows * (th + lab + 16) + 16
    img = Image.new("RGB", (W, H), (20, 20, 24))
    d = ImageDraw.Draw(img)
    for k, n in enumerate(names):
        x, y = 16 + (k % cols) * (tw + 16), 16 + (k // cols) * (th + lab + 16)
        try:
            a = render_array(n, sizes=(32, 128))
        except Exception as e:  # keep going: show the failure in its cell
            d.text((x, y), f"{n}: {e}"[:40], fill=(255, 120, 100))
            continue
        img.paste(Image.fromarray(a[32]).resize((128, 128), Image.NEAREST), (x, y))
        img.paste(Image.fromarray(a[128]), (x + 128 + 8, y))
        write_png(a[32], OUT / f"{n}.png")
        d.text((x, y + th + 2), n + ("" if not (load(n) or {}).get("auto") else "  (auto)"), fill=(220, 214, 190))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


# ---------------------------------------------------------------- auto-initialiser
CAP = None  # while not None, the hooks below record heads / eyes here (opt-in: no effect on builds)


def _hooks():
    """Import the model registry with capture hooks on Figure.head and monsters.eyes. They only record row
    indices (the rows' final positions are read after the model function returns, so later scaling, posing or
    rotation is included) and change nothing in the scene."""
    import body
    import monsters
    if not getattr(body.Figure.head, "_pfp", False):
        orig_head = body.Figure.head

        def head(self, *a, **kw):
            i0 = len(self.sc.rows)
            r = orig_head(self, *a, **kw)
            if CAP is not None:
                CAP.append(("figure", self, self.sc, i0, None))
            return r
        head._pfp = True
        body.Figure.head = head
        orig_eyes = monsters.eyes

        def eyes(sc, F, x, *a, **kw):
            i0 = len(sc.rows)
            r = orig_eyes(sc, F, x, *a, **kw)
            if CAP is not None:
                CAP.append(("eyes", F, sc, i0, x))
            return r
        monsters.eyes = eyes  # before characters is imported, so every `from monsters import eyes` gets it
    from characters import CHARACTERS
    return CHARACTERS


def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def find_face(name, mesh, scene=True):
    """(point, forward, size, how): the face centre, the direction it looks, a frame height in mm (the head),
    and which method found it. scene=False skips constructing the model's scene (mesh heuristic only: cheap)."""
    global CAP
    P = np.asarray(mesh.points)
    lo, hi = P.min(0), P.max(0)
    centre = (lo + hi) / 2
    fig = None
    CAP = []
    try:
        from sdf import PRM, T_CAPS, T_ELLIP
        reg = _hooks() if scene else {}
        if name in reg:
            from scene import Scene
            sc = Scene()
            fig = reg[name](sc)
    except Exception as e:  # a model that fails to construct: fall back to the mesh
        print(f"  {name}: scene construction failed ({e}); using the mesh")
    caps, CAP = CAP, None

    def near_mesh(p, tol):
        return np.min(np.linalg.norm(P - p, axis=1)) < tol

    figs = []
    for kind, obj, sc, i0, x in caps:
        if kind != "figure":
            continue
        row = sc.rows[i0]
        if int(row[0]) != T_ELLIP:
            continue
        H = row[3:6].astype(float)
        s = float(row[PRM + 5]) / 1.75
        nose = sc.rows[i0 + 6] if i0 + 6 < len(sc.rows) else None
        if nose is not None and int(nose[0]) == T_CAPS:
            fwd = nose[PRM + 3:PRM + 6].astype(float) - H
        else:
            fwd = obj.hp(0, -1, 0) - obj.J["head"]
        figs.append((obj is fig, H[2], H, _unit(fwd), s))
    figs = [f for f in figs if near_mesh(f[2], 3 * f[4])]
    if figs:
        _, _, H, fwd, s = max(figs, key=lambda f: (f[0], f[1]))
        return H, fwd, 6.6 * s, "figure"
    eyes = []
    for kind, F, sc, i0, x in caps:
        if kind != "eyes" or i0 + 1 >= len(sc.rows):
            continue
        a, b = sc.rows[i0][3:6].astype(float), sc.rows[i0 + 1][3:6].astype(float)
        s = np.linalg.norm(a - b) / max(2 * x, 1e-6)
        eyes.append(((a + b) / 2, _unit(F.f), s))
    eyes = [e for e in eyes if near_mesh(e[0], 3 * e[2])]
    if eyes:
        E, fwd, s = max(eyes, key=lambda e: e[2])
        return E - fwd * 0.6 * s, fwd, 3.6 * s, "eyes"
    if fig is not None and "head" in getattr(fig, "J", {}):
        H = np.asarray(fig.J["head"], float)
        if near_mesh(H, 4.0):
            d = H - centre
            d[2] = 0
            fwd = _unit(d) if np.linalg.norm(d) > 0.15 * np.linalg.norm(hi - lo) else np.array([0, -1.0, 0])
            return H, fwd, max(6.0, 0.24 * (hi[2] - lo[2])), "head joint"
    # mesh heuristic: the top-front of the model (above the base), looking out along -Y
    z0 = lo[2] + (3.2 if lo[2] < 1.0 and np.any(P[:, 2] > 3.5) else 0.0)
    h = hi[2] - z0
    top = P[P[:, 2] > z0 + 0.65 * h]
    front = top[top[:, 1] < np.percentile(top[:, 1], 35)] if len(top) > 20 else top
    p = front.mean(0) if len(front) else centre
    return p, np.array([0, -1.0, 0]), float(np.clip(0.4 * h, 6.0, 30.0)), "mesh"


AIM = dict(yaw=30.0, elev=-4.0, drop=0.04, roll=0.0, view_angle=30.0, key_yaw=-35.0, key_elev=45.0, key=KEY,
           key_intensity=1.6, ambient=AMBIENT, ambient_intensity=1.4, bg=BACKGROUND, bg_top=BACKGROUND_TOP)


def frame(at, fwd, size, yaw=30.0, elev=-4.0, drop=0.04, roll=0.0, view_angle=30.0, key_yaw=-35.0, key_elev=45.0,
          key=KEY, key_intensity=1.6, ambient=AMBIENT, ambient_intensity=1.4, bg=BACKGROUND, bg_top=BACKGROUND_TOP, **_):
    """A pfp spec looking at `at` (the face) from in front of it. fwd: where the subject looks (only its horizontal
    part counts); size: frame height in mm at the subject; yaw: degrees the camera swings round from straight in
    front (+ = toward the subject's left, its +X when it faces -Y); elev: degrees above (+) or below (-) the face;
    drop: lowers the frame centre by this fraction of size (head and shoulders: the head sits high); roll: a dutch
    tilt in degrees. The key light comes from key_yaw degrees round from the camera and key_elev up."""
    up = np.array([0, 0, 1.0])
    f = np.asarray(fwd, float).copy()
    f[2] = 0
    f = _unit(f) if np.linalg.norm(f) > 1e-6 else np.array([0, -1.0, 0])

    def dirn(y, e):
        c, s = math.cos(math.radians(y)), math.sin(math.radians(y))
        h = np.array([f[0] * c - f[1] * s, f[0] * s + f[1] * c, 0])
        return math.cos(math.radians(e)) * h + math.sin(math.radians(e)) * up
    focal = np.asarray(at, float) - up * drop * size
    d = (size / 2) / math.tan(math.radians(view_angle / 2))
    v = dirn(yaw, elev)
    pos = focal + v * d
    vu = up - v * v.dot(up)
    vu = _unit(vu) if np.linalg.norm(vu) > 1e-6 else _unit(-f)
    if roll:  # rotate the view-up about the view direction
        r = math.radians(roll)
        vu = vu * math.cos(r) + np.cross(-v, vu) * math.sin(r)
    light = focal + dirn(yaw + key_yaw, key_elev) * d * 2.5
    return {
        "camera": {"position": list(pos), "focal_point": list(focal), "view_up": list(vu),
                   "projection": "perspective", "view_angle": view_angle},
        "light": {"position": list(light), "color": key, "intensity": key_intensity},
        "ambient": {"color": ambient, "intensity": ambient_intensity},
        "background": bg,
        **({"background_top": bg_top} if bg_top else {}),
    }


def init(name, mesh=None, aim=None, fresh=False, scene=True):
    """A spec for the model. aim: overrides of the framing parameters (at, fwd, size and frame()'s keywords).
    Starts from the stored "aim" of an existing JSON unless fresh, else from the face finder."""
    old = None if fresh else load(name)
    base = dict(old["aim"]) if old and "aim" in old else None
    how = None
    if base is None:
        mesh = mesh if mesh is not None else load_mesh(name)
        p, fwd, size, how = find_face(name, mesh, scene)
        base = dict(AIM, at=list(p), fwd=list(fwd), size=size)
    base.update(aim or {})
    spec = frame(**base)
    if old and old.get("scheme"):
        spec["scheme"] = old["scheme"]
    if old and old.get("note"):
        spec["note"] = old["note"]
    spec["aim"] = base  # the framing parameters, so `--init NAME --aim yaw=40` adjusts from here
    if how and not aim:
        spec["auto"] = how  # untouched by a person or agent yet
    return spec


def parse_aim(items):
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        if k not in AIM and k not in ("at", "fwd", "size"):
            raise SystemExit(f"unknown aim key {k!r}: one of at, fwd, size, {', '.join(AIM)}")
        if v.startswith("#") or k in ("key", "ambient", "bg", "bg_top"):
            out[k] = v
        elif "," in v:
            out[k] = [float(x) for x in v.split(",")]
        else:
            out[k] = float(v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--size", type=int, default=32)
    ap.add_argument("--init", action="store_true", help="write a starting pfp JSON per model")
    ap.add_argument("--force", action="store_true", help="with --init: start again from the face finder")
    ap.add_argument("--aim", nargs="+", metavar="KEY=VALUE",
                    help="with --init: framing overrides, e.g. yaw=45 elev=-20 size=9 at=0,-1,26 fwd=0,-1,0 "
                         "key=#ffe8cc bg=#30343c (see frame())")
    ap.add_argument("--sheet", action="store_true", help="contact sheet of the names to --out")
    ap.add_argument("--out", help="sheet file (default pfp_sheet.png), or with one NAME its thumbnail's file")
    ap.add_argument("--spec", help="render with this spec JSON file instead of the model's")
    ap.add_argument("--cols", type=int, default=5)
    a = ap.parse_args()
    names = expand(a.names)
    if not names:
        ap.error("no models given")
    if a.init:
        aim = parse_aim(a.aim)
        for n in names:
            if path(n).exists() and not (a.force or aim):
                print(f"{n}: exists (--force to start again, --aim to adjust)")
                continue
            spec = init(n, aim=aim, fresh=a.force)
            save(n, spec)
            print(f"{n}: {spec.get('auto', 'aimed')}  at {dumps(spec['aim']['at'])} size {spec['aim']['size']:.1f}")
    elif a.sheet:
        print(sheet(names, a.out or "pfp_sheet.png", a.cols))
    else:
        spec = json.loads(Path(a.spec).read_text()) if a.spec else None
        for n in names:
            print(render(n, a.size, a.out if len(names) == 1 else None, spec))


if __name__ == "__main__":
    main()
