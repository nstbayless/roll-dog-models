#!/usr/bin/env python3
"""3D model viewer with written feedback.

Shows the generated miniatures in models/original (whole models only: the _base / _figure split parts are
skipped), grouped into categories. It opens on the category list (Up/Down picks, Enter opens; each category shows its
model count). In a category: drag to turn (the zenith stays up), scroll to zoom, Left/Right arrows flip between models,
Page Up/Down jump 10; running off either end carries on into the next/previous category. Escape or Backspace goes back
to the category list. Categories are hand-sorted by theme in categories.json (models folder); army models (lg_, sq_, rd_,
mr_, ct_) go to their army, fae_ ones to the misremembered, orc_, elf_ and kobold_ to their armies, goblin_ to demihuman, and anything not yet sorted falls back to the tools/minis module registering it.
c cycles the model's named colour schemes (original, then each in models/original/<name>.schemes.npz, or the
older models/original/schemes/<name>.json maps where that is missing or stale: see tools/minis/schemes.py) (shown by number only: scheme names are internal); the choice carries on to the next models, falling back to the original where one has fewer.
t toggles impostor mode: the low-LOD version from tools/minis/impostors.py (base as two textured planes,
the figure as a camera-tracking billboard); a missing impostor is rendered on the spot.

Feedback: press Enter, type a note, press Enter again to save it (Escape cancels, Backspace deletes).
A model can collect several notes; Delete removes the newest note on the current model.
Notes are saved to feedback.json in the models folder, keyed by file name:
    {"rd_skater.ply": [{"text": "...", "time": "2026-12-06T14:03:11"}], ...}
Only the viewer writes feedback.json. Notes acted on are recorded separately, by the tools, in feedback_done.json
({"rd_skater.ply": ["2026-12-06T14:03:11", ...]}: the times of the notes addressed), which the viewer only reads.

Usage: uv run viewer.py [models_dir]
"""
import json
import re
import subprocess
import sys
import time
import textwrap
from datetime import datetime
from pathlib import Path

import numpy as np
import pyvista as pv

sys.path.insert(0, str(Path(__file__).parent / "tools" / "minis"))
from materials import read_ply, add_painted  # noqa: E402  (per-vertex paint materials in our PLYs)
import impostors  # noqa: E402
import palette  # noqa: E402  (named colour schemes)

EXTS = {".glb", ".gltf", ".obj", ".stl", ".ply"}
Z_UP = {".stl", ".ply"}  # 3D-print files are Z-up; stand them upright for the Y-up camera
PARTS = ("_base", "_figure")
FADE = 0.07  # seconds to cross-fade between impostor elevation rows (yaw steps switch at once)
MINIS = Path(__file__).parent / "tools" / "minis"
ARMY = {"lg": "legion (army)", "sq": "squad (army)", "rd": "raiders (army)", "mr": "marines (army)", "pa": "power armour (army)",
        "ct": "cultists (army)"}  # name prefix -> army, listed first
PREFIX = dict(ARMY, fae="misremembered (army)", orc="orcs (army)", goblin="demihuman",
              elf="elves (army)", kobold="kobolds (army)", skel="skeletons (army)")  # name prefix -> category, if not in categories.json
LABEL = {"characters2": "characters"}  # module -> fallback category, where they differ


def registry():
    """Model name -> module that registers it (the fallback category), from the registry dicts in tools/minis/*.py
    (NAME = {"model": func, ...}) and NAME["model"] = ... assignments; nothing is imported. characters.py goes
    last: it gathers the other modules' dicts."""
    out = {}
    files = sorted(MINIS.glob("*.py"), key=lambda q: (q.stem == "characters", q.stem))
    for py in files:
        try:
            src = py.read_text()
        except OSError:
            continue
        cat = LABEL.get(py.stem, py.stem)
        names = []
        for m in re.finditer(r"^[A-Z][A-Z0-9_]* = \{", src, re.M):  # the dict, up to its matching brace
            depth, j = 0, m.end() - 1
            while j < len(src):
                depth += {"{": 1, "}": -1}.get(src[j], 0)
                if depth == 0:
                    break
                j += 1
            names += re.findall(r'"(\w+)"\s*:\s*[a-z_]\w*\s*[,}\n]', src[m.end():j + 1])
        names += re.findall(r'^\s*[A-Z][A-Z0-9_]*\["(\w+)"\]\s*=', src, re.M)
        for n in names:
            out.setdefault(n, cat)
    return out


def load_categories(root):
    """categories.json in the models folder: {"category": ["model", ...], ...}, hand-sorted by theme. Returns
    (model -> category, category order)."""
    try:
        d = json.loads((root / "categories.json").read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        d = {}
    return {n: c for c, names in d.items() for n in names}, list(d)


def category(stem, chosen, reg):
    """The hand-chosen category, else the army by name prefix, else the registering module (new models land
    there until they're sorted into categories.json)."""
    if stem in chosen:
        return chosen[stem]
    pre = stem.split("_", 1)[0]
    if pre in PREFIX and "_" in stem:
        return PREFIX[pre]
    return reg.get(stem, "other")


class Viewer:
    def __init__(self, root: Path):
        self.root = root
        skip = [d.parent for d in root.rglob(".viewerignore")]  # a folder containing .viewerignore is skipped
        self.files = sorted(p for p in root.rglob("*") if p.suffix.lower() in EXTS
                            and not any(s in p.parents for s in skip)
                            and "previews" not in p.relative_to(root).parts
                            and not p.stem.endswith(PARTS)
                            # prefer a coloured .ply over a same-named .stl
                            and not (p.suffix.lower() == ".stl" and p.with_suffix(".ply").exists()))
        if not self.files:
            sys.exit(f"No models found under {root}")
        self.db_path = root / "feedback.json"
        self.done_path = root / "feedback_done.json"  # written by the tools, never by the viewer
        self.done = {}
        self.load_done()
        try:
            self.notes = json.loads(self.db_path.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            self.notes = {}
        reg = registry()
        chosen, order = load_categories(root)
        cats = {}
        for p in self.files:
            cats.setdefault(category(p.stem, chosen, reg), []).append(p)
        rank = {}
        for c in sorted(set(ARMY.values()) | {c for c in order if c.endswith("(army)")}) + order:  # armies,
            # then categories.json's order,
            rank.setdefault(c, len(rank))
        self.cats = sorted(cats.items(), key=lambda kv: (rank.get(kv[0], len(rank)), kv[0]))  # then the rest
        self.c = 0  # current category
        self.i = 0  # model within it
        self.menu = True  # showing the category list
        self.typing = None  # the note being typed, or None
        self.impostor = False  # t: show the low-LOD impostor instead of the mesh
        self.scheme = 0  # c: 0 = original paint, k = the model's k-th named colour scheme
        self.scheme_label = ""  # what the current model is shown in
        self.imp = None  # dict(meta, quad, actor, old quad/actor, view, old view, t0) while an impostor is shown
        self.texts = {}  # name -> (actor, corner index or None): updated in place, not re-created, per keystroke

        self.pl = pv.Plotter(title="Model feedback", window_size=(1100, 850))
        self.pl.set_background("#2b2d35", top="#4a4e5c")
        iren = self.pl.iren
        # take over the keyboard: pyvista's own single-key shortcuts (q, b, v, ...) would fire while typing,
        # and the VTK interactor style's char handlers (w = wireframe, e/q = exit, ...) too
        iren.clear_key_event_callbacks()
        iren.add_observer("KeyPressEvent", self.on_key)
        self.pl.enable_terrain_style(mouse_wheel_zooms=True, shift_pans=True)  # turntable: zenith stays up
        # the interactor style's own char handlers (e/q = exit, w = wireframe, ...) fire while typing: drop them,
        # after the style is set, since setting a style attaches its handlers again
        iren.interactor.RemoveObservers("CharEvent")
        self.pl.renderer.AddObserver("StartEvent", self.track_impostor)
        # the impostor's figure quad is drawn in a layer over the base while the camera is above the base top:
        # then nothing of the base can truly hide the figure (all of it stands above that plane), but a flat quad
        # through the base's middle would dip below the top and be cut off by the base's near half
        from vtkmodules.vtkRenderingCore import vtkRenderer
        self.over = vtkRenderer()
        self.over.SetLayer(1)
        self.over.InteractiveOff()
        self.pl.render_window.SetNumberOfLayers(2)
        self.pl.render_window.AddRenderer(self.over)
        self.on_top = False  # figure quad currently in the overlay layer
        iren.interactor.AddObserver("TimerEvent", self.on_timer)  # drives the impostor cross-fade
        self.fading = False
        self.show_menu()

    # ---- feedback ----
    @property
    def cur(self):
        return self.cats[self.c][1]

    def key(self):
        return self.cur[self.i].relative_to(self.root).as_posix()

    def save(self):
        self.db_path.write_text(json.dumps(self.notes, indent=2, sort_keys=True, ensure_ascii=False) + "\n")

    def load_done(self):
        try:
            self.done = {k: set(v) for k, v in json.loads(self.done_path.read_text()).items()}
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    def is_done(self, key, n):
        return n.get("time") in self.done.get(key, ()) or bool(n.get("addressed"))  # (old files kept the flag inline)

    def reload(self):
        """Re-read the file before changing it, in case it was edited while the viewer is open."""
        try:
            self.notes = json.loads(self.db_path.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    def add_note(self, text):
        text = text.strip()
        if text:
            self.reload()
            self.notes.setdefault(self.key(), []).append(
                {"text": text, "time": datetime.now().isoformat(timespec="seconds")})
            self.save()

    def drop_note(self):
        self.reload()
        lst = self.notes.get(self.key())
        if lst:
            lst.pop()
            if not lst:
                del self.notes[self.key()]
            self.save()

    # ---- keyboard ----
    def on_key(self, obj, _event):
        sym = obj.GetKeySym() or ""
        code = obj.GetKeyCode()
        ch = code if isinstance(code, str) else ""
        if self.typing is not None:
            if sym in ("Return", "KP_Enter"):
                self.add_note(self.typing)
                self.typing = None
            elif sym == "Escape":
                self.typing = None
            elif sym == "BackSpace":
                self.typing = self.typing[:-1]
            elif ch and ch.isprintable():
                self.typing += ch
            self.draw_entry()
            self.pl.render()
            return
        if self.menu:
            if sym in ("Up", "Down", "Prior", "Page_Up", "Next", "Page_Down", "Home", "End"):
                d = {"Up": -1, "Down": 1, "Prior": -10, "Page_Up": -10, "Next": 10, "Page_Down": 10,
                     "Home": -len(self.cats), "End": len(self.cats)}[sym]
                self.c = min(max(self.c + d, 0), len(self.cats) - 1)
                self.draw_menu()
                self.pl.render()
            elif sym in ("Return", "KP_Enter", "Right"):
                self.menu = False
                self.i = 0
                self.show_model()
            elif sym in ("q", "Escape"):
                self.pl.close()
            return
        if sym in ("Escape", "BackSpace", "Home"):
            self.show_menu()
        elif sym in ("Return", "KP_Enter"):
            self.typing = ""
            self.draw_text()
            self.pl.render()
        elif sym == "Right":
            self.step(1)
        elif sym == "Left":
            self.step(-1)
        elif sym in ("Prior", "Page_Up"):
            self.step(-10)
        elif sym in ("Next", "Page_Down"):
            self.step(10)
        elif sym == "t":
            self.impostor = not self.impostor
            self.show_model(keep_camera=True)
        elif sym == "c":
            n = len(palette.scheme_names(str(self.cur[self.i])))
            self.scheme = (min(self.scheme, n) + 1) % (n + 1) if n else 0
            self.show_model(keep_camera=True)
        elif sym == "Delete":
            self.drop_note()
            self.draw_text()
            self.pl.render()
        elif sym == "q":
            self.pl.close()

    # ---- display ----
    def step(self, d):
        """Move d models on; past the end of a category carry on into the next one (and back), wrapping only
        from the last category to the first."""
        i, c = self.i + d, self.c
        while i >= len(self.cats[c][1]):
            i -= len(self.cats[c][1])
            c = (c + 1) % len(self.cats)
        while i < 0:
            c = (c - 1) % len(self.cats)
            i += len(self.cats[c][1])
        self.i, self.c = i, c
        self.show_model()

    def clear_scene(self):
        acts = self.over.GetActors()  # the impostor figure (3D actors only: the text overlays stay)
        for a in [acts.GetItemAsObject(k) for k in range(acts.GetNumberOfItems())]:
            self.over.RemoveActor(a)
        self.on_top = False
        ren = self.pl.renderer
        actors = ren.GetActors()  # remove only 3D model actors, not the text overlays
        for a in [actors.GetItemAsObject(k) for k in range(actors.GetNumberOfItems())]:
            ren.RemoveActor(a)
        self.pl.remove_actor("err", render=False)

    def show_menu(self):
        self.menu = True
        self.typing = None
        self.imp = None
        self.fading = False
        self.clear_scene()
        for name in ("notes", "notes_done", "notes_strike", "entry"):  # blank only texts already made: set_text keeps a text's first style
            if name in self.texts:
                self.set_text(name, "")
        self.draw_menu()
        self.pl.render()

    def draw_menu(self):
        self.load_done()
        rows = 22  # entries per column
        cols = []
        for k0 in range(0, len(self.cats), rows):
            col = []
            for k in range(k0, min(k0 + rows, len(self.cats))):
                name, fs = self.cats[k]
                open_ = sum(1 for p in fs for k in [p.relative_to(self.root).as_posix()]
                            for n in self.notes.get(k, []) if not self.is_done(k, n))
                mark = ">" if k == self.c else " "
                col.append(f"{mark} {name:<13}{len(fs):>4}" + (f"  ({open_} open)" if open_ else ""))
            cols.append(col)
        width = max(len(line) for col in cols for line in col) + 4
        lines = []
        for r in range(rows):
            lines.append("".join(col[r].ljust(width) if r < len(col) else " " * width for col in cols).rstrip())
        self.set_text("title", f"Categories ({len(self.files)} models)", position="upper_left", font_size=16,
                      color="white")
        self.set_text("menu", "\n".join(lines).rstrip(), position=(30, 60), font_size=11, color="#e8e2c8",
                      font="courier")
        self.set_text("count", "", position="upper_right", font_size=10, color="#bbbbbb")
        self.set_text("hint", "Up/Down: choose   PgUp/PgDn: 10   Enter: open   q: quit",
                      position="lower_right", font_size=8, color="#999999")

    def show_model(self, keep_camera=False):
        self.menu = False
        if "menu" in self.texts:
            self.set_text("menu", "")
        f = self.cur[self.i]
        ren = self.pl.renderer
        cam = self.pl.camera.copy() if keep_camera else None
        self.imp = None
        if self.impostor:  # impostor textures have alpha: sort their overlaps (costly, so only in this mode)
            self.pl.enable_depth_peeling(4)
            self.over.SetUseDepthPeeling(True)
            self.over.SetMaximumNumberOfPeels(4)
        else:
            self.pl.disable_depth_peeling()
            self.over.SetUseDepthPeeling(False)
        self.clear_scene()
        ren.RemoveAllLights()
        self.scheme_label = ""
        try:
            if self.impostor and f.suffix.lower() == ".ply":
                self.show_impostor(f)
            elif f.suffix.lower() in (".glb", ".gltf"):
                self.pl.import_gltf(str(f))
            else:
                mesh = read_ply(str(f)) if f.suffix.lower() == ".ply" else pv.read(str(f))
                schemes = palette.variants(mesh, str(f)) if f.suffix.lower() == ".ply" else []
                if schemes:  # [(label, mesh)]: from <name>.schemes.npz, else the old JSON maps
                    k = self.scheme if self.scheme <= len(schemes) else 0
                    if k:
                        mesh = schemes[k - 1][1]  # scheme names are internal: show only its number
                    self.scheme_label = f"{k}/{len(schemes)}" if k else "original"
                if "RGB" in mesh.point_data:
                    add_painted(self.pl, mesh)
                else:
                    self.pl.add_mesh(mesh, smooth_shading=True, specular=0.3, color="#b9b4ac")
        except Exception as e:  # keep browsing even if one file is broken
            self.pl.add_text(f"Could not load: {e}", position="upper_edge", font_size=12, color="tomato", name="err")
        self.pl.add_light(pv.Light(light_type="headlight", intensity=0.6))
        self.pl.add_light(pv.Light(position=(3, 6, 5), intensity=0.8))
        if cam is not None:
            self.pl.camera = cam
        elif f.suffix.lower() in Z_UP:  # print files are Z-up: keep the zenith up, look at the front (-Y)
            self.pl.view_vector((0.5, -1.0, 0.35), viewup=(0, 0, 1))
            self.pl.reset_camera()
            self.pl.camera.zoom(1.15)
        else:
            self.pl.view_vector((0.5, 0.35, 1.0), viewup=(0, 1, 0))
            self.pl.reset_camera()
            self.pl.camera.zoom(1.15)
        self.draw_text()
        self.pl.render()

    # ---- impostor mode ----
    def show_impostor(self, f):
        name = f.stem
        names = palette.scheme_names(str(f))  # the impostor follows the chosen colour scheme too
        k = self.scheme if self.scheme <= len(names) else 0
        self.scheme_label = (f"{k}/{len(names)}" if k else "original") if names else ""
        meta = impostors.load(name, k)
        png = impostors.OUT / f"{impostors.stem(name, k)}.png"
        srcs = [f, f.with_name(name + "_figure.ply"), f.with_name(name + "_base.ply")]
        if k:
            srcs += [p.with_name(p.stem + ".schemes.npz") for p in srcs]
        newest = max(p.stat().st_mtime for p in srcs if p.exists())
        if meta is None or "anchor" not in meta or meta.get("cols") != impostors.COLS or not png.exists() or png.stat().st_mtime < newest:  # missing or older than the model (or its parts, or its schemes)
            self.set_text("title", f"rendering impostor for {name}" + (f" (colours {k})" if k else "") + "...")
            self.pl.render()
            subprocess.run([sys.executable, str(Path(impostors.__file__)), name, "--scheme", str(k)], check=True)
            meta = impostors.load(name, k)
        tex = pv.read_texture(str(png))
        tex.interpolate = True
        for corners, tc in impostors.base_quads(meta):
            self.pl.add_mesh(self._quad(corners, tc), texture=tex, lighting=False)
        corners, tc, w = impostors.impostor_quad(meta, (0, -1, 0))
        quad, old = self._quad(corners, tc), self._quad(corners, tc)
        old_actor = self.pl.add_mesh(old, texture=tex, lighting=False, opacity=0.0)  # the view fading out
        actor = self.pl.add_mesh(quad, texture=tex, lighting=False)
        self.imp = dict(meta=meta, quad=quad, actor=actor, old=old, old_actor=old_actor, view=w, old_view=None, t0=0.0)

    @staticmethod
    def _quad(corners, tc):
        q = pv.PolyData(np.asarray(corners, float), faces=[4, 0, 1, 2, 3])
        q.active_texture_coordinates = np.asarray(tc, float)
        return q

    def layer_figure(self, on_top):
        """Move the impostor's figure quads between the overlay layer and the main renderer."""
        if on_top == self.on_top or self.imp is None:
            return
        src, dst = (self.pl.renderer, self.over) if on_top else (self.over, self.pl.renderer)
        for a in (self.imp["old_actor"], self.imp["actor"]):
            src.RemoveActor(a)
            dst.AddActor(a)
        self.on_top = on_top

    def track_impostor(self, *_):
        """Before every render: turn the impostor to the camera and pick its atlas view."""
        im = self.imp
        if im is None:
            return
        cam = self.pl.camera
        self.over.SetActiveCamera(self.pl.renderer.GetActiveCamera())  # the plotter may swap camera objects
        top = im["meta"]["anchor"][2]
        above = (cam.position[2] > top) if not cam.parallel_projection else \
            (cam.position[2] > cam.focal_point[2])
        self.layer_figure(above and im["meta"].get("base") is not None)
        v = np.asarray(cam.position) - np.asarray(cam.focal_point)
        v = v / np.linalg.norm(v)
        eye = None if cam.parallel_projection else cam.position
        corners, tc, w = impostors.impostor_quad(im["meta"], v, eye)
        now = time.monotonic()
        if w["row"] != im["view"]["row"]:  # new elevation row: cross-fade to it
            im["old_view"], im["view"], im["t0"] = im["view"], w, now
        elif w["col"] != im["view"]["col"]:  # a yaw step: switch at once (ending any fade under way)
            im["old_view"], im["view"], im["t0"] = None, w, now - FADE
        a = min(1.0, (now - im["t0"]) / FADE)
        im["quad"].points = corners
        im["quad"].active_texture_coordinates = tc
        im["actor"].prop.opacity = a
        if im["old_view"] is not None and a < 1.0:
            oc, otc, _ = impostors.impostor_quad(im["meta"], v, eye, w=im["old_view"])
            im["old"].points = oc - v * 0.02  # just behind the new one
            im["old"].active_texture_coordinates = otc
            im["old_actor"].prop.opacity = 1.0 - a
            self.fading = True
            if not getattr(self, "timer", None):  # made on first use: needs the started interactor
                self.timer = self.pl.iren.interactor.CreateRepeatingTimer(15)
        else:
            im["old_actor"].prop.opacity = 0.0
            self.fading = False

    def on_timer(self, *_):
        if self.fading:
            self.pl.render()

    # ---- text: actors made once, then only their strings change ----
    def set_text(self, name, text, **kw):
        if name not in self.texts:
            pos = kw.get("position")
            a = self.pl.add_text(text, name=name, **kw)
            self.pl.renderer.RemoveActor(a)  # text lives in the top layer, over the impostor figure
            self.over.AddActor(a)
            corner = {"lower_left": 0, "lower_right": 1, "upper_left": 2, "upper_right": 3}.get(pos) \
                if isinstance(pos, str) else None
            self.texts[name] = (a, corner)
            return
        a, corner = self.texts[name]
        if corner is not None:
            a.SetText(corner, text)
        else:
            a.SetInput(text)

    def draw_entry(self):
        if self.typing is not None:
            shown = "\n".join(textwrap.wrap(self.typing, 90)[-3:]) if self.typing else ""
            entry = f"note> {shown}_"
            hint = "typing: Enter saves   Esc cancels   Backspace deletes"
        else:
            entry = ""
            hint = ("drag: turn   scroll: zoom   Left/Right: next   PgUp/PgDn: 10   Enter: write feedback   "
                    "Delete: remove newest note   c: colours   t: impostor" + (" (on)" if self.impostor else "")
                    + "   Esc: categories   q: quit")
        self.set_text("entry", entry, position=(20, 20), font_size=12, color="#ffd36b")
        self.set_text("hint", hint, position="lower_right", font_size=8, color="#999999")

    def draw_text(self):
        f = self.cur[self.i]
        self.set_text("title", f"{self.cats[self.c][0]}  {self.i + 1}/{len(self.cur)}   {f.stem.replace('_', ' ')}"
                      + ("   [impostor]" if self.impostor else "")
                      + (f"   colours: {self.scheme_label}" if self.scheme_label else ""),
                      position="upper_left", font_size=16, color="white")
        self.load_done()
        open_ = sum(1 for k, lst in self.notes.items() for n in lst if not self.is_done(k, n))
        self.set_text("count", f"{len(self.notes)}/{len(self.files)} with feedback, {open_} notes open",
                      position="upper_right", font_size=10, color="#bbbbbb")
        # Open notes bright; addressed ones (listed in feedback_done.json) greyed and struck through. Three
        # monospace text actors share one position and the same line count (a blank " " line where a row belongs
        # to another actor), so their rows line up: open text, done text, and a row of dashes over each done row.
        open_rows, done_rows, strike = [], [], []
        for n in self.notes.get(self.key(), [])[-6:]:
            done = self.is_done(self.key(), n)
            for j, w in enumerate(textwrap.wrap(n["text"], 90) or [""]):
                row = ("- " if j == 0 else "  ") + w
                open_rows.append(" " if done else row)
                done_rows.append(row if done else " ")
                strike.append(" " * 2 + "-" * len(w) if done else " ")
        for name, rows, colour in (("notes", open_rows, "#e8e2c8"), ("notes_done", done_rows, "#6c6c6c"),
                                   ("notes_strike", strike, "#8a8a8a")):
            self.set_text(name, "\n".join(rows), position=(20, 70), font_size=10, color=colour,
                          font="courier")
        self.draw_entry()

    def run(self):
        self.pl.show()


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "models" / "original").resolve()
    Viewer(root).run()
